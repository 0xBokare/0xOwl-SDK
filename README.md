# Bowl SDK

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/branding/bowl-sdk-logo-dark.svg"><img src="docs/branding/bowl-sdk-logo.svg" width="300" alt="Bowl SDK overhead symbol and wordmark"></picture></p>

Inspect an authorized page, fill a local form or run a saved Bowl workflow from Python, JavaScript or TypeScript. The browser owns page access and asks before interactions.

[![MIT license](https://img.shields.io/badge/license-MIT-394451)](LICENSE) [Pairing](docs/alpha/connect.md) · [18 exercises](docs/alpha/examples.md) · [Python](docs/alpha/python.md) · [JavaScript](docs/alpha/javascript.md) · [TypeScript](docs/alpha/typescript.md) · [Contributing](CONTRIBUTING.md)

**[Alpha 1 downloads](https://github.com/0xBokare/Bowl-SDK/releases/tag/v0.1.0-alpha.1)** · [SHA256SUMS](docs/alpha/SHA256SUMS) · [Release notes and matching source](docs/alpha/notes.md)

The public Alpha 1 tag points to older source. Use the build link in the release notes for reproduction. If a downloaded filename ends in `.tgz.tar` or `.tar.gz.tar`, remove only the last `.tar` before verification.

## Compatibility

| Component | Development and compatibility |
| --- | --- |
| Browser | [Bowl 0.1.0-alpha.1 for Linux x64](https://github.com/0xBokare/Bowl/commit/da63ec64b465134184e0893930bbad0f13801894) |
| SDK | Python 0.1.0a1 · npm 0.1.0-alpha.1 · experimental protocol v1 · [exact pin](protocol/pin.json) |
| Clients | Python 3.10+ · Node 22+ ESM · bundled TypeScript declarations |

Use the GitHub release archives. Follow [package verification and filename instructions](docs/alpha/connect.md) before installing. Verify the checksum list and unpack the matching examples first. Serve the loopback demo in [the connection guide](docs/alpha/connect.md). Enable Automation in Settings. Copy only the endpoint and instance into Bash variables as described there. Enter each fresh pairing code at the hidden prompt.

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
