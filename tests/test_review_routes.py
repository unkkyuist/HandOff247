"""Routes on Flask blueprints and FastAPI routers: distinct features, endpoint lookup, URL prefixes.

Run: python -m unittest discover -s tests
"""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff247.pipeline import analyze_project  # noqa: E402


def analyse(files: dict[str, str], name: str = "RoutesApp"):
    """The analysed project for a small synthetic tree; the caller removes ``.tmp_dir``."""
    tmp = Path(tempfile.mkdtemp())
    root = tmp / "app"
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    project = analyze_project(root, name)
    project.tmp_dir = tmp
    return project


class ProjectCase(unittest.TestCase):
    FILES: dict[str, str] = {}

    @classmethod
    def setUpClass(cls):
        cls.project = analyse(cls.FILES)
        cls.j = cls.project.links["journeys"]
        cls.features = {f["id"]: f for f in cls.j["features"]}
        cls.ids = [f["id"] for f in cls.j["features"]]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.project.tmp_dir, ignore_errors=True)

    def prefix_gaps(self, fid: str) -> list[str]:
        return [g["what"] for g in self.j["gaps"] if g["what"].startswith(fid + ": ") and "may start with a prefix" in g["what"]]

    def term(self, text: str) -> dict:
        return next(t for t in self.j["terms"] if t["text"] == text)


# ------------------------------------------------------------------ finding 1: same path on two blueprints

SHOP = '''from flask import Blueprint, redirect, render_template, url_for
shop = Blueprint("shop", __name__, url_prefix="/shop")


@shop.route("/")
def index():
    return render_template("shop.html")


@shop.route("/list")
def items():
    return render_template("shop.html")


@shop.route("/again")
def again():
    return redirect(url_for("shop.items"))


@shop.route("/near")
def near():
    return redirect(url_for(".items"))


@shop.route("/lost")
def lost():
    return redirect(url_for("items"))
'''

ADMIN = '''from flask import Blueprint, render_template, session, abort, request
admin = Blueprint("admin", __name__, url_prefix="/admin")
db = None


@admin.route("/")
def index():
    if session.get("role") != "admin":
        abort(403)
    return render_template("admin.html")


@admin.route("/list", methods=["GET"])
def items():
    if session.get("role") != "admin":
        abort(403)
    db.execute("DELETE FROM orders WHERE id = ?", (request.args["id"],))
    return render_template("admin.html")
'''

APP = '''from flask import Flask
from shop import shop
from admin import admin
app = Flask(__name__)
app.register_blueprint(shop, url_prefix="/shop")
app.register_blueprint(admin, url_prefix="/admin")
'''

SHOP_HTML = ('<html><title>Shop</title><body><a href="{{ url_for(\'shop.items\') }}">Browse</a> '
             '<a href="{{ url_for(\'items\') }}">Somewhere</a> <a href="{{ url_for(\'shop.again\') }}">Again</a></body></html>\n')
ADMIN_HTML = '<html><title>Admin</title><body><a href="{{ url_for(\'admin.items\') }}">Delete orders</a></body></html>\n'


