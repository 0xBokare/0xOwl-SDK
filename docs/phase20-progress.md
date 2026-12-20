# Phase 20 · Internal alpha log

## 20A · Freeze and audit

Source at branching `c4df9b350a7bed28a17074f930a1276ff1196c38`. Default main `142b61e1c09807238481be71810c415b66224226` is an ancestor. Clean working tree. Scanned 148 tracked paths including package manifests, historical evidence and workflows. GitHub returned 10 open PRs and no open standalone issues. Feature freeze applies to both repos. Preserve version 0.0.1, MIT, approved artwork and experimental v1. No distribution approval.

The table is the pre-branch snapshot. Ancestor checks compare each PR head with the Phase 19.1 tip. No branch-protection assumption follows from an ancestry check.

| PR | State | Base | Head | Revision | Ancestor |
|---|---|---|---|---|---|
| 10 | open draft | phase-19/diagnostics-sdk | phase-19.1/browser-ui-compatibility | c4df9b350a | yes |
| 9 | open draft | phase-18/extension-toolkit | phase-19/diagnostics-sdk | 914bed073f | yes |
| 8 | open draft | phase-17/automation-studio-sdk | phase-18/extension-toolkit | 6fe7989787 | yes |
| 7 | open draft | phase-16/dom-sdk | phase-17/automation-studio-sdk | e3ebe38271 | yes |
| 6 | open draft | phase-15/workflow-sdk | phase-16/dom-sdk | 01af6c3931 | yes |
| 5 | open draft | phase-14.4/memory-stability | phase-15/workflow-sdk | 5c8e633b2a | yes |
| 4 | open draft | phase-14.3/sdk-qualification | phase-14.4/memory-stability | 5987b58926 | yes |
| 3 | open draft | phase-14.1/bowl-sdk-rebranding | phase-14.3/sdk-qualification | 254cb48420 | yes |
| 2 | open draft | phase-14/sdk-foundation | phase-14.1/bowl-sdk-rebranding | 7e11afabe2 | yes |
| 1 | open draft | main | phase-14/sdk-foundation | c3dfd7bec3 | yes |

Before any rename inspect 20 tracked references with `git grep -IlE 'zero-brouser|0xOwl-SDK'`. Keep immutable evidence unchanged. Confirm links, package metadata, branch rules and external integrations manually.

Resume from the latest Phase 20 branch and check the two draft PR heads before any new edits. Record immutable revisions in the external run record after packaging. Do not rewrite historical reports.

## 20D–N · Installation safeguards

Bind the physical runner to exactly one inventoried image, browser revision, SHA-256, protocol digest and packages. Five offline tamper regressions passed. The manual checklist covers browser, accessibility, local tools, printing and cleanup. Keep explicit user launch and disposable profile handling. Extend the isolated timed workload to 120 minutes alongside the existing 30 and 60 minute runs. The SDK public API and v1 schemas stay unchanged.

## 20O · Closeout

Check [draft PR 11](https://github.com/0xBokare/0xOwl-SDK/pull/11) for exact results and compare the browser release manifest with protocol/pin.json after retrieval. Keep the published defaults unchanged. Physical and independent approval remain external.
