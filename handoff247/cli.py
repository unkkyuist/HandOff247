"""Command line: build a pack, create/extend the notes file, check documentation coverage."""
from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

from . import __version__, leaving, summarize, translate, workspace
from .build import write_pack
from .notes import DEFAULT_NAME, load, skeleton, update
from .pipeline import analyze_project


def _common(p: argparse.ArgumentParser) -> None:
    p.add_argument("project", nargs="?", default=".", help="project folder to analyze (default: current folder)")
    p.add_argument("--name", help="project name shown in the pack (default: folder name)")
    p.add_argument("--notes", help=f"notes file (default: <project>/{DEFAULT_NAME})")
    p.add_argument("--exclude", action="append", default=[], metavar="GLOB",
                   help="skip matching paths (repeatable; also read from <project>/.handoffignore)")


def _notes_path(args) -> Path:
    return Path(args.notes) if args.notes else Path(args.project) / DEFAULT_NAME


COMMANDS = ("go", "build", "report", "notes", "check", "mcp", "trace")
REPORT_FORMATS = ("md", "html", "json")


def _formats(text: str) -> tuple[str, ...]:
    """argparse type for --format: one or more of md, html, json, or all."""
    asked = [x.strip().lower() for x in text.split(",") if x.strip()]
    if asked == ["all"]:
        return REPORT_FORMATS
    bad = [x for x in asked if x not in REPORT_FORMATS]
    if bad or not asked:
        raise argparse.ArgumentTypeError(f"{text!r}: choose from {', '.join(REPORT_FORMATS)} or all (comma-separated)")
    return tuple(f for f in REPORT_FORMATS if f in asked)


def _report(args) -> int:
    """Write the standard report (REPORT.md, report.html, report.json) without the rest of the pack."""
    from . import report
    from .build import REPORT_FILES, write_report
    root = Path(args.project)
    if not root.is_dir():
        print(f"error: {root} is not a folder", file=sys.stderr)
        return 2
    project = analyze_project(root, args.name, args.exclude)
    out = Path(args.out) if args.out else Path.cwd() / "handoff" / project.name
    if _out_is_project(root, out):
        return 2
    notes_path = _notes_path(args)
    notes = load(notes_path)
    label = notes_path.name if notes_path.parent.resolve() == root.resolve() else notes_path.as_posix()
    if args.stdout:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:      # nothing is kept: the text goes to the terminal
            info = write_report(project, Path(tmp), notes, "plain", "", args.date, label, (args.stdout,))
            print(info["written"][0].read_text(encoding="utf-8"), end="")
    else:
        info = write_report(project, out, notes, args.links, args.link_base, args.date, label, args.format)
        print(report.to_text(info["report"]))
        print("wrote " + ", ".join(str(p) for p in info["written"]))
        if args.open and "html" in args.format:
            import webbrowser
            webbrowser.open((out / REPORT_FILES["html"]).resolve().as_uri())
    if args.fail_on and report.fails(info["report"], args.fail_on):
        print(f"error: a finding of priority {args.fail_on} or above is open", file=sys.stderr)
        return 1
    return 0


def _summary_args(p: argparse.ArgumentParser) -> None:
    g = p.add_argument_group("summaries written by a language model (optional)")
    g.add_argument("--summarize", action="store_true",
                   help="ask the Codex CLI you are signed in to for a short description of each code file without a note "
                        "(labelled as model-written; never counted as a note)")
    g.add_argument("--model", help="model for Codex (default: Codex's own default)")
    g.add_argument("--jobs", type=int, default=3, help="requests to run at the same time (default 3)")
    g.add_argument("--limit", type=int, default=0, help="summarize at most this many files in this run (0 = all)")


summaries = summarize.prepare


def _iso_date(text: str) -> str:
    """argparse type for --date: the pack prints this text as its date, so it has to be one."""
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            raise ValueError(text)
        datetime.date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a date; expected YYYY-MM-DD") from None
    return text