class SamePathOnTwoBlueprintsTests(ProjectCase):
    FILES = {"shop.py": SHOP, "admin.py": ADMIN, "app.py": APP,
             "templates/shop.html": SHOP_HTML, "templates/admin.html": ADMIN_HTML}

    def test_every_route_is_a_feature_of_its_own(self):
        self.assertEqual(len(self.ids), len(set(self.ids)), self.ids)
        for fid in ("GET / (shop.py)", "GET /list (shop.py)", "GET / (admin.py)", "GET /list (admin.py)"):
            self.assertIn(fid, self.ids)
        self.assertNotIn("GET /list", self.ids)
        self.assertNotIn("GET /", self.ids)

    def test_the_path_is_kept_as_declared(self):
        self.assertEqual(self.features["GET /list (shop.py)"]["path"], "/list")
        self.assertEqual(self.features["GET /list (admin.py)"]["path"], "/list")
        self.assertEqual(len(self.prefix_gaps("GET /list (shop.py)")), 1)
        self.assertEqual(len(self.prefix_gaps("GET /list (admin.py)")), 1)

    def test_each_feature_describes_its_own_handler(self):
        shop, admin = self.features["GET /list (shop.py)"], self.features["GET /list (admin.py)"]
        self.assertEqual((shop["file"], shop["handler"]), ("shop.py", "items"))
        self.assertEqual((admin["file"], admin["handler"]), ("admin.py", "items"))
        self.assertEqual(shop["sql"], [])
        self.assertEqual(shop["branches"], [])
        self.assertEqual([q["verb"] for q in admin["sql"]], ["DELETE"])
        self.assertIn("abort(403)", admin["branches"][0]["outcome"])

    def test_each_route_of_the_project_carries_the_id_of_its_feature(self):
        routes = self.project.links["routes"]
        self.assertEqual(sorted(r["id"] for r in routes), sorted(self.ids))
        for r in routes:
            self.assertEqual((self.features[r["id"]]["file"], self.features[r["id"]]["line"]), (r["file"], r["line"]))

    def test_an_id_that_is_unique_is_not_qualified(self):
        self.assertIn("GET /again", self.ids)

    def test_a_blueprint_endpoint_leads_to_the_route_of_that_blueprint(self):
        self.assertEqual(self.term("Browse")["leads_to"], ["GET /list (shop.py)"])
        self.assertEqual(self.term("Delete orders")["leads_to"], ["GET /list (admin.py)"])
        self.assertEqual(self.term("Again")["leads_to"], ["GET /again"])

    def test_a_bare_handler_name_that_fits_two_functions_leads_nowhere(self):
        term = self.term("Somewhere")
        self.assertEqual(term["leads_to"], [])
        self.assertTrue(term.get("unmatched"))

    def test_redirects_resolve_the_same_way(self):
        def to(fid: str) -> list[str]:
            return self.features[fid]["redirects"][0]["to"]
        self.assertEqual(to("GET /again"), ["GET /list (shop.py)"])
        self.assertEqual(to("GET /near"), ["GET /list (shop.py)"])      # ".items": the blueprint of the handler
        self.assertEqual(to("GET /lost"), [])

    def test_screens_are_shown_by_their_own_routes(self):
        screens = {s["id"]: s for s in self.j["screens"]}
        self.assertEqual(sorted(screens["templates/shop.html"]["routes"]), ["GET / (shop.py)", "GET /list (shop.py)"])
        self.assertEqual(sorted(screens["templates/admin.html"]["routes"]), ["GET / (admin.py)", "GET /list (admin.py)"])

    def test_every_reference_names_an_existing_feature(self):
        for s in self.j["screens"]:
            for fid in s["routes"]:
                self.assertIn(fid, self.features)
        for u in self.j["user_types"]:
            for fid in u["features"]:
                self.assertIn(fid, self.features)


TWO_IN_ONE = '''from flask import Blueprint, Flask
a = Blueprint("alpha", __name__)
b = Blueprint("beta", __name__)


@a.route("/list")
def a_list():
    return "a"


@b.route("/list")
def b_list():
    return "b"


@a.route("/list")
def a_list_again():
    return "a"
'''


class SamePathOnTwoBlueprintsOfOneFileTests(ProjectCase):
    FILES = {"views.py": TWO_IN_ONE}

    def test_the_blueprint_tells_them_apart(self):
        self.assertEqual(self.ids, ["GET /list (views.py, a)", "GET /list (views.py, b)"])
        self.assertEqual(self.features["GET /list (views.py, a)"]["handler"], "a_list")


# ------------------------------------------------------------------ finding 3: keyword and computed registrations

KEYWORD_ROUTER = '''from fastapi import FastAPI, APIRouter
app = FastAPI()
r10 = APIRouter()
app.include_router(router=r10, prefix="/dix")


@r10.get("/k")
def k():
    return {}
'''

KEYWORD_BLUEPRINT = '''from flask import Flask, Blueprint
wb = Blueprint("wb", __name__)
app = Flask(__name__)
app.register_blueprint(blueprint=wb, url_prefix="/web")


@wb.route("/w")
def w():
    return "w"
'''

COMPUTED = '''from flask import Flask, Blueprint
bp2 = Blueprint("bp2", __name__)


def create_app(prefix):
    app = Flask(__name__)
    app.register_blueprint(bp2, url_prefix=prefix)
    return app


@bp2.route("/c")
def c():
    return "c"
'''

COMPUTED_KEYWORD = '''from fastapi import FastAPI, APIRouter
app = FastAPI()
rc = APIRouter()
app.include_router(router=rc, prefix=PREFIX)


@rc.get("/ck")
def ck():
    return {}
'''

MIXED_ROUTER = '''from fastapi import FastAPI, APIRouter
app = FastAPI()
rm = APIRouter()
app.include_router(rm, prefix="/ten")
app.include_router(router=rm, prefix="/dix")


@rm.get("/m")
def m():
    return {}
'''

MIXED_BLUEPRINT = '''from flask import Flask, Blueprint
app = Flask(__name__)
bp7 = Blueprint("bp7", __name__)
app.register_blueprint(bp7, url_prefix="/seven")
app.register_blueprint(blueprint=bp7, url_prefix="/seven-b")


@bp7.route("/g")
def g():
    return "g"
'''

