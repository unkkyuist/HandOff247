"""Regression tests for the Mermaid diagrams (mermaid.py)."""
from __future__ import annotations

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff247.mermaid import users_map  # noqa: E402
from handoff247.pipeline import analyze_project  # noqa: E402

NEWSROOM = ROOT / "tests" / "fixtures" / "newsroom"

MEMBER_APP = '''from flask import Flask, abort, render_template

app = Flask(__name__)


def load(uid):
    return None


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/member/<int:uid>")
def member(uid):
    target = load(uid)
    if target.role != "editor":
        abort(403)
    return render_template("member.html", target=target)
'''

PAGE = '<html><head><title>{title}</title></head><body><h1>{title}</h1><a href="/">Home</a></body></html>\n'

MEMBER_ROUTE = "GET /member/<int:uid>"


def subgraphs(text: str) -> dict[str, list[str]]:
    """Title of each subgraph of a rendered flowchart -> the lines inside it."""
    out: dict[str, list[str]] = {}
    title = None
    for line in text.splitlines():
        m = re.match(r'\s*subgraph \w+\["(.*)"\]$', line)
        if m:
            title = m.group(1)
            out[title] = []
        elif line.strip() == "end":
            title = None
        elif title is not None:
            out[title].append(line.strip())
    return out


def holding(groups: dict[str, list[str]], name: str) -> list[str]:
    """Titles of the subgraphs that hold the node of a template."""
    return [title for title, lines in groups.items() if any(name in line for line in lines)]


class UsersMapAccessNotDerivedTest(unittest.TestCase):
    """A screen whose only unguarded route stops on a condition is not drawn as seen by anyone."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        root = cls.tmp / "memberapp"
        (root / "templates").mkdir(parents=True)
        (root / "app.py").write_text(MEMBER_APP, encoding="utf-8")
        for name, title in (("home", "Home"), ("about", "About"), ("member", "Member")):
            (root / "templates" / f"{name}.html").write_text(PAGE.format(title=title), encoding="utf-8")
        cls.root = root

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def build(self, roles: list[str] | None = None, not_derived: list[str] | None = None) -> str:
        """The users diagram, with the contract key set directly on the member screen."""
        project = analyze_project(self.root, "Member")
        screens = {s["id"]: s for s in project.links["journeys"]["screens"]}
        member = screens["templates/member.html"]
        self.assertTrue(member["open"])                 # the model still lists the screen under anyone
        member["access_not_derived"] = [MEMBER_ROUTE] if not_derived is None else not_derived
        if roles:
            member["roles"] = roles
        return users_map(project).render()

    def test_the_screen_is_not_in_the_seen_by_anyone_subgraph(self):
        groups = subgraphs(self.build())
        self.assertEqual(holding(groups, "member.html"), ["user type not derived"])
        self.assertEqual(holding(groups, "home.html"), ["seen by anyone"])
        self.assertEqual(holding(groups, "about.html"), ["seen by anyone"])

    def test_a_named_role_that_also_sees_the_screen_is_still_named(self):
        groups = subgraphs(self.build(roles=["editor"]))
        self.assertEqual(holding(groups, "member.html"), ["seen by editor and a user type not derived"])
        self.assertNotIn("anyone", holding(groups, "member.html")[0])
        self.assertEqual(holding(groups, "home.html"), ["seen by anyone"])

    def test_an_empty_list_leaves_the_screen_under_anyone(self):
        groups = subgraphs(self.build(not_derived=[]))
        self.assertEqual(holding(groups, "member.html"), ["seen by anyone"])
        self.assertNotIn("user type not derived", groups)

    def test_the_diagram_stays_valid(self):
        text = self.build()
        ids = re.findall(r"(?m)^\s*subgraph (\w+)\[", text)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(text.count("subgraph "), sum(1 for line in text.splitlines() if line.strip() == "end"))
        nodes = re.findall(r'(?m)^\s*(n\d+)\["', text)
        self.assertEqual(len(nodes), len(set(nodes)))
        self.assertEqual(sum("member.html" in line for line in text.splitlines()), 1)     # drawn once, not dropped


class UsersMapNewsroomTest(unittest.TestCase):
    """No feature of the newsroom fixture has such a condition, so its diagram has no such subgraph."""

    def test_no_subgraph_for_underived_user_types(self):
        text = users_map(analyze_project(NEWSROOM, "Newsroom")).render()
        self.assertIn("seen by anyone", text)
        self.assertNotIn("not derived", text)


if __name__ == "__main__":
    unittest.main()
