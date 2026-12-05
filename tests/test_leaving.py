"""Regression tests for the notes file the folder command writes into the project.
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
from handoff247.pipeline import analyze_project  # noqa: E402

NEWSROOM = ROOT / "tests" / "fixtures" / "newsroom"
USER_LINE = "hello from the person who is leaving"


class NotesLineEndingTests(unittest.TestCase):
    """The notes file is the one file written into the analysed project: keep its line endings."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="handoff247-leaving-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = self.tmp / "newsroom"
        shutil.copytree(NEWSROOM, self.root)
        self.project = analyze_project(self.root, "Newsroom")
        self.path = self.root / "HANDOFF.notes.md"

    def test_new_notes_file_uses_lf(self):
        notes_mod.update(self.path, self.project)
        data = self.path.read_bytes()
        self.assertIn(b"\n", data)
        self.assertNotIn(b"\r", data)

    def test_lf_notes_file_stays_lf(self):
        original = f"# Notes\n\n## Topic: Deploy and release\n{USER_LINE}\n".encode("utf-8")
        self.path.write_bytes(original)
        missing, _, _ = notes_mod.update(self.path, self.project)
        self.assertGreater(missing, 0, "the test needs an update that rewrites the file")
        data = self.path.read_bytes()
        self.assertNotIn(b"\r", data)
        self.assertTrue(data.startswith(original), "the user's own text must be kept byte for byte")

    def test_crlf_notes_file_stays_crlf(self):
        original = f"# Notes\r\n\r\n## Topic: Deploy and release\r\n{USER_LINE}\r\n".encode("utf-8")
        self.path.write_bytes(original)
        missing, _, _ = notes_mod.update(self.path, self.project)
        self.assertGreater(missing, 0, "the test needs an update that rewrites the file")
        data = self.path.read_bytes()
        self.assertEqual(data.count(b"\r\n"), data.count(b"\n"))
        self.assertEqual(data.count(b"\r\n"), data.count(b"\r"))
        self.assertNotIn(b"\r\r\n", data)
        self.assertTrue(data.startswith(original), "the user's own text must be kept byte for byte")

    def test_unchanged_notes_file_is_not_rewritten(self):
        notes_mod.update(self.path, self.project)
        before = self.path.read_bytes()
        missing, added, _ = notes_mod.update(self.path, self.project)
        self.assertEqual((missing, added), (0, 0))
        self.assertEqual(self.path.read_bytes(), before)


class DataFileHostTests(unittest.TestCase):
    """Host names that occur only in data files are counted, not listed as external hosts."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="handoff247-hosts-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = self.tmp / "widgets"
        (self.root / "data").mkdir(parents=True)

    def _write(self, rel: str, text: str) -> None:
        (self.root / rel).write_text(text, encoding="utf-8")

    def _code_and_docs(self) -> None:
        self._write("README.md", "# Widgets\n\nThe guide is at https://docs.widget-maker.org/guide\n")
        self._write("app.py", 'import urllib.request\n\nurllib.request.urlopen("https://api.widget-maker.org/v1")\n')

    def _data(self) -> None:
        self._write("data/feed.jsonl",
                    '{"url": "https://cdn.alpha-feed.net/a.png"}\n'
                    '{"url": "https://news.beta-feed.net/story/1"}\n'
                    '{"url": "https://api.widget-maker.org/v1/items/9"}\n')
        self._write("data/more.ndjson", '{"url": "https://cdn.alpha-feed.net/b.png"}\n')
        self._write("data/links.csv", "id,url\n1,https://gamma-feed.io/a\n2,https://docs.widget-maker.org/guide\n")
        self._write("data/rows.tsv", "id\turl\n1\thttps://delta-feed.io/x\n")

    def _handover(self, project) -> str:
        from handoff247.render_md import Linker, Pages
        return Pages(project, {}, notes_mod.Notes(), Linker("plain"), "HANDOFF.notes.md", "").handover()

    def test_hosts_only_in_data_files_are_counted_not_listed(self):
        self._code_and_docs()
        self._data()
        project = analyze_project(self.root, "Widgets")
        lv = project.links["leaving"]
        self.assertEqual(sorted(h["host"] for h in lv["hosts"]), ["api.widget-maker.org", "docs.widget-maker.org"])
        self.assertEqual(lv["hosts_data_only"], 4)
        by_host = {h["host"]: h for h in lv["hosts"]}
        self.assertEqual(by_host["api.widget-maker.org"]["code"], [{"file": "app.py", "line": 3}])
        self.assertEqual(by_host["api.widget-maker.org"]["docs"], [])
        self.assertEqual(by_host["docs.widget-maker.org"]["docs"], [{"file": "README.md", "line": 3}])
        page = self._handover(project)
        self.assertIn("4 further host names appear only in data files (not listed).", page)
        for name in ("alpha-feed", "beta-feed", "gamma-feed", "delta-feed"):
            self.assertNotIn(name, page)
        self.assertIn("api.widget-maker.org", page)
        self.assertIn("docs.widget-maker.org", page)

    def test_count_is_shown_when_no_host_is_listed(self):
        self._write("README.md", "# Widgets\n\nNothing to see.\n")
        self._write("data/rows.tsv", "id\turl\n1\thttps://delta-feed.io/x\n")
        project = analyze_project(self.root, "Widgets")
        lv = project.links["leaving"]
        self.assertEqual(lv["hosts"], [])
        self.assertEqual(lv["hosts_data_only"], 1)
        page = self._handover(project)
        self.assertIn("1 further host name appears only in data files (not listed).", page)
        self.assertNotIn("delta-feed", page)

    def test_no_data_files_means_no_extra_key_and_no_line(self):
        self._code_and_docs()
        project = analyze_project(self.root, "Widgets")
        lv = project.links["leaving"]
        self.assertEqual(sorted(h["host"] for h in lv["hosts"]), ["api.widget-maker.org", "docs.widget-maker.org"])
        self.assertNotIn("hosts_data_only", lv)
        self.assertNotIn("only in data files", self._handover(project))


if __name__ == "__main__":
    unittest.main()
