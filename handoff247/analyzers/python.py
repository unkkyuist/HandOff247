"""Python analyzer built on the standard ``ast`` module (no code is executed)."""
from __future__ import annotations

import ast
import io
import re
import tokenize

from ..lexer import first_sentence
from ..model import Fact, FileInfo, Symbol

SUBPROCESS_FUNCS = {"run", "Popen", "call", "check_call", "check_output", "system", "execv", "execvp",
                    "spawnv", "startfile", "create_subprocess_exec", "create_subprocess_shell"}
ROUTE_DECOS = {"route", "get", "post", "put", "delete", "patch", "websocket"}


def _name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Call):
        return _name(node.func)
    return ""


def _dotted(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = _dotted(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    return ""


def _lit(node: ast.AST) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _render_cmd(node: ast.AST) -> str:
    """Readable rendering of a subprocess argument (literals kept, variables shown as {name})."""
    if isinstance(node, (ast.List, ast.Tuple)):
        parts = []
        for el in node.elts:
            if isinstance(el, ast.Starred):
                parts.append("{*" + (_dotted(el.value) or "…") + "}")
            elif _lit(el) is not None:
                parts.append(_lit(el))
            elif isinstance(el, ast.Call) and _name(el.func) == "str" and el.args:
                parts.append("{" + (_dotted(el.args[0]) or "…") + "}")
            else:
                parts.append("{" + (_dotted(el) or "…") + "}")
        return " ".join(parts)
    if _lit(node) is not None:
        return _lit(node)
    if isinstance(node, ast.JoinedStr):
        out = ""
        for v in node.values:
            if isinstance(v, ast.Constant):
                out += str(v.value)
            else:
                out += "{" + (_dotted(getattr(v, "value", v)) or "…") + "}"
        return out
    return "{" + (_dotted(node) or "…") + "}"


def _kw(call: ast.Call, name: str) -> ast.AST | None:
    return next((k.value for k in call.keywords if k.arg == name), None)


def _binding_counts(tree: ast.Module, names: set[str]) -> dict[str, int]:
    """How many times each name is bound anywhere in the file, in any scope: assignment targets of
    every kind, parameters, imports, ``def`` / ``class`` names, and assignments to ``<name>.url_prefix``
    or ``<name>.prefix``. A name that is bound more than once may not be the object it looks like."""
    counts = dict.fromkeys(names, 0)

    def hit(name: str) -> None:
        if name in counts:
            counts[name] += 1

    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            if isinstance(node.ctx, (ast.Store, ast.Del)):
                hit(node.id)
        elif isinstance(node, ast.arg):
            hit(node.arg)
        elif isinstance(node, ast.alias):
            hit((node.asname or node.name).split(".")[0])
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            hit(node.name)
        elif isinstance(node, ast.ExceptHandler):
            hit(node.name or "")
        elif isinstance(node, ast.Attribute):
            if (isinstance(node.ctx, (ast.Store, ast.Del)) and isinstance(node.value, ast.Name)
                    and node.attr in ("url_prefix", "prefix")):
                hit(node.value.id)
    return counts


def _registered_object(call: ast.Call) -> ast.AST | None:
    """The blueprint / router argument of a ``register_blueprint`` / ``include_router`` call, given
    by position or by keyword (``blueprint=`` / ``router=``)."""
    if call.args:
        return call.args[0]
    return _kw(call, "blueprint" if call.func.attr == "register_blueprint" else "router")


def _blueprint_prefixes(tree: ast.Module) -> dict[str, dict]:
    """Names bound at module level to a Flask ``Blueprint`` / FastAPI ``APIRouter`` in this file
    (by a plain or an annotated assignment). For each name:

        router     True for an ``APIRouter``
        state      "applied": the URL prefix is certain and is in ``prefix`` (it may be empty);
                   "unregistered": no registration of the name was found in this file;
                   "uncertain": it is registered in this file, but the prefix cannot be relied on
        prefix     the certain prefix (state "applied" only)
        declared   the literal constructor prefix that was not applied (other states; "" when none
                   or when the name is bound more than once)
        name       the blueprint's own name, the literal first argument of ``Blueprint(...)``, which
                   is what ``url_for("<name>.<handler>")`` uses ("" when not a literal or rebound)

    A prefix is certain only when the name is bound exactly once in the whole file, is not put into a
    collection or given a second name, its constructor prefix is absent or a string literal, and every
    registration of it in this file (``register_blueprint`` / ``include_router``, the object given by
    position or by keyword) gives the same literal value. With a computed prefix, two different
    values or a parent blueprint the route keeps the path as declared."""
    own: dict[str, str | None] = {}  # name -> literal constructor prefix ("" when none), None when computed
    routers: set[str] = set()
    flask_names: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
        elif isinstance(node, ast.AnnAssign):
            target = node.target
        else:
            continue
        if not (isinstance(target, ast.Name) and isinstance(node.value, ast.Call)):
            continue
        ctor = _name(node.value.func)
        if ctor not in ("Blueprint", "APIRouter"):
            continue
        name = target.id
        if name in own:
            continue
        value = _kw(node.value, "url_prefix" if ctor == "Blueprint" else "prefix")
        own[name] = "" if value is None else _lit(value)
        if ctor == "APIRouter":
            routers.add(name)
        else:
            first = node.value.args[0] if node.value.args else _kw(node.value, "name")
            flask_names[name] = (_lit(first) if first is not None else None) or ""
    counts = _binding_counts(tree, set(own))
    single = {name for name in own if counts[name] == 1}
    unresolved: set[str] = set()
    registered: dict[str, set[str]] = {}
    seen_registration: set[str] = set()
    for node in ast.walk(tree):
        # a name that is put into a collection, given a second name or looped over can be registered
        # through that other name, which is not followed
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            held = node.elts
        elif isinstance(node, ast.Dict):
            held = node.values
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            held = [node.value]
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
            held = [node.iter]
        else:
            held = []
        for h in held:
            if isinstance(h, ast.Name) and h.id in own:
                unresolved.add(h.id)
                seen_registration.add(h.id)
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in ("register_blueprint", "include_router")):
            continue
        obj = _registered_object(node)
        if not (isinstance(obj, ast.Name) and obj.id in own):
            continue
        name = obj.id
        seen_registration.add(name)
        flask = node.func.attr == "register_blueprint"
        value = _kw(node, "url_prefix" if flask else "prefix")
        if (flask == (name in routers) or own[name] is None or _dotted(node.func.value) in own
                or any(k.arg is None for k in node.keywords) or (value is not None and _lit(value) is None)):
            unresolved.add(name)  # wrong kind of registration, nested blueprint, **options or computed prefix
        elif value is None:
            registered.setdefault(name, set()).add(own[name])
        elif flask:
            registered.setdefault(name, set()).add(_lit(value))  # Flask: the registration prefix replaces
        else:
            registered.setdefault(name, set()).add(_lit(value) + own[name])  # FastAPI: plain concatenation
    out: dict[str, dict] = {}
    for name, prefix in own.items():
        info = {"router": name in routers, "state": "uncertain" if name in seen_registration else "unregistered",
                "prefix": "", "declared": "", "name": flask_names.get(name, "") if name in single else ""}
        seen = registered.get(name, set())
        if name in single and prefix is not None and name not in unresolved and len(seen) == 1:
            info["state"], info["prefix"] = "applied", next(iter(seen))
        elif name in single and prefix:
            info["declared"] = prefix
        out[name] = info
    return out


def _prefixed(prefix: str, path: str, plain: bool = False) -> str:
    """The route path under a prefix. ``plain`` is FastAPI (prefix and path are concatenated as they
    are); otherwise Flask, where an empty rule is the prefix itself and one slash joins the two."""
    if not prefix:
        return path
    if plain:
        return prefix + path
    if not path:
        return prefix
    return prefix.rstrip("/") + "/" + path.lstrip("/")


def _url_rule_views(call: ast.Call, funcs: dict, classes: dict) -> list[tuple[str, str, int]]:
    """(verb, handler name, handler line) for one ``add_url_rule`` call; empty when the view is not a
    function or a ``Class.as_view(...)`` defined exactly once at module level in the same file."""
    view = _kw(call, "view_func") or (call.args[2] if len(call.args) > 2 else None)
    methods = _kw(call, "methods")
    verbs = None
    if methods is not None:
        if not isinstance(methods, (ast.List, ast.Tuple)) or not all(_lit(e) for e in methods.elts):
            return []
        verbs = [_lit(e).upper() for e in methods.elts]
    if isinstance(view, ast.Name) and len(funcs.get(view.id, [])) == 1:
        return [(",".join(verbs) if verbs else "GET", view.id, funcs[view.id][0].lineno)]
    if (isinstance(view, ast.Call) and isinstance(view.func, ast.Attribute) and view.func.attr == "as_view"
            and isinstance(view.func.value, ast.Name) and len(classes.get(view.func.value.id, [])) == 1):
        body = classes[view.func.value.id][0].body
        if verbs is None:
            # Flask routes only the verbs of a class-level ``methods`` when add_url_rule names none
            own = [s.value for s in body
                   if (isinstance(s, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "methods" for t in s.targets))
                   or (isinstance(s, ast.AnnAssign) and s.value is not None
                       and isinstance(s.target, ast.Name) and s.target.id == "methods")]
            if own:
                if (len(own) != 1 or not isinstance(own[0], (ast.List, ast.Tuple))
                        or not all(_lit(e) for e in own[0].elts)):
                    return []
                verbs = [_lit(e).upper() for e in own[0].elts]
        out = []
        for sub in body:
            if (isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and sub.name in ("get", "post", "put", "delete", "patch")
                    and (verbs is None or sub.name.upper() in verbs)):
                out.append((sub.name.upper(), sub.name, sub.lineno))
        return out
    return []


def analyze(f: FileInfo, facts: list[Fact]) -> None:
    try:
        tree = ast.parse(f.text, filename=f.path)
    except (SyntaxError, ValueError) as e:
        f.skipped = f"python syntax error line {getattr(e, 'lineno', '?')}"
        return
    doc = ast.get_docstring(tree)
    if doc:
        f.summary, f.summary_source = first_sentence(" ".join(doc.split()), 300), "module docstring"
    else:
        head = []
        try:
            for tok in tokenize.generate_tokens(io.StringIO(f.text).readline):
                if tok.type == tokenize.COMMENT:
                    text = tok.string.lstrip("#").strip()
                    if text and not text.startswith("!") and "coding" not in text[:20]:
                        head.append(text)
                elif tok.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.ENCODING):
                    break
        except (tokenize.TokenError, IndentationError, SyntaxError):
            pass
        if head:
            f.summary, f.summary_source = first_sentence(" ".join(head), 300), "file comment"

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            kind = "class" if isinstance(node, ast.ClassDef) else "function"
            d = ast.get_docstring(node) or ""
            f.symbols.append(Symbol(node.name, kind, node.lineno, first_sentence(" ".join(d.split())),
                                    public=not node.name.startswith("_"), end_line=getattr(node, "end_lineno", node.lineno)))
            if isinstance(node, ast.ClassDef):
                for sub in node.body:
                    if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and not sub.name.startswith("_"):
                        sd = ast.get_docstring(sub) or ""
                        f.symbols.append(Symbol(sub.name, "method", sub.lineno, first_sentence(" ".join(sd.split())),
                                                parent=node.name, end_line=getattr(sub, "end_lineno", sub.lineno)))

    func_spans = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            func_spans.append((node.name, node.lineno, getattr(node, "end_lineno", node.lineno)))
    if func_spans:
        facts.append(Fact("func_spans", f.path, 1, {"spans": func_spans}))

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                f.imports.append((a.name, node.lineno))
        elif isinstance(node, ast.ImportFrom):
            mod = "." * node.level + (node.module or "")
            f.imports.append((mod, node.lineno))
            if node.level and not node.module:
                for a in node.names:
                    f.imports.append(("." * node.level + a.name, node.lineno))
        elif isinstance(node, ast.If):
            t = node.test
            if (isinstance(t, ast.Compare) and isinstance(t.left, ast.Name) and t.left.id == "__name__"
                    and t.comparators and _lit(t.comparators[0]) == "__main__"):
                facts.append(Fact("entry", f.path, node.lineno, {"style": "__main__ guard"}))
                if "entry" not in f.tags:
                    f.tags.append("entry")
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            f.strings.append((node.value, node.lineno))

    from_subprocess = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module in ("subprocess", "os", "asyncio"):
            from_subprocess.update(a.asname or a.name for a in node.names)
    blueprints = _blueprint_prefixes(tree)
    imported_roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            imported_roots.update((a.asname or a.name).split(".")[0] for a in node.names)
    top_funcs: dict[str, list[ast.AST]] = {}
    top_classes: dict[str, list[ast.ClassDef]] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            top_funcs.setdefault(node.name, []).append(node)
        elif isinstance(node, ast.ClassDef):
            top_classes.setdefault(node.name, []).append(node)

    def route_data(owner: str, verb: str, path: str, handler: str) -> dict:
        """Route fact data. Besides verb, path and handler:

        blueprint        the name the route is declared on, when this file binds it to a Blueprint / APIRouter
        blueprint_name   that blueprint's own name (``Blueprint("<name>", ...)``), when it is a literal
        router           True when it is an APIRouter
        prefix_state     "applied" (the path includes the certain prefix), "unregistered" or "uncertain"
                         (the path is as declared; see ``_blueprint_prefixes``)
        declared_prefix  the constructor prefix that was not applied
        imported_owner   the name the route is declared on, when it is imported into this file; what it
                         is (application, blueprint, router) is then not known here
        """
        bp = blueprints.get(owner)
        data = {"verb": verb, "path": path, "handler": handler, "calls": []}
        if bp is not None:
            data["path"] = _prefixed(bp["prefix"], path, plain=bp["router"])
            data["blueprint"] = owner
            data["prefix_state"] = bp["state"]
            if bp["name"]:
                data["blueprint_name"] = bp["name"]
            if bp["router"]:
                data["router"] = True
            if bp["declared"]:
                # not applied: the registration that decides the real prefix is not certain from this file
                data["declared_prefix"] = bp["declared"]
        elif owner and owner.split(".")[0] in imported_roots:
            data["imported_owner"] = owner
        return data

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for deco in node.decorator_list:
                dname = _name(deco)
                target = deco.func if isinstance(deco, ast.Call) else deco
                owner = _dotted(target.value) if isinstance(target, ast.Attribute) else ""
                if dname in ROUTE_DECOS and isinstance(deco, ast.Call) and deco.args and _lit(deco.args[0]) is not None:
                    # Flask, Quart, Bottle and Starlette all answer GET only when `route` names no methods
                    verb = dname.upper() if dname != "route" else "GET"
                    for kw in deco.keywords:
                        if kw.arg == "methods" and isinstance(kw.value, (ast.List, ast.Tuple)):
                            verb = ",".join(_lit(e) or "?" for e in kw.value.elts)
                    facts.append(Fact("route", f.path, node.lineno, route_data(owner, verb, _lit(deco.args[0]), node.name)))
                if dname == "tool" and owner:
                    name = node.name
                    if isinstance(deco, ast.Call):
                        for kw in deco.keywords:
                            if kw.arg == "name" and _lit(kw.value):
                                name = _lit(kw.value)
                    facts.append(Fact("mcp_tool", f.path, node.lineno, {
                        "name": name, "name_source": "decorator", "method": node.name, "cls": "",
                        "description": " ".join((ast.get_docstring(node) or "").split()), "literals": [],
                        "params": [a.arg for a in node.args.args]}))
        if not isinstance(node, ast.Call):
            continue
        fname = _name(node.func)
        dotted = _dotted(node.func)
        if fname == "add_url_rule" and isinstance(node.func, ast.Attribute) and node.args and _lit(node.args[0]) is not None:
            owner = _dotted(node.func.value)
            for verb, handler, line in _url_rule_views(node, top_funcs, top_classes):
                facts.append(Fact("route", f.path, line, route_data(owner, verb, _lit(node.args[0]), handler)))
        if node.args and _lit(node.args[0]) is not None and re.fullmatch(r"[A-Za-z][\w.:/-]{0,79}", _lit(node.args[0])):
            facts.append(Fact("call", f.path, node.lineno, {"func": fname, "value": _lit(node.args[0])}))
        if fname in SUBPROCESS_FUNCS and (dotted.startswith(("subprocess.", "os.", "asyncio.")) or dotted in from_subprocess):
            if node.args:
                cmd = _render_cmd(node.args[0])
                env_keys = []
                for kw in node.keywords:
                    if kw.arg == "env" and isinstance(kw.value, ast.Call) and _name(kw.value.func) == "dict":
                        env_keys = [k.arg for k in kw.value.keywords if k.arg]
                facts.append(Fact("launch", f.path, node.lineno, {"cmd": cmd.split(" ", 1)[0], "text": cmd[:220]}))
                for k in env_keys:
                    facts.append(Fact("env_write", f.path, node.lineno, {"name": k}))
        if dotted in ("os.environ.get", "os.getenv", "environ.get", "os.environ.setdefault") and node.args and _lit(node.args[0]):
            default = _lit(node.args[1]) if len(node.args) > 1 else ""
            facts.append(Fact("env_read", f.path, node.lineno, {"name": _lit(node.args[0]), "default": default or ""}))
        if fname == "add_parser" and node.args and _lit(node.args[0]):
            help_text = next((_lit(k.value) for k in node.keywords if k.arg == "help" and _lit(k.value)), "")
            facts.append(Fact("subcommand", f.path, node.lineno, {"name": _lit(node.args[0]), "help": help_text or ""}))
        if fname == "add_argument" and node.args and _lit(node.args[0]):
            help_text = next((_lit(k.value) for k in node.keywords if k.arg == "help" and _lit(k.value)), "")
            facts.append(Fact("cli_option", f.path, node.lineno, {"name": _lit(node.args[0]), "help": help_text or ""}))
        if fname == "Tool" and any(k.arg == "name" for k in node.keywords):
            nm = next((_lit(k.value) for k in node.keywords if k.arg == "name"), None)
            if nm:
                desc = next((_lit(k.value) for k in node.keywords if k.arg == "description" and _lit(k.value)), "")
                facts.append(Fact("mcp_tool", f.path, node.lineno, {"name": nm, "name_source": "Tool(name=…)",
                                                                   "method": "", "cls": "", "description": desc or "",
                                                                   "literals": [], "params": []}))
        if fname in ("join",) and dotted.endswith("path.join") or (fname == "Path" and node.args):
            parts = [_lit(a) for a in node.args if _lit(a)]
            if parts:
                facts.append(Fact("path_literal", f.path, node.lineno, {"parts": parts}))
        if fname in ("urlopen", "Request", "get", "post", "put", "delete") and node.args:
            url = _render_cmd(node.args[0])
            if url.startswith(("http://", "https://", "{")) and ("/" in url):
                if fname in ("urlopen", "Request") or dotted.startswith(("requests.", "httpx.", "session.")):
                    facts.append(Fact("http_call", f.path, node.lineno, {"path": url, "func": fname}))

    # names that certainly refer to callables: functions defined here, imported modules/names
    defined = {n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    imported_mods = set()
    imported_names = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            imported_mods.update((a.asname or a.name).split(".")[0] for a in n.names)
        elif isinstance(n, ast.ImportFrom):
            imported_names.update(a.asname or a.name for a in n.names)

    def callable_ref(v: ast.AST) -> bool:
        if isinstance(v, ast.Lambda):
            return True
        if isinstance(v, ast.Name):
            return v.id in defined or v.id in imported_names
        if isinstance(v, ast.Attribute) and isinstance(v.value, ast.Name):
            base = v.value.id
            return base in imported_mods or base in imported_names or (base in ("self", "cls") and v.attr in defined)
        return False

    for node in ast.walk(tree):
        # os.environ["X"] reads and writes
        if isinstance(node, ast.Subscript) and _dotted(node.value) in ("os.environ", "environ"):
            key = _lit(node.slice)
            if key:
                kind = "env_write" if isinstance(node.ctx, ast.Store) else "env_read"
                facts.append(Fact(kind, f.path, node.lineno, {"name": key, "default": ""}))
        # if op == "a" / elif op == "b" chains and match statements as dispatch tables
        if isinstance(node, ast.Dict):
            keys = [_lit(k) for k in node.keys if k is not None]
            vals = node.values
            if len(keys) >= 3 and all(keys) and all(callable_ref(v) for v in vals):
                table = f"{f.path}:{node.lineno}"
                facts.append(Fact("dispatch_table", f.path, node.lineno, {"table": table, "cls": "", "method": "",
                                                                         "selector": "dict", "count": len(keys)}))
                for k, v in zip(keys, vals):
                    facts.append(Fact("dispatch", f.path, getattr(v, "lineno", node.lineno), {
                        "table": table, "key": k, "handler_type": "", "handler_method": _dotted(v) if not isinstance(v, ast.Lambda) else "lambda",
                        "expr": _dotted(v) or "lambda"}))
        if isinstance(node, ast.Match) and isinstance(node.subject, ast.Name):
            keys = []
            for case in node.cases:
                pat = case.pattern
                if isinstance(pat, ast.MatchValue) and _lit(pat.value):
                    keys.append((_lit(pat.value), case.pattern.lineno))
            if len(keys) >= 3:
                table = f"{f.path}:{node.lineno}"
                facts.append(Fact("dispatch_table", f.path, node.lineno, {"table": table, "cls": "", "method": "",
                                                                         "selector": node.subject.id, "count": len(keys)}))
                for k, ln in keys:
                    facts.append(Fact("dispatch", f.path, ln, {"table": table, "key": k, "handler_type": "",
                                                               "handler_method": "", "expr": ""}))
    # if/elif chains comparing one variable to string literals
    in_chain: set[int] = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.If) or id(node) in in_chain:
            continue
        chain = []
        cur = node
        var = None
        while isinstance(cur, ast.If):
            t = cur.test
            if (isinstance(t, ast.Compare) and isinstance(t.left, ast.Name) and len(t.ops) == 1
                    and isinstance(t.ops[0], ast.Eq) and _lit(t.comparators[0]) is not None):
                if var is None:
                    var = t.left.id
                if t.left.id != var:
                    break
                in_chain.add(id(cur))
                chain.append((_lit(t.comparators[0]), cur.lineno))
            else:
                break
            cur = cur.orelse[0] if len(cur.orelse) == 1 and isinstance(cur.orelse[0], ast.If) else None
        if len(chain) >= 3 and var and var != "__name__":
            table = f"{f.path}:{node.lineno}"
            facts.append(Fact("dispatch_table", f.path, node.lineno, {"table": table, "cls": "", "method": "",
                                                                     "selector": var, "count": len(chain)}))
            for k, ln in chain:
                facts.append(Fact("dispatch", f.path, ln, {"table": table, "key": k, "handler_type": "",
                                                           "handler_method": "", "expr": ""}))
