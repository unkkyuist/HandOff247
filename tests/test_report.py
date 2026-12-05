"""The standard report: fixed form, three renderings of one model, the command and the MCP tool."""
from __future__ import annotations

import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff247 import report  # noqa: E402
from handoff247.build import write_pack, write_report  # noqa: E402
from handoff247.cli import main  # noqa: E402
from handoff247.mcp import Server  # noqa: E402
from handoff247.notes import load  # noqa: E402
from handoff247.pipeline import analyze_project  # noqa: E402

NEWSROOM = ROOT / "tests" / "fixtures" / "newsroom"
SECTION_IDS = ["summary", "scope", "readiness", "system", "running", "interfaces", "users", "data", "external",
               "open", "knowledge", "limits", "inventory", "definitions"]
SECRET = "Hunter2" + "SecretValue99"


def run(argv: list[str]) -> tuple[object, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = main(argv)
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), err.getvalue()


class Tags(HTMLParser):
    """Collects what a browser would see: ids, link targets, text; fails on a tag that never closes."""
    VOID = {"meta", "br", "hr", "img", "input", "link"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.ids, self.hrefs, self.text, self.errors = [], [], [], [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "a" and "href" in a:
            self.hrefs.append(a["href"])
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"</{tag}> closes {self.stack[-1] if self.stack else 'nothing'}")
        else:
            self.stack.pop()

    def handle_data(self, data):
        if self.stack and self.stack[-1] not in ("script", "style"):
            self.text.append(data)


class _Case(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="handoff247-report-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def copy(self) -> Path:
        dst = self.tmp / "newsroom"
        shutil.copytree(NEWSROOM, dst)
        return dst

    def written(self, root: Path, **kw) -> dict:
        project = analyze_project(root, None, [])
        return write_report(project, self.tmp / "out", load(root / "HANDOFF.notes.md"), date="2026-01-02", **kw)


class FormTest(_Case):
    def test_every_section_is_present_in_the_same_order_for_any_project(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        (empty / "note.txt").write_text("nothing to analyse\n", encoding="utf-8")
        for root in (self.copy(), empty):
            data = self.written(root)["report"]
            self.assertEqual([s["id"] for s in data["sections"]], SECTION_IDS)
            self.assertEqual([s["number"] for s in data["sections"]], [str(n) for n in range(1, 13)] + ["A", "B"])
            self.assertEqual(data["schema"], "handoff247.report/1")

    def test_an_empty_table_says_so_instead_of_being_left_out(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        (empty / "note.txt").write_text("nothing to analyse\n", encoding="utf-8")
        info = self.written(empty)
        md = (self.tmp / "out" / "REPORT.md").read_text(encoding="utf-8")
        self.assertIn("### HTTP routes\n\nNo HTTP route was found.", md)
        self.assertIn("### User types\n\nNo user type was derived from the code.", md)
        tables = [b for s in info["report"]["sections"] for b in s["blocks"] if b["type"] == "table"]
        self.assertTrue(all(b["empty"] for b in tables))

    def test_rows_have_one_cell_per_column(self):
        data = self.written(self.copy())["report"]
        for s in data["sections"]:
            for b in s["blocks"]:
                if b["type"] == "table":
                    for row in b["rows"]:
                        self.assertEqual(len(row), len(b["columns"]), f"{s['id']}/{b['title']}")

    def test_table_ids_are_unique_within_a_section(self):
        data = self.written(self.copy())["report"]
        for s in data["sections"]:
            ids = [b["id"] for b in s["blocks"] if b["type"] == "table"]
            self.assertEqual(len(ids), len(set(ids)), s["id"])
            self.assertTrue(all(ids), s["id"])


class FindingsTest(_Case):
    def test_open_checks_become_findings_with_fixed_ids_and_priorities(self):
        data = self.written(self.copy())["report"]          # the copy is not in Git and has no notes
        by_id = {f["id"]: f for f in data["findings"]}
        self.assertEqual(by_id["HO-05"]["priority"], "High")
        self.assertEqual(by_id["HO-11"]["priority"], "Medium")
        self.assertEqual(by_id["HO-04"]["priority"], "Low")
        self.assertEqual(data["summary"]["findings"]["High"], sum(f["priority"] == "High" for f in data["findings"]))
        order = [report.PRIORITIES.index(f["priority"]) for f in data["findings"]]
        self.assertEqual(order, sorted(order))
        self.assertTrue(all(f["action"] for f in data["findings"]))

    def test_a_ready_check_is_not_a_finding(self):
        root = self.copy()
        (root / "LICENSE").write_text("MIT\n", encoding="utf-8")
        data = self.written(root)["report"]
        self.assertNotIn("HO-04", [f["id"] for f in data["findings"]])
        self.assertNotIn("HO-01", [f["id"] for f in data["findings"]])        # the fixture has a README

    def test_a_credential_setting_is_named_but_its_value_is_not_in_any_form(self):
        root = self.copy()
        (root / "extra.py").write_text(
            "import os\n\nAPI_TOKEN = os.environ.get('PAYMENT_API_TOKEN', '" + SECRET + "')\n", encoding="utf-8")
        info = self.written(root)
        self.assertIn("HO-20", [f["id"] for f in info["report"]["findings"]])
        for path in info["written"]:
            text = path.read_text(encoding="utf-8")
            self.assertIn("PAYMENT_API_TOKEN", text, path.name)
            self.assertNotIn(SECRET, text, path.name)

    def test_fails_compares_against_the_asked_level(self):
        rep = {"summary": {"findings": {"High": 0, "Medium": 2, "Low": 1}}}
        self.assertFalse(report.fails(rep, "high"))
        self.assertTrue(report.fails(rep, "medium"))
        self.assertTrue(report.fails(rep, "low"))
        self.assertEqual(report.worst(rep), "Medium")
        self.assertEqual(report.worst({"summary": {"findings": {"High": 0, "Medium": 0, "Low": 0}}}), "")


class RenderTest(_Case):
    def test_the_three_forms_carry_the_same_tables(self):
        info = self.written(self.copy())
        data = info["report"]
        out = self.tmp / "out"
        self.assertEqual(json.loads((out / "report.json").read_text(encoding="utf-8")), json.loads(report.to_json(data)))
        md = (out / "REPORT.md").read_text(encoding="utf-8")
        page = (out / "report.html").read_text(encoding="utf-8")
        for s in data["sections"]:
            self.assertIn(f"## {report.heading(s)}\n", md)
            self.assertIn(f'id="s-{s["id"]}"', page)
            for b in s["blocks"]:
                if b["type"] == "table":
                    self.assertIn(f"### {b['title']}", md)
                    self.assertIn(f">{b['title']}", page)
        rows = sum(len(b["rows"]) for s in data["sections"] for b in s["blocks"] if b["type"] == "table")
        self.assertEqual(page.count("<tr>") - page.count("<thead><tr>"), rows)

    def test_html_is_well_formed_and_its_contents_links_resolve(self):
        self.written(self.copy())
        page = (self.tmp / "out" / "report.html").read_text(encoding="utf-8")
        tags = Tags()
        tags.feed(page)
        tags.close()
        self.assertEqual(tags.errors, [])
        self.assertEqual(tags.stack, [])
        self.assertEqual(len(tags.ids), len(set(tags.ids)), "duplicate id")
        inner = [h[1:] for h in tags.hrefs if h.startswith("#")]
        self.assertEqual(len(inner), 2 * len(SECTION_IDS))                  # contents entry and heading anchor
        self.assertTrue(set(inner) <= set(tags.ids))

    def test_html_loads_no_script_but_the_pinned_diagram_library(self):
        self.written(self.copy())
        page = (self.tmp / "out" / "report.html").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'<script[^>]*\bsrc="([^"]+)"', page), [report.MERMAID])
        self.assertNotIn("<link", page)
        self.assertIn("@media print", page)

    def test_markdown_contents_point_at_the_headings(self):
        self.written(self.copy())
        md = (self.tmp / "out" / "REPORT.md").read_text(encoding="utf-8")
        targets = re.findall(r"^- \[[^\]]+\]\(#([^)]+)\)$", md, flags=re.M)
        self.assertEqual(len(targets), len(SECTION_IDS))
        headings = {"".join(ch for ch in h.lower() if ch.isalnum() or ch in " -_").replace(" ", "-")
                    for h in re.findall(r"^## (.+)$", md, flags=re.M)}
        self.assertTrue(set(targets) <= headings, set(targets) - headings)

    def test_project_text_cannot_become_markup(self):
        root = self.copy()
        (root / "templates" / "odd.html").write_text(
            "<html><title>A &lt;script&gt;alert(1)&lt;/script&gt; | page</title><body></body></html>\n", encoding="utf-8")
        (root / "HANDOFF.notes.md").write_text(
            "## Project\n\nUse <b>care</b> & see </script><script>alert(2)</script>\n", encoding="utf-8")
        self.written(root)
        page = (self.tmp / "out" / "report.html").read_text(encoding="utf-8")
        self.assertNotIn("<script>alert(", page)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", page)
        self.assertIn("Use &lt;b&gt;care&lt;/b&gt; &amp; see", page)
        self.assertEqual(page.count("</script>"), 2)                        # the library and the report's own script
        md = (self.tmp / "out" / "REPORT.md").read_text(encoding="utf-8")
        row = next(line for line in md.splitlines() if "alert(1)" in line and line.startswith("|"))
        self.assertNotIn("<script", row)
        self.assertIn("\\| page", row)                                     # a pipe in a title does not split the row

    def test_a_placeholder_in_project_text_is_not_filled_in(self):
        root = self.copy()
        (root / "HANDOFF.notes.md").write_text("## Project\n\nThe words __BODY__ and __TOC__ are ours.\n", encoding="utf-8")
        self.written(root)
        page = (self.tmp / "out" / "report.html").read_text(encoding="utf-8")
        self.assertIn("The words __BODY__ and __TOC__ are ours.", page)

    def test_source_links_follow_the_link_mode(self):
        root = self.copy()
        self.written(root, links="auto", link_base="https://example.test/blob/main/")
        page = (self.tmp / "out" / "report.html").read_text(encoding="utf-8")
        self.assertIn('href="https://example.test/blob/main/app.py#L18"', page)
        self.written(root, links="plain")
        page = (self.tmp / "out" / "report.html").read_text(encoding="utf-8")
        self.assertNotIn('class="ref" href=', page)
        self.assertIn('<span class="ref">app.py:18</span>', page)

    def test_only_the_asked_forms_are_written(self):
        info = self.written(self.copy(), formats=("json",))
        self.assertEqual([p.name for p in info["written"]], ["report.json"])
        self.assertFalse((self.tmp / "out" / "report.html").exists())


class CommandTest(_Case):
    def test_report_writes_three_files_and_nothing_else(self):
        root = self.copy()
        out = self.tmp / "rep"
        code, text, err = run(["report", str(root), "-o", str(out), "--date", "2026-01-02"])
        self.assertEqual(code, 0, err)
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["REPORT.md", "report.html", "report.json"])
        self.assertIn("hand-over checklist:", text)
        self.assertIn("open findings:", text)
        self.assertFalse((root / "HANDOFF.notes.md").exists())              # the project is not touched

    def test_format_selects_the_forms(self):
        out = self.tmp / "rep"
        code, _, err = run(["report", str(self.copy()), "-o", str(out), "--format", "md,json"])
        self.assertEqual(code, 0, err)
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["REPORT.md", "report.json"])
        code, _, err = run(["report", str(self.tmp / "newsroom"), "-o", str(out), "--format", "pdf"])
        self.assertEqual(code, 2)
        self.assertIn("choose from md, html, json", err)

    def test_stdout_prints_one_form_and_writes_nothing(self):
        root = self.copy()
        before = sorted(p.name for p in self.tmp.iterdir())
        code, text, err = run(["report", str(root), "--stdout", "json", "-o", str(self.tmp / "rep")])
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(text)["schema"], "handoff247.report/1")
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), before)

    def test_fail_on_sets_the_exit_code(self):
        root = self.copy()                                                  # not in Git: HO-05, high
        out = self.tmp / "rep"
        code, _, err = run(["report", str(root), "-o", str(out), "--fail-on", "high"])
        self.assertEqual(code, 1)
        self.assertIn("priority high or above is open", err)
        self.assertTrue((out / "report.html").exists())                     # the report is written all the same

    def test_report_refuses_out_equal_to_project(self):
        root = self.copy()
        code, _, err = run(["report", str(root), "--out", str(root)])
        self.assertEqual(code, 2)
        self.assertIn("--out is the project folder itself", err)
        self.assertFalse((root / "report.html").exists())

    def test_the_pack_holds_the_report_and_says_the_same(self):
        root = self.copy()
        project = analyze_project(root, None, [])
        info = write_pack(project, self.tmp / "pack", load(root / "HANDOFF.notes.md"), date="2026-01-02")
        pack = self.tmp / "pack"
        for name in ("REPORT.md", "report.html", "report.json"):
            self.assertTrue((pack / name).is_file(), name)
        self.assertIn("REPORT.md", info["pages"])
        data = json.loads((pack / "report.json").read_text(encoding="utf-8"))
        ready = sum(r["state"] == "ok" for r in info["readiness"])
        self.assertEqual(data["summary"]["readiness"]["ready"], ready)
        self.assertIn("[REPORT.md](REPORT.md)", (pack / "README.md").read_text(encoding="utf-8"))
        self.assertIn("['REPORT.md', 'Report']", (pack / "index.html").read_text(encoding="utf-8"))


