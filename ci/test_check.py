"""Regression fixtures for check.sh; no external network or packages needed."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import unittest


CHECK = Path(__file__).with_name("check.sh").resolve()


class LinkHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/redirect":
            self.send_response(302)
            self.send_header("Location", "/ok")
        elif self.path == "/loop":
            self.send_response(302)
            self.send_header("Location", "/loop")
        else:
            self.send_response(200 if self.path == "/ok" else 404)
        self.end_headers()

    def log_message(self, *args):
        pass


class CheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("localhost", 0), LinkHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://localhost:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="profile-check-")
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        (self.repo / "ci").mkdir()
        (self.repo / "profile").mkdir()
        shutil.copyfile(CHECK, self.repo / "ci/check.sh")
        self.profile = self.repo / "profile/README.md"
        self.profile.write_text(f"# Profile\n\n[Site]({self.url}/ok)\n")
        (self.repo / "version-register.json").write_text('{"components": []}\n')
        (self.repo / ".gitignore").write_text("CLAUDE.md\n")
        self.git("init", "-q")
        self.git("config", "user.name", "Check tests")
        self.git("config", "user.email", "checks@example.invalid")
        self.git("add", ".")
        self.git("-c", "commit.gpgsign=false", "commit", "-qm", "Baseline")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.repo, check=True, capture_output=True, text=True
        )

    def check(self, expected_error=None):
        result = subprocess.run(
            ["bash", "ci/check.sh"], cwd=self.repo,
            capture_output=True, text=True, timeout=30,
        )
        output = result.stdout + result.stderr
        if expected_error is None:
            self.assertEqual(result.returncode, 0, output)
            self.assertEqual(output, "")
        else:
            self.assertNotEqual(result.returncode, 0, output)
            self.assertIn(expected_error, output)

    def test_clean_checkout(self):
        self.assertEqual(self.git("status", "--porcelain").stdout, "")
        self.check()

    def test_missing_profile(self):
        self.profile.unlink()
        self.check("must exist and contain text")

    def test_empty_profile(self):
        self.profile.write_text("")
        self.check("must exist and contain text")

    def test_blank_profile(self):
        self.profile.write_text("\n")
        self.check("must exist and contain text")

    def test_dead_link(self):
        self.profile.write_text(f"[Dead]({self.url}/missing)\n")
        self.check("expected HTTP 200, got 404")

    def test_redirect_to_live_page(self):
        self.profile.write_text(f"[Moved]({self.url}/redirect)\n")
        self.check()

    def test_redirect_limit(self):
        self.profile.write_text(f"[Loop]({self.url}/loop)\n")
        self.check("expected HTTP 200")

    def test_no_links(self):
        self.profile.write_text("# Profile\n")
        self.check("must contain an HTTP(S) link")

    def test_committed_markdown_conflict(self):
        # Put the defect in the baseline too: only the content scan can find it.
        self.profile.write_text(f"{'<' * 7} ours\n[Site]({self.url}/ok)\n")
        self.git("add", "profile/README.md")
        self.git("-c", "commit.gpgsign=false", "commit", "-qm", "Conflict fixture")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.check("conflict markers found")

    def test_whitespace_in_each_git_state(self):
        original = self.profile.read_text()
        for state in ("unstaged", "staged", "committed"):
            with self.subTest(state=state):
                self.profile.write_text(original + "Bad whitespace \n")
                if state != "unstaged":
                    self.git("add", "profile/README.md")
                if state == "committed":
                    self.git("-c", "commit.gpgsign=false", "commit", "-qm", "Whitespace fixture")
                self.check("trailing whitespace")
                if state != "unstaged":
                    # Fixing the worktree must not hide the index/HEAD defect.
                    self.profile.write_text(original)
                    self.check("trailing whitespace")

    def test_malformed_register(self):
        (self.repo / "version-register.json").write_text('{"components": [')
        self.check("version-register.json:")

    def test_tracked_agent_file(self):
        path = self.repo / "nested/CLAUDE.md"
        path.parent.mkdir()
        path.write_text("Forbidden fixture\n")
        self.git("add", "-f", "nested/CLAUDE.md")
        self.check("CLAUDE.md must not be tracked")
        path.unlink()
        self.check("CLAUDE.md must not be tracked")

    def test_missing_base_ref(self):
        self.git("update-ref", "-d", "refs/remotes/origin/main")
        self.check("Not a valid object name origin/main")

    def test_required_files_removed_from_index(self):
        for name in ("profile/README.md", "version-register.json"):
            with self.subTest(name=name):
                self.git("rm", "--cached", name)
                self.check(f"{name} must be tracked")
                self.git("add", name)

    def test_staged_bad_profile_with_healthy_worktree(self):
        original = self.profile.read_text()
        cases = [
            ("", "must exist and contain text"),
            (f"[Dead]({self.url}/missing)\n", "expected HTTP 200, got 404"),
        ]
        for content, error in cases:
            with self.subTest(error=error):
                self.profile.write_text(content)
                self.git("add", "profile/README.md")
                self.profile.write_text(original)
                self.check(error)

    def test_staged_bad_register_with_healthy_worktree(self):
        register = self.repo / "version-register.json"
        original = register.read_text()
        register.write_text("{")
        self.git("add", "version-register.json")
        register.write_text(original)
        self.check("version-register.json: index:")

    def test_main_whitespace_fix_does_not_break_older_branch(self):
        original = self.profile.read_text()
        self.profile.write_text(original + "Inherited whitespace \n")
        self.git("add", "profile/README.md")
        self.git("-c", "commit.gpgsign=false", "commit", "-qm", "Old baseline")
        self.profile.write_text(original)
        self.git("add", "profile/README.md")
        self.git("-c", "commit.gpgsign=false", "commit", "-qm", "Main fixes whitespace")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("checkout", "--detach", "HEAD~1")
        self.check()


if __name__ == "__main__":
    unittest.main()
