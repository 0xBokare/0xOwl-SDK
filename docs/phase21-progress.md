# Phase 21 · Internal alpha log

## 21A · Freeze and audit

Source at branching `8e1cac00bce88f86f922c731d5306be34685894c`. Default main `142b61e1c09807238481be71810c415b66224226` is an ancestor. Clean working tree. Scanned 152 tracked paths including package manifests, historical evidence and workflows. GitHub returned 11 open PRs. Feature freeze applies to both repos. Preserve version 0.0.1, MIT, approved artwork and experimental v1. No distribution approval.

The table is the pre-branch snapshot. Ancestor checks compare each PR head with the Phase 20 tip. No branch-protection assumption follows from an ancestry check.

| PR | State | Base | Head | Revision | Ancestor |
|---|---|---|---|---|---|
| 11 | open draft | phase-19.1/browser-ui-compatibility | phase-20/alpha-sdk-qualification | 8e1cac00bc | yes |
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

Before any rename inspect 22 tracked references with `git grep -IlE 'zero-brouser|0xOwl-SDK'`. Keep immutable evidence unchanged. Confirm links, package metadata, branch rules and external integrations manually.

Resume from the latest Phase 21 branch and check the two draft PR heads before any new edits. Record immutable revisions in the external run record after packaging. Do not rewrite historical reports.

## 21A–B · Evidence

The maintainer confirms physical Kali Linux x64 testing on an i3-4130 with 8 GB of RAM and a 256 GB SSD. No individual acceptance report, revision or digest supplied by the tester was available for comparison. The archived internal Phase 20 image had SHA-256 fa86448d50f4815aa6e8cc35cc1c576ab68746f4c3e47aa500a9a8a100e5b3f1. No claim is made for a rebuilt binary. The previous ten browser and eight SDK workflow results are historical only.

The previous tips remain the bases. Audit the default branch again before integration. The new draft PR records exact source IDs, merge-tree rehearsal results, checks and artifacts after build. No integration or distribution decision is implied.

## 21C–O · Distribution preparation

A dry-run patch proposes version metadata. The approved 0.0.1 builds remain unchanged in identity. A prerelease interval mismatch was fixed in both authoring validators. Four Python and four Node extension tests passed locally including exact prerelease acceptance and stable interval denial. Contract regenerated against browser d28b979e2b8a82e22615302e469f46f13be9ad4f with unchanged protocol v1 schema.

[Connection](alpha/connect.md), [exercises](alpha/examples.md), [Python](alpha/python.md), [JavaScript](alpha/javascript.md) and [TypeScript](alpha/typescript.md) feed the browser handbook. Generate with python3 scripts/reference.py after compiling TypeScript. SDK qualification compares regenerated docs. Issue forms, notices, [notes](alpha/notes.md) and [runbook](alpha/release.md) are review material only.

## 21P–R · Resume

Check the latest draft record for exact revisions, installed package hashes and results. Repeat the pinned integration and clean archive installation if any byte changes. Do not infer namespace ownership from registry response codes. A verified private disclosure route, external review, version selection, integration and publication require separate decisions. No deployment or registry write is enabled here.
