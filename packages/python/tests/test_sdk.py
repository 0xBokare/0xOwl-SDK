import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import contextmanager
from pathlib import Path

from bowl_sdk import Browser, BowlError, InvalidResponseError, OperationCancelledError, StaleElementError
from bowl_sdk.contracts import CONTRACT, METHODS, PARAMS, RESULTS, valid, PIN

ROOT = Path(__file__).resolve().parents[3]
CASE_FILE = ROOT / "tests/fixtures/generated-cases.json"
CAPS = CONTRACT["capabilities"]


@contextmanager
def peer(scenario="normal"):
    with tempfile.TemporaryDirectory(prefix="owl-sdk-") as tmp:
        path = str(Path(tmp) / "peer.sock")
        p = subprocess.Popen(
            [
                sys.executable,
                str(ROOT / "tests/fixtures/peer.py"),
                path,
                scenario,
                str(ROOT / "protocol/generated/protocol-v1-schema.json"),
                str(CASE_FILE),
            ],
            stdout=subprocess.PIPE,
            text=True,
        )
        try:
            assert p.stdout.readline().strip() == "PEER_READY"
            yield path
        finally:
            if p.poll() is None:
                p.terminate()
            p.wait(timeout=5)
            p.stdout.close()


def connect(path):
    return Browser.connect(path, "fixture-instance", capabilities=CAPS, credential_provider=lambda: "0" * 64)


