"""Regression tests for the Markdown of the user-context pages (render_users.py)."""
from __future__ import annotations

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
from handoff247.render_users import code  # noqa: E402

NEWSROOM = ROOT / "tests" / "fixtures" / "newsroom"


class CodeSpanTest(unittest.TestCase):
    """A code span shows the text exactly as it was read from the code."""

    def test_plain_text_keeps_the_single_backtick_span(self):
        self.assertEqual(code("plain"), "`plain`")
        self.assertEqual(code("GET /articles/<int:article_id>"), "`GET /articles/<int:article_id>`")
        self.assertEqual(code(12), "`12`")

    def test_a_backtick_in_the_text_is_not_rewritten(self):
        span = code("GET /t`ick")
        self.assertIn("GET /t`ick", span)
        self.assertNotIn("t'ick", span)
        # A longer fence, padded so that CommonMark strips exactly one space on each side.
        self.assertEqual(span, "`` GET /t`ick ``")

    def test_the_fence_is_longer_than_the_longest_run(self):
        self.assertEqual(code("a``b"), "``` a``b ```")
        self.assertEqual(code("a`b``c"), "``` a`b``c ```")

    def test_a_leading_or_trailing_backtick_survives(self):
        self.assertEqual(code("`edge`"), "`` `edge` ``")

    def test_an_apostrophe_in_the_source_stays_an_apostrophe(self):
        self.assertEqual(code("it's"), "`it's`")


