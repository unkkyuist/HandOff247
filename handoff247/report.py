"""The standard hand-over report: the same numbered sections for every project, in three forms.

``build`` turns the analysed project into one report model (``report.json``); ``to_markdown``
and ``to_html`` render that model and nothing else, so the three files always say the same.
A section is never left out: when nothing was found it says so, and a reader who knows the
form from one project finds the same place in the next.

The report adds no analysis of its own. Every row comes from the model the other pages are
written from, with the same file:line evidence, and a secret-looking value that the model
does not hold cannot appear here either. Defaults and values of settings are left out.
"""
from __future__ import annotations

import html
import json
from collections import Counter, defaultdict
from urllib.parse import quote

from . import __version__, leaving
from .connect import area_of
from .explore import CAVEAT, Explorer
from .labels import t
from .notes import TOPICS

SCHEMA = "handoff247.report/1"
MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js"
PRIORITIES = ("High", "Medium", "Low")
PRIORITY_MEANING = {
    "High": "Something would be lost or exposed once the previous owner's computer or account is gone.",
    "Medium": "The successor would have to work it out again from the code.",
    "Low": "Housekeeping; nothing is lost by leaving it.",
}
BASIS = {
    "observed": "Read from the project's files without running them; each row names the file and line.",
    "inferred": "Concluded from two observations that fit together; not verified.",
    "person": "Written by a person in the notes file; the report repeats it unchanged.",
    "model": "Written by a language model and labelled as such; never counted as a note.",
}
STATE_WORD = {"ok": "Ready", "todo": "To do", "na": "Not applicable"}
LANG_NAMES = {"csharp": "C#", "python": "Python", "javascript": "JavaScript", "typescript": "TypeScript",
              "powershell": "PowerShell", "shell": "Shell", "batch": "Batch", "markdown": "Markdown",
              "html": "HTML", "css": "CSS", "json": "JSON", "toml": "TOML", "yaml": "YAML", "msbuild": "MSBuild"}

# readiness key -> (finding id, priority, the problem in words, what to do)
CHECKS = {
    "readme": ("HO-01", "Medium", "The project has no README",
               "Add a README at the top level that says what the project is and how to start it."),
    "start": ("HO-02", "Medium", "How to start the program was not found in the files",
              "Write the start command into the notes file, or add a launch script."),
    "tests": ("HO-03", "Medium", "No tests were found",
              "Say in the notes how a change is checked before it is released."),
    "license": ("HO-04", "Low", "No license file", "Add a LICENSE file, or say in the notes who may use the code."),
    "git": ("HO-05", "High", "The folder is not in Git, or the repository has no remote",
            "Put the folder in a repository the successor can reach and push it."),
    "committed": ("HO-06", "High", "There are uncommitted changes", "Commit them, or discard them on purpose."),
    "pushed": ("HO-07", "High", "Commits or stashes exist on no remote", "Push every branch; apply or drop the stashes."),
    "local": ("HO-08", "High", "Settings or data files exist only on this computer",
              "Hand each file over, or say in the notes how it is recreated."),
    "paths": ("HO-09", "Medium", "Personal folder paths are written into code",
              "Replace them with a setting or a path relative to the project."),
    "secrets": ("HO-10", "High", "Secret-looking values are stored in files",
                "Move the values out of the files and replace the credentials that were exposed."),
    "project": ("HO-11", "Medium", "The notes do not say what the project is",
                "Answer the Project heading in the notes file."),
    "topics": ("HO-12", "Medium", "Hand-over questions are unanswered", "Answer the open Topic headings in the notes file."),
    "files": ("HO-13", "Medium", "Important files have no notes",
              "Write one or two sentences for each listed file in the notes file."),
    "english": ("HO-14", "Low", "Comments in another language have no English version",
                "Fill the English column of the Translations table in the notes file."),
}


# ---------------------------------------------------------------------------- cells
def at(file: str, line: int = 0) -> dict:
    return {"file": file, "line": int(line or 0)}


def where(items, limit: int = 3) -> dict:
    """A cell of source locations. ``items`` are dicts with ``file`` and optionally ``line``."""
    items = [x for x in items if x and x.get("file")]
    cell = {"refs": [at(x["file"], x.get("line", 0)) for x in items[:limit]]}
    if len(items) > limit:
        cell["more"] = len(items) - limit
    return cell


def code(text) -> dict:
    return {"text": str(text), "code": True}


def tag(text: str, order: int = 0) -> dict:
    return {"text": text, "tag": True, "sort": order}


def table(title: str, columns: list, rows: list, empty: str = "None found.", key: str = "") -> dict:
    cols = [c if isinstance(c, dict) else {"name": c} for c in columns]
    return {"type": "table", "id": key, "title": title, "columns": cols, "rows": rows, "empty": empty}


def text(body: str) -> dict:
    return {"type": "text", "text": body}


def note(heading: str, body: str, todo: str = "") -> dict:
    """What a person wrote under a notes heading, or the open question when nothing was written."""
    if body:
        return {"type": "note", "heading": heading, "text": body}
    return {"type": "missing", "heading": heading, "text": todo.removeprefix("TODO: ")}


def figures(items: list) -> dict:
    return {"type": "figures", "items": [{"label": k, "value": v} for k, v in items]}


def bars(title: str, items: list, unit: str = "") -> dict:
    return {"type": "bars", "title": title, "unit": unit, "items": [{"label": k, "value": v} for k, v in items]}


# ---------------------------------------------------------------------------- findings
def findings(project, pages) -> list[dict]:
    """Open points of the hand-over checklist, each with a fixed id and a priority."""
    lv = project.links["leaving"]
    out = []
    for row in pages.ready():
        if row["state"] != "todo":
            continue
        fid, prio, title, action = CHECKS.get(row["key"], ("HO-99", "Medium", row["label"], ""))
        refs: list[dict] = []
        if row["key"] == "secrets":
            refs = lv["secrets"]
        elif row["key"] == "paths":
            refs = [w for x in lv["machine_paths"] if x["user"] and x["in_code"] for w in x["where"][:1]]
        elif row["key"] == "files":
            refs = [{"file": g} for g in pages.undocumented()]
        elif row["key"] == "local":
            refs = []
        out.append({"id": fid, "priority": prio, "title": title, "detail": row["detail"], "action": action,
                    "section": "3", "where": where(refs, 5)})
    if lv["secret_env"]:
        n = len(lv["secret_env"])
        out.append({"id": "HO-20", "priority": "Medium",
                    "title": "Credentials have to be handed over outside the repository",
                    "detail": f"{n} setting(s) have a name that suggests a credential: " + ", ".join(lv["secret_env"][:8])
                              + (f" and {n - 8} more" if n > 8 else "") + ". Their values are not in this report.",
                    "action": "Hand the values over through a password manager and record where they are kept in the notes.",
                    "section": "9", "where": where([])})
    if lv["todos"]:
        out.append({"id": "HO-21", "priority": "Low", "title": "TODO and FIXME comments mark unfinished work",
                    "detail": f"{len(lv['todos'])} comment(s) in code.",
                    "action": "Say in the notes which of them matter, or resolve them.",
                    "section": "10", "where": where(lv["todos"], 5)})
    order = {p: i for i, p in enumerate(PRIORITIES)}
    return sorted(out, key=lambda f: (order[f["priority"]], f["id"]))


def _priority(name: str) -> dict:
    return tag(name, len(PRIORITIES) - PRIORITIES.index(name))


