"""Review findings about the notes file and secret-looking values:
a note that states a password, key or token is refused while ordinary notes about where one is kept
are accepted; writing a note or updating the notes file leaves every other line byte-identical and
keeps a byte order mark; the default of an environment variable whose name suggests a secret is not
copied into the model.
Run: python -m unittest discover -s tests"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from handoff247 import build, mcp, notes  # noqa: E402
from handoff247.mermaid import all_diagrams  # noqa: E402
from handoff247.pipeline import analyze_project  # noqa: E402
from handoff247.render_md import Linker, Pages  # noqa: E402

NEWSROOM = ROOT / "tests" / "fixtures" / "newsroom"
BOM = b"\xef\xbb\xbf"
NOT_COPIED = "[value not copied]"

# Each of these states a value; the reviewer's list, all accepted before the fix.
STATED_SECRETS = [
    "The admin password is hunter2hunter2 for now",
    "The DB password is tr0ub4dor&3",
    "the token is 9f8a7b6c5d4e3f2a1b0c9d8e7f6a5b4c",
    "the api key is 7c2e91aa-55b0-4e1c-9d3f-0a1b2c3d4e5f",
    "The password is Winter2026-prod",
    "The password is Passw0rd-admin.",
    "the secret is CORRECT-HORSE-BATTERY-42",
    "pwd is Hunter2hunter2X",
    "the key is Hunter2hunter2X",
    "login admin / pw Xk29dkLLq0aa",
    # further shapes of the same thing
    "The password is now hunter2hunter2",
    "the passphrase is 'Blue42Monkey'",
    "The password is \"Hunter2 hunter2\"",
    "The token is XkqdkLLqZaaPQw",                      # letters only, but no word looks like this
    "the secret is deadbeefcafebabefeedface",           # hexadecimal without a digit
    "The secret is rotated2024 style quarterly",        # one token with a digit after "is": see test_mcp.py
]
# Ordinary notes: where a secret is kept, what it is for, how it is handled.
ORDINARY_NOTES = [
    "The password is kept in 1Password under Ops",
    "the token is rotated monthly",
    "the API key is in the vault",
    "The secret is stored in Azure Key Vault",
    "password is required for login",
    "the key is to restart the worker first",
    # accepted before this fix as well, and still
    "The API key is AWS_SECRET_KEY_2 in the vault; ask ops.",
    "The password is 1Password-managed (vault Newsroom).",
    "The token is HS256-signed and expires after 30min.",
    "The token is short-lived and user-specific.",
    "The token is refreshed nightly by cron",
    "The password is 12 characters long at least",
    "The key is **not** in the repository",
    "The API key is $NEWS_API_KEY, set by the deploy script",
    "The admin password is stored in the team vault under ops/newsroom",
]


def call(server, tool, /, **args):
    return server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": args}})


def text_of(reply):
    return reply["result"]["content"][0]["text"]


def lone_lf(data: bytes) -> int:
    return data.replace(b"\r\n", b"").count(b"\n")


class _Copy(unittest.TestCase):
    """A private copy of the newsroom fixture with an LF notes file."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "newsroom"
        shutil.copytree(NEWSROOM, self.root)
        self.notes = self.root / notes.DEFAULT_NAME
        self.server = mcp.Server(str(self.root))
        if not self.notes.exists():
            notes.update(self.notes, analyze_project(self.root))
        self.notes.write_bytes(self.notes.read_bytes().replace(b"\r\n", b"\n"))

    def write(self, **args):
        return call(self.server, "handoff_write_note", **args)

    def ok(self, reply):
        self.assertNotIn("error", reply)
        self.assertFalse(reply["result"]["isError"], text_of(reply))


class StatedSecretTest(_Copy):
    def test_a_note_that_states_a_secret_is_refused(self):
        self.ok(self.write(heading="Project", text="base"))
        before = self.notes.read_bytes()
        for bad in STATED_SECRETS:
            with self.subTest(text=bad):
                reply = self.write(heading="Project", text=bad, replace=True)
                self.assertNotIn("error", reply)
                self.assertTrue(reply["result"]["isError"], f"accepted: {bad!r}")
                self.assertIn("text looks like it contains a key, token or password", text_of(reply))
                self.assertEqual(self.notes.read_bytes(), before)

    def test_an_ordinary_note_about_a_secret_is_accepted(self):
        for fine in ORDINARY_NOTES:
            with self.subTest(text=fine):
                self.ok(self.write(heading="Project", text=fine, replace=True))
                self.assertIn(fine, notes.load(self.notes).get("Project"))

    def test_the_rule_itself(self):
        for bad in STATED_SECRETS:
            self.assertTrue(mcp.states_secret(bad), bad)
        for fine in ORDINARY_NOTES:
            self.assertFalse(mcp.states_secret(fine), fine)


