"""Regression tests for handoff247/handlers.py: secret values, inline role checks, SQL built at run time."""
from __future__ import annotations

import ast
import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from handoff247.cli import main  # noqa: E402
from handoff247.handlers import PyIndex, parse_sql  # noqa: E402
from handoff247.pipeline import analyze_project  # noqa: E402

APP = '''from flask import Flask, request, session, abort

app = Flask(__name__)


@app.route("/seed")
def seed():
    db.execute("INSERT INTO users (name, password) VALUES ('admin', 'SqlLiteralPw777')")
    db.execute("UPDATE users SET api_token = 'Tok123Value' WHERE id = ?", (1,))
    db.execute("SELECT * FROM users WHERE password = 'Pw9Filter'")
    db.execute("UPDATE orders SET status = 'refunded' WHERE id = ?", (1,))
    return "ok"


@app.route("/login", methods=["POST"])
def login():
    if request.form["password"] == "InlineComparePw999":
        return "ok"
    if row["status"] == "draft":
        return "draft"
    return "no"


@app.route("/ship", methods=["POST"])
def ship():
    t = "orders"
    db.execute(f"UPDATE {t} SET status = 'x', token = 'DynTok555' WHERE id = ?", (1,))
    db.execute(f"SELECT * FROM {t} WHERE id = ?", (1,))
    return "ok"


@app.route("/orders")
def orders():
    if session.get("role") != "manager":
        abort(403)
    return "orders"


@app.route("/refund")
def refund():
    if session.get("role") not in ("manager", "support"):
        abort(403)
    return "refund"


@app.route("/helper")
def helper():
    if not user_ok():
        abort(403)
    return "helper"


@app.route("/nested")
def nested():
    if request.args.get("x"):
        if session.get("role") != "manager":
            abort(403)
    if session.get("role") == "guest":
        abort(403)
    return "nested"
'''

SECRETS = ("SqlLiteralPw777", "Tok123Value", "Pw9Filter", "InlineComparePw999", "DynTok555")

HOOKS = '''import requests
from flask import Flask, render_template, send_file
from flask.views import MethodView

app = Flask(__name__)
API_KEY = "ConstKey4242"
PAGE = "plain.html"


@app.route("/notify", methods=["POST"])
def notify():
    requests.post(url, headers={"Authorization": "Bearer abc123tok"}, data={"password": "hunter2pw"})
    requests.get("https://example.org/status", timeout=5)
    worker.enqueue(send, token="QueueTok88")
    return render_template(pick(password="RenderPw31"))


@app.route("/export")
def export():
    return send_file(build(secret="FileTok77"))


class ListView(MethodView):
    def get(self):
        return render_template("list.html")

    def post(self):
        db.execute("INSERT INTO items (name) VALUES (?)", (name,))
        return "ok"


class OtherView(MethodView):
    def get(self):
        return render_template("other.html")


app.add_url_rule("/items", view_func=ListView.as_view("items"))
app.add_url_rule("/other", view_func=OtherView.as_view("other"))
'''

CALL_SECRETS = ("abc123tok", "hunter2pw", "QueueTok88", "RenderPw31", "FileTok77", "ConstKey4242")


class HandlerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        src = cls.tmp / "app"
        src.mkdir()
        (src / "app.py").write_text(APP, encoding="utf-8")
        (src / "hooks.py").write_text(HOOKS, encoding="utf-8")
        cls.project = analyze_project(src, "Lab")
        cls.out = cls.tmp / "out"
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            cls.code = main(["build", str(src), "--out", str(cls.out)])
        cls.features = {f["id"]: f for f in cls.project.links["journeys"]["features"]}
        cls.py = PyIndex(cls.project)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def feature(self, path: str) -> dict:
        return next(f for fid, f in self.features.items() if fid.endswith(" " + path))

    def effects(self, name: str) -> list[dict]:
        return self.py.effects("app.py", self.py.funcs["app.py"][name])

    # ---- secret values (principle 5)
    def test_secret_literals_are_not_copied_into_the_pack(self):
        self.assertFalse(self.code)
        self.assertTrue((self.out / "USERS.md").is_file())
        for path in sorted(p for p in self.out.rglob("*") if p.is_file()):
            text = path.read_text(encoding="utf-8", errors="replace")
            for secret in SECRETS:
                self.assertFalse(secret in text, f"{secret} copied into {path.name}")

    def test_sql_on_a_secret_column_keeps_the_table_but_not_the_value(self):
        ins = parse_sql("INSERT INTO users (name, password) VALUES ('admin', 'SqlLiteralPw777')")
        self.assertEqual(ins["writes"], ["users"])
        self.assertEqual(ins["sets"], [{"table": "users", "column": "name", "value": "admin"}])
        self.assertNotIn("SqlLiteralPw777", ins["text"])
        upd = parse_sql("UPDATE users SET api_token = ? WHERE id = ?", [("lit", "Tok123Value"), None])
        self.assertEqual((upd["writes"], upd["sets"]), (["users"], []))
        sel = parse_sql("SELECT * FROM users WHERE password = 'Pw9Filter'")
        self.assertEqual((sel["reads"], sel["filters"]), (["users"], []))
        self.assertNotIn("Pw9Filter", sel["text"])

    def test_state_values_of_other_columns_are_unchanged(self):
        upd = parse_sql("UPDATE orders SET status = 'refunded' WHERE author = 'ann'")
        self.assertEqual(upd["sets"], [{"table": "orders", "column": "status", "value": "refunded"}])
        self.assertEqual(upd["filters"], [{"table": "orders", "column": "author", "value": "ann"}])
        self.assertEqual(upd["text"], "UPDATE orders SET status = 'refunded' WHERE author = 'ann'")
        made = parse_sql("CREATE TABLE notes (id INTEGER PRIMARY KEY, state TEXT DEFAULT 'draft')")
        self.assertIn("'draft'", made["text"])
        sets = [s for q in self.feature("/seed")["sql"] for s in q["sets"]]
        self.assertIn({"table": "orders", "column": "status", "value": "refunded"}, sets)
        self.assertIn({"table": "users", "column": "name", "value": "admin"}, sets)

    def test_condition_on_a_secret_keeps_the_location_but_not_the_literal(self):
        before = ast.dump(self.py.trees["app.py"])
        first = [e for e in self.effects("login") if e["kind"] == "branch"]
        again = [e for e in self.effects("login") if e["kind"] == "branch"]
        self.assertEqual(first, again)
        self.assertEqual(before, ast.dump(self.py.trees["app.py"]))            # the indexed tree is not changed
        self.assertEqual(first[0]["test"], "request.form['password'] == '[value not copied]'")
        self.assertEqual(first[0]["line"], APP.split("\n").index('    if request.form["password"] == "InlineComparePw999":') + 1)
        self.assertEqual(first[1]["test"], "row['status'] == 'draft'")
        self.assertNotIn("InlineComparePw999", repr(self.effects("login")))

    def test_call_text_naming_a_secret_keeps_its_shape_but_no_literal(self):
        import json
        fn = self.py.funcs["hooks.py"]
        got = {name: self.py.effects("hooks.py", fn[name]) for name in ("notify", "export")}
        dumped = json.dumps([got, self.py.access("hooks.py", fn["notify"]), self.py.consts["hooks.py"]], default=str)
        for secret in CALL_SECRETS:
            self.assertNotIn(secret, dumped)
        line = HOOKS.split("\n").index('    requests.post(url, headers={"Authorization": "Bearer abc123tok"}, '
                                       'data={"password": "hunter2pw"})') + 1
        ext = [e for e in got["notify"] if e["kind"] == "external"]
        self.assertEqual([(e["what"], e["file"], e["line"]) for e in ext],
                         [("HTTP request", "hooks.py", line), ("HTTP request", "hooks.py", line + 1)])
        self.assertTrue(ext[0]["text"].startswith("requests.post(url, headers={'Authorization': '[value not copied]'}"))
        self.assertEqual(ext[1]["text"], "requests.get('https://example.org/status', timeout=5)")   # no secret word
        self.assertEqual([e["line"] for e in got["notify"] if e["kind"] == "background"], [line + 2])
        self.assertEqual([e["text"] for e in got["notify"] if e["kind"] == "render_dynamic"],
                         ["render_template(pick(password='[value not copied]'))"])
        self.assertEqual([e["op"] for e in got["export"] if e["kind"] == "file"], ["serve"])
        self.assertEqual(self.py.consts["hooks.py"]["PAGE"]["expr"], "'plain.html'")
        self.assertEqual(self.py.consts["hooks.py"]["API_KEY"]["line"], HOOKS.split("\n").index('API_KEY = "ConstKey4242"') + 1)

    # ---- class-based views
    def test_method_view_methods_are_followed_and_told_apart_by_line(self):
        lines = HOOKS.split("\n")
        gets = [i + 1 for i, text in enumerate(lines) if text == "    def get(self):"]
        post = lines.index("    def post(self):") + 1
        self.assertEqual(len(gets), 2)
        shown = []
        for line in gets:
            node = self.py.handler("hooks.py", "get", line)
            self.assertEqual(node.lineno, line)
            shown.append([e["template"] for e in self.py.effects("hooks.py", node) if e["kind"] == "render"])
        self.assertEqual(shown, [["list.html"], ["other.html"]])
        node = self.py.handler("hooks.py", "post", post)
        self.assertEqual([e["writes"] for e in self.py.effects("hooks.py", node) if e["kind"] == "sql"], [["items"]])

    # ---- SQL built at run time
    def test_dynamic_sql_carries_its_verb_and_no_table(self):
        dyn = [e for e in self.effects("ship") if e["kind"] == "sql_dynamic"]
        self.assertEqual([e["verb"] for e in dyn], ["UPDATE", "SELECT"])
        self.assertNotIn("DynTok555", repr(dyn))
        for q in [e for e in self.effects("ship") if e["kind"] == "sql"] + self.feature("/ship")["sql"]:
            self.assertEqual((q["reads"], q["writes"], q["sets"], q["filters"]), ([], [], [], []))   # no table is guessed

    # ---- role check written in the handler body
    def test_inline_role_check_names_the_user_type(self):
        self.assertEqual(self.feature("/orders")["roles"], ["manager"])
        self.assertEqual(self.feature("/refund")["roles"], ["manager", "support"])
        ev = self.feature("/orders")["access_evidence"][0]
        self.assertEqual(ev["text"], "if session.get('role') != 'manager': abort(403)")
        self.assertEqual((ev["file"], ev["line"]), ("app.py", APP.split("\n").index('    if session.get("role") != "manager":') + 1))

    def test_other_inline_checks_do_not_name_a_user_type(self):
        for name in ("helper", "nested"):
            acc = self.py.access("app.py", self.py.funcs["app.py"][name])
            self.assertEqual((acc["roles"], acc["evidence"]), ([], []), name)
        acc = self.py.access("app.py", self.py.funcs["app.py"]["helper"])
        self.assertEqual([(c["file"], c["text"]) for c in acc["inline_checks"]], [("app.py", "if not user_ok(): abort(403)")])
        acc = self.py.access("app.py", self.py.funcs["app.py"]["nested"])
        # The check nested under `if request.args.get("x"):` is listed too (it used to be left out, and a
        # route whose only refusal was nested was then presented as open to anyone). It still names no user type.
        self.assertEqual([c["text"] for c in acc["inline_checks"]], ["if session.get('role') != 'manager': abort(403)",
                                                                     "if session.get('role') == 'guest': abort(403)"])
        self.assertEqual(self.feature("/helper")["roles"], [])
        self.assertEqual(self.feature("/nested")["roles"], [])