# ---------------------------------------------------------------------------- the report model
def build(project, notes, pages, diagrams: dict, date: str, notes_label: str = "HANDOFF.notes.md") -> dict:
    """The report as data. ``pages`` is the render_md.Pages of the same run (readiness, reading order)."""
    L, lv = project.links, project.links["leaving"]
    j = L.get("journeys") or {}
    for key in ("user_types", "screens", "features", "data", "assets", "handoffs", "gaps"):
        j.setdefault(key, [])
    ex = Explorer(project, notes)
    g = project.git
    files = {f.path: f for f in project.files}
    found = findings(project, pages)
    ok, total = leaving.score(pages.ready())
    by_prio = Counter(f["priority"] for f in found)
    source = project.name
    if g.get("remote") and g.get("head"):
        source = f"{g['remote'].removesuffix('.git')}@{g['head']}"
    elif g.get("head"):
        source = f"{project.name}@{g['head']}"

    def diagram(name: str, title: str) -> list[dict]:
        fl = diagrams.get(name)
        return [{"type": "diagram", "name": name, "title": title, "source": fl.render()}] if fl is not None else []

    def topic(key: str, todo: str) -> dict:
        return note(f"Topic: {t(key)}", notes.get(f"Topic: {t(key)}"), t(todo))

    code_like = [f for f in project.files if f.lang in LANG_NAMES and f.category in ("code", "script", "web", "test")]
    lang_files, lang_lines = Counter(), Counter()
    for f in code_like:
        lang_files[f.lang] += 1
        lang_lines[f.lang] += f.lines
    counts = [("Files", len(project.files)), ("Lines", sum(f.lines for f in project.files)),
              ("Languages", len(lang_files)), ("Run modes", len({m["name"] for m in L["modes"]})),
              ("Operations", sum(len(tb["ops"]) for tb in L["tables"])), ("HTTP routes", len(L["routes"])),
              ("MCP tools", len(L["mcp_tools"])), ("Settings", len([k for k, v in L["env"].items() if not v["system"]])),
              ("User types", len(j["user_types"])), ("Screens", len(j["screens"])), ("Features", len(j["features"])),
              ("Data tables", len(j["data"]))]
    sections: list[dict] = []

    def section(sid: str, number: str, title: str, basis: list[str], blocks: list) -> None:
        sections.append({"id": sid, "number": number, "title": title, "basis": basis,
                         "blocks": [b for b in blocks if b]})

    # 1 ---------------------------------------------------------------- summary
    readme = next((f for f in project.files if f.path.lower() in ("readme.md", "readme.en.md", "readme.txt", "readme")), None)
    section("summary", "1", "Summary", ["observed", "person"], [
        note("Project", notes.get("Project"), t("todo_project")),
        text(f"The README says: {readme.summary}") if readme and readme.summary else None,
        figures([c for c in counts if c[1]]),
        {"type": "meter", "label": "Hand-over checklist", "value": ok, "total": total},
        bars("Open findings by priority", [(p, by_prio.get(p, 0)) for p in PRIORITIES]),
        table("Findings of high priority", ["Id", "Finding", "Detail", "What to do"],
              [[f["id"], f["title"], f["detail"], f["action"]] for f in found if f["priority"] == "High"],
              "No finding of high priority.", "top-findings"),
    ])

    # 2 ---------------------------------------------------------------- scope and method
    skipped = [f for f in project.files if f.skipped]
    vendored = [f for f in project.files if "vendored" in f.tags]
    section("scope", "2", "Scope and method", ["observed"], [
        text("The report was produced by reading the files of the project folder. Nothing was run, no network "
             "request was made and no database was opened. " + CAVEAT),
        figures([("Files read", len(project.files)), ("Files not parsed", len(skipped)),
                 ("Third-party files kept in the project", len(vendored)),
                 ("Commit", g.get("head") or "not in Git"), ("Branch", g.get("branch") or "–"),
                 ("Notes file", notes_label)]),
        bars("Code by language", [(LANG_NAMES[k], v) for k, v in lang_lines.most_common()], "lines"),
        table("Languages", ["Language", {"name": "Files", "num": True}, {"name": "Lines", "num": True}],
              [[LANG_NAMES[k], n, lang_lines[k]] for k, n in lang_files.most_common()],
              "No source file in a language the analysers read.", "languages"),
        table("Files that were not parsed", ["File", "Reason"], [[where([at(f.path)]), f.skipped] for f in skipped],
              "Every file was parsed.", "skipped"),
    ])

    # 3 ---------------------------------------------------------------- readiness
    states = {"todo": 2, "ok": 1, "na": 0}
    section("readiness", "3", "Hand-over readiness", ["observed", "person"], [
        {"type": "meter", "label": "Checks ready", "value": ok, "total": total},
        table("Checklist", [{"name": "State", "facet": True}, "Check", "Detail"],
              [[tag(STATE_WORD[r["state"]], states[r["state"]]), r["label"], r["detail"]] for r in pages.ready()],
              key="checklist"),
        table("Findings", ["Id", {"name": "Priority", "facet": True}, "Finding", "Detail", "What to do", "Where"],
              [[f["id"], _priority(f["priority"]), f["title"], f["detail"], f["action"], f["where"]] for f in found],
              "No open finding.", "findings"),
    ])

    # 4 ---------------------------------------------------------------- system overview
    areas = defaultdict(lambda: [0, 0])
    for f in project.files:
        if f.category != "asset":
            a = areas[area_of(f.path)]
            a[0] += 1
            a[1] += f.lines
    starts = [[code(m["name"]) | ({"text": m["name"] + " (default)"} if m.get("default") else {}), "run mode",
               where([at(m["file"], m.get("start") or m.get("line", 0))]),
               ", ".join(list(m.get("transports", [])) + [f"{len(m['routes'])} routes"] * bool(m.get("routes")))]
              for m in L["modes"]]
    starts += [[code(p), "launch script", where([at(p)]), ""] for p in L.get("launchers", {})]
    starts += [["entry point", e.get("style", ""), where([at(e["file"], e["line"])]), ""] for e in L["entries"]]
    section("system", "4", "System overview", ["observed", "person"], [
        *(diagram("system", "System map") or diagram("areas", "Areas")),
        table("How it starts", ["Name", {"name": "Kind", "facet": True}, "Where", "Exposes"], starts,
              "No launch script, run mode or entry point was recognised.", "starts"),
        table("Areas", ["Area", {"name": "Files", "num": True}, {"name": "Lines", "num": True}, "Note"],
              [[a, n[0], n[1], notes.get(f"Area: {a}")] for a, n in sorted(areas.items())], key="areas"),
        table("Files to read first", [{"name": "Order", "num": True}, "File", "Why", "Note or leading comment"],
              [[i, where([at(p)]), why, notes.get(f"File: {p}") or files[p].summary]
               for i, (p, why) in enumerate(pages.importance()[:20], 1)],
              "No reading order could be derived.", "reading-order"),
    ])

    # 5 ---------------------------------------------------------------- running
    launches = [l for l in L["launches"] if files.get(l["file"]) is not None
                and files[l["file"]].category in ("script", "config") and not l["ci"]]
    env_rows = []
    secret_names = set(lv["secret_env"])
    for name, use in sorted(L["env"].items(), key=lambda kv: (kv[1]["system"], kv[0])):
        kind = "system" if use["system"] else ("credential by name" if name in secret_names else "setting")
        env_rows.append([code(name), kind, where(use["reads"]), where(use["writes"])])
    section("running", "5", "Running and environment", ["observed", "person"], [
        topic("topic_checklist", "todo_checklist"),
        table("Launch commands", ["Where", "Command", "Runs"],
              [[where([l]), code(l["text"][:140]), where([at(x) for x in l["targets"]], 4)] for l in launches],
              "No launch command was found in scripts or configuration.", "launches"),
        table("Tools and versions the project declares", ["Tool", "Version", "Declared in"],
              [[x["tool"], code(x["version"]), where([x])] for x in lv["prerequisites"]],
              "No tool version is declared.", "prerequisites"),
        table("Command-line tools the scripts start", ["Command", {"name": "Uses", "num": True}, "Where"],
              [[code(x["command"]), x["count"], where(x["where"])] for x in lv["commands"]],
              "No well-known command-line tool is started.", "commands"),
        table("Settings (environment variables)", ["Name", {"name": "Kind", "facet": True}, "Read at", "Set at"], env_rows,
              "No environment variable is read.", "settings"),
        table("Ports", ["Port", "Where", "Source"],
              [[x["port"], where([x]), x["source"]] for x in L["ports"]], "No port number was found.", "ports"),
        table("Tests", ["File", "Leading comment"],
              [[where([at(f.path)]), f.summary] for f in project.files if f.category == "test"],
              "No test file was found.", "tests"),
        topic("topic_deploy", "todo_deploy"),
        table("Continuous integration files", ["File"], [[where([at(x)])] for x in lv["has"]["ci"]],
              "No CI configuration was found.", "ci"),
        topic("topic_routine", "todo_routine"),
        table("Scheduled jobs", ["Where", "What"], [[where([x]), code(x["what"])] for x in lv["schedules"]],
              "No schedule was found in the files.", "schedules"),
    ])

    # 6 ---------------------------------------------------------------- interfaces
    ops = []
    for tb in L["tables"]:
        for op in tb["ops"]:
            handler = ""
            if op.get("handler_type") and op.get("handler_method"):
                handler = f"{op['handler_type']}.{op['handler_method']}"
            ops.append([code(tb["id"]), code(op["key"]), where([at(tb["file"], op["line"])]),
                        {"text": handler, "code": True, "refs": [at(op["handler_file"])] if op.get("handler_file") else []}
                        if handler else "",
                        len({u["file"] for u in op.get("used_by", [])}), ", ".join(op.get("mcp_tools", [])),
                        notes.get(f"Op: {op['key']}")])
    section("interfaces", "6", "Interfaces", ["observed"], [
        *diagram("operations", "Operations and their callers"),
        table("HTTP routes", [{"name": "Verb", "facet": True}, "Path", "Where", "Forwards to", "In run modes"],
              [[r["verb"], code(r["path"]), where([r]), r.get("forwards_to", ""), ", ".join(r.get("modes", []))]
               for r in L["routes"]], "No HTTP route was found.", "routes"),
        table("Operations", ["Table", "Operation", "Where", "Handler", {"name": "Calling files", "num": True}, "MCP tools", "Note"],
              ops, "No dispatch table was found.", "operations"),
        table("MCP tools the project offers", ["Tool", "Operation", "Where", "Description"],
              [[code(x["name"]), code(x["op"]) if x.get("op") else "", where([x]), x.get("description", "")[:240]]
               for x in L["mcp_tools"]], "The project defines no MCP tool.", "mcp-tools"),
        table("MCP servers the project connects to", ["Where", "Server", "Command", "Run mode"],
              [[where([c]), c["server"], code(c["command"]), c.get("mode", "")] for c in L["mcp_clients"]],
              "No MCP client configuration was found.", "mcp-clients"),
        table("Subcommands", ["Command", "Where", "Description"],
              [[code(c["name"]), where([c]), c.get("help", "")] for c in L["subcommands"]],
              "No subcommand was found.", "subcommands"),
    ])

    # 7 ---------------------------------------------------------------- users and features
    feature_rows = []
    for f in j["features"]:
        reads = sorted({x for s in f.get("sql", []) for x in s.get("reads", [])})
        writes = sorted({x for s in f.get("sql", []) for x in s.get("writes", [])})
        screens = sorted({r["screen"] for r in f.get("renders", []) if r.get("screen")})
        feature_rows.append([code(f["id"]),
                             {"text": f.get("handler", ""), "code": True, "refs": [at(f["file"], f["line"])]},
                             "; ".join(ex.who(f["id"])), where([at(s) for s in screens], 4),
                             ", ".join(reads), ", ".join(writes), "yes" if f.get("analysed") else "no"])
    section("users", "7", "Users and features", ["observed", "inferred", "person"], [
        text("User types are those of the analysed application: who its code lets do what. They say nothing about "
             "who may read this report."),
        *diagram("users", "User types, screens and features"),
        table("User types", ["User type", {"name": "Kind", "facet": True}, {"name": "Features", "num": True},
                             {"name": "Screens", "num": True}, "Evidence", "Note"],
              [[u["name"], u["kind"], len(u["features"]), len(u["screens"]), where(u.get("evidence", [])),
                notes.get(f"User: {u['name']}")] for u in j["user_types"]],
              "No user type was derived from the code.", "user-types"),
        table("Features", ["Feature", "Handler", "Who", "Screens", "Reads", "Writes", {"name": "Handler followed", "facet": True}],
              feature_rows, "No feature (route with a handler) was found.", "features"),
        table("Screens", ["Screen", "Title", {"name": "Kind", "facet": True}, "Shown by", "Seen by"],
              [[where([at(s["file"])]), s.get("title", ""), s.get("kind", ""), ", ".join(s.get("routes", [])),
                "; ".join(ex.seen_by(s["id"]))] for s in j["screens"]],
              "No screen template was found.", "screens"),
    ])

    # 8 ---------------------------------------------------------------- data and assets
    state_rows = []
    for d in j["data"]:
        for s in d.get("states", []):
            state_rows.append([code(f"{s['table']}.{s['column']}"), code(s["value"]),
                               where(s.get("set_by", [])), where(s.get("read_by", []))])
    local_data = [x for x in (lv["local_only"] or []) if x["kind"] == "data"]
    paths = defaultdict(list)
    for rp in L["runtime_paths"]:
        paths[" / ".join(rp["parts"])].append(rp)
    section("data", "8", "Data and assets", ["observed", "inferred", "person"], [
        topic("topic_data", "todo_data"),
        table("Tables", ["Table", "Columns", "Defined at", {"name": "Reading features", "num": True},
                         {"name": "Writing features", "num": True}],
              [[code(d["id"]), ", ".join(d.get("columns", [])), where(d.get("defined", [])),
                len({r["feature"] for r in d.get("readers", [])}), len({r["feature"] for r in d.get("writers", [])})]
               for d in j["data"]], "No table was found in SQL text.", "tables"),
        table("State values", ["Column", "Value", "Set at", "Read at"], state_rows,
              "No state value was found.", "states"),
        table("Hand-overs between features", ["From", "To", "Through", "Basis"],
              [[code(h["from"]), code(h["to"]), code(".".join(str(x) for x in h.get("state", []))),
                "inferred: " + h.get("inferred", "")] for h in j["handoffs"]],
              "No hand-over between features was inferred.", "handoffs"),
        table("Assets", ["Asset", {"name": "Kind", "facet": True}, {"name": "Screens", "num": True}, "Used at"],
              [[a.get("name") or a["id"], a["kind"], len(a.get("screens", [])), where(a.get("used_in", []))]
               for a in j["assets"]], "No asset was found.", "assets"),
        table("Files and folders the program writes or reads at run time", ["Path", "Where"],
              [[code(k), where(v)] for k, v in sorted(paths.items())], "No run-time path was found.", "runtime-paths"),
        table("Data files present here but not in the repository", ["Path"], [[code(x["path"])] for x in local_data],
              "None found." if lv["local_only"] is not None else "Unknown: the folder is not in Git.", "local-data"),
    ])

    # 9 ---------------------------------------------------------------- external
    section("external", "9", "External services and credentials", ["observed", "person"], [
        topic("topic_secrets", "todo_secrets"),
        text("Values of credentials are never copied into this report; only names and places are listed."),
        table("Settings whose name suggests a credential", ["Name", "Read at"],
              [[code(n), where(L["env"][n]["reads"] or L["env"][n]["writes"])] for n in lv["secret_env"]],
              "No setting has such a name.", "secret-settings"),
        table("Places that match a key or token pattern", ["Where", "Kind"],
              [[where([x]), x["kind"]] for x in lv["secrets"]], "No key or token pattern matched.", "secret-hits"),
        table("Hosts the project names", ["Host", "In code", "In documents"],
              [[code(x["host"]), where(x["code"]), where(x["docs"])] for x in lv["hosts"]],
              "No host name was found.", "hosts"),
        text(f"{lv['hosts_data_only']} further host name(s) appear only in data files and are not listed.")
        if lv.get("hosts_data_only") else None,
        table("Packages", ["Package", "Version", {"name": "Ecosystem", "facet": True}, "Declared in"],
              [[code(p["name"]), p.get("version", ""), p["ecosystem"],
                where([p] if p.get("line") else [at(u) for u in p.get("used_in", [])])]
               for p in sorted(L["packages"], key=lambda x: (x["ecosystem"], x["name"].lower()))],
              "No package dependency is declared.", "packages"),
    ])

    # 10 --------------------------------------------------------------- open work and risks
    gs = lv["git"]
    git_rows = [("In Git", "yes" if gs["repo"] else "no")]
    if gs["repo"]:
        git_rows += [("Branch", gs.get("branch") or "?"), ("Remotes", ", ".join(gs["remotes"]) or "none"),
                     ("Uncommitted changes", gs["uncommitted"]),
                     ("Commits on no remote", sum(u["commits"] for u in gs["unpushed"])), ("Stashes", gs["stashes"]),
                     ("Commits", gs.get("commits", "unknown")), ("Last commit", gs.get("last_commit", "unknown"))]
    lo = lv["local_only"]
    section("open", "10", "Open work and risks", ["observed", "person"], [
        topic("topic_open", "todo_open"),
        topic("topic_risks", "todo_risks"),
        figures(git_rows),
        table("Uncommitted files", ["State", "File"], [[code(x["state"]), code(x["path"])] for x in gs.get("uncommitted_files", [])],
              "The work tree is clean." if gs["repo"] else "Unknown: the folder is not in Git.", "uncommitted"),
        table("TODO and FIXME comments", ["Where", {"name": "Tag", "facet": True}, "Text"],
              [[where([x]), x["tag"], x["text"]] for x in lv["todos"]], "No such comment was found in code.", "todos"),
        table("Files Git ignores that are present on this computer", ["Path", {"name": "Kind", "facet": True}],
              [[code(x["path"]), x["kind"]] for x in (lo or [])],
              "None found." if lo is not None else "Unknown: the folder is not in Git.", "local-only"),
        table("Folder paths of one computer written into files", ["Path", "Where", {"name": "Personal folder", "facet": True}],
              [[code(x["path"]), where(x["where"]), "yes" if x["user"] else "no"] for x in lv["machine_paths"]],
              "No absolute path was found.", "machine-paths"),
    ])

    # 11 --------------------------------------------------------------- knowledge transfer
    gaps = set(pages.undocumented())
    section("knowledge", "11", "Knowledge transfer", ["observed", "person"], [
        table("Hand-over questions", ["Question", {"name": "Answered", "facet": True}],
              [["Project", "yes" if notes.get("Project") else "no"]]
              + [[t(k), "yes" if notes.get(f"Topic: {t(k)}") else "no"] for k, _ in TOPICS], key="questions"),
        table("Notes on the important files", ["File", "Why it matters", {"name": "Has a note", "facet": True}],
              [[where([at(p)]), why, "no" if p in gaps else ("yes" if notes.get(f"File: {p}") else "document")]
               for p, why in pages.importance()], "No important file was derived.", "file-notes"),
        text(f"{len(L.get('untranslated', []))} comment(s) or heading(s) in another language have no English version yet.")
        if L.get("untranslated") else None,
        topic("topic_people", "todo_people"),
        table("Authors in the Git history", ["Author", {"name": "Commits", "num": True}, "First commit", "Last commit"],
              [[a["name"], a["commits"], a["first"], a["last"]] for a in gs.get("authors", [])],
              "No author is known (no Git history, or a shallow clone).", "authors"),
    ])

    # 12 --------------------------------------------------------------- limits
    unfollowed = [f for f in j["features"] if not f.get("analysed")]
    section("limits", "12", "Limits and items not verified", ["observed"], [
        text("What is not listed was not found, which does not mean it does not exist. The items below were seen "
             "but could not be followed; treat every statement about them as incomplete."),
        table("Not verified", ["What", "Where"],
              [[x["what"], where([x] if x.get("file") else [])] for x in j["gaps"]],
              "Nothing was recorded as not verified.", "gaps"),
        table("Features whose handler was not followed", ["Feature", "Where"],
              [[code(f["id"]), where([f])] for f in unfollowed], "Every handler that was found was followed.", "unfollowed"),
        table("Third-party files with dispatch tables that were left out", ["File"],
              [[where([at(x if isinstance(x, str) else x.get("file", ""))])] for x in L.get("vendored_tables") or []],
              "None.", "vendored-tables"),
    ])

    # appendices ------------------------------------------------------- inventory, definitions
    section("inventory", "A", "File inventory", ["observed", "person"], [
        table("Files", ["File", {"name": "Language", "facet": True}, {"name": "Lines", "num": True},
                        {"name": "Category", "facet": True}, "Area", {"name": "Has a note", "facet": True}],
              [[where([at(f.path)]), LANG_NAMES.get(f.lang, f.lang), f.lines, f.category, area_of(f.path),
                "yes" if notes.get(f"File: {f.path}") else "no"] for f in project.files if f.category != "asset"],
              key="files"),
    ])
    section("definitions", "B", "How to read this report", ["observed"], [
        table("Basis of a statement", ["Label", "Meaning"], [[k, v] for k, v in BASIS.items()], key="basis"),
        table("Priority of a finding", ["Priority", "Meaning"], [[_priority(k), v] for k, v in PRIORITY_MEANING.items()],
              key="priorities"),
        table("Finding ids", ["Id", "Priority", "Finding"],
              [[v[0], _priority(v[1]), v[2]] for v in CHECKS.values()]
              + [["HO-20", _priority("Medium"), "Credentials have to be handed over outside the repository"],
                 ["HO-21", _priority("Low"), "TODO and FIXME comments mark unfinished work"]], key="finding-ids"),
    ])

    return {
        "schema": SCHEMA, "generator": "HandOff247", "version": __version__, "generated": date,
        "title": f"Hand-over report: {project.name}",
        "project": {"name": project.name, "source": source, "commit": g.get("head", ""), "branch": g.get("branch", ""),
                    "notes_file": notes_label},
        "summary": {"readiness": {"ready": ok, "total": total},
                    "findings": {p: by_prio.get(p, 0) for p in PRIORITIES},
                    "figures": dict(counts)},
        "findings": found,
        "sections": sections,
    }