class WriteNoteBytesTest(_Copy):
    def assert_lines_kept(self, old: bytes, new: bytes, heading: str) -> None:
        """Every line of the old file outside the body of ``heading`` is in the new file, in order,
        with the bytes (line ending included) it had."""
        lines = old.splitlines(keepends=True)
        mark = b"## " + heading.encode("utf-8")
        start = next(i for i, l in enumerate(lines) if l.rstrip(b"\r\n") == mark)
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(b"## ")), len(lines))
        pos = 0
        for line in lines[:start + 1] + lines[end:]:
            at = new.find(line, pos)
            self.assertGreaterEqual(at, 0, f"line was rewritten or lost: {line!r}")
            pos = at + len(line)
        self.assertEqual(new[:len(lines[0])], lines[0])
        self.assertTrue(new.endswith(b"".join(lines[end:])))

    def test_mixed_line_endings_stay_as_they_are(self):
        lf = self.notes.read_bytes()
        parts = lf.split(b"\n")
        old = b"\r\n".join(parts[:12]) + b"\r\n" + b"\n".join(parts[12:])        # 12 CRLF lines, the rest LF
        self.assertGreater(lone_lf(old), 12)
        self.notes.write_bytes(old)
        self.ok(self.write(heading="Topic: Deploy and release", text="deploy note\nsecond line"))
        new = self.notes.read_bytes()
        self.assert_lines_kept(old, new, "Topic: Deploy and release")
        self.assertIn(b"deploy note\nsecond line\n", new)                        # LF like the lines around it
        self.assertEqual(new.count(b"\r\n"), 12)
        self.assertEqual(new.count(b"\r"), 12)
        self.assertIn("deploy note", notes.load(self.notes).get("Topic: Deploy and release"))

    def test_note_under_a_crlf_heading_of_a_mixed_file_uses_crlf(self):
        lf = self.notes.read_bytes()
        parts = lf.split(b"\n")
        old = b"\r\n".join(parts[:12]) + b"\r\n" + b"\n".join(parts[12:])
        self.notes.write_bytes(old)
        self.assertIn(b"## Project\r\n", old)
        self.ok(self.write(heading="Project", text="An order tool.\nSecond line."))
        new = self.notes.read_bytes()
        self.assert_lines_kept(old, new, "Project")
        self.assertIn(b"## Project\r\nAn order tool.\r\nSecond line.\r\n", new)
        self.assertEqual(lone_lf(new), lone_lf(old))
        self.assertEqual(new.count(b"\r"), new.count(b"\r\n"))

    def test_byte_order_mark_is_kept(self):
        old = BOM + self.notes.read_bytes()
        self.notes.write_bytes(old)
        self.ok(self.write(heading="Project", text="An order tool."))
        new = self.notes.read_bytes()
        self.assertTrue(new.startswith(BOM))
        self.assertEqual(new.count(BOM), 1)
        self.assert_lines_kept(old, new, "Project")
        self.assertNotIn(b"\r", new)
        self.assertIn("An order tool.", notes.load(self.notes).get("Project"))

    def test_crlf_file_stays_crlf(self):
        old = self.notes.read_bytes().replace(b"\n", b"\r\n")
        self.notes.write_bytes(old)
        self.ok(self.write(heading="Project", text="one\ntwo"))
        self.ok(self.write(heading="Topic: Deploy and release", text="three"))
        new = self.notes.read_bytes()
        self.assertEqual(lone_lf(new), 0)
        self.assertEqual(new.count(b"\r"), new.count(b"\r\n"))
        self.assertIn(b"one\r\ntwo\r\n", new)

    def test_file_keeps_its_last_newline_and_a_new_heading_goes_to_the_end(self):
        old = b"# Mine\r\n\r\n## Project\r\nTODO\r\n"
        self.notes.write_bytes(BOM + old)
        self.ok(self.write(heading="Project", text="filled"))
        new = self.notes.read_bytes()
        self.assertTrue(new.startswith(BOM + b"# Mine\r\n\r\n## Project\r\nfilled\r\n"))
        self.assertTrue(new.endswith(b"\r\n"))
        self.ok(self.write(heading="Topic: Deploy and release", text="by hand"))
        newer = self.notes.read_bytes()
        self.assertTrue(newer.startswith(new))                                   # only an addition at the end
        self.assertIn(b"\r\n## Topic: Deploy and release\r\nby hand\r\n", newer)
        self.assertEqual(lone_lf(newer), 0)