CHECKS = '''from flask import Flask, request, session, abort, g, render_template
from flask_login import current_user

app = Flask(__name__)


@app.route("/panel", methods=["GET", "POST"])
def panel():
    if request.method == "GET":
        return render_template("a.html")
    if session.get("role") != "admin":
        abort(403)
    return "saved"


@app.route("/promote/<uid>", methods=["POST"])
def promote(uid):
    target = load(uid)
    if target.role != "editor":
        abort(403)
    return "ok"


@app.route("/called")
def called():
    if find_user().role != "editor":
        abort(403)
    return "called"


@app.route("/desk")
def desk():
    """The desk."""
    def inner():
        return 1
    if current_user.role != "editor":
        abort(403)
    return "desk"


@app.route("/gdesk")
def gdesk():
    if g.user.role not in ("editor", "chief"):
        abort(403)
    return "gdesk"


@app.route("/two")
def two():
    if not session.get("uid"):
        abort(401)
    if session.get("role") != "chief":
        abort(403)
    return "two"


@app.route("/either")
def either():
    if request.args.get("preview"):
        abort(403)
    else:
        return "preview"
    if session.get("role") != "chief":
        abort(403)
    return "either"


@app.route("/enter", methods=["POST"])
def enter():
    if check_password(request.form["pw"], "CallArgPw111"):
        return "in"
    if request.headers.get("X-Api-Key", "DefaultKey222") == "x":
        return "key"
    if not token.startswith("sk-live-Start555"):
        raise ValueError("token TokRaise666 refused")
    if request.headers.get("Authorization") != "Bearer HeaderTok777":
        abort(401)
    if row["status"] == "draft":
        raise ValueError("still a draft")
    return "no"


@app.route("/mark", methods=["POST"])
def mark():
    column = request.form["column"]
    db.execute(f"UPDATE notes SET {column} = 1 WHERE id = ?", (1,))
    db.execute(f"SELECT * FROM users WHERE id = {uid}")
    return "ok"
'''