def worst(report: dict) -> str:
    """The highest priority that has an open finding, or ''."""
    return next((p for p in PRIORITIES if report["summary"]["findings"].get(p)), "")


def fails(report: dict, level: str) -> bool:
    """True when a finding at ``level`` or above is open (``level``: high, medium or low)."""
    limit = [p.lower() for p in PRIORITIES].index(level.lower())
    return any(report["summary"]["findings"].get(p) for p in PRIORITIES[:limit + 1])


def to_text(report: dict) -> str:
    """A few lines for the terminal."""
    s = report["summary"]
    out = [f"{report['title']} ({report['generated']})",
           f"hand-over checklist: {s['readiness']['ready']} of {s['readiness']['total']} ready",
           "open findings: " + ", ".join(f"{s['findings'][p]} {p.lower()}" for p in PRIORITIES)]
    out += [f"  [{f['priority'].lower():<6}] {f['id']} {f['title']}: {f['detail']}" for f in report["findings"]]
    return "\n".join(out)


# ---------------------------------------------------------------------------- cells, shared by the renderers
def _cell(c) -> dict:
    if isinstance(c, dict):
        return c
    if c is None:
        return {"text": ""}
    return {"text": c}


def cell_text(c) -> str:
    """A cell as plain text: what the filter, the sort and the CSV export see."""
    c = _cell(c)
    bits = [str(c["text"])] if c.get("text") not in (None, "") else []
    bits += [r["file"] + (f":{r['line']}" if r.get("line") else "") for r in c.get("refs", [])]
    if c.get("more"):
        bits.append(f"and {c['more']} more")
    return " ".join(bits)


