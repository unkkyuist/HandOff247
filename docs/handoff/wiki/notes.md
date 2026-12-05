---
generator: HandOff247
---

# Notes from the previous owner

Written by a person in `HANDOFF.notes.md`; nothing on this page was derived from code. A question without an answer is a real gap: ask, do not guess.

## What the project is

HandOff247 reads a project folder and writes a handoff pack for the next person: diagrams, structure, extracted comments and a map of how the tools connect. It is static analysis only (it never imports or runs the target's code) and it is standard-library Python, so `python -m handoff247` works on any machine with Python 3.10+.
Status: v0.6.0. `python -m handoff247 <folder>` does everything in one step (notes file, pack, handover checklist), and a folder that holds several projects gets one pack per project plus an index. Since v0.4.0 every pack also holds the ontology (`ontology.json`), a graph of it in the viewer, and a wiki for AI assistants (`wiki/`, `llms.txt`). v0.6.0 adds the user-context view: who uses the analysed application (user types found from role checks), what each of them sees and can do, how work passes from one user type to the next, the words on the screens, and assets in context (USERS.md, the Users tab, `handoff247 trace`, seven more MCP tools; see `examples/newsroom`). v0.5.0 added optional file summaries written through the signed-in Codex CLI (`--summarize`) and an MCP server (`handoff247 mcp`) through which an AI agent reads the project and writes notes. The first real target was PlayBookOS (see examples/playbookos). C#, Python, JavaScript/TypeScript, PowerShell, shell and batch have analyzers; other languages are inventoried but not parsed. Output is English; a project's own comments and headings in another language get English versions from the notes file's `## Translations` table.

## Successor checklist

1. Run the tests: `python -m unittest discover -s tests`.
2. Regenerate the examples after any analyzer change (`examples/newsroom` too: `python -m handoff247 build tests/fixtures/newsroom --name Newsroom -o examples/newsroom --notes examples/newsroom.notes.md --date <date> --link-base https://github.com/unkkyuist/HandOff247/blob/main/tests/fixtures/newsroom/`): `python -m handoff247 build <PlayBookOS checkout> --name PlayBookOS -o examples/playbookos --notes examples/playbookos.notes.md --date <date>`. If an analyzer change surfaces new Korean comments or headings, `check --notes examples/playbookos.notes.md` reports them; add their rows to the Translations table there. Read the diff of the generated pages: a change there is a change in what successors will be told.
3. Regenerate this pack after committing and pushing, so its Handover page does not report your own work as uncommitted: `python -m handoff247 . --date <date>`.
4. Open `index.html` of a pack in a browser and check that every diagram renders (Mermaid errors show as red text in the page).

## Known issues and risks

- The rule that matters most: a wrong statement is worse than a missing one. When a pattern is ambiguous the analyzers leave it out; inferences (for example a wrapper passed in as a parameter) are labelled and drawn dashed. Keep it that way.
- Analysis is regex/lexer based for everything except Python (which uses `ast`). Code built from runtime strings, reflection or dependency-injection containers is not followed.
- MCP tool names from the C# SDK are derived from method names (snake_case, `Async` removed) and marked with * in the pack.
- Mermaid labels must go through `mermaid.esc`; `*`, `_` and backticks are escaped because Mermaid otherwise formats them as Markdown.

## Credentials and accounts

None. The tool needs no keys. The GitHub Action only uses the workflow's own checkout.

## Open work and next steps

- Left from the review before 1.0: a value under a name that does not say it is secret (`code`, `signature`, `serial`, `sid`) is still copied (`handlers.SECRET_WORD`; adding `code` would hide too much); two role checks in a row name the first role and record the second as an inline check; a route on a mounted sub-application (`app.mount("/sub", sub)`) is shown bare without a gap; FILES.md and CODEMAP.md print a template's title as its source characters; `Linker` does not escape `&` or `<` in a link label; the pages still word every recorded refusal as "stops with abort(401/403)" although `inline_checks[].text` holds the real form.
- The standard report (`report.py`) exists per project. A folder of projects gets one report per pack and no report across projects; `workspace.py` would be the place to add a summary of the per-project findings.
- The report's HTML form draws its diagrams with Mermaid from a CDN, as the viewer does. Everything else in it works offline; embedding rendered SVG would need a Mermaid renderer at build time, which the standard library does not have.
- A folder of projects has a graph and a wiki per project but no single graph across projects; `workspace.py` only writes an `llms.txt` that links them.
- Codex is the only engine for `--summarize` (`summarize.codex_call`). Another signed-in CLI (Claude Code's `claude -p`, for example) would be a second function with the same signature: prompt in, JSON text out.
- The MCP server is tested by driving it over stdio (`test_mcp_server`) and was tried once by hand with Codex. It speaks protocol versions up to 2025-11-25 and offers 14 tools plus the pages of the pack as resources (`handoff://page/<name>`); it offers no prompts.
- The user-context view follows Python handlers only (Flask-style routes, SQL written as strings). An ORM, Django URL patterns, and handlers in JavaScript or C# are not followed; their routes are listed with what sits on the route itself and reported under "Not verified". Controls of a single-page app that a script wires up are listed without a target. The next analyzers to write are an Express handler reader and an ORM model reader, each with an assertion per fact in `UserContextTests`.
- A Blueprint or APIRouter prefix is applied to a route only when the blueprint and its registration are in the same file (`analyzers/python.py`, `_blueprint_prefixes`). Otherwise the path stays as declared and the route fact keeps `blueprint` and `declared_prefix`. Resolving registrations across files (imports, application factories) is the next step for route URLs; it needs a project-level pass, because the analyzers see one file at a time.
- A vendored file (under `vendor/`, or a library bundle recognised by its licence banner in `inventory.py`) no longer contributes dispatch tables or reading-order entries. Its other facts (an MCP tool registration, a route, an environment read) are still linked as the project's own in `connect.link`.
- A condition in a handler that stops with `abort(401/403)` names a user type only in one plain shape (`handlers.py`, `PyIndex.access`). Everything else is carried as `inline_checks` on the feature and worded as *user type not derived*; reading helper functions such as `require_admin()` would be the next step there.
- Every `.html` file counts as a screen, including backup copies and the demo pages of a bundled tool. The path is printed with each screen, so nothing false is said, but the screen count is inflated on such projects. Dropping them by folder name would hide real pages, so it was left alone; a reported group ("pages no route or link reaches") would be the honest way to separate them.
- Go, Rust, Java and other languages are only inventoried. An analyzer for one of them is the natural next piece: copy the shape of `analyzers/python.py` and add an assertion per fact to the tests.
- The workspace index has no example in `examples/`; it is covered by `test_go_folder_of_projects` only.

## Deploy and release

There is no server and no package upload. A release is a push to `main` on GitHub; people run it from a clone or use the repository as a GitHub Action (`uses: unkkyuist/HandOff247@main`), so `main` is what users get. Bump the version in `handoff247/__init__.py` and `pyproject.toml` together. To roll back, revert the commit.

## Routine operations

Nothing runs on a schedule. CI runs on every push and pull request. The viewer loads marked, DOMPurify and Mermaid from jsDelivr at pinned versions (`render_html.py`); check now and then that those versions still load.

## Data and backups

The tool stores nothing. Its only state is the Git repository. Generated packs can always be rebuilt; a project's `HANDOFF.notes.md` cannot, so it belongs in that project's repository.

## People and contacts

Owner: the GitHub account `unkkyuist` (issues on the repository). There are no other maintainers and no known outside users yet.