class SDKTests(unittest.TestCase):
    def test_legacy_dom_probe(self):
        with (
            peer("legacy") as path,
            Browser.connect(
                path, "fixture-instance", capabilities=["metadata"], credential_provider=lambda: "0" * 64
            ) as browser,
        ):
            with self.assertRaises(BowlError) as exc:
                browser.authorized_tab().dom_support()
            self.assertEqual(exc.exception.code, "UNSUPPORTED_METHOD")
            self.assertEqual(browser.version(), "0.1.0-alpha.1")

    def test_contract_cases(self):
        cases = json.loads(CASE_FILE.read_text())
        self.assertEqual(set(cases["cases"]), set(METHODS))
        for name, c in cases["cases"].items():
            with self.subTest(name=name):
                self.assertTrue(PARAMS[name].is_valid(c["params"]))
                self.assertFalse(PARAMS[name].is_valid(c["invalidParams"]))
                self.assertTrue(RESULTS[name].is_valid(c["result"]))
                self.assertFalse(RESULTS[name].is_valid(c["invalidResult"]))
        for event in cases["events"].values():
            self.assertTrue(valid("event", event))
        self.assertEqual(PIN["browserVersion"], "0.1.0-alpha.1")

    def test_connection_and_all_methods(self):
        cases = json.loads(CASE_FILE.read_text())["cases"]
        with peer() as path, connect(path) as b:
            self.assertEqual(b.authorized_tab().title(), "Fixture")
            self.assertEqual(b.version(), "0.1.0-alpha.1")
            self.assertEqual(b.session_info()["target"]["tabId"], 1)
            for method, c in cases.items():
                if method == "session.disconnect":
                    continue
                with self.subTest(method=method):
                    b.request(method, c["params"])
            with self.assertRaises(BowlError) as e:
                b.request("browser.eval")
            self.assertEqual(e.exception.code, "UNSUPPORTED_METHOD")
            with self.assertRaises(BowlError) as e:
                b.request("page.title", {"extra": True})
            self.assertEqual(e.exception.code, "INVALID_REQUEST")
        self.assertTrue(b.closed)

    def test_wrappers(self):
        with peer() as path, connect(path) as b:
            p = b.authorized_tab()
            self.assertEqual(p.origin(), "http://127.0.0.1:1234")
            self.assertEqual(p.info()["tabId"], 1)
            self.assertEqual(p.tab_info()["tabId"], 1)
            self.assertEqual(b.authorized_tabs()[0]["tabId"], 1)
            e = p.scan().elements[0]
            self.assertEqual(e.ref, p.elements()[0].ref)
            self.assertEqual(e.ref, p.find_one("Fixture button").ref)
            self.assertEqual(len(p.find_all("duplicate")), 2)
            for name in ("missing", "duplicate"):
                with self.assertRaises(BowlError):
                    p.find_one(name)
            self.assertTrue(e.exists())
            e.info()
            for action in (
                e.click,
                e.double_click,
                e.clear,
                e.focus,
                e.hover,
                e.check,
                e.uncheck,
                e.highlight,
                e.wait_visible,
                e.wait_hidden,
                e.wait_exists,
                e.wait_enabled,
            ):
                action()
            e.fill("fixture")
            e.select("fixture")
            e.press("Enter")
            p.scroll("bottom")
            p.wait_for_text("fixture")
            p.extract_text()
            p.extract_links()
            p.extract_images()
            p.extract_tables()
            p.navigate("http://127.0.0.1:1234/next")
            p.reload()

    def test_cancel(self):
        with peer() as path, connect(path) as b:
            b.subscribe()
            op = b.start("wait.text", {"text": "never", "timeoutMs": 3000})
            self.assertEqual(b.next_event()["event"], "operation.started")
            self.assertTrue(op.cancel()["priorEffectsMayRemain"])
            with self.assertRaises(OperationCancelledError):
                op.result()
            self.assertEqual(b.next_event()["event"], "operation.cancelled")

    def test_event_order_and_terminal_pending_request(self):
        with peer("load-end") as path, connect(path) as b:
            b.subscribe()
            with self.assertRaises(BowlError) as caught:
                b.authorized_tab().title()
            self.assertEqual(caught.exception.code, "DOCUMENT_CHANGED")
            self.assertTrue(b.closed)
            events = [b.next_event(0) for _ in range(4)]
            self.assertEqual([e["sequence"] for e in events], [1, 2, 3, 4])
            self.assertEqual(
                [e["event"] for e in events],
                ["page.loaded", "page.navigationStarted", "page.documentChanged", "session.ended"],
            )
            self.assertIsNone(b.next_event(0))

    def test_invalid_caps_cleanup(self):
        import threading

        def readers():
            return {t.ident for t in threading.enumerate() if t.name == "bowl_sdk-receiver"}

        before = readers()
        with peer() as path:
            with self.assertRaises(BowlError) as caught:
                Browser.connect(
                    path,
                    "fixture-instance",
                    capabilities=[],
                    credential_provider=lambda: self.fail("unexpected credential prompt"),
                )
            self.assertEqual(caught.exception.code, "INVALID_REQUEST")
            self.assertEqual(readers(), before)

    def test_bad_peers(self):
        for name in (
            "duplicate-sequence",
            "partial-eof",
            "invalid-json",
            "invalid-utf8",
            "oversized",
            "wrong-id",
            "wrong-type",
            "missing-result",
            "wrong-version",
            "event-sequence",
            "unknown-event",
        ):
            with self.subTest(name=name), peer(name) as path, connect(path) as b:
                with self.assertRaises(InvalidResponseError):
                    b.authorized_tab().title()
                self.assertTrue(b.closed)

    def test_remote_codes_and_uncertain_write(self):
        for scenario, code in (
            ("revoked", "SESSION_REVOKED"),
            ("expired", "SESSION_EXPIRED"),
            ("error", "CAPABILITY_DENIED"),
        ):
            with self.subTest(scenario=scenario), peer(scenario) as path, connect(path) as b:
                with self.assertRaises(BowlError) as e:
                    b.authorized_tab().title()
                self.assertEqual(e.exception.code, code)
                self.assertNotIn("untrusted peer", str(e.exception))
        with peer("drop-write") as path, connect(path) as b:
            with self.assertRaises(BowlError) as e:
                b.request("element.click", {"ref": "@0123456789abcdef-1"})
            self.assertTrue(e.exception.prior_effects_may_remain)

    def test_duplicate_response_and_event_overflow(self):
        with peer("duplicate") as path, connect(path) as b:
            self.assertEqual(b.authorized_tab().title(), "fixture")
            deadline = time.monotonic() + 2
            while not b.closed and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertTrue(b.closed)
            with self.assertRaises(InvalidResponseError):
                b.authorized_tab().title()
        with peer("overflow") as path, connect(path) as b:
            with self.assertRaises(BowlError) as e:
                b.authorized_tab().title()
            self.assertEqual(e.exception.code, "EVENT_OVERFLOW")
            self.assertTrue(b.closed)

    def test_request_quota_is_not_renewed(self):
        with peer() as path, connect(path) as b:
            for _ in range(CONTRACT["limits"]["requests"] - 3):
                b.authorized_tab().title()
            with self.assertRaises(BowlError) as e:
                b.authorized_tab().title()
            self.assertEqual(e.exception.code, "RATE_LIMITED")

    def test_denied_and_endpoint(self):
        with peer("bad-token") as path:
            with self.assertRaises(InvalidResponseError):
                connect(path)
        with peer("denied") as path:
            with self.assertRaises(BowlError) as e:
                connect(path)
            self.assertEqual(e.exception.code, "AUTHENTICATION_FAILED")
        with self.assertRaises(BowlError):
            connect("/tmp/nonexistent-owl-sdk.sock")


if __name__ == "__main__":
    unittest.main()
