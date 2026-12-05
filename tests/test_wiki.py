"""Tests for the wiki pages and the ontology behind them. Run: python -m unittest discover -s tests"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff247 import ontology, wiki  # noqa: E402


class CodeSpan(unittest.TestCase):
    def test_plain_text_is_one_backtick_each_side(self):
        self.assertEqual(wiki._code("save_article"), "`save_article`")

    def test_backtick_is_kept_not_rewritten(self):
        out = wiki._code("a`b")
        self.assertIn("a`b", out)
        self.assertNotIn("a'b", out)
        self.assertEqual(out, "`` a`b ``")

    def test_fence_is_longer_than_the_longest_run(self):
        self.assertEqual(wiki._code("x ``y`` z"), "``` x ``y`` z ```")


class OpenTo(unittest.TestCase):
    def _feature(self, **extra) -> dict:
        f = {"id": "POST /articles/<id>/pin", "file": "app.py", "line": 40, "access_evidence": [],
             "roles": [], "permissions": [], "signed_in": False}
        f.update(extra)
        return f

    def test_no_check_at_all_keeps_the_plain_wording(self):
        file, line, label, inferred = ontology._open_to(self._feature(), "anyone")
        self.assertEqual((file, line, label, inferred), ("app.py", 40, "no role check found", ""))

    def test_inline_check_is_never_called_no_role_check(self):
        check = {"file": "app.py", "line": 43, "text": "if g.user.level < 3", "inline": True}
        file, line, label, inferred = ontology._open_to(self._feature(inline_checks=[check]), "anyone")
        self.assertEqual((file, line), ("app.py", 43))
        self.assertNotIn("no role check", label)
        self.assertIn("abort(401/403) at app.py:43 (if g.user.level < 3)", inferred)
        self.assertIn("the user type it admits was not derived", inferred)

    def test_derived_user_type_is_not_qualified(self):
        check = {"file": "app.py", "line": 43, "text": "if g.user.level < 3", "inline": True}
        ev = {"file": "app.py", "line": 39, "text": "@roles_required('editor')"}
        f = self._feature(roles=["editor"], access_evidence=[ev], inline_checks=[check])
        self.assertEqual(ontology._open_to(f, "editor"), ("app.py", 39, "@roles_required('editor')", ""))


APP = '''from flask import Flask, abort, render_template, session

app = Flask(__name__)


def allowed(s):
    return s.get("ok")


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/vault", methods=["GET", "POST"])
def vault():
    if not allowed(session):
        abort(403)
    return render_template("vault.html")
'''

HOME = '''<html><head><title>Tags &amp; more</title></head><body>
<h1>Use &lt;img src=x onerror=alert(1)&gt; tags</h1>
<a href="/vault">Open &lt;b&gt;vault&lt;/b&gt;</a>
<form method="post" action="/vault">
<label for="n">Name &lt;i&gt;x&lt;/i&gt;</label><input id="n" name="n">
<input type="submit" value="Save &lt;b&gt;now&lt;/b&gt; | pipe">
</form>
</body></html>
'''

VAULT = '''<html><head><title>Vault &lt;u&gt;room&lt;/u&gt;</title></head><body>
<h1>Vault</h1>
<a href="/">Back</a>
</body></html>
'''


def _outside_code(text: str) -> str:
    import re
    if text.startswith("---\n"):                                # the front matter is data, not Markdown
        text = text.split("\n---\n", 1)[1]
    text = re.sub(r"(?ms)^```.*?^```", "", text)
    return re.sub(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", "", text)


class BuiltWiki(unittest.TestCase):
    """The wiki of a real pack: literal markup from the screens is escaped, every relative link
    leads to a file, and a handler that stops with abort(401/403) is a sentence, not a user type."""

    @classmethod
    def setUpClass(cls):
        import tempfile
        from handoff247 import notes as notes_mod
        from handoff247.build import write_pack
        from handoff247.pipeline import analyze_project
        cls.tmp = Path(tempfile.mkdtemp())
        root = cls.tmp / "markupapp"
        (root / "templates").mkdir(parents=True)
        (root / "app.py").write_text(APP, encoding="utf-8")
        (root / "templates" / "home.html").write_text(HOME, encoding="utf-8")
        (root / "templates" / "vault.html").write_text(VAULT, encoding="utf-8")
        cls.out = cls.tmp / "pack"
        write_pack(analyze_project(root, "Markup <b>App</b>"), cls.out, notes_mod.load(None), "local", "", "2026-01-01")
        cls.md = {p.relative_to(cls.out).as_posix(): p.read_text(encoding="utf-8") for p in cls.out.rglob("*.md")}
        cls.wiki = {k: v for k, v in cls.md.items() if k.startswith("wiki/")}

    @classmethod
    def tearDownClass(cls):
        import shutil
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_wiki_pages_do_not_carry_the_raw_tags(self):
        self.assertTrue(self.wiki)
        for name, text in self.wiki.items():
            plain = _outside_code(text)
            for raw in ("<img", "<b>now", "<b>vault", "<i>x", "<u>room", "<b>App"):
                self.assertFalse(raw in plain, f"{raw} in {name}")

    def test_the_wording_is_still_there_escaped(self):
        feature = next(v for k, v in self.wiki.items() if k.startswith("wiki/features/") and "vault" in k)
        self.assertIn("Save &lt;b>now&lt;/b> | pipe", feature)
        screen = next(v for k, v in self.wiki.items() if k.startswith("wiki/screens/") and "home" in k)
        self.assertIn("Tags &amp; more", screen)

    def test_every_relative_link_leads_to_a_file(self):
        import posixpath
        import re
        missing = []
        for name, text in self.md.items():
            for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", _outside_code(text)):
                if "://" in target or target.startswith("mailto:"):
                    continue
                path = posixpath.normpath(posixpath.join(posixpath.dirname(name), target.replace("%20", " ")))
                if path.startswith("../"):                      # a source file of the analysed project
                    continue
                if not (self.out / path).exists():
                    missing.append(f"{name} -> {target}")
        self.assertEqual(missing, [])

    def test_the_sentence_about_the_handler_is_not_a_user_type(self):
        self.assertEqual(sorted(k for k in self.wiki if k.startswith("wiki/users/")), ["wiki/users/anyone.md"])
        for name, text in self.wiki.items():
            self.assertFalse("`user type not derived" in text, name)
            self.assertFalse("[user type not derived" in text, name)

    def test_the_feature_page_says_it_once(self):
        feature = next(v for k, v in self.wiki.items() if k.startswith("wiki/features/") and "vault" in k)
        line = next(l for l in feature.splitlines() if l.startswith("**User types:**"))
        self.assertEqual(line.count("stops with abort(401/403)"), 1)
        self.assertEqual(line.count("not derived"), 1)
        self.assertIn("app.py:17", line)
        self.assertNotIn("anyone", line)


if __name__ == "__main__":
    unittest.main()