def _href(link, path: str, line: int = 0) -> str:
    if link is None or link.mode == "plain" or not path:
        return ""
    base = link.base if link.mode == "url" else link.rel_prefix
    return base + quote(path, safe="/") + (f"#L{line}" if line else "")


# ---------------------------------------------------------------------------- Markdown
def _md(value) -> str:
    """Project text outside a code span: shown as the characters it is, on one table line."""
    s = str(value).replace("&", "&amp;").replace("<", "&lt;").replace("|", "\\|")
    return " ".join(s.split())


def _md_code(value) -> str:
    s = " ".join(str(value).split()).replace("|", "\\|")
    if not s:
        return ""
    return f"`` {s} ``" if "`" in s else f"`{s}`"


def _md_cell(c, link) -> str:
    c = _cell(c)
    head, tail = "", []
    if c.get("text") not in (None, ""):
        head = _md_code(c["text"]) if c.get("code") else _md(c["text"])
    for r in c.get("refs", []):
        label = r["file"] + (f":{r['line']}" if r.get("line") else "")
        target = _href(link, r["file"], r.get("line", 0))
        shown = label.replace("[", "\\[").replace("]", "\\]").replace("|", "\\|")
        tail.append(f"[{shown}]({target})" if target else _md_code(label))
    if c.get("more"):
        tail.append(f"and {c['more']} more")
    return f"{head} ({', '.join(tail)})" if head and tail else head or ", ".join(tail)


