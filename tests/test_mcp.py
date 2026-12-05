"""Regression tests for the MCP server: argument checking, the notes-writing guarantees and protocol edge cases."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from handoff247 import mcp, notes  # noqa: E402

NEWSROOM = ROOT / "tests" / "fixtures" / "newsroom"
SUBMIT = "POST /desk/<int:article_id>/submit"


def call(server, tool, /, **args):
    return server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": args}})


def text_of(reply):
    return reply["result"]["content"][0]["text"]


class _Copy(unittest.TestCase):
    """A private copy of the newsroom fixture with an LF notes file."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "newsroom"
        shutil.copytree(NEWSROOM, self.root)
        self.notes = self.root / notes.DEFAULT_NAME
        if self.notes.exists():
            self.notes.write_bytes(self.notes.read_bytes().replace(b"\r\n", b"\n"))
        self.server = mcp.Server(str(self.root))

    def write(self, **args):
        return call(self.server, "handoff_write_note", **args)

    def ok(self, reply):
        self.assertNotIn("error", reply)
        self.assertFalse(reply["result"]["isError"], text_of(reply))
        return text_of(reply)

    def refused(self, reply, word=""):
        self.assertNotIn("error", reply, reply)
        self.assertTrue(reply["result"]["isError"], text_of(reply))
        self.assertIn(word, text_of(reply))
        return text_of(reply)


class WriteNoteTest(_Copy):
    def test_only_a_json_true_replaces_existing_text(self):
        self.ok(self.write(heading="Project", text="first text"))
        for bad in ("false", 1, "true"):
            self.refused(self.write(heading="Project", text="second text", replace=bad))
            self.assertIn("first text", notes.load(self.notes).get("Project"))
        self.refused(self.write(heading="Project", text="second text"), "already has text")
        self.refused(self.write(heading="Project", text="second text", replace=False), "already has text")
        self.assertIn("first text", notes.load(self.notes).get("Project"))
        self.ok(self.write(heading="Project", text="second text", replace=True))
        got = notes.load(self.notes).get("Project")
        self.assertIn("second text", got)
        self.assertNotIn("first text", got)

    def test_summarize_must_be_a_boolean(self):
        self.refused(call(self.server, "handoff_build", summarize="false"), "summarize")

    def test_carriage_return_cannot_inject_a_heading(self):
        self.ok(self.write(heading="Project", text="base"))
        before = self.notes.read_bytes()
        self.refused(self.write(heading="Topic: Deploy and release", text="fine\r## Injected heading\rmore", replace=True),
                     "must not contain")
        self.refused(self.write(heading="Project", text="a\r## Topic: X\rb", replace=True), "must not contain")
        self.assertEqual(self.notes.read_bytes(), before)
        self.ok(self.write(heading="Project", text="a\r\nb", replace=True))
        data = self.notes.read_bytes()
        self.assertNotIn(b"\r", data.replace(b"\r\n", b""))
        loaded = notes.load(self.notes)
        self.assertTrue(loaded.get("Project").startswith("a\nb"))
        self.assertFalse(loaded.get("Topic: X"))
        self.assertFalse(loaded.get("Injected heading"))

    def test_lf_notes_file_stays_lf(self):
        self.ok(self.write(heading="Topic: Deploy and release", text="deploy note"))
        self.assertNotIn(b"\r", self.notes.read_bytes())
        self.ok(self.write(heading="Topic: Deploy and release", text="deploy note two", replace=True))
        data = self.notes.read_bytes()
        self.assertNotIn(b"\r", data)
        self.assertIn(b"deploy note two", data)

    def test_secret_shapes_are_refused(self):
        self.ok(self.write(heading="Project", text="base"))
        before = self.notes.read_bytes()
        for bad in ("The admin password is hunter2PASSWORDxyz and the db one is Sup3rS3cret!",
                    "DATABASE_URL is postgres://dbuser:UrlPassw0rd555@host:5432/db",
                    "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.abcDEF123456"):
            self.refused(self.write(heading="Project", text=bad, replace=True), "say where it is kept")
            self.assertEqual(self.notes.read_bytes(), before)
        for fine in ("The token is refreshed nightly by cron",
                     "The admin password is stored in the team vault under ops/newsroom",
                     "Docs at https://example.com:8443/guide"):
            self.ok(self.write(heading="Project", text=fine, replace=True))

    def test_notes_naming_a_location_tool_or_format_are_accepted(self):
        self.ok(self.write(heading="Project", text="base"))
        for fine in ("The API key is AWS_SECRET_KEY_2 in the vault; ask ops.",
                     "The password is 1Password-managed (vault Newsroom).",
                     "The token is HS256-signed and expires after 30min."):
            self.ok(self.write(heading="Project", text=fine, replace=True))
            self.assertIn(fine, notes.load(self.notes).get("Project"))
        before = self.notes.read_bytes()
        # "The secret is rotated2024 style quarterly" was in the accepted list above. Moved here after a review:
        # one token with a digit right after "secret is" cannot be told from "the password is hunter2hunter2",
        # which must be refused, so it is refused too (tests/test_review_notes.py has both lists).
        for bad in ("The secret is rotated2024 style quarterly",
                    "the password is Hunter2Pass99",
                    "The password is Hunter2Pass99 for the admin account",
                    "Deploy notes.\nThe API key was 'Ab12cdEF34gh'.\nAsk ops."):
            self.refused(self.write(heading="Project", text=bad, replace=True), "say where it is kept")
            self.assertEqual(self.notes.read_bytes(), before)


class ReadToolsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root = Path(cls.tmp.name) / "newsroom"
        shutil.copytree(NEWSROOM, cls.root)
        cls.server = mcp.Server(str(cls.root))

    def refused(self, reply, word=""):
        self.assertNotIn("error", reply, reply)
        self.assertTrue(reply["result"]["isError"], text_of(reply))
        self.assertIn(word, text_of(reply))

    def test_wrong_typed_arguments_are_tool_errors_naming_the_argument(self):
        s = self.server
        self.refused(call(s, "handoff_request", text="submit", limit="abc"), "limit")
        self.refused(call(s, "handoff_todo", limit="many"), "limit")
        self.refused(call(s, "handoff_source", path="app.py", start="x"), "start")
        self.refused(call(s, "handoff_page", name="README.md", start="zz"), "start")
        self.refused(call(s, "handoff_impact", path="app.py", line="ten"), "line")
        self.refused(call(s, "handoff_overview", project=5), "project")
        self.refused(call(s, "handoff_request", text="submit", bogus=1), "bogus")
        self.refused(call(s, "handoff_request", limit=3), "text")
        ok = call(s, "handoff_request", text="submit", limit=3)
        self.assertFalse(ok["result"]["isError"])
        self.assertFalse(call(s, "handoff_request", text="submit", limit=3.0, user=None)["result"]["isError"])

    def test_params_that_are_not_objects_are_invalid_params(self):
        for params in (["x"], {"name": "handoff_overview", "arguments": ["x"]}):
            reply = self.server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": params})
            self.assertEqual(reply["error"]["code"], -32602)

    def test_source_range_past_the_end_is_refused(self):
        s = self.server
        head = text_of(call(s, "handoff_source", path="app.py")).split("\n")[0]
        total = int(head.split(" of ")[1].split(";")[0])
        self.refused(call(s, "handoff_source", path="app.py", start=9999), str(total))
        self.refused(call(s, "handoff_source", path="app.py", start=5, end=2), "before")
        part = text_of(call(s, "handoff_source", path="app.py", start=5, end=7)).split("\n")
        self.assertTrue(part[0].startswith(f"app.py lines 5-7 of {total}"))
        self.assertEqual(len(part), 4)
        last = call(s, "handoff_source", path="app.py", start=total)
        self.assertFalse(last["result"]["isError"])

    def test_page_start_past_the_end_is_refused(self):
        s = self.server
        whole = text_of(call(s, "handoff_page", name="README.md"))
        self.refused(call(s, "handoff_page", name="README.md", start=10_000_000), "characters")
        tail = call(s, "handoff_page", name="README.md", start=10)
        self.assertFalse(tail["result"]["isError"])
        self.assertEqual(text_of(tail)[:50], whole[10:60])

    def test_page_names_with_parent_segments_are_not_rewritten(self):
        s = self.server
        self.refused(call(s, "handoff_page", name="../../README.md"), "no page")
        for name in ("README.md", "./README.md"):
            self.assertFalse(call(s, "handoff_page", name=name)["result"]["isError"])

    def test_non_positive_limit_is_refused(self):
        s = self.server
        self.refused(call(s, "handoff_request", text="submit", limit=-1), "limit")
        self.refused(call(s, "handoff_todo", limit=-1), "limit")
        plain = json.loads(text_of(call(s, "handoff_request", text="submit")))
        zero = json.loads(text_of(call(s, "handoff_request", text="submit", limit=0)))
        self.assertEqual(plain["candidates"], zero["candidates"])
        self.assertTrue(plain["candidates"])
        self.assertIn(SUBMIT, json.dumps(plain["candidates"][0]))

    def test_responses_are_not_answered(self):
        self.assertIsNone(self.server.handle({"jsonrpc": "2.0", "id": 33, "result": {}}))

    def test_request_without_a_usable_method_is_an_invalid_request(self):
        s = self.server
        for msg in ({"jsonrpc": "2.0", "id": 33}, {"jsonrpc": "2.0", "id": 34, "method": 5},
                    {"jsonrpc": "2.0", "id": "a", "method": None, "params": {}}):
            reply = s.handle(msg)
            self.assertIsNotNone(reply, msg)
            self.assertEqual(reply["error"]["code"], -32600)
            self.assertEqual(reply["id"], msg["id"])
        for silent in ({"jsonrpc": "2.0", "id": 33, "result": {}},
                       {"jsonrpc": "2.0", "id": 33, "error": {"code": -1, "message": "x"}},
                       {"jsonrpc": "2.0", "id": 33, "result": None},
                       {"jsonrpc": "2.0"}, {"jsonrpc": "2.0", "method": 5},
                       {"jsonrpc": "2.0", "method": "notifications/initialized"}):
            self.assertIsNone(s.handle(silent), silent)

    def test_resources_read_only_takes_listed_uris(self):
        s = self.server
        bad = s.handle({"jsonrpc": "2.0", "id": 3, "method": "resources/read", "params": {"uri": "README.md"}})
        self.assertEqual(bad["error"]["code"], -32002)
        good = s.handle({"jsonrpc": "2.0", "id": 4, "method": "resources/read", "params": {"uri": "handoff://page/README.md"}})
        self.assertTrue(good["result"]["contents"][0]["text"])