class BacktickRouteTest(unittest.TestCase):
    """USERS.md names a route with a backtick in its path as the code wrote it."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.root = cls.tmp / "newsroom"
        shutil.copytree(NEWSROOM, cls.root)
        app = cls.root / "app.py"
        src = app.read_text(encoding="utf-8")
        marker = 'if __name__ == "__main__":'
        assert marker in src
        extra = '@app.route("/t`ick/<name>")\ndef tick(name):\n    return name\n\n\n'
        app.write_text(src.replace(marker, extra + marker), encoding="utf-8")
        project = analyze_project(cls.root, "Newsroom")
        cls.out = cls.tmp / "pack"
        write_pack(project, cls.out, notes_mod.load(None), "local", "", "2026-01-01")
        cls.users = (cls.out / "USERS.md").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_users_page_shows_the_route_as_written(self):
        self.assertIn("GET /t`ick/<name>", self.users)
        self.assertNotIn("t'ick", self.users)


def _feature(**over):
    f = {"roles": [], "permissions": [], "signed_in": False, "sql": [], "files": [], "external": [], "renders": [],
         "dynamic": [], "analysed": True, "inline_checks": []}
    f.update(over)
    return f


class InlineCheckWordingTest(unittest.TestCase):
    """A handler that stops with abort(401/403) is never worded as having no access check."""

    CHECK = [{"file": "app.py", "line": 12, "text": "g.user is None", "inline": True}]

    @staticmethod
    def link(file, line, *rest):
        return f"{file}:{line}"

    def test_the_condition_and_its_place_are_named(self):
        from handoff247.render_users import inline_note
        note = inline_note(_feature(inline_checks=self.CHECK), self.link)
        self.assertIn("abort(401/403)", note)
        self.assertIn("app.py:12", note)
        self.assertIn("`g.user is None`", note)
        self.assertIn("the user type it admits was not derived", note)
        self.assertNotIn("no role check", note)

    def test_no_note_without_an_inline_check_or_with_a_derived_user_type(self):
        from handoff247.render_users import inline_note
        self.assertEqual(inline_note(_feature(), self.link), "")
        self.assertEqual(inline_note({"roles": [], "permissions": [], "signed_in": False}, self.link), "")
        self.assertEqual(inline_note(_feature(inline_checks=self.CHECK, roles=["editor"]), self.link), "")
        self.assertEqual(inline_note(_feature(inline_checks=self.CHECK, signed_in=True), self.link), "")

    def test_the_label_of_anyone_is_qualified_when_a_feature_has_an_inline_check(self):
        from handoff247.journeys import ANYONE
        from handoff247.render_users import user_label
        self.assertEqual(user_label(ANYONE), "anyone (no role check found)")
        self.assertIn("abort(401/403)", user_label(ANYONE, True))
        self.assertIn("not derived", user_label(ANYONE, True))


class DynamicVerbTest(unittest.TestCase):
    """A statement built at run time is listed with its verb and nothing else."""

    def test_what_the_code_does_names_the_verb_only(self):
        from types import SimpleNamespace
        from handoff247.render_users import does
        dyn = [{"file": "app.py", "line": 9, "what": "SQL built at run time", "text": "f'UPDATE {t} SET x=1'", "verb": "UPDATE"},
               {"file": "app.py", "line": 3, "what": "template name is not a literal", "text": "name"}]
        ex = SimpleNamespace(features={"POST /x": _feature(dynamic=dyn)}, screens={})
        self.assertEqual(does(ex, "POST /x"), "runs an UPDATE built at run time (not read)")
        ex.features["POST /x"]["dynamic"][0]["verb"] = ""
        self.assertEqual(does(ex, "POST /x"), "")


MARKUP_APP = '''from flask import Flask, abort, render_template, session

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

MARKUP_HOME = '''<html><head><title>Tags &amp; more</title></head><body>
<h1>Use &lt;img src=x onerror=alert(1)&gt; tags</h1>
<a href="/vault">Open &lt;b&gt;vault&lt;/b&gt;</a>
<form method="post" action="/vault">
<label for="n">Name &lt;i&gt;x&lt;/i&gt;</label><input id="n" name="n">
<input type="submit" value="Save &lt;b&gt;now&lt;/b&gt; | pipe">
</form>
</body></html>
'''

MARKUP_VAULT = '''<html><head><title>Vault &lt;u&gt;room&lt;/u&gt;</title></head><body>
<h1>Vault</h1>
<a href="/">Back</a>
</body></html>
'''


def build_markup_pack(tmp: Path) -> Path:
    """A real pack of a small Flask app whose templates show markup as literal characters and
    whose /vault handler stops with abort(403) on a condition no user type was derived from."""
    root = tmp / "markupapp"
    (root / "templates").mkdir(parents=True)
    (root / "app.py").write_text(MARKUP_APP, encoding="utf-8")
    (root / "templates" / "home.html").write_text(MARKUP_HOME, encoding="utf-8")
    (root / "templates" / "vault.html").write_text(MARKUP_VAULT, encoding="utf-8")
    out = tmp / "pack"
    write_pack(analyze_project(root, "Markup"), out, notes_mod.load(None), "local", "", "2026-01-01")
    return out


def outside_code(text: str) -> str:
    """The text of a Markdown page without its fenced blocks and code spans."""
    import re
    text = re.sub(r"(?ms)^```.*?^```", "", text)
    return re.sub(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", "", text)


class EscapedMarkupTest(unittest.TestCase):
    """Text the application shows as literal characters is not markup in the Markdown pages."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.out = build_markup_pack(cls.tmp)
        cls.md = {p.relative_to(cls.out).as_posix(): p.read_text(encoding="utf-8") for p in cls.out.rglob("*.md")}
        cls.users = cls.md["USERS.md"]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_no_markdown_page_carries_the_raw_tags(self):
        for name, text in self.md.items():
            plain = outside_code(text)
            for raw in ("<img", "<b>now", "<b>vault", "<i>x", "<u>room"):
                self.assertFalse(raw in plain, f"{raw} in {name}")

    def test_users_page_shows_the_wording_escaped(self):
        self.assertIn("Use &lt;img src=x onerror=alert(1)> tags", self.users)
        self.assertIn("Save &lt;b>now&lt;/b> \\| pipe", self.users)
        self.assertIn("Tags &amp; more", self.users)

    def test_the_model_keeps_the_decoded_text(self):
        data = (self.out / "handoff.json").read_text(encoding="utf-8")
        self.assertIn("Use <img src=x onerror=alert(1)> tags", data)
        self.assertIn("Save <b>now</b> | pipe", data)

    def test_generated_line_breaks_in_cells_are_kept(self):
        root = self.tmp / "newsroom"
        shutil.copytree(NEWSROOM, root)
        out = self.tmp / "newsroom-pack"
        write_pack(analyze_project(root, "Newsroom"), out, notes_mod.load(None), "local", "", "2026-01-01")
        users = (out / "USERS.md").read_text(encoding="utf-8")
        self.assertIn("<br>", users)
        self.assertFalse("&lt;br>" in users)
        self.assertFalse("&amp;lt;" in users or "&amp;amp;" in users)
        # What the tool itself writes about a tag or a route parameter is text too, in USERS.md and the wiki.
        for path in [out / "USERS.md", *sorted((out / "wiki").rglob("*.md"))]:
            text = path.read_text(encoding="utf-8")
            body = outside_code(text.split("\n---\n", 1)[1] if text.startswith("---\n") else text)
            for raw in ("<img>", "<int:", "<path:"):
                self.assertFalse(raw in body, f"{raw} in {path.name}")


