"""The notes file belongs to a person: updating it only adds, byte for byte.
Run: python -m unittest discover -s tests"""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff247 import notes as notes_mod  # noqa: E402
from handoff247.cli import main  # noqa: E402
from handoff247.pipeline import analyze_project  # noqa: E402

BOM = b"\xef\xbb\xbf"
# A notes file written by hand: one filled heading, a Translations table in the middle
# (so a new row is inserted between existing lines) and a heading of the person's own.
HAND_WRITTEN = ["# My notes", "", "## Project", "Front desk records.", "", "## Translations",
                "| Original | English |", "|---|---|", "| 사용 안내 | User guide |", "",
                "## Topic: Mine", "Kept by hand."]


def lone_lf(data: bytes) -> int:
    return data.replace(b"\r\n", b"").count(b"\n")


class NotesLineEndingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "desk"
        self.root.mkdir()
        (self.root / "Ledger.cs").write_text(
            "// 기록을 저장하는 원장.\nnamespace Desk;\npublic class Ledger { public int Count() { return 0; } }\n",
            encoding="utf-8")
        (self.root / "Program.cs").write_text(
            "namespace Desk;\npublic static class Program { public static void Main() { } }\n", encoding="utf-8")
        self.path = self.root / "HANDOFF.notes.md"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, endings: list[str], prefix: bytes = b"") -> bytes:
        text = "".join(line + end for line, end in zip(HAND_WRITTEN, endings))
        data = prefix + text.encode("utf-8")
        self.path.write_bytes(data)
        return data

    def update(self) -> tuple[int, int, int]:
        return notes_mod.update(self.path, analyze_project(self.root, "Desk"))

    def assert_only_insertions(self, old: bytes, new: bytes) -> None:
        """Every old line is still there, in order, with the bytes (line ending included) it had."""
        old_lines = old.splitlines(keepends=True)
        i = 0
        for line in new.splitlines(keepends=True):
            if i == len(old_lines):
                break
            want = old_lines[i]
            last_unterminated = i == len(old_lines) - 1 and not want.endswith((b"\n", b"\r"))
            if line == want or (last_unterminated and line.rstrip(b"\r\n") == want):
                i += 1
        self.assertEqual(i, len(old_lines), f"line {i + 1} of the notes file was rewritten: {old_lines[i:i + 1]!r}")

    def check_added(self, new: bytes) -> None:
        text = new.decode("utf-8")
        self.assertIn("| 기록을 저장하는 원장. | TODO |", text)          # a row inserted inside the table
        self.assertIn("## File: Ledger.cs", text)                       # headings appended at the end
        self.assertLess(text.index("| 기록을 저장하는 원장. | TODO |"), text.index("## Topic: Mine"))

    def test_lf_file_keeps_every_byte(self):
        old = self.write(["\n"] * len(HAND_WRITTEN))
        headings, rows, _ = self.update()
        new = self.path.read_bytes()
        self.assertGreater(headings, 0)
        self.assertEqual(rows, 1)
        self.check_added(new)
        self.assert_only_insertions(old, new)
        self.assertNotIn(b"\r", new)
        self.assertEqual(self.update()[:2], (0, 0))                     # a second run changes nothing
        self.assertEqual(self.path.read_bytes(), new)

    def test_crlf_file_keeps_every_byte(self):
        old = self.write(["\r\n"] * len(HAND_WRITTEN))
        headings, rows, _ = self.update()
        new = self.path.read_bytes()
        self.assertGreater(headings, 0)
        self.assertEqual(rows, 1)
        self.check_added(new)
        self.assert_only_insertions(old, new)
        self.assertEqual(lone_lf(new), 0)
        self.assertEqual(new.count(b"\r"), new.count(b"\r\n"))
        self.assertEqual(self.update()[:2], (0, 0))
        self.assertEqual(self.path.read_bytes(), new)

    def test_mixed_file_keeps_every_byte(self):
        endings = ["\r\n" if i % 2 else "\n" for i in range(len(HAND_WRITTEN))]
        endings[-1] = ""                                                # and no newline at the end of the file
        old = self.write(endings)
        self.assertEqual(main(["notes", str(self.root)]), 0)            # the way a person runs it
        new = self.path.read_bytes()
        self.check_added(new)
        self.assert_only_insertions(old, new)
        # Changed after review finding 14: this used to assert that one CRLF anywhere makes every
        # added line CRLF. Added lines now use the ending most lines have: here 6 LF against 5 CRLF.
        self.assertEqual(new.count(b"\r\n"), old.count(b"\r\n"))
        self.assertGreater(lone_lf(new), lone_lf(old))
        self.assertEqual(new.count(b"\r"), new.count(b"\r\n"))
        self.assertEqual(self.update()[:2], (0, 0))
        self.assertEqual(self.path.read_bytes(), new)

    def test_mixed_file_with_the_table_last(self):
        lines = HAND_WRITTEN[:9]                                        # ends with the last table row, no newline
        data = "".join(l + e for l, e in zip(lines, ["\n", "\r\n"] * 4 + [""])).encode("utf-8")
        self.path.write_bytes(data)
        self.update()
        new = self.path.read_bytes()
        self.check_added(new + b"\n## Topic: Mine")
        self.assert_only_insertions(data, new)
        self.assertEqual(lone_lf(new), lone_lf(data))
        self.assertEqual(new.count(b"\r"), new.count(b"\r\n"))
        self.assertEqual(self.update()[:2], (0, 0))
        self.assertEqual(self.path.read_bytes(), new)

    def test_byte_order_mark(self):
        # Changed after review finding 14: this test used to assert that a rewritten file loses
        # its byte order mark. The mark is part of the person's file and is kept now, so the
        # first line too is byte-identical.
        old = self.write(["\n"] * len(HAND_WRITTEN), prefix=BOM)
        self.update()
        new = self.path.read_bytes()
        self.assertTrue(new.startswith(BOM))
        self.assertEqual(new.count(BOM), 1)
        self.check_added(new[len(BOM):])
        self.assert_only_insertions(old, new)
        self.assertEqual(self.update()[:2], (0, 0))
        self.assertEqual(self.path.read_bytes(), new)


if __name__ == "__main__":
    unittest.main()
