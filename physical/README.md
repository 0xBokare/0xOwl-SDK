# Bowl 0.0.1 · Internal Kali Linux test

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
npm install --ignore-scripts ../bowl-sdk-0.0.1.tgz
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