def _count(value) -> str:
    """A number with thousands separators; anything else as it is."""
    return f"{value:,}" if isinstance(value, int) and not isinstance(value, bool) else str(value)


def _md_table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def to_markdown(report: dict, link=None) -> str:
    p = report["project"]
    s = [f"# {_md(report['title'])}", "",
         _md_table(["", ""], [["Project", _md(p["name"])], ["Source", _md(p["source"])],
                              ["Commit", _md_code(p["commit"]) or "not in Git"], ["Branch", _md(p["branch"]) or "–"],
                              ["Report date", report["generated"]],
                              ["Generated by", f"HandOff247 {report['version']}"],
                              ["Report form", _md_code(report["schema"])],
                              ["Notes file", _md_code(p["notes_file"])]]),
         "Every section below is present in every report of this form; when nothing was found, the section says so. "
         "The same content is in `report.html` (interactive) and `report.json` (data).", "",
         "## Contents", ""]
    for sec in report["sections"]:
        s.append(f"- [{heading(sec)}](#{_anchor(sec)})")
    s.append("")
    for sec in report["sections"]:
        s += [f"## {heading(sec)}", "", f"<sub>Basis: {', '.join(sec['basis'])}</sub>", ""]
        for b in sec["blocks"]:
            s.append(_md_block(b, link))
    return "\n".join(s).rstrip("\n") + "\n"


def heading(sec: dict) -> str:
    """'3. Hand-over readiness', or 'Appendix A. File inventory' for a lettered section."""
    return f"{sec['number']}. {sec['title']}" if sec["number"].isdigit() else f"Appendix {sec['number']}. {sec['title']}"


def _anchor(sec: dict) -> str:
    """The anchor GitHub gives the heading: lower case, punctuation dropped, spaces to hyphens."""
    title = heading(sec).lower()
    return "".join(ch for ch in title if ch.isalnum() or ch in " -_").replace(" ", "-")


def _md_block(b: dict, link) -> str:
    kind = b["type"]
    if kind == "text":
        return _md(b["text"]) + "\n"
    if kind == "note":
        quoted = "\n".join("> " + line if line.strip() else ">" for line in b["text"].split("\n"))
        return f"> **Notes** ({_md(b['heading'])})\n>\n{quoted}\n"
    if kind == "missing":
        return f"*Not answered in the notes file ({_md(b['heading'])}): {_md(b['text'])}*\n"
    if kind == "figures":
        return _md_table(["Item", "Value"], [[_md(i["label"]), _md(_count(i["value"]))] for i in b["items"]])
    if kind == "meter":
        return f"**{_md(b['label'])}:** {b['value']} of {b['total']} ready.\n"
    if kind == "bars":
        if not b["items"]:
            return ""
        unit = f" ({b['unit']})" if b.get("unit") else ""
        return f"**{_md(b['title'])}{unit}**\n\n" + _md_table(["", "Count"], [[_md(i["label"]), f"{i['value']:,}"] for i in b["items"]])
    if kind == "diagram":
        return f"**{_md(b['title'])}**\n\n```mermaid\n{b['source']}```\n\n<sub>Source: `diagrams/{b['name']}.mmd`</sub>\n"
    if kind == "table":
        head = f"### {_md(b['title'])}" + (f" ({len(b['rows'])})" if b["rows"] else "") + "\n\n"
        if not b["rows"]:
            return head + _md(b["empty"]) + "\n"
        return head + _md_table([_md(c["name"]) for c in b["columns"]], [[_md_cell(c, link) for c in r] for r in b["rows"]])
    return ""


# ---------------------------------------------------------------------------- HTML
def _e(value) -> str:
    return html.escape(str(value), quote=True)


def _html_cell(c, link, num: bool = False) -> str:
    c = _cell(c)
    bits = []
    v = c.get("text")
    sort = c.get("sort", v if isinstance(v, (int, float)) and not isinstance(v, bool) else None)
    if v not in (None, ""):
        shown = _count(v) if num else str(v)
        if c.get("tag"):
            bits.append(f'<span class="tag tag-{_e(str(v).lower().replace(" ", "-"))}">{_e(shown)}</span>')
        elif c.get("code"):
            bits.append(f"<code>{_e(shown)}</code>")
        else:
            bits.append(_e(shown))
    for r in c.get("refs", []):
        label = r["file"] + (f":{r['line']}" if r.get("line") else "")
        target = _href(link, r["file"], r.get("line", 0))
        bits.append(f'<a class="ref" href="{_e(target)}">{_e(label)}</a>' if target else f'<span class="ref">{_e(label)}</span>')
    if c.get("more"):
        bits.append(f'<span class="muted">and {c["more"]} more</span>')
    attrs = (f' data-v="{_e(sort)}"' if sort is not None else "") + (' class="num"' if num else "")
    return f"<td{attrs}>{' '.join(bits)}</td>"


def _html_block(b: dict, link, sid: str) -> str:
    kind = b["type"]
    if kind == "text":
        return f"<p>{_e(b['text'])}</p>"
    if kind == "note":
        return (f'<div class="note"><div class="note-h">Written by a person · <code>{_e(b["heading"])}</code></div>'
                f'<div class="note-b">{_e(b["text"])}</div></div>')
    if kind == "missing":
        return (f'<div class="missing"><div class="note-h">Not answered in the notes file · <code>{_e(b["heading"])}</code></div>'
                f'<div>{_e(b["text"])}</div></div>')
    if kind == "figures":
        tiles = "".join(f'<div class="tile"><div class="tile-v">{_e(_count(i["value"]))}</div>'
                        f'<div class="tile-l">{_e(i["label"])}</div></div>' for i in b["items"])
        return f'<div class="tiles">{tiles}</div>'
    if kind == "meter":
        pct = round(100 * b["value"] / b["total"]) if b["total"] else 0
        return (f'<div class="meter" role="img" aria-label="{_e(b["label"])}: {b["value"]} of {b["total"]}">'
                f'<div class="meter-l"><strong>{_e(b["label"])}</strong> <span>{b["value"]} of {b["total"]} ready</span></div>'
                f'<div class="meter-t"><div class="meter-f" style="width:{pct}%"></div></div></div>')
    if kind == "bars":
        if not b["items"]:
            return ""
        top = max(i["value"] for i in b["items"]) or 1
        rows = "".join(f'<div class="bar"><span class="bar-l">{_e(i["label"])}</span>'
                       f'<span class="bar-t"><span class="bar-f bar-{_e(str(i["label"]).lower())}" '
                       f'style="width:{max(round(100 * i["value"] / top), 1 if i["value"] else 0)}%"></span></span>'
                       f'<span class="bar-v">{i["value"]:,}</span></div>' for i in b["items"])
        unit = f' <span class="muted">({_e(b["unit"])})</span>' if b.get("unit") else ""
        return f'<div class="bars"><div class="bars-h">{_e(b["title"])}{unit}</div>{rows}</div>'
    if kind == "diagram":
        return (f'<figure class="diagram"><figcaption>{_e(b["title"])}</figcaption><div class="mm"></div>'
                f'<details><summary>Diagram source (Mermaid, <code>diagrams/{_e(b["name"])}.mmd</code>)</summary>'
                f'<pre>{_e(b["source"])}</pre></details></figure>')
    if kind == "table":
        tid = f"{sid}-{b['id']}" if b.get("id") else ""
        count = f' <span class="count">{len(b["rows"])}</span>' if b["rows"] else ""
        head = f'<h3 id="{_e(tid)}">{_e(b["title"])}{count}</h3>'
        if not b["rows"]:
            return f'<div class="tbl">{head}<p class="empty">{_e(b["empty"])}</p></div>'
        ths = "".join('<th scope="col"' + (' class="num"' if c.get("num") else "")
                      + (' data-facet="1"' if c.get("facet") else "") + f'>{_e(c["name"])}</th>' for c in b["columns"])
        trs = "".join("<tr>" + "".join(_html_cell(c, link, bool(b["columns"][i].get("num"))) for i, c in enumerate(r)) + "</tr>"
                      for r in b["rows"])
        return (f'<div class="tbl" data-name="{_e(b["id"] or b["title"])}">{head}<div class="tools"></div>'
                f'<div class="scroll"><table><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table></div></div>')
    return ""


