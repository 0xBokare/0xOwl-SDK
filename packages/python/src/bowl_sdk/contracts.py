"""Load only the pinned, generated browser contract; do not compile peer schemas."""

import hashlib
import json
from importlib.resources import files
from typing import Any

from jsonschema import Draft202012Validator

base = files("bowl_sdk").joinpath("protocol")
raw = base.joinpath("protocol-v1-schema.json").read_bytes()
MANIFEST = json.loads(base.joinpath("protocol-v1-manifest.json").read_text())
PIN = json.loads(base.joinpath("pin.json").read_text())
if (
    hashlib.sha256(raw).hexdigest() != PIN["schemaSha256"]
    or MANIFEST["schemaSha256"] != PIN["schemaSha256"]
    or MANIFEST["browserRevision"] != PIN["browserRevision"]
):
    raise RuntimeError("SDK contract integrity check failed")
CONTRACT = json.loads(raw)
LIMITS = CONTRACT["limits"]
METHODS = CONTRACT["methods"]
CAPABILITIES = tuple(CONTRACT["capabilities"])
ERROR_CODES = CONTRACT["errorCodes"]
if set(MANIFEST["methods"]) != {"session.connect", *METHODS} or set(MANIFEST["events"]) != set(
    CONTRACT["events"]
):
    raise RuntimeError("SDK registry mismatch")
VALIDATORS = {
    key: Draft202012Validator(CONTRACT[key])
    for key in ("connect", "connectResult", "request", "response", "failure", "event")
}
PARAMS = {key: Draft202012Validator(value["params"]) for key, value in METHODS.items()}
RESULTS = {key: Draft202012Validator(value["result"]) for key, value in METHODS.items()}


def valid(key: str, data: Any) -> bool:
    return VALIDATORS[key].is_valid(data)
