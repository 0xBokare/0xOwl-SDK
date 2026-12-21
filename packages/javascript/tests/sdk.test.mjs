import test from "node:test";
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import {
  Browser,
  InvalidResponseError,
  OperationCancelledError,
} from "../dist/index.js";
import { CONTRACT, METHODS, valid } from "../dist/contracts.js";
const root = fileURLToPath(new URL("../../../", import.meta.url));
const casesPath = join(root, "tests/fixtures/generated-cases.json");
const cases = JSON.parse(readFileSync(casesPath, "utf8"));
async function peer(scenario, fn) {
  const dir = mkdtempSync(join(tmpdir(), "owl-sdk-")),
    socketPath = join(dir, "peer.sock");
  const child = spawn(
    "python3",
    [
      join(root, "tests/fixtures/peer.py"),
      socketPath,
      scenario,
      join(root, "protocol/generated/protocol-v1-schema.json"),
      casesPath,
    ],
    { stdio: ["ignore", "pipe", "inherit"] },
  );
  try {
    await new Promise((resolve, reject) => {
      const timer = setTimeout(
        () => reject(Error("peer startup timeout")),
        5000,
      );
      child.stdout.once("data", (b) => {
        clearTimeout(timer);
        String(b).includes("PEER_READY")
          ? resolve()
          : reject(Error("peer startup"));
      });
      child.once("error", reject);
    });
    await fn(socketPath);
  } finally {
    if (child.exitCode === null) {
      child.kill();
      await new Promise((r) => child.once("exit", r));
    }
    rmSync(dir, { recursive: true, force: true });
  }
}
const connect = (socketPath) =>
  Browser.connect({
    socketPath,
    instance: "fixture-instance",
    capabilities: CONTRACT.capabilities,
    credentialProvider: () => "0".repeat(64),
  });
test("all generated contract cases and event shapes", () => {
  assert.deepEqual(Object.keys(cases.cases), Object.keys(METHODS));
  for (const [name, c] of Object.entries(cases.cases)) {
    assert(valid(name + ":params", c.params), name);
    assert(!valid(name + ":params", c.invalidParams));
    assert(valid(name + ":result", c.result), name);
    assert(!valid(name + ":result", c.invalidResult));
  }
  for (const e of Object.values(cases.events)) assert(valid("event", e));
});
test("all supported method requests and local input validation", async () =>
  peer("normal", async (path) => {
    const b = await connect(path);
    try {
      assert.equal(await b.authorizedTab().title(), "Fixture");
      assert.equal(await b.version(), "0.1.0-alpha.1");
      for (const [m, c] of Object.entries(cases.cases))
        if (m !== "session.disconnect") await b.request(m, c.params);
      await assert.rejects(b.request("browser.eval", {}), {
        code: "UNSUPPORTED_METHOD",
      });
      await assert.rejects(b.request("page.title", { extra: true }), {
        code: "INVALID_REQUEST",
      });
    } finally {
      await b.disconnect();
    }
    assert(b.closed);
  }));
test("explicit cancellation and AbortSignal", async () =>
  peer("normal", async (path) => {
    const b = await connect(path);
    try {
      await b.subscribe();
      const op = b.start("wait.text", { text: "never", timeoutMs: 3000 });
      assert.equal((await b.nextEvent()).event, "operation.started");
      assert((await op.cancel()).priorEffectsMayRemain);
      await assert.rejects(op.result, OperationCancelledError);
      assert.equal((await b.nextEvent()).event, "operation.cancelled");
      const abort = new AbortController();
      const next = b.start(
        "wait.text",
        { text: "never", timeoutMs: 3000 },
        { signal: abort.signal },
      );
      assert.equal((await b.nextEvent()).event, "operation.started");
      abort.abort();
      await assert.rejects(next.result, OperationCancelledError);
      abort.abort();
      assert.throws(() => b.start("page.title", {}, { signal: abort.signal }), {
        code: "OPERATION_CANCELLED",
      });
    } finally {
      await b.disconnect();
    }
  }));
test("malformed peers fail closed", async () => {
  for (const s of [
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
  ])
    await peer(s, async (path) => {
      const b = await connect(path);
      try {
        await assert.rejects(b.authorizedTab().title(), InvalidResponseError);
        assert(b.closed);
      } finally {
        await b.disconnect();
      }
    });
});
test("server codes preserved, unsafe peer message discarded, uncertain mutation", async () => {
  for (const [s, code] of [
    ["revoked", "SESSION_REVOKED"],
    ["expired", "SESSION_EXPIRED"],
    ["error", "CAPABILITY_DENIED"],
  ])
    await peer(s, async (path) => {
      const b = await connect(path);
      try {
        await assert.rejects(
          b.authorizedTab().title(),
          (e) => e.code === code && !e.message.includes("untrusted peer"),
        );
      } finally {
        await b.disconnect();
      }
    });
  await peer("drop-write", async (path) => {
    const b = await connect(path);
    try {
      await assert.rejects(
        b.request("element.click", { ref: "@0123456789abcdef-1" }),
        (e) => e.priorEffectsMayRemain,
      );
    } finally {
      await b.disconnect();
    }
  });
});
test("denial and unavailable endpoint", async () => {
  await peer("denied", async (path) =>
    assert.rejects(connect(path), { code: "AUTHENTICATION_FAILED" }),
  );
  await assert.rejects(connect("/tmp/invalid-owl-sdk.sock"), {
    code: "ENDPOINT_INVALID",
  });
});

