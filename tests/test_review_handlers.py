"""Regression tests for defects a reviewer reproduced in handoff247/handlers.py and screens.py:
role checks that named the wrong user type or were not seen, and secret-looking values that reached the pack."""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from handoff247 import screens  # noqa: E402
from handoff247.cli import main  # noqa: E402
from handoff247.handlers import NOT_COPIED, SECRET_WORD, PyIndex, _hide_quoted, parse_sql  # noqa: E402
from handoff247.model import FileInfo  # noqa: E402
from handoff247.pipeline import analyze_project  # noqa: E402

ACCESS = '''from http import HTTPStatus
from fastapi import Depends, HTTPException
from flask import Flask, session, abort, render_template, request, g, flash, jsonify, redirect, url_for
from flask_login import current_user, login_required

app = Flask(__name__)


def load(uid):
    return None


@app.route("/record/<uid>")
def record(uid):
    user = load(uid)
    if user.role != "admin":
        abort(403)
    return "record"


@app.route("/rebound")
def rebound():
    current_user = load(request.args["id"])
    if current_user.role != "admin":
        abort(403)
    return "rebound"


@app.route("/setrole")
def setrole():
    session["role"] = request.args.get("as", "admin")
    if session["role"] != "admin":
        abort(403)
    return "setrole"


@app.route("/empty")
def empty():
    if session.get("role") != "":
        abort(403)
    return "empty"


@app.route("/real")
def real():
    if current_user.role != "admin":
        abort(403)
    return "real"


@app.route("/posted", methods=["GET", "POST"])
def posted():
    if request.method == "POST":
        if session.get("role") != "admin":
            abort(403)
    return "posted"


@app.route("/tried")
def tried():
    try:
        if session.get("role") != "admin":
            abort(403)
    except KeyError:
        pass
    return "tried"


@app.route("/looped")
def looped():
    while True:
        if session.get("role") != "admin":
            abort(403)
        break
    return "looped"


@app.route("/flashed")
def flashed():
    if session.get("role") != "admin":
        flash("no")
        abort(403)
    return "flashed"


@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        if current_user.role not in ("editor", "admin"):
            abort(403)
        return "saved"
    return "form"


@app.route("/either")
def either():
    session.get("uid") or abort(401)
    return "either"


@app.route("/bare")
def bare():
    abort(403)


@app.route("/raised")
def raised(user=Depends(load)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="admins only")
    return "raised"


@app.route("/raisedpos")
def raisedpos():
    if not g.ok:
        raise HTTPException(401)
    return "raisedpos"


@app.route("/raisedrole")
def raisedrole():
    if current_user.role != "auditor":
        raise HTTPException(status_code=403)
    return "raisedrole"


@app.route("/tuple")
def tupled():
    if not session.get("uid"):
        return jsonify(error="forbidden"), 403
    return "tuple"


@app.route("/enum")
def enum():
    if not session.get("uid"):
        abort(HTTPStatus.FORBIDDEN)
    return "enum"


@app.route("/kw")
def kw():
    if not session.get("uid"):
        abort(code=401)
    return "kw"


@app.route("/notfound")
def notfound():
    if not session.get("uid"):
        abort(404)
    if not request.args.get("q"):
        return jsonify(error="missing"), 400
    return "notfound"
'''