class UpdateBytesTest(unittest.TestCase):
    """``handoff247 notes`` on a notes file a person wrote."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "desk"
        self.root.mkdir()
        (self.root / "main.py").write_text('"""Orders."""\ndef run():\n    return 1\n', encoding="utf-8")
        self.path = self.root / notes.DEFAULT_NAME

    def update(self):
        return notes.update(self.path, analyze_project(self.root, "Desk"))

    def test_byte_order_mark_is_kept(self):
        old = BOM + b"# My notes\n\n## Project\nFront desk records.\n"
        self.path.write_bytes(old)
        added = self.update()[0]
        new = self.path.read_bytes()
        self.assertGreater(added, 0)
        self.assertTrue(new.startswith(old), new[:60])
        self.assertEqual(new.count(BOM), 1)
        self.assertIn(b"## File: main.py", new)
        self.assertEqual(self.update()[:2], (0, 0))
        self.assertEqual(self.path.read_bytes(), new)

    def test_added_lines_use_the_ending_most_lines_have(self):
        old = b"# My notes\r\n\n## Project\nFront desk records.\n\n## Topic: Mine\nKept by hand.\n"   # 1 CRLF, 7 LF
        self.path.write_bytes(old)
        self.update()
        new = self.path.read_bytes()
        self.assertTrue(new.startswith(old))
        self.assertEqual(new.count(b"\r"), 1)
        crlf = old.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        self.path.write_bytes(crlf)
        self.update()
        new = self.path.read_bytes()
        self.assertTrue(new.startswith(crlf))
        self.assertEqual(lone_lf(new), 0)


class SecretEnvDefaultTest(unittest.TestCase):
    """The literal default (or set value) of an environment variable whose name suggests a secret."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        root = Path(cls.tmp.name) / "svc"
        root.mkdir()
        (root / "app.py").write_text(
            'import os\n\n'
            'TOKEN = os.environ.get("API_TOKEN", "ZZLIT52-defaulttoken")\n'
            'MODE = os.environ.get("APP_MODE", "production-eu")\n'
            'PORT = os.environ.get("PORT", "8123")\n\n'
            'def main():\n    return TOKEN, MODE, PORT\n\n'
            'if __name__ == "__main__":\n    main()\n', encoding="utf-8")
        (root / "run.sh").write_text('#!/bin/sh\nexport DB_PASSWORD=ZZSETLIT99-pw\nexport APP_REGION=eu-west\npython app.py\n',
                                     encoding="utf-8", newline="\n")
        cls.project = analyze_project(root, "Svc")
        cls.env = cls.project.links["env"]

    def test_the_model_does_not_hold_the_value(self):
        self.assertEqual([r["default"] for r in self.env["API_TOKEN"]["reads"]], [NOT_COPIED])
        self.assertEqual([w["value"] for w in self.env["DB_PASSWORD"]["writes"]], [NOT_COPIED])
        dumped = json.dumps(self.env)
        self.assertNotIn("ZZLIT52", dumped)
        self.assertNotIn("ZZSETLIT99", dumped)

    def test_other_names_keep_their_values(self):
        self.assertEqual([r["default"] for r in self.env["APP_MODE"]["reads"]], ["production-eu"])
        self.assertEqual([r["default"] for r in self.env["PORT"]["reads"]], ["8123"])
        self.assertEqual([w["value"] for w in self.env["APP_REGION"]["writes"]], ["eu-west"])
        self.assertIn(8123, [p["port"] for p in self.project.links["ports"]])

    def test_a_secret_name_without_a_literal_stays_empty(self):
        root = Path(self.tmp.name) / "bare"
        root.mkdir()
        (root / "app.py").write_text('import os\nKEY = os.environ.get("SIGNING_KEY")\nK2 = os.environ["SIGNING_KEY"]\n',
                                     encoding="utf-8")
        env = analyze_project(root, "Bare").links["env"]
        self.assertEqual({r["default"] for r in env["SIGNING_KEY"]["reads"]}, {""})

    def test_running_page_and_json_do_not_print_it(self):
        loaded = notes.Notes()
        pages = Pages(self.project, all_diagrams(self.project), loaded, Linker("plain"), notes.DEFAULT_NAME, "2026-01-01")
        running = pages.running()
        self.assertIn("API_TOKEN", running)
        self.assertIn(NOT_COPIED, running)
        self.assertIn("production-eu", running)
        self.assertNotIn("ZZLIT52", running)
        self.assertNotIn("ZZSETLIT99", running)
        links = json.dumps(build.to_json(self.project, loaded, "2026-01-01")["links"]["env"])
        self.assertNotIn("ZZLIT52", links)
        self.assertNotIn("ZZSETLIT99", links)


if __name__ == "__main__":
    unittest.main()