test("high-level wrapper coverage and exact ambiguous/absent behavior", async () =>
  peer("normal", async (path) => {
    const b = await connect(path);
    try {
      const p = b.authorizedTab();
      assert.equal(await p.origin(), "http://127.0.0.1:1234");
      assert.equal((await p.info()).tabId, 1);
      assert.equal((await p.tabInfo()).tabId, 1);
      assert.equal((await b.authorizedTabs())[0].tabId, 1);
      const e = (await p.scan()).elements[0];
      assert.equal(e.ref, (await p.elements())[0].ref);
      assert.equal(e.ref, (await p.findOne("Fixture button")).ref);
      assert.equal((await p.findAll("duplicate")).length, 2);
      await assert.rejects(p.findOne("duplicate"), {
        code: "AMBIGUOUS_ELEMENT",
      });
      await assert.rejects(p.findOne("missing"), { code: "ELEMENT_NOT_FOUND" });
      assert(await e.exists());
      await e.info();
      for (const m of [
        "click",
        "doubleClick",
        "clear",
        "focus",
        "hover",
        "check",
        "uncheck",
        "highlight",
        "waitVisible",
        "waitHidden",
        "waitExists",
        "waitEnabled",
      ])
        await e[m]();
      await e.fill("fixture");
      await e.select("fixture");
      await e.press("Enter");
      await p.scroll("bottom");
      await p.waitForText("fixture");
      await p.extractText();
      await p.extractLinks();
      await p.extractImages();
      await p.extractTables();
      await p.navigate("http://127.0.0.1:1234/next");
      await p.reload();
    } finally {
      await b.disconnect();
    }
  }));
test("malformed session credentials fail closed", async () =>
  peer("bad-token", async (path) =>
    assert.rejects(connect(path), { code: "INVALID_RESPONSE" }),
  ));

test("duplicate response and event overflow close the peer", async () => {
  await peer("duplicate", async (path) => {
    const b = await connect(path);
    try {
      assert.equal(await b.authorizedTab().title(), "fixture");
      const deadline = performance.now() + 2000;
      while (!b.closed && performance.now() < deadline)
        await new Promise((r) => setTimeout(r, 10));
      assert(b.closed);
      await assert.rejects(b.authorizedTab().title(), InvalidResponseError);
    } finally {
      await b.disconnect();
    }
  });
  await peer("overflow", async (path) => {
    const b = await connect(path);
    try {
      await assert.rejects(b.authorizedTab().title(), {
        code: "EVENT_OVERFLOW",
      });
      assert(b.closed);
    } finally {
      await b.disconnect();
    }
  });
});
test("request quota is not renewed automatically", async () =>
  peer("normal", async (path) => {
    const b = await connect(path);
    try {
      for (let i = 0; i < CONTRACT.limits.requests - 3; i++)
        await b.authorizedTab().title();
      await assert.rejects(b.authorizedTab().title(), { code: "RATE_LIMITED" });
    } finally {
      await b.disconnect();
    }
  }));

test("ordered load and terminal event settle an outstanding call", async () =>
  peer("load-end", async (path) => {
    const b = await connect(path);
    try {
      await b.subscribe();
      await assert.rejects(b.authorizedTab().title(), {
        code: "DOCUMENT_CHANGED",
      });
      assert(b.closed);
      for (const [index, name] of [
        "page.loaded",
        "page.navigationStarted",
        "page.documentChanged",
        "session.ended",
      ].entries()) {
        const e = await b.nextEvent(0);
        assert.equal(e.sequence, index + 1);
        assert.equal(e.event, name);
      }
      assert.equal(await b.nextEvent(0), null);
    } finally {
      await b.disconnect();
    }
  }));
test("metadata probe tolerates a peer without DOM extensions", async () => {
  await peer("legacy", async (socketPath) => {
    const browser = await Browser.connect({
      socketPath,
      instance: "fixture-instance",
      capabilities: ["metadata"],
      credentialProvider: () => "0".repeat(64),
    });
    try {
      await assert.rejects(browser.authorizedTab().domSupport(), {
        code: "UNSUPPORTED_METHOD",
      });
      assert.equal(await browser.version(), "0.1.0-alpha.1");
    } finally {
      await browser.disconnect();
    }
  });
});