def to_html(report: dict, link=None) -> str:
    """One self-contained page. It is complete without scripts (and prints as the whole report);
    the script adds sorting, filtering, search, folding and CSV export. Only the diagrams need
    the network (Mermaid from a pinned CDN address); without it their source is shown."""
    p = report["project"]
    toc, body = [], []
    for sec in report["sections"]:
        sid = "s-" + sec["id"]
        toc.append(f'<li><a href="#{sid}"><span class="n">{_e(sec["number"])}</span>{_e(sec["title"])}'
                   f'<span class="hits" hidden></span></a></li>')
        basis = "".join(f'<span class="basis basis-{_e(x)}" title="{_e(BASIS[x])}">{_e(x)}</span>' for x in sec["basis"])
        blocks = "\n".join(_html_block(b, link, sid) for b in sec["blocks"])
        body.append(f'<section class="sec" id="{sid}"><h2><button type="button" class="fold" aria-expanded="true" '
                    f'aria-controls="{sid}-b"><span class="n">{_e(sec["number"])}</span>{_e(sec["title"])}</button>'
                    f'<span class="bases">{basis}</span><a class="anchor" href="#{sid}" aria-label="Link to this section">#</a></h2>'
                    f'<div class="body" id="{sid}-b">{blocks}</div></section>')
    control = "".join(f"<div><dt>{_e(k)}</dt><dd>{v}</dd></div>" for k, v in (
        ("Project", _e(p["name"])), ("Source", _e(p["source"])),
        ("Commit", f"<code>{_e(p['commit'])}</code>" if p["commit"] else "not in Git"), ("Branch", _e(p["branch"] or "–")),
        ("Report date", _e(report["generated"])), ("Generated by", f"HandOff247 {_e(report['version'])}"),
        ("Report form", f"<code>{_e(report['schema'])}</code>"), ("Notes file", f"<code>{_e(p['notes_file'])}</code>")))
    page = (TEMPLATE.replace("__TITLE__", _e(report["title"])).replace("__VERSION__", _e(report["version"]))
            .replace("__DATE__", _e(report["generated"])).replace("__MERMAID__", MERMAID)
            .replace("__CONTROL__", control).replace("__TOC__", "".join(toc)))
    return page.replace("__BODY__", "\n".join(body), 1)      # last, so project text can never hit a placeholder


