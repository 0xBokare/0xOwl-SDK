# Phase 18 progress

## 18A · 20 December 2026

Clean branches from browser 79a224b and SDK e3ebe38. Both drafts remain open. All ten browser and eight SDK base runs succeeded. Phase 17 measured idle shell RSS of 272.11 MiB versus 252.32 before Studio. Post-collection it was 183.42 versus 174.95 MiB. Listener counts stabilized at 281. Compare both natural idle and retained heap after the new workload. Physical acceptance remains open.

The browser already validates strict v1 and v2 JSON, maps operations to registered commands, protects the six bundled identities, migrates the atomic registry and quarantines stale approvals. Manager review, one-use execution, document checks and dataset ownership stay authoritative. Keep Extension Studio inside Extensions. Authoring generates data offline using a browser-generated schema. Leave automation protocol v1 independent. Permit workflow composition only for explicitly pinned, read-only operations with an additional review inside the existing lock. The Inspector continues to issue document-bound handles only.

Resume on phase-18/extension-ecosystem and phase-18/extension-toolkit. Inspect the latest draft checks and pin before relying on any candidate. Remaining work at audit includes authoring, integration, qualification, documentation and packaging.

## 18F and 18I

Offline authoring from the browser schema. Local PASS for three Python and three JS tests, TypeScript build, generated contract test and synthetic workflow compilation. Rebuild with the contract pinned in protocol/pin.json. The CLI checks static data only. No new connected permission.

## 18K through 18M

The installed package job compares output across Python, JavaScript, TypeScript and bowl-ext, including the exact fixture. Inventory checks require a byte-identical extension schema in all three packages. Timed jobs retain the existing workload and add Manager, Studio validation, installation, five reviewed reads, disable and removal per round. Use the authoring tutorial and physical checklist. Recover by checking draft #8 for exact revision outcomes before rebuilding. Never reuse memory evidence after repinning.

Repinned after synchronized Studio form, redacted export and packaged lifecycle coverage. Python and JS now enforce UTF-16 metadata limits consistently. Repeated three Python and three Node authoring tests and generated contract check locally (PASS). Recheck hosted results on this revision.