THROUGH_ANOTHER_NAME = '''from flask import Flask, Blueprint
app = Flask(__name__)
bp9 = Blueprint("bp9", __name__)
app.register_blueprint(bp9, url_prefix="/nine")
for b in [bp9]:
    app.register_blueprint(b, url_prefix="/other")


@bp9.route("/j")
def j():
    return "j"
'''


class RegistrationFormsTests(ProjectCase):
    FILES = {"kw_router.py": KEYWORD_ROUTER, "kw_blueprint.py": KEYWORD_BLUEPRINT, "computed.py": COMPUTED,
             "computed_kw.py": COMPUTED_KEYWORD, "mixed_router.py": MIXED_ROUTER, "mixed_blueprint.py": MIXED_BLUEPRINT,
             "alias.py": THROUGH_ANOTHER_NAME}

    def test_a_keyword_registration_is_read_like_a_positional_one(self):
        for fid in ("GET /dix/k", "GET /web/w"):
            self.assertIn(fid, self.ids)
            self.assertEqual(self.prefix_gaps(fid), [], fid)

    def test_a_computed_prefix_keeps_the_declared_path_and_says_so(self):
        for fid, kind in (("GET /c", "blueprint bp2"), ("GET /ck", "router rc")):
            self.assertIn(fid, self.ids)
            gaps = self.prefix_gaps(fid)
            self.assertEqual(len(gaps), 1, self.j["gaps"])
            self.assertIn(kind, gaps[0])
            self.assertIn("not certain", gaps[0])
            self.assertNotIn("was not found", gaps[0])

    def test_two_registrations_with_different_prefixes_state_neither(self):
        for fid in ("GET /m", "GET /g", "GET /j"):
            self.assertIn(fid, self.ids)
            gaps = self.prefix_gaps(fid)
            self.assertEqual(len(gaps), 1, self.j["gaps"])
            self.assertIn("not certain", gaps[0])
        for wrong in ("GET /ten/m", "GET /dix/m", "GET /seven/g", "GET /seven-b/g", "GET /nine/j", "GET /other/j"):
            self.assertNotIn(wrong, self.ids)


# ------------------------------------------------------------------ finding 4: annotated and imported blueprints

ANNOTATED = '''from flask import Flask, Blueprint
bp3: Blueprint = Blueprint("bp3", __name__, url_prefix="/three")
app = Flask(__name__)
app.register_blueprint(bp3)


@bp3.route("/d")
def d():
    return "d"
'''

ANNOTATED_UNREGISTERED = '''from fastapi import APIRouter
r4: APIRouter = APIRouter(prefix="/four")


@r4.get("/q")
def q():
    return {}
'''

IMPORTED = '''from flask import render_template
from annotated import bp3 as bp


@bp.route("/e")
def e():
    return "e"


@bp.route("/e2")
def e2():
    return "e"
'''

OWN_APP = '''from flask import Flask
app = Flask(__name__)


@app.route("/home")
def home():
    return "home"
'''


class AnnotatedAndImportedTests(ProjectCase):
    FILES = {"annotated.py": ANNOTATED, "annotated_router.py": ANNOTATED_UNREGISTERED, "imported.py": IMPORTED,
             "own_app.py": OWN_APP}

    def test_an_annotated_assignment_is_a_blueprint_too(self):
        self.assertIn("GET /three/d", self.ids)
        self.assertEqual(self.prefix_gaps("GET /three/d"), [])
        gaps = self.prefix_gaps("GET /q")
        self.assertEqual(len(gaps), 1, self.j["gaps"])
        self.assertIn("router r4", gaps[0])
        self.assertIn("the constructor gives prefix '/four'", gaps[0])

    def test_routes_on_an_imported_name_are_disclosed_once_for_the_file(self):
        self.assertIn("GET /e", self.ids)
        self.assertIn("GET /e2", self.ids)
        gaps = [g for g in self.j["gaps"] if "which is imported into this file" in g["what"]]
        self.assertEqual(len(gaps), 1, self.j["gaps"])
        self.assertTrue(gaps[0]["what"].startswith("GET /e and 1 other route(s) in imported.py: declared on bp,"), gaps[0])
        self.assertIn("may start with a prefix", gaps[0]["what"])
        self.assertEqual((gaps[0]["file"], gaps[0]["line"]), ("imported.py", self.features["GET /e"]["line"]))

    def test_a_route_on_an_application_made_in_the_file_is_not_a_gap(self):
        self.assertEqual(self.prefix_gaps("GET /home"), [])


if __name__ == "__main__":
    unittest.main()