def to_json(report: dict) -> str:
    return json.dumps(report, ensure_ascii=False, indent=1) + "\n"


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="HandOff247 __VERSION__">
<title>__TITLE__</title>
<style>
:root{--bg:#f6f6f3;--panel:#fff;--ink:#1d2330;--muted:#5d6675;--line:#e1e3e8;--accent:#2f5bd3;--accent-soft:#e8eefc;--chip:#eff0f3;--code:#f1f2f5;--high:#b42318;--high-soft:#fde8e6;--medium:#9a5b00;--medium-soft:#fdf0d5;--low:#3d5a80;--low-soft:#e6edf5;--ok:#1a7f4b;--ok-soft:#e2f4ea;--note:#9a5b00}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#11141a;--panel:#181c24;--ink:#e6e8ec;--muted:#9aa3b2;--line:#2a303b;--accent:#8fb0ff;--accent-soft:#1f2a44;--chip:#222833;--code:#1e232c;--high:#ff8a80;--high-soft:#3a1d1b;--medium:#f0b95a;--medium-soft:#33270f;--low:#9db8d9;--low-soft:#1c2634;--ok:#6fcf97;--ok-soft:#15281e;--note:#f0b95a}}
:root[data-theme="dark"]{--bg:#11141a;--panel:#181c24;--ink:#e6e8ec;--muted:#9aa3b2;--line:#2a303b;--accent:#8fb0ff;--accent-soft:#1f2a44;--chip:#222833;--code:#1e232c;--high:#ff8a80;--high-soft:#3a1d1b;--medium:#f0b95a;--medium-soft:#33270f;--low:#9db8d9;--low-soft:#1c2634;--ok:#6fcf97;--ok-soft:#15281e;--note:#f0b95a}
*{box-sizing:border-box}
html{scroll-padding-top:64px}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 system-ui,-apple-system,"Segoe UI","Malgun Gothic","Apple SD Gothic Neo",sans-serif}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
code{background:var(--code);padding:.08em .35em;border-radius:5px;font:.88em ui-monospace,SFMono-Regular,Consolas,monospace;overflow-wrap:anywhere}
button,input{font:inherit}
.top{position:sticky;top:0;z-index:5;background:var(--panel);border-bottom:1px solid var(--line);padding:8px 16px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.top strong{font-size:15px;letter-spacing:-.01em}
.top .meta{color:var(--muted);font-size:12px}
.controls{margin-left:auto;display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.controls button,.tools button,.more{border:1px solid var(--line);background:var(--panel);color:var(--ink);border-radius:8px;padding:4px 10px;font-size:13px;cursor:pointer}
.controls button:hover,.tools button:hover,.more:hover{border-color:var(--accent)}
input[type=search]{border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:8px;padding:5px 10px;font-size:13px;min-width:0}
#q{width:240px;max-width:100%}
.layout{display:grid;grid-template-columns:250px minmax(0,1fr);gap:24px;max-width:1320px;margin:0 auto;padding:20px 16px 80px}
#toc{position:sticky;top:64px;align-self:start;max-height:calc(100vh - 84px);overflow:auto;font-size:13.5px}
#toc ol{list-style:none;margin:0;padding:0}
#toc a{display:flex;gap:8px;align-items:baseline;padding:5px 8px;border-radius:8px;color:var(--ink)}
#toc a:hover{background:var(--chip);text-decoration:none}
#toc a.on{background:var(--accent-soft);color:var(--accent)}
#toc li.dim a{opacity:.45}
.n{color:var(--muted);font-variant-numeric:tabular-nums;min-width:1.4em;display:inline-block}
.hits{margin-left:auto;background:var(--accent);color:var(--panel);border-radius:999px;padding:0 7px;font-size:11.5px}
main{min-width:0}
.cover,.sec{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px 24px;margin:0 0 16px}
.cover h1{font-size:25px;letter-spacing:-.02em;margin:.1em 0 .5em;overflow-wrap:anywhere}
.cover dl{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px 20px;margin:0}
.cover dt{color:var(--muted);font-size:12px}
.cover dd{margin:0;overflow-wrap:anywhere}
.cover p{color:var(--muted);font-size:13px;margin:.9em 0 0}
.sec h2{font-size:19px;margin:0;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.fold{all:unset;cursor:pointer;display:inline-flex;gap:6px;align-items:baseline;font-weight:650}
.fold:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:4px}
.fold::before{content:"▾";color:var(--muted);font-size:13px;width:1em}
.fold[aria-expanded="false"]::before{content:"▸"}
.sec.closed .body{display:none}
.anchor{color:var(--muted);font-size:14px;opacity:0}
.sec h2:hover .anchor,.anchor:focus{opacity:1}
.bases{display:inline-flex;gap:4px}
.basis{font-size:11px;font-weight:500;border:1px solid var(--line);border-radius:999px;padding:0 8px;color:var(--muted)}
.basis-inferred{border-style:dashed}
.basis-person{border-color:var(--note);color:var(--note)}
.body>*:first-child{margin-top:14px}
h3{font-size:15px;margin:1.5em 0 .4em;display:flex;gap:8px;align-items:center}
.count{background:var(--chip);color:var(--muted);border-radius:999px;padding:0 8px;font-size:12px;font-weight:500}
.empty,.muted{color:var(--muted)}
.empty{margin:.2em 0 0;font-size:14px}
.note,.missing{border-left:3px solid var(--note);background:var(--medium-soft);padding:.5em .9em;border-radius:0 8px 8px 0;margin:1em 0}
.missing{border-left-style:dashed;background:transparent;border-color:var(--muted);color:var(--muted)}
.note-h{font-size:12px;color:var(--muted);margin-bottom:.2em}
.note-b{white-space:pre-wrap;overflow-wrap:anywhere}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:8px;margin:1em 0}
.tile{border:1px solid var(--line);border-radius:10px;padding:8px 12px;min-width:0}
.tile-v{font-size:19px;font-weight:650;letter-spacing:-.01em;overflow-wrap:anywhere;line-height:1.3}
.tile-l{color:var(--muted);font-size:12px}
.meter{margin:1em 0}
.meter-l{display:flex;gap:10px;align-items:baseline;justify-content:space-between;font-size:14px}
.meter-l span{color:var(--muted)}
.meter-t,.bar-t{display:block;background:var(--chip);border-radius:999px;overflow:hidden}
.meter-t{height:10px;margin-top:4px}
.meter-f{height:100%;background:var(--ok);border-radius:999px}
.bars{margin:1em 0;max-width:560px}
.bars-h{font-size:13px;font-weight:600;margin-bottom:4px}
.bar{display:grid;grid-template-columns:110px 1fr 64px;gap:10px;align-items:center;font-size:13px;padding:2px 0}
.bar-t{height:8px}
.bar-f{display:block;height:100%;background:var(--accent);border-radius:999px}
.bar-high{background:var(--high)}.bar-medium{background:var(--medium)}.bar-low{background:var(--low)}
.bar-v{text-align:right;font-variant-numeric:tabular-nums;color:var(--muted)}
.tools{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin:0 0 6px}
.tools .info{color:var(--muted);font-size:12.5px;margin-left:auto}
.tools button[aria-pressed="true"]{background:var(--accent-soft);border-color:var(--accent);color:var(--accent)}
.tools .facet{border-radius:999px;padding:2px 10px;font-size:12.5px}
.scroll{overflow-x:auto;border:1px solid var(--line);border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{padding:6px 10px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line);overflow-wrap:break-word}
tbody tr:last-child td{border-bottom:0}
th{background:var(--chip);font-weight:600;white-space:nowrap;position:sticky;top:0}
th.sortable{cursor:pointer;user-select:none}
th.sortable:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
th[aria-sort="ascending"]::after{content:" ▲";font-size:10px}
th[aria-sort="descending"]::after{content:" ▼";font-size:10px}
.num{text-align:right;font-variant-numeric:tabular-nums}
td .ref{font:.86em ui-monospace,SFMono-Regular,Consolas,monospace;white-space:nowrap}
tr.x,tr.f{display:none}
.more{margin-top:6px}
.tag{display:inline-block;border-radius:999px;padding:0 9px;font-size:12px;font-weight:600;white-space:nowrap;background:var(--chip);color:var(--muted)}
.tag-high{background:var(--high-soft);color:var(--high)}
.tag-medium,.tag-to-do{background:var(--medium-soft);color:var(--medium)}
.tag-low{background:var(--low-soft);color:var(--low)}
.tag-ready{background:var(--ok-soft);color:var(--ok)}
.diagram{margin:1em 0;border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.diagram figcaption{font-size:13px;font-weight:600;margin-bottom:6px}
.diagram .mm{overflow:auto;background:#fff;border-radius:8px}
.diagram .mm svg{max-width:none;height:auto}
.diagram summary{cursor:pointer;color:var(--muted);font-size:12.5px}
.diagram pre{background:var(--code);padding:10px;border-radius:8px;overflow:auto;font-size:12px;max-height:320px}
mark{background:#ffe58a;color:#1d2330;border-radius:2px}
@media (max-width:900px){.layout{grid-template-columns:minmax(0,1fr);gap:12px}#toc{position:static;max-height:none;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:8px}.cover,.sec{padding:14px 16px}#q{width:100%}.controls{margin-left:0;width:100%}}
@media print{
  :root{--bg:#fff;--panel:#fff;--ink:#000;--muted:#444;--line:#bbb;--chip:#eee;--code:#f2f2f2}
  body{font-size:10.5pt}
  .top,#toc,.tools,.more,.anchor,.fold::before{display:none!important}
  .layout{display:block;padding:0;max-width:none}
  .cover,.sec{border:0;padding:0;margin:0 0 18pt;border-radius:0}
  .sec.closed .body{display:block!important}
  tr.x,tr.f{display:table-row!important}
  .scroll{overflow:visible;border:0}
  th{position:static}
  h2,h3{break-after:avoid}
  tr,.tile,.note,.diagram{break-inside:avoid}
  a{color:inherit}
  .diagram details{display:none}
}
</style>
</head>
<body>
<div class="top">
  <div><strong>__TITLE__</strong><div class="meta">HandOff247 __VERSION__ · __DATE__</div></div>
  <div class="controls">
    <input id="q" type="search" placeholder="Search the report ( / )" aria-label="Search the report">
    <button type="button" id="b-fold">Collapse all</button>
    <button type="button" id="b-theme">Dark</button>
    <button type="button" id="b-print">Print / PDF</button>
  </div>
</div>
<div class="layout">
<nav id="toc" aria-label="Contents"><ol>__TOC__</ol></nav>
<main>
<section class="cover">
  <h1>__TITLE__</h1>
  <dl>__CONTROL__</dl>
  <p>Every section is present in every report of this form; when nothing was found, the section says so. The same content is in REPORT.md and report.json.</p>
</section>
__BODY__
</main>
</div>
<script src="__MERMAID__"></script>
<script>
(function () {
  'use strict';
  const PAGE = 20;
  const $ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const root = document.documentElement;
  const el = (tag, props, text) => { const e = document.createElement(tag); Object.assign(e, props || {}); if (text != null) e.textContent = text; return e; };

  // ---- theme
  const dark = () => root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  const themeBtn = document.getElementById('b-theme');
  const paint = () => { themeBtn.textContent = dark() ? 'Light' : 'Dark'; };
  try { const saved = localStorage.getItem('handoff247-theme'); if (saved) root.dataset.theme = saved; } catch (e) {}
  themeBtn.onclick = () => { root.dataset.theme = dark() ? 'light' : 'dark'; try { localStorage.setItem('handoff247-theme', root.dataset.theme); } catch (e) {} paint(); };
  paint();
  document.getElementById('b-print').onclick = () => window.print();

  // ---- folding
  const secs = $('.sec');
  const setOpen = (sec, open) => { sec.classList.toggle('closed', !open); sec.querySelector('.fold').setAttribute('aria-expanded', open); };
  const foldBtn = document.getElementById('b-fold');
  const paintFold = () => { foldBtn.textContent = secs.some(s => !s.classList.contains('closed')) ? 'Collapse all' : 'Expand all'; };
  secs.forEach(sec => { sec.querySelector('.fold').onclick = () => { setOpen(sec, sec.classList.contains('closed')); paintFold(); }; });
  foldBtn.onclick = () => { const open = !secs.some(s => !s.classList.contains('closed')); secs.forEach(s => setOpen(s, open)); paintFold(); };
  const openTarget = () => { const t = location.hash && document.getElementById(location.hash.slice(1)); const sec = t && t.closest('.sec'); if (sec) { setOpen(sec, true); paintFold(); t.scrollIntoView(); } };
  addEventListener('hashchange', openTarget);

  // ---- tables: sort, filter, facets, paging, CSV
  const tables = $('.tbl[data-name]').map(box => {
    const table = box.querySelector('table'), body = table.tBodies[0];
    const rows = Array.from(body.rows);
    const st = {box, rows, text: rows.map(r => r.textContent.toLowerCase()), q: '', facets: {}, all: rows.length <= PAGE, global: ''};
    const tools = box.querySelector('.tools');
    const heads = Array.from(table.tHead.rows[0].cells);
    if (rows.length > 5) {
      const f = el('input', {type: 'search', placeholder: 'Filter these rows'}); f.setAttribute('aria-label', 'Filter the rows of ' + box.dataset.name);
      f.oninput = () => { st.q = f.value.trim().toLowerCase(); apply(st); };
      tools.append(f);
    }
    heads.forEach((th, i) => {
      if (th.dataset.facet && rows.length > 1) {
        const values = Array.from(new Set(rows.map(r => r.cells[i].textContent.trim()))).filter(Boolean);
        if (values.length > 1 && values.length <= 8) values.forEach(v => {
          const b = el('button', {type: 'button', className: 'facet'}, v); b.setAttribute('aria-pressed', 'false'); b.title = th.textContent + ': ' + v;
          b.onclick = () => { const on = st.facets[i] === v; st.facets[i] = on ? null : v;
            $('.facet', tools).forEach(o => { if (o.dataset.col === String(i)) o.setAttribute('aria-pressed', !on && o === b); }); apply(st); };
          b.dataset.col = i; tools.append(b);
        });
      }
      if (rows.length > 1) {
        th.classList.add('sortable'); th.tabIndex = 0; th.setAttribute('aria-sort', 'none');
        const sort = () => {
          const dir = th.getAttribute('aria-sort') === 'ascending' ? -1 : 1;
          heads.forEach(h => h.setAttribute('aria-sort', 'none')); th.setAttribute('aria-sort', dir > 0 ? 'ascending' : 'descending');
          const key = r => { const c = r.cells[i]; return c.dataset.v !== undefined && c.dataset.v !== '' && !isNaN(c.dataset.v) ? Number(c.dataset.v) : c.textContent.trim().toLowerCase(); };
          const cmp = (a, b) => typeof a === typeof b ? (a < b ? -1 : a > b ? 1 : 0) : (typeof a === 'number' ? -1 : 1);
          const order = st.rows.map((r, n) => [key(r), n, r]).sort((a, b) => dir * cmp(a[0], b[0]) || a[1] - b[1]);
          st.rows = order.map(o => o[2]); st.text = st.rows.map(r => r.textContent.toLowerCase());
          st.rows.forEach(r => body.append(r)); apply(st);
        };
        th.onclick = sort; th.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); sort(); } };
      }
    });
    st.info = el('span', {className: 'info'}); st.info.setAttribute('aria-live', 'polite'); tools.append(st.info);
    const csv = el('button', {type: 'button'}, 'CSV'); csv.title = 'Download the rows that are shown as CSV';
    csv.onclick = () => {
      const q = v => '"' + v.replace(/\s+/g, ' ').trim().replace(/"/g, '""') + '"';
      const lines = [heads.map(h => q(h.textContent))].concat(st.rows.filter(r => !r.classList.contains('f')).map(r => Array.from(r.cells).map(c => q(c.textContent))));
      const a = el('a', {href: URL.createObjectURL(new Blob(['﻿' + lines.map(l => l.join(',')).join('\r\n')], {type: 'text/csv'})), download: box.dataset.name + '.csv'});
      document.body.append(a); a.click(); a.remove();
    };
    tools.append(csv);
    st.more = el('button', {type: 'button', className: 'more'}); st.more.onclick = () => { st.all = !st.all; apply(st); };
    box.append(st.more);
    apply(st);
    return st;
  });
  function apply(st) {
    let shown = 0, match = 0;
    const filtering = st.q || st.global || Object.values(st.facets).some(Boolean);
    st.rows.forEach((r, n) => {
      const ok = (!st.q || st.text[n].includes(st.q)) && (!st.global || st.text[n].includes(st.global)) &&
        Object.entries(st.facets).every(([i, v]) => !v || r.cells[i].textContent.trim() === v);
      r.classList.toggle('f', !ok);
      if (ok) match++;
      const hide = ok && !st.all && !filtering && match > PAGE;
      r.classList.toggle('x', hide);
      if (ok && !hide) shown++;
    });
    st.match = match;
    st.info.textContent = filtering ? match + ' of ' + st.rows.length + ' rows match' : (shown < st.rows.length ? shown + ' of ' + st.rows.length + ' rows' : st.rows.length + ' rows');
    st.more.hidden = filtering || st.rows.length <= PAGE;
    st.more.textContent = st.all ? 'Show the first ' + PAGE + ' rows' : 'Show all ' + st.rows.length + ' rows';
  }

  // ---- search across the report
  const q = document.getElementById('q');
  const prose = secs.map(sec => $('.body > p, .note, .missing, .tbl > .empty, h3', sec).map(n => n.textContent.toLowerCase()).join('\n'));
  q.oninput = () => {
    const term = q.value.trim().toLowerCase();
    tables.forEach(st => { st.global = term; apply(st); });
    secs.forEach((sec, n) => {
      const li = document.querySelector('#toc a[href="#' + sec.id + '"]').parentElement, badge = li.querySelector('.hits');
      const hits = term ? tables.filter(st => sec.contains(st.box)).reduce((a, st) => a + st.match, 0) + (prose[n].includes(term) ? 1 : 0) : 0;
      badge.hidden = !term || !hits; badge.textContent = hits; li.classList.toggle('dim', !!term && !hits);
      if (term && hits) setOpen(sec, true);
    });
    paintFold();
  };
  addEventListener('keydown', e => { if (e.key === '/' && !/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName)) { e.preventDefault(); q.focus(); } });

  // ---- contents: mark the section in view
  const links = new Map(secs.map(s => [s, document.querySelector('#toc a[href="#' + s.id + '"]')]));
  if ('IntersectionObserver' in window) {
    const seen = new Set();
    const io = new IntersectionObserver(es => {
      es.forEach(e => e.isIntersecting ? seen.add(e.target) : seen.delete(e.target));
      const first = secs.find(s => seen.has(s));
      links.forEach((a, s) => a.classList.toggle('on', s === first));
    }, {rootMargin: '-64px 0px -55% 0px'});
    secs.forEach(s => io.observe(s));
  }

  // ---- diagrams
  const figs = $('.diagram');
  if (window.mermaid && figs.length) {
    mermaid.initialize({startOnLoad: false, securityLevel: 'strict', theme: 'default', flowchart: {htmlLabels: true, useMaxWidth: false, wrappingWidth: 320}});
    figs.forEach((fig, n) => {
      mermaid.render('mm' + n, fig.querySelector('pre').textContent).then(r => { fig.querySelector('.mm').innerHTML = r.svg; })
        .catch(() => { fig.querySelector('details').open = true; });
    });
  } else figs.forEach(fig => { fig.querySelector('details').open = true; fig.querySelector('summary').textContent += ' — the drawing needs network access'; });

  openTarget();
})();
</script>
</body>
</html>
"""
