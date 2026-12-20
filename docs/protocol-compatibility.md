# Protocol compatibility

Phase 20 uses the exact browser revision and generated schema hashes in [pin.json](../protocol/pin.json). Earlier fixed revisions below are historical. Require fresh installed-client evidence on both heads.


| Component | Pin |
|---|---|
| Browser | Bowl 0.0.1 |
| Browser revision | e6385e74e61759836f00cf30532e6a0e09e864ac |
| Protocol | 1 experimental |
| Schema SHA-256 | 3db4d35893d404ff33de5c55bf32aa4d868ba0152d254958e4a28a57280d20ab |
| Historical pre-Bowl browser artifact SHA-256 | bb614bf5a701a6fdea99b4c2a81c5191dda51c9e1cd1bb8184fda34f5e0f9f7e |
| Platform | Linux x64 |
| SDK | 0.0.1 unreleased |

The browser repository is authoritative. [Generated manifest](../protocol/generated/protocol-v1-manifest.json), [schema](../protocol/generated/protocol-v1-schema.json), [synthetic examples](../protocol/generated/conformance-examples.json) were acquired from the pinned browser source in CI and digest checked. Reproduce with bash scripts/sync-contract.sh /path/to/clean/pinned/browser, after npm ci --ignore-scripts in that browser checkout. Then node scripts/generate-types.mjs and node scripts/copy-contract.mjs. Generated package copies are compared in CI. Pin changes require explicit review and new integration evidence.

Protocol v1 does not advertise a live revision hash or schema digest in protocol.info. Clients check version, instance, exact limits, granted capabilities, scope and (with metadata grant) browser version; this cannot attest the executable's commit. Pin the actual browser source/artifact separately; arbitrary future versions are not certified.

JSON Schema does not express live authorization, request-ID uniqueness, one-use pairing, capability uniqueness, frame byte sizes, deadlines, sequence monotonicity and concurrency. Both clients enforce client-side framing, correlation, bounded queues, capability uniqueness, strict peer validation and explicit connection lifecycle. The server remains the final authority.

Historical 0xOwl candidate reference: https://github.com/0xBokare/zero-brouser/actions/runs/50079451011/artifacts/17129062967. CI has a reproducible pinned source-build fallback; its newly built artifact may have a different byte hash. The SDK must not substitute browser main or unverified latest releases.

Package names bowl-sdk (import bowl_sdk) and @bowl/sdk are proposed, not reserved. Public registry lookup is not proof of ownership or legal clearance. npm scope must belong to the publishing account or organization. No publication authorized.
