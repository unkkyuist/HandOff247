"""Regression tests for handoff247/screens.py: template tokenising and on-screen wording."""
from __future__ import annotations

import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from handoff247 import screens  # noqa: E402
from handoff247.model import FileInfo  # noqa: E402


def parse(text: str, path: str = "templates/page.html") -> dict:
    f = FileInfo(path=path, lang="html", category="web", text=text)
    return screens.parse_template(f, screens.Locales([]))


def terms(parsed: dict) -> list[tuple[str, str]]:
    return [(t["kind"], t["text"]) for t in parsed["terms"]]


class TokenTime(unittest.TestCase):
    """A minified or malformed template must not stall the build."""

    def test_unclosed_statement_and_expression_are_not_quadratic(self):
        for head in ("{% if ", "{{ a "):
            html = head + " " * 40000
            start = time.perf_counter()
            list(screens.TOKEN.finditer(html))
            self.assertLess(time.perf_counter() - start, 1.0, head)

    def test_whitespace_control_statements_still_parse(self):
        html = "{%- if x -%}{{ a }}{%-endif-%}{{- b -}}"
        found = [(m.group("stmt"), m.group("expr")) for m in screens.TOKEN.finditer(html)]
        stripped = [(s.strip() if s is not None else None, e.strip() if e is not None else None) for s, e in found]
        self.assertEqual(stripped, [("if x", None), (None, "a"), ("endif", None), (None, "b")])

    def test_condition_and_literal_survive_padding(self):
        parsed = parse("{%-   if user.role == 'editor'   -%}\n<a href=\"/queue\">{{-  \"Queue\"  -}}</a>\n{%-  endif  -%}\n"
                       "<a href=\"/home\">Home</a>")
        by_text = {t["text"]: t for t in parsed["terms"]}
        self.assertEqual(by_text["Queue"]["conditions"], ["user.role == 'editor'"])
        self.assertEqual(by_text["Home"]["conditions"], [])


class Entities(unittest.TestCase):
    """A term is the wording the application's user reads, so markup entities are decoded."""

    def test_literal_markup_text_is_decoded(self):
        parsed = parse("<h1>Terms &amp; Conditions</h1>\n<a href=\"/terms\">Q&amp;A &#8212; caf&eacute;</a>\n"
                       "<button>Save&nbsp;now</button>")
        self.assertEqual(parsed["title"], "Terms & Conditions")
        self.assertEqual(terms(parsed), [("heading", "Terms & Conditions"), ("link", "Q&A — café"),
                                         ("button", "Save now")])
        link = parsed["terms"][1]
        self.assertEqual(link["url"], {"kind": "path", "raw": "/terms", "path": "/terms"})

    def test_visible_attribute_values_are_decoded(self):
        parsed = parse("<form action=\"/s?a=1&amp;b=2\"><input name=\"q\" placeholder=\"A &amp; B\">"
                       "<input type=\"submit\" value=\"Save &amp; close\"></form>"
                       "<img src=\"/static/l.png\" alt=\"Logo &amp; mark\">")
        self.assertEqual(terms(parsed), [("field", "A & B"), ("button", "Save & close")])
        self.assertEqual(parsed["refs"][0]["alt"], "Logo & mark")
        self.assertEqual(parsed["forms"][0]["action_raw"], "/s?a=1&amp;b=2")     # addresses stay as written

    def test_string_literal_in_expression_stays_as_written(self):
        # the template engine escapes the value of an expression, so the user reads the entity text itself
        parsed = parse("<label>{{ \"x &amp; y\" }}</label><button>{{ _(\"Send &amp; close\") }}</button>")
        self.assertEqual(terms(parsed), [("field", "x &amp; y"), ("button", "Send &amp; close")])


if __name__ == "__main__":
    unittest.main()
