# Bowl SDK

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/branding/bowl-sdk-logo-dark.svg"><img src="docs/branding/bowl-sdk-logo.svg" width="300" alt="Bowl SDK overhead symbol and wordmark"></picture></p>

Official independent Python and Node.js client libraries for the **experimental** Bowl local browser automation protocol. Browse. Script. Automate. Investigate.

[Pair with the updated browser interface](docs/phase19.1-progress.md) · [Pinned browser revision](protocol/pin.json)

[Build a local extension](docs/extension-development.md) with Python, JavaScript or TypeScript. [Qualification scope](docs/phase18-acceptance.md).

[Run saved Studio workflows](docs/studio-workflows.md) from Python, JavaScript or TypeScript with explicit pairing. See [acceptance scope](docs/phase17-acceptance.md).
[Browser repository](https://github.com/0xBokare/zero-brouser) · [Phase 14 foundation](https://github.com/0xBokare/0xOwl-SDK/pull/1) · [Protocol compatibility](docs/protocol-compatibility.md) · [Qualification](docs/phase14-acceptance.md)

[Phase 14.2 qualification](docs/phase14.2-acceptance.md) · [Phase 14.3](docs/phase14.3-acceptance.md) · [Kali kit](physical/README.md) · [Event and error handling](docs/event-lifecycle.md) · [Memory qualification](docs/phase14.4-acceptance.md)

## Status

**Internal alpha freeze.** [Qualification and limitations](docs/phase20-acceptance.md) · [Physical testing](physical/README.md) · [API](docs/api.md)
Browser source for this candidate is [e6385e7](https://github.com/0xBokare/zero-brouser/commit/e6385e74e61759836f00cf30532e6a0e09e864ac). Check the full SHA in protocol/pin.json before pairing.

Install the local wheel in a fresh virtual environment with `python -m pip install ./bowl_sdk-0.0.1-py3-none-any.whl`. Use `npm install ./bowl-sdk-0.0.1.tgz` in a separate Node project. TypeScript callers can follow [the compiled example](examples/typescript/fixture.mts).

Version 0.0.1, protocol v1 experimental. Linux x64, Python 3.10+ (qualification matrix below), Node.js 22+ ESM, TypeScript declarations. No published packages. The browser must be separately running and the Automation Server explicitly enabled.

The unpublished previous SDK imports and product-specific error class names are intentionally replaced (no permanent duplicate packages). See [migration](docs/rebranding.md) and [future repository rename checklist](docs/repository-rename-checklist.md).

## Local installation

From this repository, using a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install ./packages/python
```

For Node.js, build and pack locally:

```bash
cd packages/javascript
npm ci
npm run build
npm pack
```

Install the produced tarball into a separate Node.js project with npm install /absolute/path/to/bowl-sdk-0.0.1.tgz. Use ESM (.mjs or package type module). Do not install nonexistent registry releases. Kali users should use venv, not override externally managed system Python.

## Connect

Open a normal tab in Bowl, enable Automation Server, select Connect Application, copy the socket path and instance identifier, then enter the one-use code at the SDK's hidden prompt. Review the unverified application label, target and requested permissions in trusted browser settings. Additional reviewed write actions still require per-action approval. Never put credentials in argv, environment variables, logs or version control. Only socket path and instance are nonsecret connection arguments.

### Python

```python
from bowl_sdk import Browser

with Browser.connect(socket_path, instance, capabilities=["metadata", "discover", "extract"]) as browser:
    page = browser.authorized_tab()
    print(page.title(), page.origin())
    for element in page.scan().elements:
        print(element.role, element.name)
    print(page.extract_tables())
```

### JavaScript / TypeScript

```typescript
import { Browser } from "@bowl/sdk";

const browser = await Browser.connect({ socketPath, instance,
  capabilities: ["metadata", "discover", "extract"] });
try {
  const page = browser.authorizedTab();
  console.log(await page.title(), await page.origin());
  for (const element of (await page.scan()).elements) {
    console.log(element.role, element.name);
  }
  console.log(await page.extractTables());
} finally {
  await browser.disconnect();
}
```

Use explicit credentialProvider (JavaScript) or credential_provider (Python) only if your application already has a safe, user-approved one-use credential handoff. Default access is metadata only.

## Developer examples

[Python](examples/python/) · [JavaScript](examples/javascript/) · [TypeScript](examples/typescript/). The fixture examples deliberately restrict writes to the controlled loopback browser test page. They demonstrate a small bounded form-testing loop, reviewed actions, wait, table processing, JSON/CSV files, events and cancellation. The native and packaged integration harness uses the installed wheel and npm tarball, not source imports.

## API and security

Read [API reference](docs/api.md), [authentication and security](docs/security.md), [development and testing](docs/development.md), and [compatibility](docs/protocol-compatibility.md).

Only an explicitly approved normal tab/document/origin is accessible. URL means origin, not full URL. Cached find/list are not live selectors. A new scan can invalidate references, including from another client. Click dispatch is not business success. Cancellation is not rollback. Navigation can end the session. No automatic reconnect or retry, private tabs, arbitrary evaluation, raw CDP, generic IPC, remote shell, filesystem endpoint or cross-origin bypass.

This is not Playwright or Selenium compatibility. Load events are scoped to live documents. Physical Kali, independent security/accessibility and public release gates remain separate. No public package or browser release authorized.

## Development

Install locked dependencies, verify generated contract, run tests and package checks. The browser repository is the only authoritative protocol source. See CONTRIBUTING.md and SECURITY.md. No CI publication credentials or publish jobs.

MIT © 2026 0xBokare.

## Reviewed program preview

Read the [Phase 15 API and sample guide](docs/phase15-acceptance.md) for typed locator queries and optional reviewed programs on the pinned browser.

See [optional DOM inspection](docs/phase16-acceptance.md) for Python and TypeScript examples.

Inspect visible collections through dom_data or domData with both dom and extract grants. See [DOM examples and limits](docs/phase16-acceptance.md#structured-inspection-in-161).

## Phase 19

[Summarize a reviewed Bowl report offline](docs/diagnostics.md) using Python, JavaScript or TypeScript. [Qualification scope](docs/phase19-acceptance.md).