class EscapeHelpersTest(unittest.TestCase):
    def test_plain_escapes_ampersand_and_less_than(self):
        from handoff247.render_users import plain
        self.assertEqual(plain("a & b <c>"), "a &amp; b &lt;c>")
        self.assertEqual(plain("&lt;b&gt;"), "&amp;lt;b&amp;gt;")

    def test_cell_leaves_code_spans_and_its_own_line_breaks_alone(self):
        from handoff247.render_users import cell
        self.assertEqual(cell("`GET /a/<int:id>`<br>x <b> | y"), "`GET /a/<int:id>`<br>x &lt;b> \\| y")
        self.assertEqual(cell("`` a`<b ``"), "`` a`<b ``")
        self.assertEqual(cell("R&D"), "R&amp;D")

    def test_cell_does_not_escape_twice(self):
        from handoff247.render_users import cell, plain
        self.assertEqual(cell(plain("a <b> & c")), "a &lt;b> &amp; c")
        self.assertEqual(cell(plain("<br>")), "&lt;br>")


class NotDerivedUserTypeTest(unittest.TestCase):
    """What Explorer.who() says about a handler that stops with abort(401/403) is a sentence,
    not a user type: plain text, no page, no entry among the user types, said once."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.out = build_markup_pack(cls.tmp)
        cls.users = (cls.out / "USERS.md").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_sentence_is_never_a_code_span_or_a_link(self):
        self.assertIn("abort(401/403)", self.users)
        self.assertNotIn("`user type not derived", self.users)
        self.assertNotIn("[user type not derived", self.users)

    def test_the_condition_is_said_once_per_cell_and_line(self):
        for line in self.users.splitlines():
            for part in line.split(" | "):
                if "/vault" not in part:
                    continue
                self.assertLessEqual(part.count("stops with abort(401/403)"), 1, part)
                self.assertLessEqual(part.count("not derived"), 1, part)

    def test_the_feature_row_names_the_place_and_the_condition(self):
        rows = [l for l in self.users.splitlines() if l.startswith("| ") and "`GET,POST /vault`" in l and "abort(401/403)" in l]
        self.assertEqual(len(rows), 1)
        self.assertIn("not allowed(session)", rows[0])
        self.assertIn("app.py:17", rows[0])
        self.assertIn("the user type it admits was not derived", rows[0])
        self.assertNotIn("anyone", rows[0])

    def test_every_relative_link_of_the_page_exists(self):
        import re
        for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", outside_code(self.users)):
            if "://" in target or target.startswith("mailto:"):
                continue
            self.assertTrue((self.out / target.replace("%20", " ")).exists(), target)


class _FakeExplorer:
    """Only what the screen wording reads from the model."""

    def __init__(self, screens: dict, features: dict):
        self.screens, self.features = screens, features

    def who_sees(self, sid):
        from handoff247.journeys import ANYONE, SIGNED_IN
        s = self.screens[sid]
        out = list(s["roles"]) + ([SIGNED_IN] if s["signed_in"] else []) + ([ANYONE] if s["open"] else [])
        if not out:
            for child in s["extended_by"] + s["included_by"]:
                out += [u for u in self.who_sees(child) if u not in out]
        return out

    def screen_terms(self, sid):
        return []


def _screen(**over):
    sc = {"roles": [], "signed_in": False, "open": False, "kind": "page", "routes": [], "extends": "", "extended_by": [],
          "included_by": [], "calls": [], "assets": [], "access_not_derived": []}
    sc.update(over)
    return sc


class ScreenNotDerivedTest(unittest.TestCase):
    """A screen that only a handler with an abort(401/403) condition shows is not said to be seen by anyone."""

    FID = "GET /member/<int:uid>"
    SENTENCE = "user type not derived (a condition in the handler stops with abort(401/403) at app.py:12)"

    def setUp(self):
        from handoff247.render_users import Ctx
        check = [{"file": "app.py", "line": 12, "text": "target.role != 'editor'", "inline": True}]
        self.ex = _FakeExplorer(
            {"member.html": _screen(open=True, routes=[self.FID], access_not_derived=[self.FID], extends="base.html"),
             "both.html": _screen(open=True, roles=["editor"], routes=[self.FID], access_not_derived=[self.FID]),
             "home.html": _screen(open=True, routes=["GET /"]),
             "base.html": _screen(kind="layout", extended_by=["member.html"]),
             "shell.html": _screen(kind="layout", extended_by=["member.html", "home.html"])},
            {self.FID: _feature(inline_checks=check), "GET /": _feature()})
        self.c = Ctx(self.ex, lambda file, line=0, *rest: f"{file}:{line}", lambda target: target, {})

    def test_the_sentence_stands_in_place_of_anyone(self):
        from handoff247.journeys import ANYONE
        from handoff247.render_users import seen_names
        self.assertEqual(seen_names(self.ex, "member.html", [ANYONE]), [self.SENTENCE])
        self.assertEqual(seen_names(self.ex, "both.html", ["editor", ANYONE]), ["editor", self.SENTENCE])
        self.assertEqual(seen_names(self.ex, "home.html", [ANYONE]), [ANYONE])
        self.assertEqual(seen_names(self.ex, "member.html", ["editor"]), ["editor"])        # a term with its own role condition
        self.assertEqual(seen_names(self.ex, "", [ANYONE]), [ANYONE])
        self.assertEqual(seen_names(self.ex, "gone.html", [ANYONE]), [ANYONE])

    def test_a_screen_without_the_key_is_unchanged(self):
        from handoff247.journeys import ANYONE
        from handoff247.render_users import seen_names
        del self.ex.screens["member.html"]["access_not_derived"]
        self.assertEqual(seen_names(self.ex, "member.html", [ANYONE]), [ANYONE])

    def test_a_layout_follows_the_screens_built_on_it(self):
        from handoff247.journeys import ANYONE
        from handoff247.render_users import seen_names
        self.assertEqual(seen_names(self.ex, "base.html", [ANYONE]), [self.SENTENCE])
        self.assertEqual(seen_names(self.ex, "shell.html", [ANYONE]), [ANYONE])             # home.html is open without a check

    def test_the_seen_by_line_of_a_screen_page(self):
        from handoff247.render_users import screen_section
        line = screen_section(self.c, "member.html")[0]
        self.assertEqual(line, f"**Seen by:** {self.SENTENCE}  ")
        both = screen_section(self.c, "both.html")[0]
        self.assertEqual(both, f"**Seen by:** `editor`, {self.SENTENCE}  ")
        self.assertEqual(screen_section(self.c, "home.html")[0], "**Seen by:** `anyone`  ")

    def test_user_types_reached_through_several_screens(self):
        from handoff247.journeys import ANYONE
        from handoff247.render_users import affected_names
        self.assertEqual(affected_names(self.ex, ["member.html", "both.html"], [ANYONE, "editor"]), [self.SENTENCE, "editor"])
        self.assertEqual(affected_names(self.ex, ["member.html", "home.html"], [ANYONE]), [ANYONE])
        self.assertEqual(affected_names(self.ex, [], [ANYONE]), [ANYONE])

    def test_one_of_them_stops(self):
        from handoff247.render_users import stops_note
        self.assertIn("1 of them stops with abort(401/403)", stops_note(1))
        self.assertIn("2 of them stop with abort(401/403)", stops_note(2))


if __name__ == "__main__":
    unittest.main()
