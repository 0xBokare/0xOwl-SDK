"""Run after the Node build. Read Python definitions without importing the client."""

import ast, json, re, subprocess
from pathlib import Path as P

root = P("packages/python/src/bowl_sdk")
schema = json.loads(P("protocol/generated/protocol-v1-schema.json").read_text())


def pyrows():
    rows = []
    exports = ast.literal_eval(
        next(
            x
            for x in ast.parse((root / "__init__.py").read_text()).body
            if isinstance(x, ast.Assign) and x.targets[0].id == "__all__"
        ).value
    )
    for mod in ["browser", "client", "errors", "extensions", "diagnostics"]:
        for c in ast.parse((root / (mod + ".py")).read_text()).body:
            if isinstance(c, ast.ClassDef) and c.name in exports:
                rows.append(
                    (
                        c.name,
                        c.name,
                        "class "
                        + c.name
                        + "("
                        + ", ".join(map(ast.unparse, c.bases))
                        + ")",
                        "class",
                    )
                )
                items = c.body
            elif (
                isinstance(c, ast.FunctionDef)
                and mod in ("extensions", "diagnostics")
                and c.name != "main"
                and not c.name.startswith("_")
            ):
                items = [c]
            else:
                continue
            for f in items:
                if isinstance(f, ast.AnnAssign):
                    rows.append((c.name, f.target.id, ast.unparse(f), None))
                if not isinstance(f, ast.FunctionDef) or f.name.startswith("_"):
                    continue
                prop = any(ast.unparse(x) == "property" for x in f.decorator_list)
                args = re.sub(r"^(self|cls)(, )?", "", ast.unparse(f.args))
                sig = (
                    f.name
                    + ("" if prop else "(" + args + ")")
                    + " -> "
                    + ast.unparse(f.returns)
                )
                rows.append(
                    (
                        mod if f == c else c.name,
                        f.name,
                        sig,
                        None
                        if prop
                        else [
                            x.arg for x in f.args.args if x.arg not in ["self", "cls"]
                        ],
                    )
                )
    return rows


def norm(name):
    return name.lower().replace("_", "")


methods = {norm(v.split(".")[-1]): v for v in schema["methods"]}
methods.update(
    dict(
        exists="element.exists",
        authorizedtabs="tab.listAuthorized",
        origin="page.url",
        tabinfo="tab.info",
        elements="element.list",
        findone="element.find",
        findall="element.find",
        waitfortext="wait.text",
        extracttables="data.extractTable",
        dom="dom.read",
        domsupport="dom.support",
        domdata="dom.data",
        domstyle="dom.style",
        domaccessibility="dom.accessibility",
        domhighlight="dom.highlight",
        protocolinfo="protocol.info",
        sessioninfo="session.info",
        workflowsupport="workflow.support",
        validateworkflow="workflow.validate",
        runworkflow="workflow.run",
        pauseworkflow="workflow.pause",
        resumeworkflow="workflow.resume",
        workflowstatus="workflow.status",
    )
)
for name in ["visible", "hidden", "exists", "enabled"]:
    methods["wait" + name] = "wait." + name
for name in ["find", "one", "count", "attributes"]:
    methods["dom" + name] = "dom.read"
purpose = {
    "origin": "Read the authorized origin only",
    "scan": "Discover a bounded set of controls and start a new generation",
    "one": "Require one match or choose an explicit zero-based index",
    "preview": "Inspect a fresh complete scan",
    "count": "Count locator matches on a fresh scan",
    "authorizedtab": "Obtain a handle to the paired active tab",
    "connect": "Pair through a copied local endpoint and one-time code",
    "cancel": "Ask the browser to stop the original request",
    "closed": "Inspect connection state",
    "result": "Observe completion or the original error",
    "request": "Send a schema-checked method and wait",
    "start": "Start a method and retain its operation ID",
    "events": "Iterate until the event wait ends",
    "nextevent": "Read one queued event or return no event",
    "dom": "Read a bounded page of nodes",
    "domcount": "Return no count if pagination prevents certainty",
    "domone": "Reject missing, ambiguous or partial matches",
    "locator": "Construct a live name query without acting",
    "createextension": "Build a local manifest from ordered operations",
    "validateextension": "Reject invalid permissions, targets or order",
    "buildextension": "Produce portable JSON and digest",
    "portable": "Encode a validated manifest",
    "operation": "Describe a declarative step",
    "loadextension": "Read a bounded local manifest",
    "summarizereport": "Aggregate a reviewed diagnostics export offline",
}


