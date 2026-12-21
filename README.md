# Bowl SDK

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/branding/bowl-sdk-logo-dark.svg"><img src="docs/branding/bowl-sdk-logo.svg" width="300" alt="Bowl SDK overhead symbol and wordmark"></picture></p>

Inspect an authorized page, fill a local form or run a saved Bowl workflow from Python, JavaScript or TypeScript. The browser owns page access and asks before interactions.

[![MIT license](https://img.shields.io/badge/license-MIT-394451)](LICENSE) [Pairing](docs/alpha/connect.md) · [18 exercises](docs/alpha/examples.md) · [Python](docs/alpha/python.md) · [JavaScript](docs/alpha/javascript.md) · [TypeScript](docs/alpha/typescript.md) · [Contributing](CONTRIBUTING.md)

**[Alpha 1 downloads](https://github.com/0xBokare/Bowl-SDK/releases/tag/v0.1.0-alpha.1)** · [SHA256SUMS](docs/alpha/SHA256SUMS) · [Build source](https://github.com/0xBokare/Bowl-SDK/tree/505b6658b35a3bca1aeacfc09a0e3bb31ffbd24b). The published tag points to the earlier 0.0.1 source. The linked commit reproduces local SDK build `aebb6220aa867d493fb85787c7c19fa36335da78` (tree `2ae7c339f9d2e7df706e04ff93e2cddc798c3532`). The Linux x64 artifacts are unsigned and experimental. The published wheel and npm package target [the source tree of browser build `8a501fc791c02692ea83c34ff595caf083bd47b6`](https://github.com/0xBokare/Bowl/tree/d0d9c3400708a10d7777e04d8eed2de428cff143). If a download ends in .tgz.tar or .tar.gz.tar, remove only the final .tar before checking the hashes and installing.

## Compatibility

| Component | Candidate |
| --- | --- |
| Browser | [Bowl 0.1.0-alpha.1 for Linux x64](https://github.com/0xBokare/Bowl/commit/076db7db87c85464896fa714d11e877108bfc617) |
| SDK | Python 0.1.0a1 · npm 0.1.0-alpha.1 · experimental protocol v1 · [exact pin](protocol/pin.json) |
| Clients | Python 3.10+ · Node 22+ ESM · bundled TypeScript declarations |

These are local archives. Registry publication is pending. Verify the checksum list and unpack the matching examples first. Serve the loopback demo in [the connection guide](docs/alpha/connect.md). Enable Automation in Settings. Copy only the endpoint and instance into Bash variables as described there. Enter each fresh pairing code at the hidden prompt.

## Python

```bash
python3 -m venv .venv
.venv/bin/python -m pip install ./bowl_sdk-0.1.0a1-py3-none-any.whl
.venv/bin/python python/first_connection.py "$socket" "$instance"
```

The distribution is bowl-sdk. Import `Browser` from `bowl_sdk`. Check the browser version, title and origin before interacting.

## JavaScript

```bash
npm install --ignore-scripts ./bowl-sdk-0.1.0-alpha.1.tgz
node javascript/first-connection.mjs "$socket" "$instance"
```

Use `import { Browser } from "@bowl/sdk"` and disconnect in finally.

## TypeScript

Install the Node package above. Use NodeNext with a .mts file.

```bash
npm install --ignore-scripts -D typescript@5.9.3 @types/node@24.19.5
./node_modules/.bin/tsc --strict --skipLibCheck --target ES2022 --module NodeNext typescript/first-connection.mts
node typescript/first-connection.mjs "$socket" "$instance"
```

## Automate a local form

Reload the sample, then run `node javascript/fixture.mjs "$socket" "$instance"`. Inspect the grant list and each action. The client checks DOM metadata, submits synthetic records, extracts the table and cancels a pending wait. Inspect the JSON and CSV next to the script. Review prior effects after an interruption.

[Saved workflows](docs/studio-workflows.md) · [Extension authoring](docs/extension-development.md) · [Offline diagnostics](docs/diagnostics.md) · [Events and errors](docs/event-lifecycle.md) · [Security](SECURITY.md) · [Draft notes](docs/alpha/notes.md)

Maintained by [0xBokare](https://github.com/0xBokare). No automatic discovery, standing browser grant or remote listener.
