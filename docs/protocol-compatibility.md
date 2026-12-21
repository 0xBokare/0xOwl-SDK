# Protocol compatibility

## Alpha 1 compatibility

| Component | Version or revision |
|---|---|
| Browser | Bowl 0.1.0-alpha.1 for Linux x86_64 |
| Python | `bowl-sdk` 0.1.0a1, Python 3.10+ |
| JavaScript and TypeScript | `@bowl/sdk` 0.1.0-alpha.1, Node.js 22+ ESM |
| Protocol | 1 experimental |
| Protocol schema SHA-256 | `3db4d35893d404ff33de5c55bf32aa4d868ba0152d254958e4a28a57280d20ab` |
| Browser pinned for repository tests | [da63ec64b465134184e0893930bbad0f13801894](https://github.com/0xBokare/Bowl/commit/da63ec64b465134184e0893930bbad0f13801894) |

For the published packages, see [installation and pairing](alpha/connect.md). The published SDK embeds the local browser build ID `8a501fc791c02692ea83c34ff595caf083bd47b6`. Its [matching source tree](https://github.com/0xBokare/Bowl/tree/d0d9c3400708a10d7777e04d8eed2de428cff143) is available on GitHub. For development and CI, use [pin.json](../protocol/pin.json). The application code and protocol schema are identical across those two browser revisions. The public tag points to earlier source. Do not use its automatic source archive to reproduce Alpha 1.

## Development checks

The browser repository is authoritative. [Generated manifest](../protocol/generated/protocol-v1-manifest.json), [schema](../protocol/generated/protocol-v1-schema.json), [synthetic examples](../protocol/generated/conformance-examples.json) were acquired from the pinned browser source in CI and digest checked. Reproduce with bash scripts/sync-contract.sh /path/to/clean/pinned/browser, after npm ci --ignore-scripts in that browser checkout. Then node scripts/generate-types.mjs and node scripts/copy-contract.mjs. Generated package copies are compared in CI. Pin changes require explicit review and new integration evidence.

Protocol v1 does not advertise a live revision hash or schema digest in protocol.info. Clients check version, instance, exact limits, granted capabilities, scope and (with metadata grant) browser version; this cannot attest the executable's commit. Pin the actual browser source/artifact separately; arbitrary future versions are not certified.

JSON Schema does not express live authorization, request-ID uniqueness, one-use pairing, capability uniqueness, frame byte sizes, deadlines, sequence monotonicity and concurrency. Both clients enforce client-side framing, correlation, bounded queues, capability uniqueness, strict peer validation and explicit connection lifecycle. The server remains the final authority.

Historical 0xOwl candidate reference: https://github.com/0xBokare/Bowl/actions/runs/50079451011/artifacts/17129062967. CI has a reproducible pinned source-build fallback; its newly built artifact may have a different byte hash. The SDK must not substitute browser main or unverified latest releases.

Package names bowl-sdk (import bowl_sdk) and @bowl/sdk are proposed, not reserved. Public registry lookup is not proof of ownership or legal clearance. npm scope must belong to the publishing account or organization. No publication authorized.
