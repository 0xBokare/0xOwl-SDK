"""Explicit revocation demonstration; read-only."""

import sys
from bowl_sdk import Browser, BowlError

with Browser.connect(
    sys.argv[1],
    sys.argv[2],
    capabilities=["metadata", "events"],
    label="Python revocation fixture",
) as browser:
    browser.subscribe()
    print("SDK_REVOCATION_READY", flush=True)
    for event in browser.events(15):
        if event["event"] == "session.ended":
            assert event["data"]["reason"] == "SESSION_REVOKED"
            break
    else:
        raise RuntimeError("Terminal notification missing")
    try:
        browser.authorized_tab().title()
        raise AssertionError("Revoked access remained")
    except BowlError as exc:
        assert exc.code == "SESSION_REVOKED"
print("SDK_REVOCATION_PASS Python", flush=True)