CHECK_SECRETS = ("CallArgPw111", "DefaultKey222", "sk-live-Start555", "TokRaise666", "HeaderTok777")


class ReviewedSeamTests(unittest.TestCase):
    """Problems reviewers reproduced in the first two rounds of fixes; every one goes through a real pack build."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        src = cls.tmp / "app"
        src.mkdir()
        (src / "app.py").write_text(CHECKS, encoding="utf-8")
        cls.project = analyze_project(src, "Lab")
        cls.out = cls.tmp / "out"
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            cls.code = main(["build", str(src), "--out", str(cls.out)])
        cls.features = {f["id"]: f for f in cls.project.links["journeys"]["features"]}
        cls.py = PyIndex(cls.project)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def feature(self, path: str) -> dict:
        return next(f for fid, f in self.features.items() if fid.endswith(" " + path))

    def access(self, name: str) -> dict:
        return self.py.access("app.py", self.py.funcs["app.py"][name])

    def effects(self, name: str) -> list[dict]:
        return self.py.effects("app.py", self.py.funcs["app.py"][name])

    def line(self, text: str) -> int:
        return CHECKS.split("\n").index(text) + 1

    # ---- a role check after a statement that can leave the handler
    def test_role_check_after_an_early_return_names_no_user_type(self):
        acc = self.access("panel")
        self.assertEqual((acc["roles"], acc["evidence"]), ([], []))
        self.assertEqual([(c["file"], c["line"], c["text"], c["inline"]) for c in acc["inline_checks"]],
                         [("app.py", self.line('    if session.get("role") != "admin":'),
                           "if session.get('role') != 'admin': abort(403)", True)])
        feat = self.feature("/panel")
        self.assertEqual(feat["roles"], [])
        self.assertEqual([c["line"] for c in feat["inline_checks"]], [self.line('    if session.get("role") != "admin":')])
        acc = self.access("either")                             # the else of an earlier check returns
        self.assertEqual((acc["roles"], len(acc["inline_checks"])), ([], 2))

    def test_role_check_after_statements_that_cannot_leave_still_names_the_user_type(self):
        self.assertEqual(self.access("desk")["roles"], ["editor"])           # docstring and nested function before it
        acc = self.access("two")                                             # another 401/403 check before it
        self.assertEqual(acc["roles"], ["chief"])
        self.assertEqual([c["text"] for c in acc["inline_checks"]], ["if not session.get('uid'): abort(401)"])
        self.assertEqual(self.feature("/two")["roles"], ["chief"])

    # ---- .role of something that is not the signed-in user
    def test_role_of_another_object_names_no_user_type(self):
        for name, text in (("promote", "if target.role != 'editor': abort(403)"),
                           ("called", "if find_user().role != 'editor': abort(403)")):
            acc = self.access(name)
            self.assertEqual((acc["roles"], acc["evidence"]), ([], []), name)
            self.assertEqual([c["text"] for c in acc["inline_checks"]], [text])
        self.assertEqual(self.feature("/promote/<uid>")["roles"], [])
        self.assertEqual(len(self.feature("/promote/<uid>")["inline_checks"]), 1)

    def test_role_of_the_signed_in_user_still_names_the_user_type(self):
        self.assertEqual(self.feature("/desk")["roles"], ["editor"])
        self.assertEqual(self.feature("/gdesk")["roles"], ["editor", "chief"])

    # ---- secret values in conditions and raised errors (principle 5)
    def test_secret_literals_in_conditions_and_raises_are_not_copied_into_the_pack(self):
        self.assertFalse(self.code)
        self.assertTrue((self.out / "USERS.md").is_file())
        for path in sorted(p for p in self.out.rglob("*") if p.is_file()):
            text = path.read_text(encoding="utf-8", errors="replace")
            for secret in CHECK_SECRETS:
                self.assertFalse(secret in text, f"{secret} copied into {path.name}")

    def test_condition_naming_a_secret_keeps_lookup_keys_only(self):
        before = ast.dump(self.py.trees["app.py"])
        got = [e for e in self.effects("enter") if e["kind"] == "branch"]
        self.assertEqual(before, ast.dump(self.py.trees["app.py"]))            # the indexed tree is not changed
        self.assertEqual([e["test"] for e in got], [
            "check_password(request.form['pw'], '[value not copied]')",
            "request.headers.get('X-Api-Key', '[value not copied]') == '[value not copied]'",
            "not token.startswith('[value not copied]')",
            "request.headers.get('Authorization') != '[value not copied]'",
            "row['status'] == 'draft'"])
        self.assertEqual(got[2]["outcome"], "raises ValueError('[value not copied]')")
        self.assertEqual(got[4]["outcome"], "raises ValueError('still a draft')")      # no secret word: untouched
        self.assertEqual(got[0]["line"], self.line('    if check_password(request.form["pw"], "CallArgPw111"):'))
        dumped = repr([self.effects("enter"), self.access("enter")])
        for secret in CHECK_SECRETS:
            self.assertNotIn(secret, dumped)

    # ---- a statement that was not read is not listed as read
    def test_constant_head_of_dynamic_sql_is_listed_only_with_a_table(self):
        eff = self.effects("mark")
        self.assertEqual([e["verb"] for e in eff if e["kind"] == "sql_dynamic"], ["UPDATE", "SELECT"])
        plain = [e for e in eff if e["kind"] == "sql"]
        self.assertEqual([(e["verb"], e["reads"], e["writes"]) for e in plain], [("SELECT", ["users"], [])])
        feat = self.feature("/mark")
        self.assertEqual([(q["verb"], q["reads"], q["writes"]) for q in feat["sql"]], [("SELECT", ["users"], [])])
        self.assertEqual([d["verb"] for d in feat["dynamic"]], ["UPDATE", "SELECT"])


if __name__ == "__main__":
    unittest.main()
