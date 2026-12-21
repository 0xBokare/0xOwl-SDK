import {
  Browser,
  OperationCancelledError,
  OperationTimeoutError,
  BowlError,
  type ProtocolEvent,
  type Result,
} from "@bowl/sdk";
import { writeFileSync } from "node:fs";
import { createInterface } from "node:readline";
async function pipeCode() {
  const r = createInterface({ input: process.stdin, crlfDelay: Infinity });
  try {
    for await (const line of r) {
      if (line.length !== 64) throw Error("Pairing input invalid");
      return line;
    }
  } finally {
    r.close();
  }
  throw Error("Pairing input missing");
}
const [socketPath, instance] = process.argv.slice(2);
const started = performance.now(),
  cpu = process.cpuUsage();
const prefix = "TYPESCRIPT";
let browser: Browser | undefined;
try {
  browser = await Browser.connect({
    socketPath,
    instance,
    label: "Installed TypeScript SDK",
    capabilities: [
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
    ...(process.stdin.isTTY ? {} : { credentialProvider: pipeCode }),
  });
  const page = browser.authorizedTab();
  if (
    new URL(await page.origin()).hostname !== "127.0.0.1" ||
    (await page.title()) !== "Bowl protocol fixture"
  )
    throw Error("Controlled fixture required");
  console.log(prefix + "_TITLE", await page.title());
  await browser.subscribe();
  const node = (await page.domFind("body")).rows[0];
  if (
    (await page.domSupport()).version !== 1 ||
    !node ||
    node.tag !== "body" ||
    !(await page.domStyle(node.ref)).details.length ||
    !(await page.domAccessibility(node.ref)).details.length
  )
    throw Error("DOM inspection failed");
  await page.domHighlight(node.ref);
  const query = page.locator("Search fixture", { role: "textbox" });
  if (
    (await browser.workflowSupport()).version !== 2 ||
    (await query.count()) !== 1
  )
    throw Error("Expected one reviewed fixture field");
  const scan = await page.scan();
  console.log(prefix + "_DISCOVERY", scan.elements.length);
  const field = await page.findOne("Search fixture", "textbox"),
    button = await page.findOne("Run fixture", "button");
  for (const value of ["alpha", "beta"]) {
    await field.fill(value);
    await button.click();
    await page.waitForText("Result " + value);
  }
  // Start the read batch in a fresh 20-request quota window.
  await new Promise((resolve) => setTimeout(resolve, 1010));
  const table = await page.domOne("visible:table");
  await page.domAttributes(table.ref);
  const children = await page.dom({ op: "children", ref: table.ref });
  const preview = await page.domData(table.ref);
  const group = await page.domData(
    (await page.domOne("visible:table > tbody")).ref,
  );
  if (
    !table.width ||
    !table.height ||
    !children.rows.length ||
    preview.kind !== "table" ||
    !preview.records.length ||
    preview.truncated ||
    group.kind !== "repeated" ||
    group.count < 2
  )
    throw Error("Incomplete fixture preview");
  if ((await page.domCount("visible:th")) !== 2)
    throw Error("Expected two headers");
  try {
    await page.domAttributes("expired-demo-handle");
    throw Error("Stale reference accepted");
  } catch (e) {
    if (!(e instanceof BowlError) || e.code !== "STALE_ELEMENT") throw e;
  }
  const control = new AbortController();
  const pending = page.domFind("visible:th", 0, { signal: control.signal });
  control.abort();
  try {
    if ((await pending).rows.length !== 2)
      throw Error("Incomplete response before cancellation");
  } catch (e) {
    if (!(e instanceof OperationCancelledError)) throw e;
  }
  // Reserve a new quota window for extraction and cancellation.
  await new Promise((resolve) => setTimeout(resolve, 1010));
  if (!(await page.extractLinks()).length) throw Error("Missing fixture links");
  const tables: Result<"data.extractTable"> = await page.extractTables(),
    processed = [
      ...new Set(
        tables
          .flat()
          .filter(
            (r) => r[1] === "Processed" && /^[a-zA-Z0-9]{1,24}$/.test(r[0]),
          )
          .map((r) => r[0]),
      ),
    ];
  if (!processed.includes("beta")) throw Error("Missing fixture result");
  console.log(prefix + "_TABLE", JSON.stringify(tables));
  console.log(prefix + "_PROCESSED", JSON.stringify(processed));
  writeFileSync(
    new URL("./typescript-output.json", import.meta.url),
    JSON.stringify(processed, null, 2) + "\n",
  );
  writeFileSync(
    new URL("./typescript-output.csv", import.meta.url),
    "query\n" +
      processed.map((v) => '"' + v.replaceAll('"', '""') + '"').join("\n") +
      "\n",
  );
  const op = browser.start("wait.text", {
    text: "sdk-absent-fixture-marker",
    timeoutMs: 5000,
  });
  for (;;) {
    const e: ProtocolEvent | null = await browser.nextEvent();
    if (!e) throw Error("Missing start event");
    if (e.event === "operation.started" && e.data.id === op.id) break;
  }
  if (!(await op.cancel()).requested) throw Error("Cancellation rejected");
  try {
    await op.result;
    throw Error("Wait not cancelled");
  } catch (e) {
    if (!(e instanceof OperationCancelledError)) throw e;
  }
  for (;;) {
    const e: ProtocolEvent | null = await browser.nextEvent();
    if (!e) throw Error("Missing cancellation event");
    if (e.event === "operation.cancelled" && e.data.id === op.id) break;
  }
  await browser.unsubscribe();
  const samples: number[] = [];
  for (let i = 0; i < 5; i++) {
    const before = performance.now();
    await page.title();
    samples.push(performance.now() - before);
    await new Promise((r) => setTimeout(r, 120));
  }
  if ((await browser.authorizedTabs()).length !== 1)
    throw Error("Unexpected tab scope");
  if (!(await page.extractText()).includes("Result beta"))
    throw Error("Missing extracted text");
  try {
    await page.waitForText("sdk-absent-fixture-marker", { timeoutMs: 250 });
    throw Error("Missing text did not time out");
  } catch (e) {
    if (!(e instanceof OperationTimeoutError) || e.code !== "OPERATION_TIMEOUT")
      throw e;
  }
  try {
    await page.navigate((await page.origin()) + "/");
    throw Error("Navigation without a grant succeeded");
  } catch (e) {
    if (!(e instanceof BowlError) || e.code !== "CAPABILITY_DENIED") throw e;
  }
  if ((await browser.version()) !== "0.1.0-alpha.1")
    throw Error("Version mismatch");
  console.log(prefix + "_SCOPE_TIMEOUT_PASS");
  samples.sort((a, b) => a - b);
  const used = process.cpuUsage(cpu);
  console.log(
    prefix + "_METRICS",
    JSON.stringify({
      readCount: 5,
      p50Ms: samples[2],
      p95Ms: samples[4],
      maxRssKiB: process.resourceUsage().maxRSS,
      cpuMs: (used.user + used.system) / 1000,
      elapsedMs: performance.now() - started,
    }),
  );
  console.log(prefix + "_EVENT_CANCEL_PASS");
  console.log(prefix + "_FIXTURE_PASS");
} catch (e) {
  console.error(
    prefix + "_CLIENT_ERROR",
    e instanceof BowlError ? e.code : "FAILED",
  );
  process.exitCode = 1;
} finally {
  await browser?.disconnect();
}
if (!process.exitCode) console.log(prefix + "_CLIENT_PASS");
