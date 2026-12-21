# Connect to Bowl

Bowl SDK operates on Linux x64 through an explicitly selected local socket. Use a regular desktop account. For the published SDK, download [Bowl Alpha 1](https://github.com/0xBokare/Bowl/releases/tag/v0.1.0-alpha.1). For a source build, use [the development pin](../protocol-compatibility.md). Use browser and npm version 0.1.0-alpha.1 with Python 0.1.0a1. Protocol v1 remains experimental. Older peers may reject optional methods. Check support before relying on them.

## Prepare a project

Download the four SDK archives from the [prerelease](https://github.com/0xBokare/Bowl-SDK/releases/tag/v0.1.0-alpha.1). Use the [SDK-only checksums](SHA256SUMS) saved as SHA256SUMS. If the downloaded filenames end in .tgz.tar or .tar.gz.tar, remove only the final .tar before verification. The original combined checksum file also expects a browser AppImage. For SDK-only verification, save the raw repository file linked above. Run the following in a clean directory containing all four archives and that checksum file. Stop if verification fails.

```bash
sha256sum -c SHA256SUMS && unzip Bowl-SDK-examples.zip && sha256sum -c EXAMPLE-SHA256SUMS
python3 -m venv .venv
.venv/bin/python -m pip install ./bowl_sdk-0.1.0a1-py3-none-any.whl
.venv/bin/python -c 'import bowl_sdk; print(bowl_sdk.__version__)'
npm install --ignore-scripts ./bowl-sdk-0.1.0-alpha.1.tgz
node --input-type=module -e 'import {version} from "@bowl/sdk"; console.log(version)'
```

## Select the local page

Run `python3 -m http.server 8765 --bind 127.0.0.1 --directory demo` here. Leave the server running and open another terminal in the same directory for the client commands. Open http://127.0.0.1:8765/ in a regular Bowl tab. Keep it selected and visible. Dock Settings → Automation and enable the server. In another Bash session in the same directory read the displayed path and instance.

```bash
read -rp 'Socket path ' socket
read -rp 'Instance ID ' instance
```

Choose Connect Application when prompted and enter only a fresh pairing code at the client's hidden prompt. Clear clipboard history. Confirm the client, local origin and grants. Never supply a credential in command arguments, files, screenshots or environment variables.

## First title read

Save one example as read.py, read.mjs or read.mts. Each requests metadata only. The browser version and page title should correspond to your candidate and Bowl protocol fixture.

```python
import sys
from bowl_sdk import Browser
with Browser.connect(sys.argv[1], sys.argv[2]) as browser:
    print(browser.version(), browser.authorized_tab().title())
```

```javascript
import { Browser } from "@bowl/sdk";
const [socketPath, instance] = process.argv.slice(2);
const browser = await Browser.connect({ socketPath, instance });
try {
  console.log(await browser.version(), await browser.authorizedTab().title());
} finally {
  await browser.disconnect();
}
```

```typescript
import { Browser } from "@bowl/sdk";
const [socketPath, instance] = process.argv.slice(2);
const browser: Browser = await Browser.connect({ socketPath, instance });
try {
  console.log(await browser.version(), await browser.authorizedTab().title());
} finally {
  await browser.disconnect();
}
```

Run `.venv/bin/python read.py "$socket" "$instance"` or `node read.mjs "$socket" "$instance"`. For TypeScript use a separate folder or filename to avoid overwriting a JavaScript example. Install the development types first.

```bash
npm install --ignore-scripts -D typescript@5.9.3 @types/node@24.19.5
./node_modules/.bin/tsc --strict --skipLibCheck --target ES2022 --module NodeNext read.mts
node read.mjs "$socket" "$instance"
```

## Scope and recovery

The authorized tab list is limited to your grant. A new document, switched target or revoked session requires a new review. Do not reuse a DOM handle as an action reference. A page scan supplies actionable controls only under the appropriate grant. Drain subscribed events promptly. A load event is conditional and does not replay.

| Observation | Action |
| --- | --- |
| ENDPOINT_INVALID or BROWSER_UNAVAILABLE | Check the browser, local account, server switch and current endpoint. |
| AUTHENTICATION_FAILED or SESSION_EXPIRED | Discard the old code. Verify the active tab and pair again. |
| USER_DENIED or SESSION_REVOKED | Stop. Respect the decision and discard references. |
| STALE_ELEMENT or DOCUMENT_CHANGED | Check the page and repeat discovery after any required reauthorization. |
| AMBIGUOUS_ELEMENT | Narrow by role and name and inspect every match. |
| UNSUPPORTED_METHOD or INVALID_REQUEST | Check the pinned contract. Validate the saved workflow in Studio. |
| OPERATION_TIMEOUT, CLIENT_TIMEOUT or OPERATION_CANCELLED | Inspect visible results before considering another attempt. |
| CONNECTION_CLOSED | Discard the handle. Never replay a pending interaction automatically. |

Disconnect, disable the service, and stop the demo server with Ctrl+C. Delete the disposable project only after retaining desired reports. See [exercises](examples.md) and [event delivery](../event-lifecycle.md).