class StartTest(unittest.TestCase):
    INIT = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}) + "\n"

    def run_mcp(self, *args, stdin=None):
        return subprocess.run([sys.executable, "-m", "handoff247", "mcp", *args], cwd=ROOT, capture_output=True,
                              input=(stdin or self.INIT).encode("utf-8"), timeout=60)

    def test_missing_default_folder_fails_at_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self.run_mcp(str(Path(tmp) / "nope"))
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stdout, b"")
        self.assertIn(b"is not a folder", r.stderr)

    def test_valid_or_no_default_folder_still_starts(self):
        for args in ((str(NEWSROOM),), ()):
            r = self.run_mcp(*args)
            self.assertEqual(r.returncode, 0)
            self.assertIn("result", json.loads(r.stdout.decode("utf-8").splitlines()[0]))

    def test_empty_batch_is_an_invalid_request(self):
        r = self.run_mcp(stdin="[]\n")
        self.assertEqual(json.loads(r.stdout.decode("utf-8"))["error"]["code"], -32600)

    def test_request_without_method_gets_a_reply_on_the_stream(self):
        r = self.run_mcp(stdin='{"jsonrpc":"2.0","id":33}\n{"jsonrpc":"2.0","id":7,"result":{}}\n' + self.INIT)
        lines = [json.loads(l) for l in r.stdout.decode("utf-8").splitlines()]
        self.assertEqual(len(lines), 2)
        self.assertEqual((lines[0]["id"], lines[0]["error"]["code"]), (33, -32600))
        self.assertIn("result", lines[1])


if __name__ == "__main__":
    unittest.main()
