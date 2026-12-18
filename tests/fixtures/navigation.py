"""Reviewed loopback navigation with an independently paired installed client."""

import sys
from urllib.parse import urlsplit
from bowl_sdk import Browser

socket, instance, origin = sys.argv[1:]
if urlsplit(origin).hostname != "127.0.0.1":
    raise ValueError("Loopback fixture required")
with Browser.connect(
    socket,
    instance,
    label="Python navigation fixture",
    capabilities=["metadata", "navigate"],
    credential_provider=lambda: sys.stdin.readline(66).strip(),
) as browser:
    page = browser.authorized_tab()
    assert page.origin() == origin and page.title() == "Bowl protocol fixture"
    result = page.navigate(origin + "/next")
    assert result["dispatched"] and result["authorizationEnds"]
print("SDK_NAVIGATION_PASS Python")
