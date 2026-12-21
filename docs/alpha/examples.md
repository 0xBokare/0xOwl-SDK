# Eighteen local SDK exercises

Use [the installation guide](connect.md) for all exercises. Run the commands below in the extracted project. Check that you are on the synthetic loopback fixture. Use a fresh code per program. The table describes checkpoints within complete programs so that discovery, interaction and cancellation can share the same live session.

## Choose a walkthrough

For metadata only run `.venv/bin/python python/first_connection.py "$socket" "$instance"` or `node javascript/first-connection.mjs "$socket" "$instance"`. The TypeScript entry is typescript/first-connection.mts.

For the reviewed form exercise, choose **one** command at a time. The fixture requests metadata, discovery, interaction, extraction, events, DOM access, styles, accessibility and highlighting. Review each fill and click. Reload the demo between runs. Use a fresh working copy to preserve old output files.

```bash
.venv/bin/python python/fixture.py "$socket" "$instance" --records red1 blue2
node javascript/fixture.mjs "$socket" "$instance"
./node_modules/.bin/tsc --target ES2022 --module NodeNext --strict --skipLibCheck typescript/fixture.mts
node typescript/fixture.mjs "$socket" "$instance"
```

## Checkpoints

| Step | Action | Expected result and boundary |
| --- | --- | --- |
| 01 | Connect using the metadata program | The client prints version, title and origin. |
| 02 | In the Python connection example add `print(len(browser.authorized_tabs()))` inside the context | Only the authorized scope is visible. |
| 03 | Run the fixture and inspect DISCOVERY | A bounded scan finds interactive controls. |
| 04 | Check the Search fixture textbox locator | One complete match. Reject multiple matches. |
| 05 | Read the page title | The demo requires Bowl protocol fixture. Stop if different. |
| 06 | Approve a fill | The synthetic query appears. No password fields. |
| 07 | Review Run fixture | One click submits one record. |
| 08 | Observe the wait | Result text for the current record appears before the deadline. |
| 09 | Inspect TABLE | Processed rows match the synthetic inputs. |
| 10 | Open the generated JSON | Inspect only synthetic values. |
| 11 | Open the CSV as plain text | Check the two sample rows before importing elsewhere. |
| 12 | Review the loop | Python accepts one to five distinct alphanumeric values. Node uses its built-in examples. |
| 13 | Inspect the DOM portion | Body style, accessibility and table dimensions are read. A partial result is inconclusive. |
| 14 | Run the saved program below | Two Processed rows after fresh review. |
| 15 | Observe EVENT_CANCEL_PASS | The absent-marker wait is cancelled. Dispatched writes may remain. |
| 16 | Run a revocation client below | The session ends and cannot be reused. |
| 17 | Author a manifest offline | Validate the generated local button counter. |
| 18 | Summarize the sample export | The reviewed fixture contains six requests. |

## Saved program and revocation

Import reviewed-records.json in Automation Studio. Review all steps and limits, validate, save and obtain its ID from `workflow list`. Use a fresh page before each example. The workflow requests metadata, discovery, interaction and extraction. Runtime inputs and extension calls are restricted for external programs.

```bash
read -rp 'Workflow ID ' workflow
.venv/bin/python python/program.py "$socket" "$instance" "$workflow"
node javascript/program.mjs "$socket" "$instance" "$workflow"
```

For the negative case run `node javascript/revocation.mjs "$socket" "$instance"` or `.venv/bin/python python/revocation.py "$socket" "$instance"`. Select Revoke client within 15 seconds of SDK_REVOCATION_READY. Check SDK_REVOCATION_PASS. Repeat a form run with the first write denied and verify no new row.

## Offline extensions and diagnostics

```bash
.venv/bin/python python/extension.py > counter.json
.venv/bin/bowl-ext validate counter.json
.venv/bin/bowl-ext permissions counter.json
.venv/bin/python python/diagnostics.py diagnostics-example.json
node javascript/diagnostics.mjs diagnostics-example.json
```

These commands need no browser access. Review local manifest permissions before separately installing via Extension Manager. The SDK cannot start a live diagnostic capture. After every exercise close clients, revoke unused grants and remove unwanted test reports. Disable the service and stop the server after the lab.
