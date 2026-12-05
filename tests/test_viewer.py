"""The single-file viewer (index.html) must open whatever text the analysed project contains."""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff247.cli import main  # noqa: E402

NEWSROOM = ROOT / "tests" / "fixtures" / "newsroom"
DATA_OPEN = '<script id="data" type="application/json">'
VIEWER_MARKER = "JSON.parse(document.getElementById('data').textContent)"
HOSTILE = "<!--<script>"
HOSTILE_ROUTE = '\n\n@app.route("/evil/' + HOSTILE + '/x")\ndef evil():\n    return "x"\n'


class ViewerDataBlockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.root = cls.tmp / "newsroom"
        shutil.copytree(NEWSROOM, cls.root)
        app = cls.root / "app.py"
        app.write_text(app.read_text(encoding="utf-8") + HOSTILE_ROUTE, encoding="utf-8")
        out = cls.tmp / "out"
        with contextlib.redirect_stdout(io.StringIO()):
            cls.code = main(["build", str(cls.root), "-o", str(out), "--date", "2026-01-01"])
        cls.html = (out / "index.html").read_text(encoding="utf-8")
        start = cls.html.index(DATA_OPEN) + len(DATA_OPEN)
        end = cls.html.index("</script>", start)
        cls.payload = cls.html[start:end]
        cls.tail = cls.html[end:]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_data_block_cannot_open_a_comment_or_a_script(self):
        # "<!--" followed by "<script" inside a script element puts the HTML tokenizer into the
        # double-escaped state: the block's own </script> no longer closes it and the viewer dies.
        self.assertEqual(self.code, 0)
        # Counts, not assertNotIn: a failure must not print the whole payload.
        self.assertEqual(self.payload.count("<!--"), 0)
        self.assertEqual(self.payload.count("<script"), 0)
        self.assertEqual(self.payload.count("<"), 0)

    def test_data_block_still_carries_the_project_text_unchanged(self):
        data = json.loads(self.payload)
        self.assertIn("pages", data)
        self.assertIn(HOSTILE, json.dumps(data, ensure_ascii=False))

    def test_viewer_script_follows_the_data_block(self):
        self.assertIn(VIEWER_MARKER, self.tail)
        self.assertNotIn(DATA_OPEN, self.tail)


INLINE_APP = '''from flask import Flask, abort, render_template, session

app = Flask(__name__)


def allowed(s):
    return s.get("ok")


@app.route("/vault")
def vault():
    if not allowed(session):
        abort(403)
    return render_template("vault.html")


@app.route("/")
def home():
    return render_template("home.html")
'''
QUALIFICATION = "user type not derived: a condition in the handler stops with abort(401/403) at "


class ViewerInlineCheckTests(unittest.TestCase):
    """A handler that stops with abort(403) on a condition no user type was derived from: the
    viewer's own "anyone" chip (Search tab, words on the screens) must carry the qualification."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        root = cls.tmp / "vaultapp"
        (root / "templates").mkdir(parents=True)
        (root / "app.py").write_text(INLINE_APP, encoding="utf-8")
        (root / "templates" / "vault.html").write_text("<h1>Vault ledger</h1>\n<a href=\"/\">Back home</a>\n", encoding="utf-8")
        (root / "templates" / "home.html").write_text("<h1>Welcome desk</h1>\n", encoding="utf-8")
        out = cls.tmp / "out"
        with contextlib.redirect_stdout(io.StringIO()):
            cls.code = main(["build", str(root), "-o", str(out), "--date", "2026-01-01"])
        cls.html = (out / "index.html").read_text(encoding="utf-8")
        start = cls.html.index(DATA_OPEN) + len(DATA_OPEN)
        end = cls.html.index("</script>", start)
        cls.data = json.loads(cls.html[start:end])
        cls.tail = cls.html[end:]
        handoff = json.loads((out / "handoff.json").read_text(encoding="utf-8"))
        cls.features = {f["id"]: f for f in handoff["links"]["journeys"]["features"]}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def term(self, text):
        hits = [t for t in self.data["terms"] if t["text"] == text]
        self.assertEqual(len(hits), 1, text)
        return hits[0]

    def test_the_pipeline_marks_the_handler_condition(self):
        # the seam: what the viewer embeds comes from the feature the analysis produced
        self.assertEqual(self.code, 0)
        checks = self.features["GET /vault"]["inline_checks"]
        self.assertEqual([(c["file"], c["line"]) for c in checks], [("app.py", 12)])
        self.assertEqual(self.features["GET /"]["inline_checks"], [])

    def test_viewer_embeds_the_inline_checks(self):
        self.assertEqual(self.data["inline_checks"], {"GET /vault": [{"file": "app.py", "line": 12}]})

    def test_term_on_that_screen_names_the_feature_and_stays_listed(self):
        vault = self.term("Vault ledger")
        self.assertIn("anyone", vault["seen"])
        self.assertEqual(vault["unsure"], ["GET /vault"])
        self.assertEqual(self.term("Welcome desk")["unsure"], [])

    def test_viewer_script_carries_the_qualification(self):
        # Counts, not assertIn: a failure must not print the whole viewer.
        self.assertEqual(self.tail.count(QUALIFICATION), 1)
        self.assertGreaterEqual(self.tail.count("DATA.inline_checks"), 1)
        self.assertGreaterEqual(self.tail.count("notDerived(t.unsure)"), 1)

    def test_viewer_script_is_valid_javascript(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not on PATH")
        import subprocess
        start = self.tail.rindex("<script>") + len("<script>")
        script = self.tail[start:self.tail.index("</script>", start)]
        path = self.tmp / "viewer.js"
        path.write_text(script, encoding="utf-8")
        done = subprocess.run([node, "--check", str(path)], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])

    def test_the_note_names_the_place_and_escapes_it(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not on PATH")
        import subprocess
        start = self.tail.index("function notDerived(")
        func = self.tail[start:self.tail.index("function searchPage(", start)]
        esc = self.tail[self.tail.index("const esc = "):].split("\n", 1)[0]
        data = {"inline_checks": {"GET /vault": [{"file": "app.py", "line": 12}], "GET /<x>": [{"file": "a&b.py", "line": 3}]}}
        path = self.tmp / "note.js"
        path.write_text("const DATA = " + json.dumps(data) + ";\n" + esc + "\n" + func +
                        "\nconsole.log(notDerived(['GET /vault', 'GET /', 'GET /<x>']));\nconsole.log('[' + notDerived(undefined) + ']');\n",
                        encoding="utf-8")
        done = subprocess.run([node, str(path)], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr[-2000:])
        first, second = done.stdout.strip().split("\n")
        self.assertIn("shown by GET /vault, " + QUALIFICATION + "app.py:12</span>", first)
        self.assertIn("shown by GET /&lt;x&gt;, " + QUALIFICATION + "a&amp;b.py:3</span>", first)
        self.assertEqual(first.count(QUALIFICATION), 2)      # GET / has no such condition and gets no note
        self.assertEqual(second, "[]")


if __name__ == "__main__":
    unittest.main()
