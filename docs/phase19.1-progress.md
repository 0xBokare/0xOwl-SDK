# Browser interface compatibility

Bowl SDK 0.0.1 targets the exact [browser pin](../protocol/pin.json) for Phase 19.1 on Linux x64. See [browser PR 27](https://github.com/0xBokare/zero-brouser/pull/27). The Python distribution remains bowl-sdk, imported as bowl_sdk. The Node package remains @bowl/sdk.

## Pairing with the updated interface

Launch a local demo in a normal tab. Choose **API** on the tab strip. Keep the page visible beside the Automation controls. Enable the local server and use **Connect Application** to request a fresh, one-use pairing code. Check the actual site, capabilities and highlighted target before accepting. Revoke and disable the server after testing. Private tabs and hidden documents cannot become authorized targets. Restore visibility before requesting a new review. Never reuse stale approvals or automatically retry an uncertain write.

The search engine preference affects browser search fields. Yandex is the fresh default. Existing saved providers are preserved. SDK navigation still uses explicit approved URLs. Internal Settings and Library commands do not expose new protocol targets.

## Verification

The protocol remains experimental v1. The SDK requires a new pin and updated Actions branch filters. There is no new transport, browser authority or library API. Regenerate from the pinned browser using scripts/sync-contract.sh. Verify generated declarations and package copies, Python and Node tests, installation in fresh environments, the loopback browser integration, endurance shards and extended memory on the exact revision. Only accept packages matching both the browser release manifest and protocol/pin.json. See the draft pull request for revision-specific outcomes. Physical Kali verification remains separate.