LEAKS = '''import requests
from flask import Flask, session, abort, render_template, request, flash, redirect

app = Flask(__name__)
ADMIN_PIN = "MARK01-4711"
db = None


@app.route("/kv", methods=["POST"])
def kv():
    db.execute("UPDATE cfg SET value = 'MARK02-val' WHERE name = 'api_key'")
    db.execute("INSERT INTO cfg (name, value) VALUES ('smtp_password', 'MARK03-val')")
    db.execute("UPDATE users SET pin = 'MARK04-pin' WHERE id = 1")
    db.execute("INSERT INTO users (name, apikey, pass) VALUES ('bob', 'MARK05-key', 'MARK06-pass')")
    db.execute("UPDATE users SET pw = ? WHERE id = 1", ("MARK07-pw",))
    db.execute("SELECT * FROM users WHERE otp = 'MARK08-otp'")
    db.execute("SELECT 1 FROM t WHERE passphrase = %s", ["MARK09-pp"])
    db.execute("UPDATE orders SET status = 'shipped' WHERE passenger = 'ann'")
    return "ok"


@app.route("/quotes", methods=["POST"])
def quotes():
    n = request.form["n"]
    db.execute(f"SELECT * FROM users WHERE password = 'MARK10-pw' AND name = \\"{n}\\"")
    db.execute("""SELECT * FROM users -- the user's row
                  WHERE password = 'MARK11-pw'""")
    db.execute(f"SELECT * FROM users WHERE pin = 'MARK12-pin' AND id = {request.form['id']}")
    db.execute(f"SELECT * FROM {n} WHERE id = ?", (1,))
    return "ok"


@app.route("/texts", methods=["POST"])
def texts():
    if request.form["token"] != "x":
        abort(403, "token must be MARK13-tok")
    if request.form["otp"] == 1:
        abort(400, description="the password is MARK14-pw")
    if request.form["password"] == 99887766554:
        flash("The master password MARK15-pw was accepted")
    if not request.form["n"]:
        return redirect("/login?token=MARK16-tok&next=MARK17-next#top")
    if session.get("otp") != "MARK18-otp":
        abort(403, "wrong otp, try MARK19-otp")
    if request.form["pin"] == "MARK20-pin":
        flash("pin ok")
    flash("Your temporary password is MARK21-temp")
    flash("Saved the draft")
    return redirect("/home")


@app.route("/out", methods=["POST"])
def out():
    requests.get("https://api.example.com/x", params={"k": "@AWS@IOSFODNN7MARK222"})
    requests.get("https://user:MARK23-x9@example.com/data")
    requests.post("https://hooks.@SLK@.com/services/T00000000/B00000000/MARK24XXXXXXXXXXXXXXXXXX")
    requests.post("https://api.example.com/v1/z", json={"pin": "MARK25-pin", "lic": "MARK26-lic"})
    requests.get("https://example.org/status", timeout=5)
    return render_template("s.html", pin=ADMIN_PIN)
'''.replace("@AWS@", "AK" + "IA").replace("@SLK@", "sla" + "ck")   # split, so this file itself matches no key pattern

TEMPLATE ='''{% if session.password == 'MARK30-pw' %}<a href="/vault">Vault</a>{% endif %}
{% if user.role == 'editor' %}<a href="/queue">Queue</a>{% endif %}
{% if user.role == 'chief' and request.args.get('token') == "MARK31-tok" %}<a href="/chief">Chief</a>{% endif %}
{% if note == 'it's' and user.pin == 'MARK32-pin' %}<a href="/odd">Odd</a>{% endif %}
'''

MARKS = [f"MARK{n:02d}" for n in range(1, 33) if n not in (17,)] + ["MARK17-next"]


def build(tmp: Path, files: dict[str, str]):
    src = tmp / "app"
    for name, text in files.items():
        path = src / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    project = analyze_project(src, "Lab")
    out = tmp / "out"
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        code = main(["build", str(src), "--out", str(out)])
    return project, out, code


