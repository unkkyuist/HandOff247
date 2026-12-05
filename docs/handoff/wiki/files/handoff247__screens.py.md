---
generator: HandOff247
id: "file:handoff247/screens.py"
type: File
source: "handoff247/screens.py"
---

# `handoff247/screens.py`

> Reads templates and HTML pages as text: the visible terms (links, buttons, field labels, headings), the link target or form each belongs to, the `{% if %}` conditions around it, the layout it extends, and the files it r…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** code
- **Lines:** 484
- **Source:** [handoff247/screens.py](../../../../handoff247/screens.py)

**Notes from the previous owner**

> Reads templates and HTML pages as text: the visible terms (links, buttons, field labels, headings), the link target or form each belongs to, the `{% if %}` conditions around it, the layout it extends, and the files it references. `Locales` resolves translation keys through JSON locale files and keeps the text of every language, so a term is found by the word a user reads. `roles_in` only reports a role for a positive test (`==`, `in`, `has_role`); a negated test names a role without saying who passes, so it yields nothing. Jinja, Django, Twig, Nunjucks and Handlebars conditions are read; EJS, ERB and Razor are not.

**defines** →

- `Locales` · [handoff247/screens.py:124](../../../../handoff247/screens.py#L124)

**imports** →

- [`handoff247/handlers.py`](handoff247__handlers.py.md) · [handoff247/screens.py:20](../../../../handoff247/screens.py#L20)
- [`handoff247/model.py`](handoff247__model.py.md) · [handoff247/screens.py:21](../../../../handoff247/screens.py#L21)

**is part of** ←

- [`handoff247`](../areas/handoff247.md)

**is imported by** ←

- [`handoff247/journeys.py`](handoff247__journeys.py.md) · [handoff247/journeys.py:25](../../../../handoff247/journeys.py#L25)
- [`tests/test_handoff.py`](tests__test_handoff.py.md) · [tests/test_handoff.py:872](../../../../tests/test_handoff.py#L872)

**is referred to by** ←

- [`tests/test_screens.py`](tests__test_screens.py.md) · [tests/test_screens.py:1](../../../../tests/test_screens.py#L1)

## Comment in the file

What a person sees: screens (templates and HTML pages) and the words on them. *(module docstring)*

## Defined here

- `is_template` — function, [line 59](../../../../handoff247/screens.py#L59)
- `safe_condition` — function, [line 67](../../../../handoff247/screens.py#L67) — A template condition as it is shown.
- `roles_in` — function, [line 96](../../../../handoff247/screens.py#L96) — Role names a template condition tests for with ==, ``in`` or a has-role call.
- `Locales` — class, [line 124](../../../../handoff247/screens.py#L124) — Translation resources: flat ``key -> text`` per language, with the line of each key.
- `Locales.lookup` — method, [line 166](../../../../handoff247/screens.py#L166) — English text first; the same key in other languages is kept as alternatives, so a term can be found by the word a user of another language reads.
- `classify_url` — function, [line 189](../../../../handoff247/screens.py#L189) — What a link, form action or src points at, as far as the text says.
- `parse_template` — function, [line 233](../../../../handoff247/screens.py#L233)
- `css_refs` — function, [line 459](../../../../handoff247/screens.py#L459) — url(…) references of a stylesheet, with their lines.
- `resolve_template` — function, [line 469](../../../../handoff247/screens.py#L469) — The project file a template name such as ``admin/list.html`` refers to: next to the file that names it, or the one file whose path ends with the name.
