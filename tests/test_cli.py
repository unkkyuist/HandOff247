"""Command line behaviour: arguments that must be refused, and option order for trace."""
from __future__ import annotations

import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff247.cli import main  # noqa: E402

NEWSROOM = ROOT / "tests" / "fixtures" / "newsroom"
SENTINEL = "# My own project readme - do not lose\n"


def run(argv: list[str]) -> tuple[object, str, str]:
    """Return (exit code, stdout, stderr); an argparse exit is reported as its code."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = main(argv)
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), err.getvalue()


class CliCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="handoff247-cli-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def project(self, name: str = "proj") -> Path:
        dst = self.tmp / name
        shutil.copytree(NEWSROOM, dst)
        (dst / "README.md").write_text(SENTINEL, encoding="utf-8")
        return dst


class OutIsProjectTest(CliCase):
    def assert_untouched(self, root: Path):
        self.assertEqual((root / "README.md").read_text(encoding="utf-8"), SENTINEL)
        for name in ("index.html", "handoff.json", "HANDOFF.notes.md", "wiki"):
            self.assertFalse((root / name).exists(), name)

    def test_build_refuses_out_equal_to_project(self):
        root = self.project()
        code, out, err = run(["build", str(root), "--out", str(root)])
        self.assertEqual(code, 2)
        self.assertIn("--out is the project folder itself", err)
        self.assert_untouched(root)

    def test_go_refuses_out_equal_to_project(self):
        root = self.project()
        for extra in ([], ["--single"], ["--workspace"]):
            code, out, err = run([str(root), "--out", str(root / "."), *extra])
            self.assertEqual(code, 2, extra)
            self.assertIn("--out is the project folder itself", err)
            self.assert_untouched(root)

    def test_sub_folder_is_still_allowed(self):
        root = self.project()
        code, out, err = run(["build", str(root), "--out", str(root / "docs" / "handoff"), "--date", "2026-01-01"])
        self.assertEqual(code, 0, err)
        self.assertTrue((root / "docs" / "handoff" / "index.html").is_file())
        self.assertEqual((root / "README.md").read_text(encoding="utf-8"), SENTINEL)


class DateTest(CliCase):
    def test_build_rejects_text_that_is_not_a_date(self):
        root, out_dir = self.project(), self.tmp / "pack"
        for bad in ("notadate", "20260101", "2026-13-01"):
            code, out, err = run(["build", str(root), "-o", str(out_dir), "--date", bad])
            self.assertEqual(code, 2, bad)
            self.assertIn("YYYY-MM-DD", err)
            self.assertFalse(out_dir.exists(), bad)

    def test_go_rejects_text_that_is_not_a_date(self):
        root, out_dir = self.project(), self.tmp / "pack"
        code, out, err = run([str(root), "-o", str(out_dir), "--date", "notadate"])
        self.assertEqual(code, 2)
        self.assertFalse(out_dir.exists())
        self.assertFalse((root / "HANDOFF.notes.md").exists())

    def test_iso_date_is_printed(self):
        root, out_dir = self.project(), self.tmp / "pack"
        code, out, err = run(["build", str(root), "-o", str(out_dir), "--date", "2026-01-01"])
        self.assertEqual(code, 0, err)
        self.assertIn("2026-01-01", (out_dir / "README.md").read_text(encoding="utf-8"))


class TraceArgumentsTest(unittest.TestCase):
    root = str(NEWSROOM)

    def test_option_before_the_words(self):
        first = run(["trace", self.root, "publish", "--user", "editor"])
        after = run(["trace", self.root, "--user", "editor", "publish"])
        self.assertEqual(after[0], 0, after[2])
        self.assertIn('"Publish"', after[1])
        self.assertEqual(after[1], first[1])

    def test_stray_arguments_are_still_refused(self):
        code, out, err = run(["trace", self.root, "publish", "--bogus"])
        self.assertEqual(code, 2)
        self.assertIn("unrecognized arguments", err)
        code, out, err = run(["build", self.root, "stray"])
        self.assertEqual(code, 2)
        self.assertIn("unrecognized arguments", err)

    def test_unknown_user_with_words_is_an_error(self):
        code, out, err = run(["trace", self.root, "publish", "--user", "wizard"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("no user type 'wizard'", err)
        for known in ("author", "editor"):
            self.assertIn(known, err)
        self.assertEqual(run(["trace", self.root, "publish", "--user", "Editor"])[0], 0)

    def test_limit_below_one_is_refused(self):
        for bad in ("0", "-1", "x"):
            code, out, err = run(["trace", self.root, "publish", "--limit", bad])
            self.assertEqual(code, 2, bad)
            self.assertEqual(out, "")
        code, out, err = run(["trace", self.root, "publish", "--limit", "1"])
        self.assertEqual(code, 0, err)
        self.assertEqual(len(re.findall(r"(?m)^\s*\d+\. ", out)), 1, out)

    def test_empty_question_is_an_error(self):
        for blank in ("", "   "):
            code, out, err = run(["trace", self.root, blank])
            self.assertEqual(code, 2, repr(blank))
            self.assertEqual(out, "")
            self.assertIn("question is empty", err)
        self.assertEqual(run(["trace", self.root, "publish"])[0], 0)

    def test_empty_question_with_user_is_the_user_flow(self):
        # the refusal itself says "use --user", so a call that does must not be refused
        for argv in (["--user", "editor", ""], ["", "--user", "editor"], ["--user", "editor", "   "]):
            code, out, err = run(["trace", self.root, *argv])
            self.assertEqual(code, 0, (argv, err))
            self.assertNotIn("question is empty", err)
            self.assertEqual(json.loads(out)["user_type"], "editor", argv)
        code, out, err = run(["trace", self.root, "", "--user", "wizard"])
        self.assertEqual(code, 2)
        self.assertIn("no user type 'wizard'", err)


class UnknownCommandTest(CliCase):
    def test_first_word_that_is_neither_command_nor_folder(self):
        code, out, err = run([str(self.tmp / "frobnicate")])
        self.assertEqual(code, 2)
        self.assertIn("not a command", err)
        for command in ("build", "trace", "mcp"):
            self.assertIn(command, err)
        code, out, err = run(["buid", str(self.tmp)])
        self.assertEqual(code, 2)
        self.assertIn("not a command", err)

    def test_explicit_go_and_existing_file_keep_the_plain_message(self):
        code, out, err = run(["go", str(self.tmp / "frobnicate")])
        self.assertEqual(code, 2)
        self.assertIn("is not a folder", err)
        self.assertNotIn("not a command", err)
        f = self.tmp / "a-file.txt"
        f.write_text("x", encoding="utf-8")
        code, out, err = run([str(f)])
        self.assertEqual(code, 2)
        self.assertIn("is not a folder", err)
        self.assertNotIn("not a command", err)


if __name__ == "__main__":
    unittest.main()