def render(lang, rows):
    python = lang == "Python"
    intro = f"""# {lang} reference

Generated from {"public source annotations" if python else "the compiled package entry and exported declarations"}. Use [the connection guide](connect.md) first. Examples below are call shapes with variables from your application. Optional arguments may be omitted. Never run every row in sequence.

## Reading the tables

Obtain browser from Browser.connect and page from {"browser.authorized_tab()" if python else "browser.authorizedTab()"}. Obtain element from a current scan and locator from page.locator. Operation comes from a started request. Keep references within one document. The next scan can invalidate previous controls. Related methods are grouped by owner. {"Import offline helpers from bowl_sdk.extensions and bowl_sdk.diagnostics. Use a context manager." if python else "Use named imports from @bowl/sdk. Await Promise results and disconnect in finally. RequestOptions.signal accepts AbortSignal. The Node and TypeScript interfaces share the same declarations."}

Pairing and review each allow 60 seconds. The session limit is five minutes, 128 requests and 12 mutations. Typical browser deadlines are 20 seconds, 30 for scans and navigation. Waits use 100–10000 ms plus adapter overhead. See specific signatures for shorter defaults. Event timeouts use {"seconds" if python else "milliseconds"}. Session controls bypass the action lock. A busy operation can take longer to drain after cancellation. Discard stale handles. Read [event and error recovery](../event-lifecycle.md).

Browser calls can raise BowlError subclasses for transport, denial, invalid input, timeout or cancellation. Check the error code and prior effects before retrying. Page writes require review. Local accessors do not acquire permission. Offline helpers can reject data or file access without contacting Bowl. A capability is necessary but never overrides target checks. DOM details need dom plus their specific grant. Workflows need all grants used by their steps.

"""
    parts = [intro]
    groups = list(dict.fromkeys(r[0] for r in rows))
    for owner in groups:
        if owner.endswith("Error"):
            continue
        parts.append(
            "## "
            + owner
            + "\n\n| Signature | Purpose and scope | Call shape |\n| --- | --- | --- |"
        )
        for group, name, sig, args in rows:
            if group != owner:
                continue
            key = norm(name)
            method = methods.get(key)
            if key == "info":
                method = "element.info" if owner == "Element" else "page.info"
            if key == "highlight":
                method = "element.highlight"
            if owner == "Locator":
                method = "page.scan"
            if (
                args is None
                or isinstance(args, str)
                or sig.startswith("get ")
                or key
                in [
                    "result",
                    "closed",
                    "events",
                    "nextevent",
                    "authorizedtab",
                    "locator",
                ]
            ):
                method = None
            if key in ("start", "request"):
                method = None
            cap = (
                schema["methods"][method]["capability"] or "session"
                if method
                else "local"
            )
            if key in ("start", "request"):
                cap = "per method"
            if key == "connect":
                cap = "pairing"
            if key in ["events", "nextevent"]:
                cap = "events"
            text = purpose.get(key, ("Use " + method) if method else "Read " + name)
            if args == "class":
                text = "Handle or result provided by the SDK"
            if args == "type":
                text = "Exported contract"
            if key == "dom" and python:
                cap = "dom plus detail grant"
            if (
                method
                and method.startswith("dom.")
                and method not in ("dom.support", "dom.read")
            ):
                cap = "dom + " + cap
            if owner in ("extensions", "diagnostics", "SDK"):
                cap = "offline"
            prefix = (
                ""
                if owner in ("extensions", "diagnostics", "SDK")
                else ("Browser." if key == "connect" else owner.lower() + ".")
            )
            example = (
                prefix
                + name
                + ("(" + ", ".join(args) + ")" if isinstance(args, list) else "")
            )
            if sig.startswith("get "):
                example = prefix + name
            if name.startswith("["):
                example = example.replace(".[", "[")
            if isinstance(args, str):
                example = name
            sig = " ".join(sig.split()).replace("|", "\\|")
            parts.append(f"| `{sig}` | {text} · {cap} | `{example}` |")
        parts.append("")
    parts.append(
        "## Errors\n\nCatch BowlError and inspect code. "
        + ", ".join(g for g in groups if g.endswith("Error"))
        + " are exported.\n\n| Protocol code | Meaning |\n|---|---|"
    )
    parts.extend(f"| `{key}` | {msg} |" for key, msg in schema["errorCodes"].items())
    parts.append(
        "\nSee [protocol mapping](../api.md) for related wrappers. Local errors also include ENDPOINT_INVALID, CONNECTION_CLOSED, CLIENT_TIMEOUT, AMBIGUOUS_ELEMENT, CLIENT_BUSY, EVENT_OVERFLOW, INVALID_RESPONSE and INCOMPATIBLE_BROWSER.\n"
    )
    P("docs/alpha/" + lang.lower() + ".md").write_text("\n".join(parts))


js = json.loads(subprocess.check_output(["node", "scripts/reference.mjs"]))
render("Python", pyrows())
render("TypeScript", js)

render("JavaScript", js)
