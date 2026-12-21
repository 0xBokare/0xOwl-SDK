"""Installed SDK example. Write operations are for the controlled local fixture only."""

import csv
import json
import sys
import time
import resource
from pathlib import Path
from urllib.parse import urlsplit
from bowl_sdk import Browser, OperationCancelledError, OperationTimeoutError, BowlError


def pipe_code():
    # Explicit fixture harness only, not a default credential source.
    return sys.stdin.readline(66).strip()


def main():
    started = time.perf_counter()
    cpu = time.process_time()
    socket_path, instance = sys.argv[1:3]
    records = ["one", "two"]
    if len(sys.argv) > 3 and sys.argv[3] == "--records":
        records = sys.argv[4:]
        if (
            not 1 <= len(records) <= 5
            or len(set(records)) != len(records)
            or not all(v.isascii() and v.isalnum() and len(v) <= 24 for v in records)
        ):
            raise SystemExit(
                "Supply 1 to 5 distinct alphanumeric sample values up to 24 characters each"
            )
    provider = None if sys.stdin.isatty() else pipe_code
    with Browser.connect(
        socket_path,
        instance,
        label="Installed Python SDK",
        capabilities=[
            "metadata",
            "discover",
            "interact",
            "extract",
            "events",
            "dom",
            "styles",
            "accessibility",
            "highlight",
        ],
        credential_provider=provider,
    ) as browser:
        page = browser.authorized_tab()
        origin = page.origin()
        if (
            urlsplit(origin).hostname != "127.0.0.1"
            or page.title() != "Bowl protocol fixture"
        ):
            raise RuntimeError("Controlled fixture required")
        print("PYTHON_TITLE", page.title(), flush=True)
        browser.subscribe()
        assert page.dom_support()["version"] == 1
        node = page.dom_find("body")["rows"][0]
        assert node["tag"] == "body" and page.dom("style", ref=node["ref"])["details"]
        assert page.dom("accessibility", ref=node["ref"])["details"]
        page.dom("highlight", ref=node["ref"])
        assert browser.workflow_support()["version"] == 2
        assert page.locator("Search fixture", "textbox").count() == 1
        scan = page.scan()
        print("PYTHON_DISCOVERY", len(scan.elements), flush=True)
        field = page.find_one("Search fixture", "textbox")
        button = page.find_one("Run fixture", "button")
        for value in records:
            field.fill(value)
            button.click()
            page.wait_for_text("Result " + value)
        time.sleep(1.01)  # New 20-request quota window for the read batch.
        table = page.dom_one("visible:table")
        assert table["width"] > 0 and table["height"] > 0
        assert isinstance(page.dom_attributes(table["ref"]), dict)
        assert page.dom("children", ref=table["ref"])["rows"]
        preview = page.dom_data(table["ref"])
        assert (
            preview["kind"] == "table"
            and preview["records"]
            and not preview["truncated"]
        )
        if len(records) >= 2:
            group = page.dom_data(page.dom_one("visible:table > tbody")["ref"])
            assert group["kind"] == "repeated" and group["count"] >= 2
        assert page.dom_count("visible:th") == 2
        try:
            page.dom_attributes("expired-demo-handle")
            raise AssertionError("Stale reference accepted")
        except BowlError as exc:
            assert exc.code == "STALE_ELEMENT"
        pending = browser.start("dom.read", {"op": "find", "query": "visible:th"})
        pending.cancel()
        try:
            assert len(pending.result()["rows"]) == 2  # Completion can win.
        except OperationCancelledError:
            pass
        time.sleep(1.01)  # Reserve a new quota window for extraction and cancellation.
        assert page.extract_links()
        tables = page.extract_tables()
        processed = list(
            dict.fromkeys(
                row[0]
                for table in tables
                for row in table
                if len(row) >= 2
                and row[1] == "Processed"
                and row[0].isascii()
                and row[0].isalnum()
                and len(row[0]) <= 24
            )
        )
        assert all(v in processed for v in records)
        print("PYTHON_TABLE", json.dumps(tables), flush=True)
        print("PYTHON_PROCESSED", json.dumps(processed), flush=True)
        out = Path(__file__).with_name("python-output.json")
        out.write_text(json.dumps(processed, indent=2) + "\n")
        with out.with_suffix(".csv").open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["query"])
            writer.writerows([value] for value in processed)
        op = browser.start(
            "wait.text", {"text": "sdk-absent-fixture-marker", "timeoutMs": 5000}
        )
        while True:
            event = browser.next_event(5)
            assert event is not None
            if event["event"] == "operation.started" and event["data"]["id"] == op.id:
                break
        assert op.cancel()["requested"]
        try:
            op.result()
            raise AssertionError("Wait was not cancelled")
        except OperationCancelledError:
            pass
        while True:
            event = browser.next_event(5)
            assert event is not None
            if event["event"] == "operation.cancelled" and event["data"]["id"] == op.id:
                break
        browser.unsubscribe()
        samples = []
        for _ in range(5):
            before = time.perf_counter()
            page.title()
            samples.append((time.perf_counter() - before) * 1000)
            time.sleep(0.12)
        assert len(browser.authorized_tabs()) == 1
        assert "Result " + records[-1] in page.extract_text()
        try:
            page.wait_for_text("sdk-absent-fixture-marker", timeout_ms=250)
            raise AssertionError("Missing text did not time out")
        except OperationTimeoutError as exc:
            assert exc.code == "OPERATION_TIMEOUT"
        try:
            page.navigate(origin + "/")
            raise AssertionError("Navigation without a grant succeeded")
        except BowlError as exc:
            assert exc.code == "CAPABILITY_DENIED"
        assert browser.version() == "0.1.0-alpha.1"
        print("PYTHON_SCOPE_TIMEOUT_PASS", flush=True)
        samples.sort()
        print(
            "PYTHON_METRICS",
            json.dumps(
                {
                    "readCount": len(samples),
                    "p50Ms": samples[2],
                    "p95Ms": samples[-1],
                    "maxRssKiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                    "cpuMs": (time.process_time() - cpu) * 1000,
                    "elapsedMs": (time.perf_counter() - started) * 1000,
                }
            ),
            flush=True,
        )
        print("PYTHON_EVENT_CANCEL_PASS", flush=True)
        print("PYTHON_FIXTURE_PASS", flush=True)
    print("PYTHON_CLIENT_PASS", flush=True)


if __name__ == "__main__":
    try:
        main()
    except BowlError as exc:
        print("PYTHON_CLIENT_ERROR", exc.code, file=sys.stderr)
        sys.exit(1)
