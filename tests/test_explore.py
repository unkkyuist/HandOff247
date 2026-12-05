"""Regression tests for the answers of ``handoff247.explore``: no statement about code that
does not exist, no denial of a match that is listed right below, no pointer to a missing list."""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff247.explore import CAVEAT, Explorer, format_feature, format_find  # noqa: E402
from handoff247.pipeline import analyze_project  # noqa: E402

NEWSROOM = ROOT / "tests" / "fixtures" / "newsroom"
NO_ROUTE = "no route reaches this code"


class NewsroomExploreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.root = cls.tmp / "newsroom"
        shutil.copytree(NEWSROOM, cls.root)
        cls.ex = Explorer(analyze_project(cls.root, "Newsroom"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # ---- impact: input that names no code
    def test_impact_line_past_end_of_file_is_an_error(self):
        with self.assertRaises(KeyError) as ctx:
            self.ex.impact("app.py", line=9999)
        self.assertIn("lines", str(ctx.exception))

    def test_impact_unknown_symbol_is_an_error(self):
        with self.assertRaises(KeyError) as ctx:
            self.ex.impact("app.py", symbol="nosuchfn")
        self.assertIn("nosuchfn", str(ctx.exception))

    def test_impact_module_level_line_is_a_gap_not_a_denial(self):
        out = self.ex.impact("app.py", line=1)
        self.assertEqual(out["features"], [])
        self.assertFalse([n for n in out["not_verified"] if n.startswith(NO_ROUTE)], out["not_verified"])
        self.assertTrue([n for n in out["not_verified"] if "line 1" in n and "not analysed" in n], out["not_verified"])

    def test_impact_real_handler_still_answers(self):
        by_symbol = self.ex.impact("app.py", symbol="login")
        self.assertEqual([r["feature"] for r in by_symbol["features"]], ["GET,POST /login"])
        line = self.ex.features["GET,POST /login"]["line"]
        by_line = self.ex.impact("app.py", line=line)
        self.assertIn("GET,POST /login", [r["feature"] for r in by_line["features"]])
        self.assertEqual(self.ex.impact("app.py")["features"] != [], True)

    # ---- find: wording of the text answer
    def test_no_candidates_no_footer_about_what_the_code_does(self):
        res = self.ex.find("the spaceship warp drive is broken")
        self.assertEqual(res["candidates"], [])
        self.assertIn("no term, screen or route matched", res["not_found"])
        self.assertNotIn("This is what the code does", format_find(res))

    def test_footer_says_where_the_check_points_are(self):
        res = self.ex.find("publish")
        self.assertEqual(res["how_to_read"], CAVEAT)
        text = format_find(res)
        self.assertIn("It does not tell which condition applied", text)
        self.assertIn("--feature", text)

    def test_route_name_match_is_not_called_partial(self):
        res = self.ex.find("login")
        self.assertEqual(res["candidates"][0]["feature"], "GET,POST /login")
        self.assertLess(res["candidates"][0]["score"], 1.0)
        self.assertNotIn("partial word", res["weak_match"])
        self.assertIn("places to look", res["weak_match"])
        self.assertIn("matched route or handler name", format_find(res))

    def test_full_label_match_has_no_weak_match(self):
        res = self.ex.find("publish")
        self.assertTrue(res["candidates"])
        self.assertGreaterEqual(res["candidates"][0]["score"], 1.0)
        self.assertNotIn("weak_match", res)


class InlineCheckWordingTests(unittest.TestCase):
    """A handler that stops with abort(401/403) on a condition is not worded as open to anyone."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.root = cls.tmp / "newsroom"
        shutil.copytree(NEWSROOM, cls.root)
        cls.ex = Explorer(analyze_project(cls.root, "Newsroom"))
        cls.fid = "GET,POST /login"
        f = cls.ex.features[cls.fid]
        assert not f["roles"] and not f["signed_in"] and not f["permissions"]
        f["inline_checks"] = [{"file": "app.py", "line": 7, "text": "if not g.user", "inline": True}]
        f["dynamic"] = [{"what": "SQL built at run time", "text": "db.execute(q)", "file": "app.py", "line": 9, "verb": "UPDATE"},
                        {"what": "SQL built at run time", "text": "db.execute(z)", "file": "app.py", "line": 11}]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_card_does_not_say_no_access_check_was_found(self):
        card = self.ex.feature(self.fid)
        text = format_feature(card)
        self.assertNotIn("no access check was found", text)
        self.assertIn("abort(401/403) at app.py:7 (if not g.user); the user type it admits was not derived", text)
        self.assertEqual(card["access"]["inline_checks"][0]["line"], 7)
        self.assertNotIn("anyone", card["user_types"])
        self.assertIn("not derived", card["user_types"][0])
        self.assertIn("app.py:7", card["user_types"][0])

    def test_find_does_not_present_it_as_open_to_anyone(self):
        res = self.ex.find("login")
        row = next(c for c in res["candidates"] if c["feature"] == self.fid)
        self.assertIn("not derived", row["user_types"][0])
        self.assertTrue(row.get("for_this_user_type", True))

    def test_feature_stays_listed_for_the_user_type_it_was_listed_under(self):
        flow = self.ex.user_flow("anyone")
        opened = [r for s in flow["screens"] for r in s["opened_by"]]
        self.assertIn(self.fid, opened, flow["screens"])

    def test_dynamic_statement_shows_its_verb_and_nothing_more(self):
        notes = self.ex.feature(self.fid)["not_verified"]
        self.assertTrue([n for n in notes if "runs an UPDATE built at run time (not read)" in n and "app.py:9" in n], notes)
        plain = [n for n in notes if "app.py:11" in n]
        self.assertTrue(plain and "built at run time (not read)" not in plain[0], notes)

    def test_plain_open_feature_keeps_its_wording(self):
        f = self.ex.features[self.fid]
        saved = f.pop("inline_checks")
        try:
            card = self.ex.feature(self.fid)
            self.assertEqual(card["user_types"], ["anyone"])
            self.assertTrue([n for n in card["not_verified"] if n.startswith("no access check was found")])
        finally:
            f["inline_checks"] = saved


class StaticPagesExploreTests(unittest.TestCase):
    """Three static pages with the same button and no route at all."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.root = cls.tmp / "pages"
        cls.root.mkdir()
        for name in ("one.html", "two.html", "three.html"):
            (cls.root / name).write_text(
                "<!doctype html>\n<html><head><title>Demo " + name[:-5] + "</title></head>\n"
                "<body>\n<button id=\"go\">Start tracking free</button>\n</body></html>\n", encoding="utf-8")
        cls.ex = Explorer(analyze_project(cls.root, "Pages"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_matched_terms_are_not_denied_and_not_repeated(self):
        res = self.ex.find("I pressed start and nothing happens")
        self.assertEqual(res["candidates"], [])
        self.assertNotIn("no term", res["not_found"])
        terms = res["also_matched"]["terms_without_feature"]
        self.assertEqual(len(terms), 1, terms)
        self.assertEqual(terms[0]["places"], 3)
        self.assertEqual(sorted(x.split(":")[0] for x in terms[0]["files"]), ["one.html", "three.html", "two.html"])
        text = format_find(res)
        self.assertEqual(text.count("Start tracking free"), 1, text)
        self.assertIn("3 places", text)

    def test_nothing_matched_keeps_the_plain_sentence(self):
        res = self.ex.find("zeppelin")
        self.assertEqual(res["candidates"], [])
        self.assertNotIn("also_matched_terms", res)
        self.assertIn("no term, screen or route matched", res["not_found"])


VAULT_APP = '''\
import sqlite3

from flask import Flask, abort, render_template, request, session

app = Flask(__name__)


def allowed(s):
    return s.get("level", 0) > 2


def db():
    return sqlite3.connect("app.db")


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/vault")
def vault():
    if not allowed(session):
        abort(403)
    rows = db().execute("SELECT id, name FROM items").fetchall()
    return render_template("vault.html", rows=rows)


@app.route("/rename", methods=["POST"])
def rename():
    column = request.form["column"]
    db().execute(f"UPDATE items SET {column} = ? WHERE id = ?", (request.form["value"], request.form["id"]))
    return "ok"
'''
CARD_KEYS = {"feature", "called", "user_types", "access", "started_from", "shows", "normal_flow", "branches", "hands_over_to",
             "receives_from", "code", "data", "assets", "check", "not_verified", "how_to_read"}
ACCESS_KEYS = {"roles", "permissions", "signed_in", "evidence", "inline_checks"}


class InlineCheckPipelineTests(unittest.TestCase):
    """The same wording rule, with nothing set by hand: the model comes out of the real pipeline."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="handoff247-vault-"))
        cls.root = cls.tmp / "vault"
        (cls.root / "templates").mkdir(parents=True)
        (cls.root / "app.py").write_text(VAULT_APP, encoding="utf-8")
        (cls.root / "templates" / "home.html").write_text(
            "<!doctype html>\n<html><head><title>Home</title></head>\n<body>\n<a href=\"/vault\">Open the vault</a>\n"
            "</body></html>\n", encoding="utf-8")
        (cls.root / "templates" / "vault.html").write_text(
            "<!doctype html>\n<html><head><title>Vault</title></head>\n<body>\n<h1>Vault items</h1>\n"
            "<form method=\"post\" action=\"/rename\"><input name=\"value\"><button>Rename item</button></form>\n"
            "</body></html>\n", encoding="utf-8")
        lines = VAULT_APP.split("\n")
        cls.check_line = lines.index("    if not allowed(session):") + 1
        cls.sql_line = next(i for i, x in enumerate(lines, 1) if "UPDATE items" in x)
        cls.at = f"abort(401/403) at app.py:{cls.check_line}"
        cls.ex = Explorer(analyze_project(cls.root, "Vault"))
        cls.vault, cls.rename = "GET /vault", "POST /rename"

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def trace(self, *argv: str) -> str:
        import contextlib
        import io

        from handoff247.cli import main
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(["trace", str(self.root), *argv])
        self.assertEqual(code, 0, err.getvalue())
        return out.getvalue()

    def test_the_pipeline_delivers_both_sides_of_the_contract(self):
        f = self.ex.features[self.vault]
        self.assertEqual([(c["file"], c["line"], c["inline"]) for c in f["inline_checks"]], [("app.py", self.check_line, True)])
        self.assertEqual((f["roles"], f["permissions"], f["signed_in"]), ([], [], False))
        dyn = self.ex.features[self.rename]["dynamic"]
        self.assertEqual([(d["verb"], d["line"]) for d in dyn], [("UPDATE", self.sql_line)], dyn)

    def test_card_keeps_every_key_and_words_the_check(self):
        card = self.ex.feature(self.vault)
        self.assertEqual(set(card), CARD_KEYS)
        self.assertEqual(set(card["access"]), ACCESS_KEYS)
        self.assertEqual(card["user_types"], [f"user type not derived (a condition in the handler stops with {self.at})"])
        self.assertEqual(card["access"]["inline_checks"][0]["line"], self.check_line)
        self.assertTrue([n for n in card["not_verified"] if self.at in n and "was not derived" in n], card["not_verified"])
        self.assertFalse([n for n in card["not_verified"] if n.startswith("no access check was found")])
        self.assertTrue([s for s in card["normal_flow"] if "abort(401/403)" in s["step"] and s["line"] == self.check_line])
        text = format_feature(card)
        self.assertIn("user types: user type not derived", text)
        self.assertNotIn("no access check was found", text)
        self.assertIn(f"{self.at} (if not allowed(session): abort(403)); the user type it admits was not derived", text)

    def test_the_screen_behind_the_check_is_not_plainly_seen_by_anyone(self):
        card = self.ex.feature(self.vault)
        shown = card["shows"][0]
        self.assertEqual(shown["screen"], "templates/vault.html")
        self.assertIn(self.at, shown.get("access_not_derived", ""), shown)
        rename = self.ex.feature(self.rename)                # its button is on that screen
        start = rename["started_from"][0]
        self.assertIn(self.at, start.get("access_not_derived", ""), start)
        first = rename["normal_flow"][0]["step"]
        self.assertFalse(first.startswith("anyone:"), first)
        self.assertIn("user type not derived", first)
        home = self.ex.feature("GET /")                      # a plainly open screen keeps its plain wording
        self.assertNotIn("access_not_derived", home["shows"][0])
        self.assertEqual(home["shows"][0]["also_seen_by"], ["anyone"])

    def test_dynamic_update_names_its_verb_and_stays_open(self):
        card = self.ex.feature(self.rename)
        self.assertEqual(set(card), CARD_KEYS)
        self.assertEqual(card["user_types"], ["anyone"])
        self.assertEqual(card["access"]["inline_checks"], [])
        hit = [n for n in card["not_verified"] if "runs an UPDATE built at run time (not read)" in n]
        self.assertTrue(hit and f"app.py:{self.sql_line}" in hit[0], card["not_verified"])
        self.assertTrue([n for n in card["not_verified"] if n.startswith("no access check was found")])
        self.assertEqual(card["data"], [], "a statement that was not read names no table")
        self.assertIn("runs an UPDATE built at run time (not read)", format_feature(card))

    def test_users_qualifies_the_anyone_row(self):
        row = next(u for u in self.ex.users()["user_types"] if u["user_type"] == "anyone")
        self.assertIn("no role check was found on these routes", row["told_by"])
        self.assertIn("1 of the 3", row["told_by"])
        self.assertIn(self.at, row["told_by"])
        self.assertIn("was not derived", row["told_by"])
        by_id = {x["feature"]: x for x in row["can_do"]}
        self.assertEqual(set(by_id), {"GET /", self.vault, self.rename})        # nothing hidden
        self.assertIn(self.at, by_id[self.vault]["access_not_derived"])
        self.assertNotIn("access_not_derived", by_id[self.rename])

    def test_user_flow_of_anyone_lists_it_with_its_qualification(self):
        flow = self.ex.user_flow("anyone")
        screen = next(s for s in flow["screens"] if s["screen"] == "templates/vault.html")
        self.assertIn(self.vault, screen["opened_by"])
        self.assertIn(self.at, screen["access_not_derived"])
        self.assertEqual([x["feature"] for x in flow["features_with_access_not_derived"]], [self.vault])
        self.assertIn("was not derived", flow["features_with_access_not_derived"][0]["note"])
        home = next(s for s in flow["screens"] if s["screen"] == "templates/home.html")
        self.assertNotIn("access_not_derived", home)
        link = next(x for x in home["can_do_here"] if x["on_screen"] == "Open the vault")
        self.assertIn(self.at, link["implemented_in"][0]["access_not_derived"])

    def test_overview_and_impact_follow_the_rule(self):
        row = next(u for u in self.ex.overview()["who_uses_it"] if u["user_type"] == "anyone")
        self.assertEqual(row["features"], 3)
        self.assertIn("1 of these features", row["access_not_derived"])
        self.assertIn("abort(401/403)", row["access_not_derived"])
        out = self.ex.impact("app.py", symbol="vault")
        self.assertEqual([r["feature"] for r in out["features"]], [self.vault])
        self.assertIn("not derived", out["features"][0]["user_types"][0])
        screen = next(s for s in out["screens"] if s["screen"] == "templates/vault.html")
        self.assertIn(self.at, screen["access_not_derived"])
        # "anyone" is affected only through the plainly open page that carries the link, not through the vault screen
        home = next(s for s in out["screens"] if s["screen"] == "templates/home.html")
        self.assertNotIn("access_not_derived", home)
        self.assertEqual(out["user_types_affected"], [out["features"][0]["user_types"][0], "anyone"])
        only_vault = self.ex.impact("app.py", line=self.sql_line)          # POST /rename: started from the vault screen only
        self.assertEqual([r["feature"] for r in only_vault["features"]], [self.rename])
        self.assertEqual([s["screen"] for s in only_vault["screens"]], ["templates/vault.html"])
        self.assertEqual(only_vault["user_types_affected"], ["anyone", out["features"][0]["user_types"][0]])
        plain = self.ex.impact("app.py", symbol="home")
        self.assertEqual(plain["user_types_affected"], ["anyone"])

    def test_trace_output(self):
        import json
        found = self.trace("vault")
        line = next(x for x in found.split("\n") if "->  GET /vault" in x)
        who = found.split("\n")[found.split("\n").index(line) + 1]
        self.assertIn(f"who: user type not derived (a condition in the handler stops with {self.at})", who)
        self.assertNotIn("[other user type]", self.trace("vault", "--user", "anyone"))
        card = self.trace("--feature", self.vault)
        self.assertIn("user types: user type not derived", card)
        self.assertNotIn("user types: anyone", card)
        flow = json.loads(self.trace("--user", "anyone"))
        self.assertIn(self.vault, [r for s in flow["screens"] for r in s["opened_by"]])
        self.assertIn(self.at, json.dumps(flow["features_with_access_not_derived"]))
        users = json.loads(self.trace())
        told = next(u for u in users["user_types"] if u["user_type"] == "anyone")["told_by"]
        self.assertIn(self.at, told)


class ScreenAccessNoteTests(unittest.TestCase):
    """A screen that no route shows without such a condition is not presented as seen by anyone. The model key
    ``screen["access_not_derived"]`` is the one source, so it is set by hand here."""

    VAULT, HOME = "templates/vault.html", "templates/home.html"

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="handoff247-vault-note-"))
        cls.root = cls.tmp / "vault"
        (cls.root / "templates").mkdir(parents=True)
        (cls.root / "app.py").write_text(VAULT_APP, encoding="utf-8")
        (cls.root / "templates" / "home.html").write_text(
            "<!doctype html>\n<html><head><title>Home</title></head>\n<body>\n<a href=\"/vault\">Open the vault</a>\n"
            "</body></html>\n", encoding="utf-8")
        (cls.root / "templates" / "vault.html").write_text(
            "<!doctype html>\n<html><head><title>Vault</title></head>\n<body>\n<h1>Vault items</h1>\n"
            "<form method=\"post\" action=\"/rename\"><input name=\"value\"><button>Rename item</button></form>\n"
            "</body></html>\n", encoding="utf-8")
        line = VAULT_APP.split("\n").index("    if not allowed(session):") + 1
        cls.sentence = f"user type not derived (a condition in the handler stops with abort(401/403) at app.py:{line})"
        cls.ex = Explorer(analyze_project(cls.root, "Vault"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        self.ex.screens[self.VAULT]["access_not_derived"] = ["GET /vault"]
        self.ex.screens[self.HOME]["access_not_derived"] = []

    def test_note_is_the_sentence_of_who_and_matching_names_stay(self):
        self.assertEqual(self.ex.screen_access_note(self.VAULT), self.sentence)
        self.assertEqual(self.ex.screen_access_note(self.VAULT), self.ex.who("GET /vault")[0])
        self.assertEqual(self.ex.screen_access_note(self.HOME), "")
        self.assertEqual(self.ex.screen_access_note("no/such.html"), "")
        self.assertEqual(self.ex.who_sees(self.VAULT), ["anyone"])              # names for matching, unchanged
        self.assertEqual(self.ex.seen_by(self.VAULT), [self.sentence])
        self.assertEqual(self.ex.seen_by(self.HOME), ["anyone"])

    def test_the_screen_key_is_the_one_source(self):
        # another route shows the screen without any check: the model says so with an empty list, and nothing is qualified
        self.ex.screens[self.VAULT]["access_not_derived"] = []
        self.assertEqual(self.ex.screen_access_note(self.VAULT), "")
        self.assertEqual(self.ex.screen_note(self.VAULT), "")
        shown = self.ex.feature("GET /vault")["shows"][0]
        self.assertEqual(shown["also_seen_by"], ["anyone"])
        self.assertNotIn("access_not_derived", shown)
        del self.ex.screens[self.VAULT]["access_not_derived"]                   # a model without the key reads the same
        self.assertEqual(self.ex.seen_by(self.VAULT), ["anyone"])

    def test_feature_card_does_not_say_anyone_for_that_screen(self):
        shown = self.ex.feature("GET /vault")["shows"][0]
        self.assertEqual(shown["also_seen_by"], [self.sentence])
        self.assertIn("app.py:", shown["access_not_derived"])
        start = self.ex.feature("POST /rename")["started_from"][0]              # its button is on that screen
        self.assertEqual(start["seen_by"], [self.sentence])
        self.assertIn("app.py:", start["access_not_derived"])
        step = self.ex.feature("POST /rename")["normal_flow"][0]["step"]
        self.assertTrue(step.startswith(self.sentence + ": "), step)
        home = self.ex.feature("GET /")["shows"][0]
        self.assertEqual(home["also_seen_by"], ["anyone"])
        self.assertNotIn("access_not_derived", home)

    def test_named_roles_are_still_shown(self):
        screen = self.ex.screens[self.VAULT]
        screen["roles"] = ["editor"]
        try:
            self.assertEqual(self.ex.seen_by(self.VAULT), ["editor", self.sentence])
            self.assertEqual(self.ex.feature("GET /vault")["shows"][0]["also_seen_by"], ["editor", self.sentence])
        finally:
            screen["roles"] = []

    def test_users_and_user_flow_qualify_the_screen_and_keep_it_listed(self):
        row = next(u for u in self.ex.users()["user_types"] if u["user_type"] == "anyone")
        by_id = {s["screen"]: s for s in row["screens"]}
        self.assertEqual(set(by_id), {self.VAULT, self.HOME})                  # nothing hidden
        self.assertEqual(by_id[self.VAULT]["access_not_derived"], self.sentence)
        self.assertNotIn("access_not_derived", by_id[self.HOME])
        flow = self.ex.user_flow("anyone")
        vault = next(s for s in flow["screens"] if s["screen"] == self.VAULT)
        self.assertIn("GET /vault", vault["opened_by"])
        self.assertIn("app.py:", vault["access_not_derived"])
        self.assertEqual(vault["also_seen_by"], [])
        home = next(s for s in flow["screens"] if s["screen"] == self.HOME)
        self.assertNotIn("access_not_derived", home)

    def test_overview_impact_and_find_follow_the_screen_key(self):
        row = next(u for u in self.ex.overview()["who_uses_it"] if u["user_type"] == "anyone")
        self.assertIn("1 of these screens", row["access_not_derived"])
        out = self.ex.impact("app.py", symbol="vault")
        screen = next(s for s in out["screens"] if s["screen"] == self.VAULT)
        self.assertEqual(screen["seen_by"], [self.sentence])
        self.assertEqual(out["user_types_affected"], [self.sentence, "anyone"])
        res = self.ex.find("rename item", user="anyone")                        # matching still goes by the listed names
        hit = next(c for c in res["candidates"] if c["feature"] == "POST /rename")
        self.assertTrue(hit["for_this_user_type"])


class CaveatWordingTests(unittest.TestCase):
    """The closing sentence is printed under a Markdown heading and carried in JSON: it names neither."""

    def test_caveat_does_not_point_to_a_json_key(self):
        self.assertNotIn("`check`", CAVEAT)
        self.assertNotIn("listed under", CAVEAT)
        self.assertIn("It does not tell which condition applied to this user", CAVEAT)
        self.assertIn("what to check", CAVEAT)


if __name__ == "__main__":
    unittest.main()
