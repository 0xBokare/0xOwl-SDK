"""Offline authoring of declarative data. Nothing here connects to a browser."""

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from importlib.resources import files
from typing import Any
from jsonschema import Draft7Validator

SCHEMA = json.loads(files("bowl_sdk").joinpath("protocol/extension-schema.json").read_bytes())
RULES = SCHEMA["x-bowl"]
Manifest = dict[str, Any]


def operation(action: str, **options: Any) -> Manifest:
    if action not in RULES["scopes"]:
        raise ValueError("Unknown operation")
    return {"action": action, **options}


def create_extension(identifier: str, steps: list[Manifest]) -> Manifest:
    if any(s.get("action") not in RULES["scopes"] for s in steps):
        raise ValueError("Unknown operation")
    return validate_extension(
        {
            "manifestVersion": 2,
            "id": identifier,
            "name": "Local example",
            "description": "Inspect a synthetic fixture",
            "author": "Local developer",
            "license": "MIT",
            "category": "developer",
            "version": "1.0.0",
            "appVersion": RULES["appVersion"],
            "permissions": list(dict.fromkeys(RULES["scopes"][s["action"]] for s in steps)),
            "entry": {"type": "declarative", "steps": steps},
        }
    )


def validate_extension(m: Manifest) -> Manifest:
    raw = json.dumps(m, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    if len(raw.encode()) > RULES["bytes"]:
        raise ValueError("Too large")
    if not Draft7Validator(SCHEMA).is_valid(m):
        raise ValueError("Invalid manifest shape or operation")
    if m["id"].startswith("zero."):
        raise ValueError("Reserved bundled identity")
    r = m["appVersion"]
    bounds = re.fullmatch(RULES["interval"], r, re.ASCII)

    def version(v: str) -> tuple[int, ...]:
        return tuple(map(int, v.split(".")))

    if r != RULES["appVersion"] and not (
        ("-" not in RULES["appVersion"])
        and bounds
        and version(bounds[1]) <= version(RULES["appVersion"]) < version(bounds[2])
    ):
        raise ValueError("Incompatible browser")

    def safe(x: Any) -> None:
        if isinstance(x, str) and re.search(r"[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]", x):
            raise ValueError("Control characters")
        if isinstance(x, dict):
            for v in x.values():
                safe(v)
        if isinstance(x, list):
            for v in x:
                safe(v)

    safe(m)
    # Chromium and Zod measure these bounds in UTF-16 code units.
    for key, limit in (("name", 100), ("author", 100), ("description", 500), ("license", 48)):
        if len(m.get(key, "").encode("utf-16-le")) > limit * 2:
            raise ValueError("Text exceeds browser limit")
    for step in m["entry"]["steps"]:
        if len(step.get("value", "").encode("utf-16-le")) > 400:
            raise ValueError("Filter exceeds browser limit")
    needed = set()
    data = False
    for s in m["entry"]["steps"]:
        a = s["action"]
        if s.get("column") in ("constructor", "prototype", "__proto__"):
            raise ValueError("Unsafe column")
        if a in RULES["requiresDataset"] and not data:
            raise ValueError("Extract first")
        data = data or a in RULES["extracts"]
        needed.add(RULES["scopes"][a])
    if data and "data.export" in m["permissions"]:
        needed.add("data.export")
    if set(m["permissions"]) != needed or len(m["permissions"]) != len(needed):
        raise ValueError("Permissions must exactly match operations")
    return m


def load_extension(path: str) -> Manifest:
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW), "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise ValueError("Regular file required")
        data = f.read(RULES["bytes"] + 1)
    if len(data) > RULES["bytes"]:
        raise ValueError("File too large")
    return validate_extension(json.loads(data.decode("utf8")))


def portable(m: Manifest) -> bytes:
    return (json.dumps(validate_extension(m), sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode()


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "command", choices=["init", "validate", "format", "permissions", "inspect", "test", "build"]
    )
    p.add_argument("file")
    p.add_argument("-o", "--output")
    a = p.parse_args()
    try:
        if a.command == "init":
            with open(a.file, "xb") as f:
                f.write(portable(create_extension("local.demo", [operation("roleCount", role="button")])))
            return 0
        m = load_extension(a.file)
        data = portable(m)
        report = {
            "id": m["id"],
            "version": m["version"],
            "permissions": m["permissions"],
            "operations": [x["action"] for x in m["entry"]["steps"]],
            "sha256": hashlib.sha256(data).hexdigest(),
            "compatible": True,
            "executed": False,
        }
        if a.command == "format":
            sys.stdout.buffer.write(data)
            return 0
        if a.command == "permissions":
            print(*m["permissions"])
            return 0
        if a.command == "build":
            if not a.output:
                p.error("build requires -o destination.json")
            with open(a.output, "xb") as f:
                f.write(data)
        print(json.dumps(report))
        return 0
    except (KeyError, ValueError, TypeError, OSError, RecursionError) as e:
        print("Validation failed" if not isinstance(e, ValueError) else str(e)[:150], file=sys.stderr)
        return 1
