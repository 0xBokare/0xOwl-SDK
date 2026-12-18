"""Installed client for pinned loopback runs. Pairing is read from a private pipe."""

import json
import sys
import time
from bowl_sdk import Browser, OperationCancelledError

for line in sys.stdin:
    p = json.loads(line)
    samples = []
    forms = cancellations = 0
    with Browser.connect(
        p["socketPath"],
        p["instance"],
        label="Python endurance",
        capabilities=[
            "metadata",
            "discover",
            "interact",
            "extract",
            "events",
            "navigate",
        ],
        credential_provider=lambda: p.pop("code"),
    ) as b:
        page = b.authorized_tab()
        assert page.origin() == p["origin"] and page.title() == "Bowl protocol fixture"
        if p["sustained"]:
            began = time.monotonic()
            for read in range(100):
                time.sleep(1)  # One read per second within the original grant.
                assert page.title() == "Bowl protocol fixture"
            print(
                json.dumps({"reads": read + 1, "seconds": time.monotonic() - began}),
                flush=True,
            )
        if p["form"]:
            b.subscribe()
            op = b.start("wait.text", {"text": "absent-endurance", "timeoutMs": 5000})
            start = b.next_event(5)
            assert (
                start["event"] == "operation.started" and start["data"]["id"] == op.id
            )
            assert op.cancel()["requested"]
            try:
                op.result()
                raise AssertionError("Cancellation missing")
            except OperationCancelledError:
                assert b.next_event(5)["event"] == "operation.cancelled"
            b.unsubscribe()
            assert page.title() == "Bowl protocol fixture"
            cancellations += 1
            time.sleep(1)  # Pace the first reads beyond the handshake rate window.
            for i in range(5):
                for _ in range(2):
                    before = time.monotonic()
                    assert page.scan().elements
                    samples.append((time.monotonic() - before) * 1000)
                value = f"sample{i}"
                page.find_one("Search fixture", "textbox").fill(value)
                page.find_one("Run fixture", "button").click()
                page.wait_for_text("Result " + value)
                forms += 1
            assert (
                len(
                    [
                        r
                        for table in page.extract_tables()
                        for r in table
                        if "Processed" in r
                    ]
                )
                == 5
            )
            assert "Result sample4" in page.extract_text()
        result = page.navigate(p["origin"] + p["path"])
        assert result["dispatched"] and result["authorizationEnds"]
    print(
        json.dumps(dict(samples=samples, forms=forms, cancellations=cancellations)),
        flush=True,
    )