def _positive_int(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be 1 or more")
    return value


def _out_is_project(root: Path, out: Path) -> bool:
    """True when the pack would land in the project root: its fixed names (README.md, index.html,
    wiki/) would replace the project's own files and the next run would analyse the pack as source."""
    if out.resolve() != root.resolve():
        return False
    print("error: --out is the project folder itself; the pack would overwrite files such as README.md there. "
          f"Choose a sub-folder, for example {root / 'docs' / 'handoff'}", file=sys.stderr)
    return True


def _print_readiness(rows: list[dict]) -> None:
    ok, total = leaving.score(rows)
    print(f"handover checklist: {ok} of {total} ready")
    for r in rows:
        mark = {"ok": "[x]", "todo": "[ ]", "na": "[-]"}[r["state"]]
        print(f"  {mark} {r['label']}" + (f" ({r['detail']})" if r["detail"] and r["state"] != "ok" else ""))


def _go(args) -> int:
    """One step for a person about to leave: notes file, pack, and what is still open."""
    root = Path(args.project)
    if not root.is_dir():
        print(f"error: {root} is not a folder", file=sys.stderr)
        return 2
    date = args.date or datetime.date.today().isoformat()
    ws_out = Path(args.out) if args.out else root / "handoff"
    if args.out and _out_is_project(root, ws_out):  # before anything is written, the notes file included
        return 2
    as_workspace = args.workspace or (not args.single and workspace.is_workspace(root, ws_out))
    if as_workspace:
        data = workspace.build_workspace(root, ws_out, date, args.exclude, summaries_for=args)
        if not data["projects"] and not data["failed"]:
            print(f"error: no project found under {root} (use --single to treat the folder itself as one)", file=sys.stderr)
            return 2
        warn = [(x["name"], workspace.attention(x)) for x in data["projects"]]
        warn = [(n, a) for n, a in warn if a]
        print(f"\nHandOff247 {__version__}: {len(data['projects'])} project(s) documented"
              + (f", {len(data['failed'])} failed" if data["failed"] else "")
              + (f", {len(data['unrecognised'])} folder(s) not recognised as projects" if data["unrecognised"] else ""))
        if warn:
            print("before the computer goes away:")
            for n, a in warn:
                print(f"  {n}: " + "; ".join(a))
        index = ws_out / "index.html"
        print(f"open {index}")
        print(f"notes to fill: each project's {DEFAULT_NAME}, or {ws_out / 'notes'} for projects that had none; then run this again")
    else:
        project = analyze_project(root, None, args.exclude)
        notes_path = root / DEFAULT_NAME
        added, _, existing = update(notes_path, project)
        out = Path(args.out) if args.out else root / "docs" / "handoff"
        notes = load(notes_path)
        summaries(project, notes, summarize.cache_path(notes_path), args)
        info = write_pack(project, out, notes, "auto", "", date, DEFAULT_NAME)
        print(f"HandOff247 {__version__}: {info['files']} files, {len(info['diagrams'])} diagrams "
              f"({', '.join(info['diagrams']) or 'none'}), {len(info['pages'])} pages")
        found = info["report"]["summary"]["findings"]
        print("report: " + ", ".join(f"{n} {p.lower()}" for p, n in found.items())
              + " priority finding(s) open (REPORT.md, report.html, report.json)")
        if info["user_types"] or info["screens"]:
            print(f"users: {info['user_types']} user type(s), {info['screens']} screen(s), {info['features']} feature(s) "
                  f"(USERS.md, Users tab; ask with `handoff247 trace`)")
        print(f"ontology: {info['entities']} things, {info['relations']} relations (ontology.json, Graph tab); "
              f"wiki: {info['wiki_pages']} pages (wiki/, llms.txt)")
        print(f"notes: {notes_path} ({'created' if not existing else f'{added} heading(s) added'})")
        _print_readiness(info["readiness"])
        todo_topics = [k for k, _ in skeleton(project) if k.startswith(("Project", "Topic: ")) and not notes.get(k)]
        if todo_topics:
            print(f"next: answer these in {notes_path.name}, then run this again:")
            for k in todo_topics:
                print(f"  ## {k}")
        if info["untranslated"]:
            print(f"  ## Translations ({info['untranslated']} text(s) need an English version)")
        index = out / "index.html"
        print(f"open {index}")
    if args.open:
        import webbrowser
        webbrowser.open(index.resolve().as_uri())
    return 0


def _trace(args) -> int:
    """Answer a successor's question from the command line: the same answers the MCP tools give."""
    import json

    from .explore import Explorer, format_feature, format_find
    root = Path(args.project)
    if not root.is_dir():
        print(f"error: {root} is not a folder", file=sys.stderr)
        return 2
    question = " ".join(args.words).strip()
    if args.words and not question and not (args.user or args.feature or args.asset or args.impact):
        print("error: the question is empty; give the user's words, or use --user, --feature, --asset or --impact",
              file=sys.stderr)
        return 2
    project = analyze_project(root, None, args.exclude)
    notes = load(Path(args.notes) if args.notes else root / DEFAULT_NAME)
    translate.apply(project, notes.translations())
    ex = Explorer(project, notes)
    try:
        if args.feature:
            data, text = ex.feature(args.feature), None
            text = format_feature(data)
        elif args.asset:
            data, text = ex.asset(args.asset), None
        elif args.impact:
            path, _, line = args.impact.partition(":")
            if len(path) == 1 and line:                 # C:\x\y.py:12 -> keep the drive letter with the path
                rest, _, line = line.rpartition(":") if ":" in line else (line, "", "")
                path = path + ":" + rest
            data, text = ex.impact(path, int(line) if line.isdigit() else 0, args.symbol or ""), None
        elif question:
            user = args.user or ""
            if user and user not in ex.users_by_name:
                # same lookup as user_flow, so a mistyped --user stops here too instead of tagging every
                # candidate relative to a user type that does not exist
                known = [n for n in ex.users_by_name if n.lower() == user.lower()]
                if not known:
                    raise KeyError(f"no user type {user!r}; known: {', '.join(ex.users_by_name) or 'none found'}")
                user = known[0]
            data = ex.find(question, user, args.limit)
            text = format_find(data)
        elif args.user:
            data, text = ex.user_flow(args.user), None
        else:
            data, text = ex.users(), None
    except KeyError as e:
        print(f"error: {e.args[0]}", file=sys.stderr)
        return 2
    print(json.dumps(data, ensure_ascii=False, indent=1) if args.json or text is None else text)
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] not in COMMANDS and not argv[0].startswith("-"):
        if not Path(argv[0]).exists():              # a mistyped command would otherwise be reported as a missing folder
            print(f"error: {argv[0]} is not a folder and not a command (commands: {', '.join(COMMANDS)})", file=sys.stderr)
            return 2
        argv.insert(0, "go")                        # handoff247 <folder> is the one-step form
    ap = argparse.ArgumentParser(prog="handoff247", description="Turn a project folder into a handoff pack: "
                                 "diagrams, structure, comments, how the tools connect, and a handover checklist. "
                                 "`handoff247 <folder>` does everything in one step.")
    ap.add_argument("--version", action="version", version=f"HandOff247 {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    go = sub.add_parser("go", help="one step: create or extend the notes file, build the pack, list what is left; "
                        "a folder of projects gets one pack per project plus an index")
    go.add_argument("project", nargs="?", default=".", help="a project folder, or a folder that holds projects")
    go.add_argument("-o", "--out", help="output folder (default: <project>/docs/handoff, or <folder>/handoff for several projects)")
    go.add_argument("--single", action="store_true", help="treat the folder as one project")
    go.add_argument("--workspace", action="store_true", help="treat the folder as a set of projects")
    go.add_argument("--date", type=_iso_date, metavar="YYYY-MM-DD", help="date printed in the pack (default: today)")
    go.add_argument("--exclude", action="append", default=[], metavar="GLOB", help="skip matching paths (repeatable)")
    go.add_argument("--open", action="store_true", help="open the result in the browser")
    _summary_args(go)
    b = sub.add_parser("build", help="analyze the project and write the handoff pack")
    _common(b)
    b.add_argument("-o", "--out", help="output folder (default: ./handoff/<name>)")
    b.add_argument("--links", choices=["auto", "relative", "url", "plain"], default="auto",
                   help="how file:line references link to source (auto: relative inside the project, GitHub blob URL otherwise)")
    b.add_argument("--link-base", default="", help="URL prefix for source links, e.g. https://github.com/me/repo/blob/main/")
    b.add_argument("--date", type=_iso_date, metavar="YYYY-MM-DD", help="date printed in the pack (default: today); pin it in CI for stable diffs")
    _summary_args(b)
    r = sub.add_parser("report", help="write the standard hand-over report: the same numbered sections for every project, "
                       "as Markdown, as an interactive HTML page and as JSON")
    _common(r)
    r.add_argument("-o", "--out", help="output folder (default: ./handoff/<name>)")
    r.add_argument("--format", type=_formats, default=REPORT_FORMATS, metavar="LIST",
                   help="which forms to write: md, html, json, or all (comma-separated; default all)")
    r.add_argument("--stdout", choices=REPORT_FORMATS, metavar="FORM",
                   help="print one form (md, html or json) instead of writing files")
    r.add_argument("--fail-on", choices=["high", "medium", "low"],
                   help="exit with 1 when a finding of this priority or above is open (for CI)")
    r.add_argument("--links", choices=["auto", "relative", "url", "plain"], default="auto",
                   help="how file:line references link to source (as for build)")
    r.add_argument("--link-base", default="", help="URL prefix for source links")
    r.add_argument("--date", type=_iso_date, metavar="YYYY-MM-DD", help="date printed in the report (default: today)")
    r.add_argument("--open", action="store_true", help="open report.html in the browser")
    n = sub.add_parser("notes", help="create the notes file or add headings for new files/modes/folders")
    _common(n)
    c = sub.add_parser("check", help="report what is still undocumented; non-zero exit below --min")
    _common(c)
    c.add_argument("--min", type=float, default=0.0, help="minimum share (0-100) of files with notes")
    m = sub.add_parser("mcp", help="run an MCP server (stdio) so an AI agent can read the ontology and source "
                       "and write notes; add it to Codex or Claude Code as a command")
    m.add_argument("project", nargs="?", default="", help="default project folder for the tools (optional)")
    tr = sub.add_parser("trace", help="answer a question about the application from a user's side: start from a user's "
                        "words, a user type, a feature, an asset or a code file (no pack is written)")
    tr.add_argument("project", help="project folder to analyze")
    tr.add_argument("words", nargs="*", help="what the user said, or the words they see on the screen")
    tr.add_argument("--user", help="the requester's user type; alone, it prints that user type's whole flow")
    tr.add_argument("--feature", metavar="ID", help="everything about one feature: a route id, handler name or path")
    tr.add_argument("--asset", metavar="NAME", help="an asset (file, upload field, generated file) or a table name")
    tr.add_argument("--impact", metavar="PATH[:LINE]", help="which features, screens and user types a file or line reaches")
    tr.add_argument("--symbol", help="with --impact: a function name in that file")
    tr.add_argument("--limit", type=_positive_int, default=8, help="maximum candidates for a request (default 8)")
    tr.add_argument("--json", action="store_true", help="print the full answer as JSON")
    tr.add_argument("--notes", help=f"notes file (default: <project>/{DEFAULT_NAME})")
    tr.add_argument("--exclude", action="append", default=[], metavar="GLOB", help="skip matching paths (repeatable)")
    args, extra = ap.parse_known_args(argv)
    if extra:
        # trace takes the user's words before or after its options; argparse only collects the ones before
        if args.cmd == "trace" and not any(e.startswith("-") for e in extra):
            args.words = list(args.words) + extra
        else:
            ap.error("unrecognized arguments: " + " ".join(extra))
    if args.cmd == "go":
        return _go(args)
    if args.cmd == "trace":
        return _trace(args)
    if args.cmd == "report":
        return _report(args)
    if args.cmd == "mcp":
        from . import mcp
        return mcp.serve(args.project or None)

    root = Path(args.project)
    if not root.is_dir():
        print(f"error: {root} is not a folder", file=sys.stderr)
        return 2
    project = analyze_project(root, args.name, args.exclude)
    notes_path = _notes_path(args)

    if args.cmd == "build":
        out = Path(args.out) if args.out else Path.cwd() / "handoff" / project.name
        if _out_is_project(root, out):
            return 2
        notes = load(notes_path)
        summaries(project, notes, summarize.cache_path(notes_path), args)
        label = notes_path.name if notes_path.parent.resolve() == root.resolve() else notes_path.as_posix()
        info = write_pack(project, out, notes, args.links, args.link_base, args.date, label)
        L = project.links
        print(f"HandOff247 {__version__}: {info['files']} files, {info['edges']} links, "
              f"{len({m['name'] for m in L['modes']})} modes, {sum(len(t['ops']) for t in L['tables'])} operations, "
              f"{len(L['routes'])} routes, {len(L['mcp_tools'])} MCP tools")
        print(f"diagrams: {', '.join(info['diagrams']) or 'none'} · source links: {info['links']}")
        print(f"ontology: {info['entities']} things, {info['relations']} relations · wiki: {info['wiki_pages']} pages")
        if info["applied"] or info["untranslated"] or info["unused"]:
            print(f"translations: {info['applied']} used, {info['untranslated']} text(s) still in another language"
                  + (f", {info['unused']} row(s) no longer match the code" if info["unused"] else ""))
        print(f"wrote {out}{'' if notes_path.exists() else f'  (no notes file yet: run handoff247 notes {args.project})'}")
        return 0
    if args.cmd == "notes":
        added, rows, existing = update(notes_path, project)
        print(f"{notes_path}: {added} heading(s) added, {existing} already there. Existing text was not changed.")
        if rows:
            print(f"{rows} comment(s) or heading(s) in another language listed under ## Translations; fill the English column.")
        stale = load(notes_path).stale(project)
        if stale:
            print("headings for items that no longer exist (kept, review by hand):")
            for s in stale:
                print(f"  ## {s}")
        return 0
    # check
    notes = load(notes_path)
    items = skeleton(project)
    file_items = [k for k, _ in items if k.startswith("File: ")]
    filled = [k for k in file_items if notes.get(k)]
    share = 100.0 * len(filled) / len(file_items) if file_items else 100.0
    print(f"notes: {notes_path} ({'found' if notes_path.exists() else 'missing'})")
    print(f"files with notes: {len(filled)}/{len(file_items)} ({share:.0f}%)")
    for key in ("Project",):
        print(f"{key}: {'ok' if notes.get(key) else 'TODO'}")
    topics = [k for k, _ in items if k.startswith("Topic: ")]
    for k in topics:
        print(f"{k}: {'ok' if notes.get(k) else 'TODO'}")
    foreign = translate.texts(project)
    if foreign:
        have = {translate.norm(o) for o in notes.translations()}
        print(f"translations: {sum(x in have for x in foreign)}/{len(foreign)} texts in another language have an English version")
    from .render_md import Pages, Linker
    pages = Pages(project, {}, notes, Linker("plain"), notes_path.name, "")
    gaps = pages.undocumented()
    project.links.setdefault("untranslated", [x for x in foreign if x not in {translate.norm(o) for o in notes.translations()}])
    _print_readiness(pages.ready())
    if gaps:
        print("most important undocumented files:")
        for g in gaps[:15]:
            print(f"  {g}")
    stale = notes.stale(project)
    if stale:
        print("stale headings:")
        for s in stale:
            print(f"  ## {s}")
    return 1 if share < args.min else 0
