# Bowl 0.1.0-alpha.1 · Internal Kali Linux test

For Linux x64 on the i3-4130, 8 GB RAM, 256 GB SSD. Use a normal user with Python 3.10+ and venv, Node 22+, npm and a graphical session. Use a dedicated test account if possible. Install dependencies online, then run only local fixtures. The runner uses the standard library and checks optional desktop tools without installing anything. Its JSON records aggregate hardware information and test outcomes only. Review reports locally. Never share profiles, terminal transcripts or credentials.

## Before launching

Compare the archive digest against the supplied digest. Extract into an empty folder. From the extracted bowl-kali folder run

```bash
sha256sum -c SHA256SUMS
python3 accept.py
bash start.sh
```

Stop on integrity failure. The launcher creates a private temporary configuration and profile, cleans them on exit and leaves the normal profile alone. Close Bowl normally between launches. If FUSE fails record the failure, then try `bash start.sh --extract`. Test `bash start.sh x11` and `bash start.sh wayland` in corresponding sessions where available. Do not bypass sandbox, mount or user namespace protections. Record unavailable prerequisites separately.

## Run the local project

In Bowl choose **System Terminal → Bash**. Bowl Console accepts browser commands. Python and Node prompts accept their respective languages. Use Bash for setup. Change to this extracted directory and run

```bash
mkdir project
cp examples/* project/
cd project
python3 -m venv .venv
.venv/bin/python -m pip install ../bowl_sdk-*.whl
npm init -y
npm install --ignore-scripts ../bowl-sdk-0.1.0-alpha.1.tgz
python3 -m http.server 8765 --bind 127.0.0.1 --directory ../demo
```

Use a second Bash session in the same project folder. Open http://127.0.0.1:8765/ in a normal tab and keep it selected. In Settings enable Automation Server. Enter only the socket path and instance ID at these two prompts.

```bash
read -r -p 'Socket path: ' socket
read -r -p 'Instance ID: ' instance
.venv/bin/python fixture.py "$socket" "$instance" --records red1 blue2
node fixture.mjs "$socket" "$instance"
.venv/bin/python revocation.py "$socket" "$instance"
node revocation.mjs "$socket" "$instance"
```

Run **one line at a time**. For each client select Connect Application and enter its fresh code only at the hidden SDK prompt. Verify target, client and grants. Approve only expected form writes. Clear any pairing code from clipboard history. Check two new rows per form script, JSON and CSV beside the scripts, and EVENT_CANCEL_PASS. For each revocation program click Revoke client within 15 seconds of SDK_REVOCATION_READY and check SDK_REVOCATION_PASS. Separately deny the first write and check no row appears. Never retry a write without checking the result.

For TypeScript use `npm install --ignore-scripts --save-dev typescript@5.9.3 @types/node@24.19.5`, then `./node_modules/.bin/tsc --target ES2022 --module NodeNext --moduleResolution NodeNext --strict --skipLibCheck typed.mts` and `node typed.mjs "$socket" "$instance"` with fresh pairing.

## Close and record

Check window and launcher icons, clipboard using synthetic text, keyboard-only pairing, Escape, screen reader announcements, tab order, contrast and focus return in both themes. Check Back and Forward. Split and detach sessions, try the Python and Node interpreters, open only the new project in the workspace, review trust, edit and save a sample file. Compare memory in the system monitor at startup, after repeated tests and after closing.

Stop the server with Ctrl+C, revoke clients, disable Automation Server and exit Bowl. Check that child processes exit. In an external terminal run `python3 accept.py --manual` from the kit root. Enter p, f or s for each step. Record reasons for skips separately. Keep the resulting acceptance JSON and REVISIONS. Remove only the disposable kit directory when finished. No persistent desktop entry is installed.

## Optional 8 GB observation

From the verified kit root run `python3 endurance.py --minutes 30` instead of start.sh. For an extracted run use `python3 endurance.py --minutes 60 --extract`. Add `--display x11` or `--display wayland` in a matching desktop session. The observer uses the standard Linux ps command from procps and needs no extra privileges. Keep the launching terminal open.

Repeat the same sequence in each of three equal windows. Use the demo, create and close tabs, reload and traverse history. Switch themes in Settings. Check that the icon and preference remain correct across tabs. Open the disposable project and an editor file. Try Bash and available Zsh and Fish profiles, split and detach the terminal and run `seq 1 6000`. Run the paired examples above with fresh approval. Check denial, recovery and revocation. Record any differences between windows manually.

After the third window close the extra tabs, project and terminal sessions, disable automation and leave the browser idle for at least 60 seconds. Wait for the observation-finished prompt before exiting normally. Verify in the desktop process monitor that the test processes have gone. Do not change OS security settings on startup failure.

The local observer totals descendant RSS every five seconds, including terminal children. Shared pages may be counted more than once. Window four is idle recovery. A PASS covers sampling duration and launcher exit only. An early exit or incomplete visibility can yield SKIP. Both tools write local JSON and text reports without collecting command lines or profile data. No data leaves the device automatically. Save only reviewed reports before deleting the test directory.

## Phase 15 · Saved programs

