import { Browser, BowlError } from "@bowl/sdk";
import { writeFileSync } from "node:fs";
const [socketPath, instance, workflowId] = process.argv.slice(2);
let browser;
try {
  browser = await Browser.connect({
    socketPath,
    instance,
    label: "Local records",
    capabilities: ["metadata", "discover", "interact", "extract"],
  });
  const page = browser.authorizedTab();
  if (
    (await page.origin()) !== "http://127.0.0.1:8765" ||
    (await page.title()) !== "Bowl protocol fixture"
  )
    throw Error("Select the loopback form first");
  const controller = new AbortController();
  const cancel = () => controller.abort();
  process.once("SIGINT", cancel);
  try {
    const job = await browser.runWorkflow(workflowId, {
      signal: controller.signal,
    });
    const summary = await job.result;
    const processed = (await page.extractTables())
      .flat()
      .filter(
        (r) =>
          r.length === 2 &&
          ["one", "two"].includes(r[0]) &&
          r[1] === "Processed",
      )
      .slice(-2)
      .map((r) => r[0]);
    if (processed.join(",") !== "one,two")
      throw Error("Check previous effects before repeating");
    writeFileSync(
      "typescript-program.json",
      JSON.stringify({ summary, processed }, null, 2) + "\n",
    );
  } finally {
    process.off("SIGINT", cancel);
  }
} catch (e) {
  if (!(e instanceof BowlError)) throw e;
  console.error(e.code, "Inspect the form before another run");
  process.exitCode = 1;
} finally {
  await browser?.disconnect();
}
