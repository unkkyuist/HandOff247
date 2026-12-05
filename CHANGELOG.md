# Changelog

## 1.0.0

- **The standard report.** `REPORT.md`, `report.html` and `report.json` are written into every pack, and
  `handoff247 report` writes them alone. Twelve numbered sections and two appendices are present for every project;
  open points of the handover checklist are findings with a fixed id, a priority and what to do. `report.html` is one
  self-contained interactive page (search, sort, filter, CSV export, folding sections, light and dark, print layout).
  `--fail-on high|medium|low` turns open findings into an exit code. The MCP server has a fourteenth tool,
  `handoff_report`, and serves `REPORT.md` as a page; the viewer has a *Report* tab.
- **Says less when it cannot know.** A secret-looking value is not copied from SQL, conditions, raised errors,
  messages, redirects or the text of outside calls. A role check inside a handler names a user type only in its
  plain form on the signed-in user; any other condition that stops with 401 or 403 is reported as *user type not
  derived* instead of *anyone*. A Blueprint or APIRouter prefix is applied only when it is certain; otherwise the
  declared path is kept and listed as not verified.
- **Routes.** `add_url_rule` and `MethodView` routes are read. Routes of different blueprints that declare the same
  path stay separate features.
- **Robustness.** `--out` equal to the project folder is refused; `--date` is validated; `trace` takes its options
  before or after the words. `handoff_write_note` cannot overwrite through a non-boolean `replace`, refuses heading
  injection and pasted credentials, and leaves the other lines of the notes file byte for byte as they were.
- **Stability.** From this version the commands and options, the file names of a pack, the MCP tools and form 1 of
  the report are kept; see the README.

## 0.6.0

The application from its users' side (`USERS.md`, `handoff247 trace`), and an MCP server that briefs an agent on the
whole project.

## 0.5.0

`--summarize` (file summaries by the signed-in Codex CLI, labelled as model-written) and the first MCP server.

## 0.4.0

The ontology (`ontology.json`), the Graph tab and the wiki for AI assistants (`wiki/`, `llms.txt`). MIT license.

## 0.3.0

One command for a folder: notes file, pack and handover checklist; a folder of projects gets one pack per project
and an index.

## 0.2.0, 0.1.0

The pack: diagrams, run modes, dispatch tables and their callers, file cards, the notes file.
