# Reviewed programs · experimental v1

Use the [loopback setup and package instructions](../physical/README.md). On a fresh approved session, call page.locator("Search fixture", role="textbox").one() in Python or await page.locator("Search fixture", {role:"textbox"}).one() in TypeScript. Preview and count each rescan the current document. Each scan invalidates earlier references. Resolve a new element immediately before use. Complete visible scans support partial, enabled, ignore_case or ignoreCase, and an optional zero-based index on one. Incomplete scans raise RATE_LIMITED. Ambiguous and absent targets are distinct. Locator names are accessible names, including labels when exposed by Chromium.

Use [Python](../examples/python/program.py) or [JavaScript](../examples/javascript/program.mjs) to run the saved sample. The [TypeScript form](../examples/typescript/fixture.mts) uses the emitted declarations. The program helpers probe support and validate the saved UUID. Unsupported peers reject optional methods. No fallback replay.

| Python | TypeScript | Behavior |
|---|---|---|
| workflow_support | workflowSupport | Probe format 2 and 12-operation ceiling |
| validate_workflow | validateWorkflow | Browser checks the saved ID and scope |
| run_workflow | await runWorkflow | Return an operation after preflight |
| workflow_status | workflowStatus | Pass the live operation for status and step |
| pause_workflow | pauseWorkflow | Request a checkpoint pause |
| resume_workflow | resumeWorkflow | Continue only when paused |
| job.cancel() | await job.cancel() | Request cancellation and inspect prior effects |
| job.result() | await job.result | Counts only, no variable contents |

The browser requires metadata, discover, interact and extract. Use an unspent mutation quota, an exact origin and no runtime inputs, reads of individual properties, opaque IDs, navigation or dataset steps. Read the local table separately under extract. Handle OPERATION_BUSY during native review and after completion. Subscribe explicitly for lifecycle metadata. A navigation can end the session before any loaded event arrives. Always close the client.

PASS for local locator unit checks and TypeScript build. See the draft PR for hosted package, native and sustained results. MANUAL VERIFICATION REQUIRED for new desktop interactions. No registry publication.