class AccessTests(unittest.TestCase):
    """Findings 6 to 8: which user type an inline check names, and which refusals are seen at all."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.project, cls.out, cls.code = build(cls.tmp, {"app.py": ACCESS})
        cls.features = {f["id"]: f for f in cls.project.links["journeys"]["features"]}
        cls.py = PyIndex(cls.project)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def access(self, name: str) -> dict:
        return self.py.access("app.py", self.py.funcs["app.py"][name])

    def feature(self, path: str) -> dict:
        return next(f for fid, f in self.features.items() if fid.endswith(" " + path))

    def line(self, text: str, nth: int = 0) -> int:
        return [i for i, l in enumerate(ACCESS.split("\n"), 1) if l == text][nth]

    def texts(self, name: str) -> list[str]:
        return [c["text"] for c in self.access(name)["inline_checks"]]

    # ---- finding 6
    def test_role_of_a_loaded_record_names_no_user_type(self):
        for name, text in (("record", "if user.role != 'admin': abort(403)"),
                           ("rebound", "if current_user.role != 'admin': abort(403)"),
                           ("setrole", "if session['role'] != 'admin': abort(403)")):
            acc = self.access(name)
            self.assertEqual((acc["roles"], acc["evidence"]), ([], []), name)
            self.assertEqual([c["text"] for c in acc["inline_checks"]], [text])
            self.assertTrue(all(c["inline"] for c in acc["inline_checks"]))
        self.assertEqual(self.feature("/record/<uid>")["roles"], [])
        self.assertEqual(len(self.feature("/record/<uid>")["inline_checks"]), 1)

    def test_empty_role_name_is_not_a_user_type(self):
        acc = self.access("empty")
        self.assertEqual(acc["roles"], [])
        self.assertEqual(len(acc["inline_checks"]), 1)
        self.assertNotIn("", self.project.links["journeys"]["user_types"] if isinstance(
            self.project.links["journeys"]["user_types"], dict) else
            [u["name"] for u in self.project.links["journeys"]["user_types"]])

    def test_signed_in_user_role_still_names_the_user_type(self):
        self.assertEqual(self.access("real")["roles"], ["admin"])
        self.assertEqual(self.access("real")["inline_checks"], [])

    # ---- finding 7
    def test_nested_refusals_are_recorded_without_a_user_type(self):
        want = "if session.get('role') != 'admin': abort(403)"
        for name in ("posted", "tried", "looped", "flashed"):
            acc = self.access(name)
            self.assertEqual((acc["roles"], acc["evidence"]), ([], []), name)
            self.assertEqual([(c["text"], c["line"], c["inline"]) for c in acc["inline_checks"]],
                             [(want, self.line("        if session.get(\"role\") != \"admin\":" if name != "flashed" else
                                               "    if session.get(\"role\") != \"admin\":",
                                               {"posted": 0, "tried": 1, "looped": 2, "flashed": 0}[name]), True)], name)
        self.assertEqual(len(self.feature("/posted")["inline_checks"]), 1)

    def test_check_in_a_post_branch_under_login_required(self):
        acc = self.access("upload")
        self.assertEqual((acc["roles"], acc["signed_in"]), ([], True))
        self.assertEqual([c["text"] for c in acc["inline_checks"]],
                         ["if current_user.role not in ('editor', 'admin'): abort(403)"])
        self.assertEqual(len(self.feature("/upload")["inline_checks"]), 1)

    def test_refusal_inside_an_expression_or_without_a_condition(self):
        self.assertEqual(self.texts("either"), ["session.get('uid') or abort(401)"])
        self.assertEqual(self.texts("bare"), ["abort(403)"])

    # ---- finding 8
    def test_other_refusal_idioms_are_recorded(self):
        self.assertEqual(self.texts("raised"), ["if user.role != 'admin': raise HTTPException(403)"])
        self.assertEqual(self.access("raised")["roles"], [])
        self.assertEqual(self.texts("raisedpos"), ["if not g.ok: raise HTTPException(401)"])
        self.assertEqual(self.texts("tupled"), ["if not session.get('uid'): return with status 403"])
        self.assertEqual(self.texts("enum"), ["if not session.get('uid'): abort(403)"])
        self.assertEqual(self.texts("kw"), ["if not session.get('uid'): abort(401)"])
        for path in ("/raised", "/tuple", "/enum", "/kw"):
            self.assertEqual(len(self.feature(path)["inline_checks"]), 1, path)

    def test_raise_on_the_signed_in_users_role_names_the_user_type(self):
        acc = self.access("raisedrole")
        self.assertEqual(acc["roles"], ["auditor"])
        self.assertEqual([e["text"] for e in acc["evidence"]], ["if current_user.role != 'auditor': raise HTTPException(403)"])

    def test_other_statuses_are_not_refusals(self):
        self.assertEqual(self.access("notfound")["inline_checks"], [])


class LeakTests(unittest.TestCase):
    """Findings 9 to 13: values that must not be copied, checked on the model and on every file of a built pack."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.project, cls.out, cls.code = build(cls.tmp, {"app.py": LEAKS, "templates/s.html": TEMPLATE})
        cls.features = {f["id"]: f for f in cls.project.links["journeys"]["features"]}
        cls.py = PyIndex(cls.project)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def effects(self, name: str) -> list[dict]:
        return self.py.effects("app.py", self.py.funcs["app.py"][name])

    def test_handler_model_holds_no_marked_value(self):
        fn = self.py.funcs["app.py"]
        dumped = json.dumps([[self.py.effects("app.py", f), self.py.access("app.py", f)] for f in fn.values()]
                            + [self.py.consts["app.py"]], default=str)
        for mark in MARKS:
            self.assertNotIn(mark, dumped)

    def test_built_pack_holds_no_marked_value(self):
        self.assertFalse(self.code)
        self.assertTrue((self.out / "USERS.md").is_file())
        found = set()
        for path in sorted(p for p in self.out.rglob("*") if p.is_file()):
            text = path.read_text(encoding="utf-8", errors="replace")
            found |= {(mark, path.name) for mark in MARKS if mark in text}
        self.assertEqual(found, set())

    # ---- finding 9
    def test_key_value_statement_copies_no_literal(self):
        upd = parse_sql("UPDATE cfg SET value = 'MARK02-val' WHERE name = 'api_key'")
        self.assertEqual((upd["writes"], upd["sets"], upd["filters"]), (["cfg"], [], []))
        self.assertNotIn("MARK02", upd["text"])
        ins = parse_sql("INSERT INTO cfg (name, value) VALUES ('smtp_password', 'MARK03-val')")
        self.assertEqual((ins["writes"], ins["sets"]), (["cfg"], []))
        par = parse_sql("UPDATE cfg SET value = ? WHERE name = ?", [("lit", "MARK02-val"), ("lit", "token")])
        self.assertEqual((par["writes"], par["sets"], par["filters"]), (["cfg"], [], []))
        plain = parse_sql("UPDATE orders SET status = 'shipped' WHERE passenger = 'ann'")
        self.assertEqual(plain["sets"], [{"table": "orders", "column": "status", "value": "shipped"}])
        self.assertEqual(plain["filters"], [{"table": "orders", "column": "passenger", "value": "ann"}])
        self.assertEqual(plain["text"], "UPDATE orders SET status = 'shipped' WHERE passenger = 'ann'")

    def test_placeholder_inside_a_literal_does_not_shift_the_parameters(self):
        got = parse_sql("UPDATE notes SET title = 'why?', state = ? WHERE id = ?", [("lit", "draft"), None])
        self.assertEqual(got["sets"], [{"table": "notes", "column": "state", "value": "draft"}])

    # ---- finding 10
    def test_hide_quoted_leaves_no_literal(self):
        for text in ("SELECT * FROM users -- the user's row\n WHERE password = 'MARK11-pw'",
                     "SELECT * FROM users /* it's */ WHERE password = 'MARK11-pw'",
                     "SELECT * FROM users WHERE password = 'MARK11-pw' AND name = \"MARK11-b\"",
                     "SELECT * FROM users WHERE note = 'it''s' AND password = 'MARK11-pw'",
                     "SELECT * FROM users WHERE x's AND password = 'MARK11-pw' AND y's",
                     "SELECT * FROM users WHERE password = 'MARK11-pw"):
            self.assertNotIn("MARK11", _hide_quoted(text), text)
        self.assertEqual(_hide_quoted("SELECT * FROM t WHERE password = 'a' AND b = \"c\""),
                         "SELECT * FROM t WHERE password = '…' AND b = '…'")
        self.assertEqual(_hide_quoted("SELECT * FROM t WHERE state = 'draft'"), "SELECT * FROM t WHERE state = 'draft'")

    def test_dynamic_sql_text_keeps_its_shape(self):
        dyn = [e for e in self.effects("quotes") if e["kind"] == "sql_dynamic"]
        self.assertEqual([e["text"] for e in dyn], [
            "f'SELECT * FROM users WHERE password = '…' AND name = '…''",
            "f'SELECT * FROM users WHERE pin = '…' AND id = {request.form['id']}'",
            "f'SELECT * FROM {n} WHERE id = ?'"])
        plain = [e for e in self.effects("quotes") if e["kind"] == "sql"]
        self.assertTrue(plain)
        self.assertEqual({(tuple(e["reads"]), tuple(e["filters"])) for e in plain}, {(("users",), ())})
        self.assertNotIn("MARK", repr(plain))

    # ---- finding 11
    def test_messages_aborts_and_redirects_naming_a_secret(self):
        eff = sorted(self.effects("texts"), key=lambda e: e["line"])
        self.assertEqual([(e["how"], e["text"]) for e in eff if e["kind"] == "message"], [
            ("abort(403)", NOT_COPIED), ("abort(400)", NOT_COPIED), ("flash", NOT_COPIED), ("abort(403)", NOT_COPIED),
            # "pin ok" names a secret but holds no value-like word: it is what the user sees, so it stays
            ("flash", "pin ok"), ("flash", NOT_COPIED), ("flash", "Saved the draft")])
        self.assertEqual([e["path"] for e in eff if e["kind"] == "redirect"],
                         [f"/login?token={NOT_COPIED}&next={NOT_COPIED}", "/home"])
        outcomes = [e["outcome"] for e in eff if e["kind"] == "branch"]
        self.assertEqual(outcomes[0], f"stops with abort(403, '{NOT_COPIED}')")
        self.assertEqual(outcomes[1], f"stops with abort(400, description='{NOT_COPIED}')")
        self.assertEqual(outcomes[2], f'shows the message "{NOT_COPIED}"')
        self.assertEqual(outcomes[3], f"redirects to /login?token={NOT_COPIED}&next={NOT_COPIED}")

    # ---- finding 12
    def test_outside_calls_copy_no_secret_value(self):
        ext = [e["text"] for e in self.effects("out") if e["kind"] == "external"]
        self.assertEqual(ext, [
            f"requests.get('https://api.example.com/x', params={{'k': '{NOT_COPIED}'}})",
            f"requests.get('https://{NOT_COPIED}@example.com/data')",
            f"requests.post('https://hooks.slack.com/{NOT_COPIED}')",
            f"requests.post('{NOT_COPIED}', json={{'pin': '{NOT_COPIED}', 'lic': '{NOT_COPIED}'}})",
            "requests.get('https://example.org/status', timeout=5)"])

    # ---- finding 13
    def test_secret_word_matches_whole_identifier_words_only(self):
        for name in ("passphrase", "pass", "user_pass", "pw", "admin_pw", "pin", "ADMIN_PIN", "otp", "otp_code", "userPass",
                     "pinCode", "request.form['pin']", "password", "api_key"):
            self.assertTrue(SECRET_WORD.search(name), name)
        for name in ("passenger", "bypass", "spinner", "pinned", "compass", "passed", "author", "status", "pwned", "opinion",
                     "laptop", "shipping", "Pinned"):
            self.assertFalse(SECRET_WORD.search(name), name)
        self.assertEqual(self.py.consts["app.py"]["ADMIN_PIN"]["expr"], f"'{NOT_COPIED}'")

    def test_template_condition_naming_a_secret_copies_no_literal(self):
        f = FileInfo(path="templates/s.html", lang="html", category="web", text=TEMPLATE)
        parsed = screens.parse_template(f, screens.Locales([]))
        cond = {t["text"]: t["conditions"] for t in parsed["terms"]}
        self.assertEqual(cond["Vault"], [f"session.password == '{NOT_COPIED}'"])
        self.assertEqual(cond["Queue"], ["user.role == 'editor'"])
        self.assertEqual(cond["Chief"], [f"user.role == 'chief' and request.args.get('token') == '{NOT_COPIED}'"])
        self.assertNotIn("MARK32", repr(cond["Odd"]))
        self.assertEqual(screens.classify_url("/s?token=MARK32-tok&page=2"),
                         {"kind": "path", "raw": f"/s?token={NOT_COPIED}&page={NOT_COPIED}", "path": "/s"})
        self.assertEqual(screens.classify_url("https://bob:MARK32-x@files.example.com/a"),
                         {"kind": "external", "raw": f"https://{NOT_COPIED}@files.example.com/a", "host": "files.example.com"})
        self.assertEqual(screens.classify_url("/terms#top"), {"kind": "path", "raw": "/terms#top", "path": "/terms"})
        self.assertEqual(screens.roles_in(cond["Chief"][0]), ["chief"])
        self.assertEqual(screens.roles_in(f"user.role == '{NOT_COPIED}'"), [])


if __name__ == "__main__":
    unittest.main()
