import { Browser, OperationCancelledError } from "@bowl/sdk";
import { createInterface } from "node:readline";
import assert from "node:assert/strict";
for await (const line of createInterface({ input: process.stdin })) {
  const p = JSON.parse(line),
    samples = [];
  let forms = 0,
    cancellations = 0;
  const b = await Browser.connect({
    socketPath: p.socketPath,
    instance: p.instance,
    label: "Node endurance",
    capabilities: [
      "metadata",
      "discover",
      "interact",
      "extract",
      "events",
      "navigate",
    ],
    credentialProvider: () => p.code,
  });
  try {
    const page = b.authorizedTab();
    assert.equal(await page.origin(), p.origin);
    assert.equal(await page.title(), "Bowl protocol fixture");
    if (p.sustained) {
      const began = performance.now();
      let reads = 0;
      for (; reads < 100; reads++) {
        await new Promise((resolve) => setTimeout(resolve, 1000));
        assert.equal(await page.title(), "Bowl protocol fixture");
      }
      console.log(
        JSON.stringify({ reads, seconds: (performance.now() - began) / 1000 }),
      );
    }
    if (p.form) {
      await b.subscribe();
      const op = b.start("wait.text", {
        text: "absent-endurance",
        timeoutMs: 5000,
      });
      const start = await b.nextEvent();
      assert(start.event === "operation.started" && start.data.id === op.id);
      assert((await op.cancel()).requested);
      await assert.rejects(op.result, OperationCancelledError);
      assert.equal((await b.nextEvent()).event, "operation.cancelled");
      await b.unsubscribe();
      assert.equal(await page.title(), "Bowl protocol fixture");
      cancellations++;
      // Keep the first burst of form reads out of the handshake rate window.
      await new Promise((resolve) => setTimeout(resolve, 1000));
      for (let i = 0; i < 5; i++) {
        for (let k = 0; k < 2; k++) {
          const before = performance.now();
          assert((await page.scan()).elements.length);
          samples.push(performance.now() - before);
        }
        const value = "sample" + i;
        await (await page.findOne("Search fixture", "textbox")).fill(value);
        await (await page.findOne("Run fixture", "button")).click();
        await page.waitForText("Result " + value);
        forms++;
      }
      assert.equal(
        (await page.extractTables())
          .flat()
          .filter((row) => row.includes("Processed")).length,
        5,
      );
    }
    if (p.form) assert((await page.extractText()).includes("Result sample4"));
    const result = await page.navigate(p.origin + p.path);
    assert(result.dispatched && result.authorizationEnds);
  } finally {
    await b.disconnect();
  }
  console.log(JSON.stringify({ samples, forms, cancellations }));
}
