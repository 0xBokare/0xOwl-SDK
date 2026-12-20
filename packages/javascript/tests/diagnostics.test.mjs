import test from "node:test";
import assert from "node:assert/strict";
import { summarizeReport } from "../dist/index.js";
const summarize = (sections) =>
  summarizeReport({ format: "bowl-diagnostics", version: 1, sections });
test("only known counters survive", () => {
  const result = summarize({
    network: { requests: 0, secret: "sentinel" },
    timeline: { events: ["sentinel"] },
  });
  assert.equal(result.requests, 0);
  assert.equal(result.events, 1);
  assert.equal(result.samples, null);
  assert(!JSON.stringify(result).includes("sentinel"));
});
test("reject oversized or malformed summaries", () => {
  for (const section of [
    null,
    [],
    { network: { requests: true } },
    { network: { failures: -1 } },
    { performance: { samples: Array(61) } },
    { timeline: { events: Array(201) } },
  ])
    assert.throws(() => summarize(section), TypeError);
  assert.throws(
    () =>
      summarizeReport({ format: "bowl-diagnostics", version: 2, sections: {} }),
    TypeError,
  );
});
