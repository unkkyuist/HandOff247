"""Tests for the page renderers (Markdown, Mermaid, labels, pack build). Run: python -m unittest discover -s tests"""
from __future__ import annotations

import ast
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff247 import notes as notes_mod  # noqa: E402
from handoff247.build import write_pack  # noqa: E402
from handoff247.pipeline import analyze_project  # noqa: E402

PAGE_MODULES = ("render_md.py", "mermaid.py", "labels.py", "build.py")


def _tree(name: str) -> ast.Module:
    return ast.parse((ROOT / "handoff247" / name).read_text(encoding="utf-8"), filename=name)


def _unused_imports(tree: ast.Module) -> list[str]:
    imported = {}
    for node in tree.body:
        if isinstance(node, ast.Import):
            for a in node.names:
                imported[(a.asname or a.name).split(".")[0]] = node.lineno
        elif isinstance(node, ast.ImportFrom) and node.module != "__future__":
            for a in node.names:
                imported[a.asname or a.name] = node.lineno
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    exported = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(tg, ast.Name) and tg.id == "__all__" for tg in node.targets):
            exported = {e.value for e in ast.walk(node.value) if isinstance(e, ast.Constant) and isinstance(e.value, str)}
    return sorted(f"{name} (line {line})" for name, line in imported.items() if name not in used | exported)


def _dropped_assignments(tree: ast.Module) -> list[str]:
    """Plain `name = value` statements in a function whose name is never read in that function."""
    found = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        read = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
        scoped = {name for n in ast.walk(fn) if isinstance(n, (ast.Global, ast.Nonlocal)) for name in n.names}
        for node in ast.walk(fn):
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                name = node.targets[0].id
                if name != "_" and name not in read and name not in scoped:
                    found.append(f"{name} in {fn.name} (line {node.lineno})")
    return sorted(set(found))


class DeadCodeTests(unittest.TestCase):
    def test_page_modules_have_no_unused_imports(self):
        for name in PAGE_MODULES:
            with self.subTest(module=name):
                self.assertEqual(_unused_imports(_tree(name)), [])

    def test_page_modules_do_not_compute_and_drop_values(self):
        for name in PAGE_MODULES:
            with self.subTest(module=name):
                self.assertEqual(_dropped_assignments(_tree(name)), [])


VENDORED_LIB = """/*! ChartLib v1.0.0 | MIT License | example bundle */
export function draw(kind, data) {
  switch (kind) {
    case 'bar': return bar(data);
    case 'line': return line(data);
    case 'pie': return pie(data);
    default: return null;
  }
}
server.tool("chart-render", "Render a chart");
"""


class VendoredLibraryTests(unittest.TestCase):
    """A banner-carrying library under static/ is third-party code: not a file to read first, and the
    dispatch tables left out of the operations are said to be left out."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        root = cls.tmp / "shop"
        (root / "static").mkdir(parents=True)
        (root / "app").mkdir()
        (root / "README.md").write_text("# Shop\n\nA small shop front.\n", encoding="utf-8")
        (root / "static" / "chartlib.js").write_text(VENDORED_LIB, encoding="utf-8")
        for name in ("orders", "stock", "sales", "returns", "visits"):
            (root / "app" / f"{name}.js").write_text(
                f"import {{ draw }} from '../static/chartlib.js';\n\nexport function {name}Chart(rows) {{\n"
                f"  return draw('bar', rows);\n}}\n", encoding="utf-8")
        cls.root = root
        cls.p = analyze_project(root, "Shop")
        cls.notes = notes_mod.load(root / "HANDOFF.notes.md")
        write_pack(cls.p, cls.tmp / "pack", cls.notes, links="plain", date="2026-01-01")
        cls.readme = (cls.tmp / "pack" / "README.md").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_synthetic_library_is_tagged_and_its_table_is_left_out(self):
        lib = next(f for f in self.p.files if f.path == "static/chartlib.js")
        self.assertIn("vendored", lib.tags)
        self.assertEqual(self.p.links["vendored_tables"], [{"file": "static/chartlib.js", "tables": 1}])
        self.assertEqual(self.p.links["tables"], [])

    def test_reading_order_skips_vendored_files(self):
        order = self.readme.split("## Suggested reading order", 1)[1].split("\n## ", 1)[0]
        self.assertIn("README.md", order)
        self.assertNotIn("chartlib.js", order)
        self.assertNotIn("- `static/chartlib.js`", self.readme)          # nor asked for a note of its own
        self.assertNotIn("static/chartlib.js", (self.tmp / "pack" / "HANDOVER.md").read_text(encoding="utf-8"))

    def test_readme_says_vendored_dispatch_tables_were_not_analysed(self):
        self.assertIn("1 vendored file(s) hold dispatch tables that were not analysed for operations (see FILES.md).",
                      self.readme)
        self.assertIn("vendored", (self.tmp / "pack" / "FILES.md").read_text(encoding="utf-8"))

    def test_project_without_the_key_builds_and_says_nothing(self):
        p = analyze_project(self.root, "Shop")
        del p.links["vendored_tables"]                                   # a Project made by an older version
        write_pack(p, self.tmp / "old", self.notes, links="plain", date="2026-01-01")
        self.assertNotIn("dispatch tables that were not analysed", (self.tmp / "old" / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