class McpTest(_Case):
    def call(self, server, **args):
        reply = server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                               "params": {"name": "handoff_report", "arguments": args}})
        return reply["result"]

    def test_the_tool_gives_findings_then_one_section(self):
        server = Server(str(self.copy()))
        top = json.loads(self.call(server)["content"][0]["text"])
        self.assertEqual([s["id"] for s in top["sections"]], SECTION_IDS)
        self.assertIn("HO-05", [f["id"] for f in top["findings"]])
        sec = json.loads(self.call(server, section="7")["content"][0]["text"])
        self.assertEqual(sec["id"], "users")
        same = json.loads(self.call(server, section="users")["content"][0]["text"])
        self.assertEqual(sec, same)
        md = self.call(server, section="readiness", format="markdown")["content"][0]["text"]
        self.assertIn("## 3. Hand-over readiness", md)
        self.assertNotIn("## 4.", md)

    def test_an_unknown_section_or_format_is_a_tool_error(self):
        server = Server(str(self.copy()))
        bad = self.call(server, section="nope")
        self.assertTrue(bad["isError"])
        self.assertIn("known:", bad["content"][0]["text"])
        self.assertTrue(self.call(server, format="pdf")["isError"])

    def test_the_report_is_a_page_too(self):
        server = Server(str(self.copy()))
        reply = server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                               "params": {"name": "handoff_page", "arguments": {"name": "REPORT.md"}}})
        self.assertIn("# Hand-over report: newsroom", reply["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
