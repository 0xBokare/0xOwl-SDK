"""Synthetic Unix peer for client conformance only. Never grants real browser authority."""

import json
import os
import socket
import sys
import time
from pathlib import Path

endpoint, scenario, contract_path, cases_path = sys.argv[1:5]
contract = json.loads(Path(contract_path).read_text())
cases = json.loads(Path(cases_path).read_text())["cases"]
caps = contract["capabilities"]
target = {
    "tabId": 1,
    "documentId": "fixture-document",
    "origin": "http://127.0.0.1:1234",
}
with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as listener:
    listener.bind(endpoint)
    os.chmod(endpoint, 0o600)
    listener.listen(1)
    print("PEER_READY", flush=True)
    conn, _ = listener.accept()
    with conn, conn.makefile("rb") as stream:
        conn.settimeout(10)
        pending = None
        sequence = 0
        session = {
            "id": "fixture-session",
            "label": "Fixture",
            "target": target,
            "capabilities": caps,
            "expires": int(time.time() * 1000) + 300000,
            "operation": None,
            "quota": {"requestsRemaining": 127, "mutationsRemaining": 12},
        }

        def send(value):
            conn.sendall((json.dumps(value, separators=(",", ":")) + "\n").encode())

        def result(q, value):
            send({"version": 1, "id": q["id"], "result": value})

        def fail(q, code):
            send(
                {
                    "version": 1,
                    "id": q["id"],
                    "error": {"code": code, "message": "untrusted peer message"},
                }
            )

        def event(name, data):
            global sequence
            sequence += 1
            send({"version": 1, "event": name, "sequence": sequence, "data": data})

        try:
            for line in stream:
                q = json.loads(line)
                m = q["method"]
                if m == "session.connect":
                    if scenario == "denied":
                        fail(q, "AUTHENTICATION_FAILED")
                        break
                    session["capabilities"] = q["params"]["capabilities"]
                    session["label"] = q["params"]["label"]
                    result(
                        q,
                        {
                            **session,
                            "session": session["id"],
                            "token": "invalid" if scenario == "bad-token" else "0" * 64,
                            "instance": q["params"]["instance"],
                        },
                    )
                elif scenario == "legacy" and m.startswith("dom."):
                    fail(q, "UNSUPPORTED_METHOD")
                elif m == "protocol.info":
                    result(
                        q,
                        {
                            "version": 1,
                            "instance": q["instance"],
                            "limits": contract["limits"],
                        },
                    )
                elif m == "browser.version":
                    result(q, {"version": "0.1.0-alpha.1"})
                elif m == "session.info":
                    result(q, session)
                elif m == "session.capabilities":
                    result(q, session["capabilities"])
                elif m in ("page.info", "tab.info"):
                    result(q, {**target, "title": "Fixture"})
                elif m == "tab.listAuthorized":
                    result(q, [{**target, "title": "Fixture"}])
                elif m == "page.url":
                    result(q, {"url": target["origin"]})
                elif m == "session.disconnect":
                    result(q, {"disconnected": True})
                    event("session.ended", {"reason": "SESSION_DISCONNECTED"})
                    break
                elif m == "page.title" and scenario != "normal":
                    if scenario == "load-end":
                        event("page.loaded", {})
                        event("page.navigationStarted", {})
                        event("page.documentChanged", {})
                        event("session.ended", {"reason": "DOCUMENT_CHANGED"})
                    elif scenario == "duplicate-sequence":
                        event("page.loaded", {})
                        sequence -= 1
                        event("page.loaded", {})
                    elif scenario == "partial-eof":
                        conn.sendall(b'{"version":1')
                    elif scenario == "invalid-json":
                        conn.sendall(b"{broken}\n")
                    elif scenario == "invalid-utf8":
                        conn.sendall(b"\xc3\x28\n")
                    elif scenario == "oversized":
                        conn.sendall(b"x" * (contract["limits"]["response"] + 1))
                    elif scenario == "wrong-id":
                        result({"id": "wrong"}, {"title": "fixture"})
                    elif scenario == "wrong-type":
                        result(q, {"title": 42})
                    elif scenario == "missing-result":
                        send({"version": 1, "id": q["id"]})
                    elif scenario == "wrong-version":
                        send(
                            {
                                "version": 2,
                                "id": q["id"],
                                "result": {"title": "fixture"},
                            }
                        )
                    elif scenario == "event-sequence":
                        send(
                            {
                                "version": 1,
                                "event": "operation.completed",
                                "sequence": 0,
                                "data": {"id": q["id"]},
                            }
                        )
                    elif scenario == "unknown-event":
                        send({"version": 1, "event": "evil", "sequence": 1, "data": {}})
                    elif scenario == "overflow":
                        for _ in range(101):
                            event("operation.completed", {"id": q["id"]})
                    elif scenario == "duplicate":
                        result(q, {"title": "fixture"})
                        result(q, {"title": "fixture"})
                    elif scenario == "revoked":
                        event("session.ended", {"reason": "SESSION_REVOKED"})
                    elif scenario == "expired":
                        event("session.ended", {"reason": "SESSION_EXPIRED"})
                    elif scenario == "error":
                        fail(q, "CAPABILITY_DENIED")
                        continue
                    break
                elif m == "wait.text" and q["params"].get("text") == "never":
                    pending = q
                    event("operation.started", {"id": q["id"], "method": m})
                elif (
                    m == "request.cancel"
                    and pending
                    and q["params"]["id"] == pending["id"]
                ):
                    result(q, {"requested": True, "priorEffectsMayRemain": True})
                    fail(pending, "OPERATION_CANCELLED")
                    event(
                        "operation.cancelled",
                        {"id": pending["id"], "code": "OPERATION_CANCELLED"},
                    )
                    pending = None
                elif m == "page.title":
                    # Fragment one response to exercise stream framing.
                    msg = (
                        json.dumps(
                            {
                                "version": 1,
                                "id": q["id"],
                                "result": {"title": "Fixture"},
                            }
                        )
                        + "\n"
                    ).encode()
                    conn.sendall(msg[:7])
                    conn.sendall(msg[7:])
                elif m in ("page.scan", "element.list", "element.find"):
                    row = {
                        "ref": "@0123456789abcdef-1",
                        "tag": "button",
                        "role": "button",
                        "name": "Fixture button",
                        "visible": True,
                        "enabled": True,
                        "frame": "main",
                        "generation": 1,
                    }
                    rows = (
                        []
                        if m == "element.find" and q["params"]["name"] == "missing"
                        else [row, row]
                        if m == "element.find" and q["params"]["name"] == "duplicate"
                        else [row]
                    )
                    result(
                        q,
                        {
                            "elements": rows,
                            **(
                                {"generation": 1, "possiblyTruncated": False}
                                if m == "page.scan"
                                else {}
                            ),
                        },
                    )
                elif m == "element.click" and scenario == "drop-write":
                    break
                else:
                    result(q, cases[m]["result"])
        except (OSError, BrokenPipeError, ConnectionResetError):
            pass