Reload the local page to start with an empty table. In Workflows import reviewed-records.json from the kit. Inspect the two synthetic records. In Bowl Console run `workflow list` and copy its saved ID. In System Terminal Bash, in the project directory from above, run one client at a time. Use a fresh code for each client and reload the page between them.

```bash
read -r -p 'Saved workflow UUID: ' workflow
.venv/bin/python program.py "$socket" "$instance" "$workflow"
node program.mjs "$socket" "$instance" "$workflow"
```

Check the native plan and each field or submit request. Expect two rows and python-program.json or node-program.json. Run once with a breakpoint before the loop, observe the paused status and resume or stop from Operations. On denial or timeout inspect the table and reload before retrying. New documents require fresh pairing. A program reserves the entire session mutation quota. Never grant a session on an unrelated page.

Expand Additional locator exercises. Test duplicate buttons with an explicit parent, click Load sample and wait for Delayed record. Click the new button to remove it. The shadow sample is in an open root. Submit an empty value to check validation. Fresh document ends the current session.

## Phase 16 physical checklist

On Kali x64 verify SHA256SUMS before opening the private build. Use only synthetic records. Start the loopback demonstration and select its normal tab. Open Elements → Explore. Pick the Run fixture button. Confirm that picking does not submit. Check HTML for absence of executable handlers and field values. Inspect style, box, accessibility and selector. Preview the locator and verify uniqueness. Choose Add to Workflow, create a disposable v2 draft and insert a Locate step. Select the button again and insert Click after Locate. Validate, save and review before execution. Check the proposed target and approve the click only on the local demo. Use a synthetic input first. Select the populated table and open Data. Choose fields, check the preview and confirm the CSV destination. Use control to prefill a command and cancel its approval.

Use Find with button, visible:role=button, #sample-card and //table. Try the open shadow example and the opaque frame boundary. Choose watch on the card section and press Update card. Check the summary and stop watching. Reload and ensure stale references fail. Try dark and light themes, keyboard navigation, compact docking and detached placement.

Use the installed Python and Node examples above from System Terminal. Review metadata, dom, styles, accessibility and highlight only when needed. Revoke access, confirm later operations fail and pair anew for the next example. Check the synthetic exports and compare them with the visible table. Record display scale, memory, CPU and any failures. Phase 14.4 physical startup is the only prior physical result.

### Inspector acceptance record

Repeat with Explore docked and floating, then detach it and return to the main window. Exercise split, center, maximize and restore where available. Record unsupported placements separately. Check 1024 × 768, 1280 × 720, 1366 × 768 and 1920 × 1080 at normal scaling and any supported high DPI scale. Hover at viewport edges, scroll and zoom. Use Escape, then cancel by closing Explore. Check that neither submits the form. Revoke during inspection and check that the tooltip and highlight clear.

Find visible:table and confirm the synthetic headers. After processing two records, find visible:table > tbody and inspect the inferred pair. Select the North and South list, inspect Data and choose a field. Check preview before confirming each export. Use Watch on the delayed output, toggle updates and trigger the delay. Verify that detached nodes cannot be inserted. Close the test browser before recording results.

Run `python3 accept.py --manual` from the extracted kit. Enter p for verified, f for failed or s for untested. Keep the generated local JSON and text files separate from the kit. The report never certifies untested items.

## Phase 17 · Studio

Follow automation-studio.md for the visual tutorial. Inspect templates before importing. For local-dataset.json bind data/records.csv or data/records.json to records, keep both rows and inspect the masked events. Run the saved records example separately. After installing the TypeScript tools above, compile and run the third client from the same project directory with a fresh document and pairing.

```bash
./node_modules/.bin/tsc --target ES2022 --module NodeNext --moduleResolution NodeNext --strict --skipLibCheck studio.mts
node studio.mjs "$socket" "$instance" "$workflow"
```

Check typescript-program.json and the two rows. Record each outcome separately. Close clients and disable the server when finished.

## Extension acceptance

Follow authoring.md and extension-studio.md in the kit. Verify nine bundled entries and disabled Developer mode on first open. Exercise validation, save, review denial, installation, enablement, reviewed execution, pinned workflow, update, rollback, removal and restart. Compare keyboard focus, compact layouts and light and dark themes. Keep every grant inside the synthetic tab. Record failures with the revisions and a redacted step number.

## Phase 20 inventory

First authenticate the ZIP using the SHA-256 from the separate qualification report. Inner checksums alone cannot establish who built the ZIP. Use a fresh extraction without extra AppImages. The launcher uses exactly Bowl-0.1.0-alpha.1-linux-x64.AppImage. Local verification checks the expected file name, size, digest, versioned contract, build revision and SDK pin.

Run **python3 accept.py** for prerequisites. Stop on failure. After the supervised session run **python3 accept.py --manual**. Enter p, f or s for each observation. Both TXT and JSON stay next to the launcher. They contain test outcomes and aggregate hardware information. Review locally and do not send terminal transcripts or profile data.

The normal launcher creates a temporary profile for each run. Compare preferences during one session. For upgrade tests use an independent disposable copy. Keep downloaded files in a dedicated test directory. Never disable the sandbox. Use a normal user on a graphical Linux desktop.
