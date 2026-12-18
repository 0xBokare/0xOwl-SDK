# Phase 14.3 · SDK qualification recovery

Evidence recovered 2026-12-18. This is a partial acceptance report, not release authorization.

Browser pin: `068e4d58b1ab455e0eaaeaf6d15becd39c292445`. Tested SDK revision: `93c88c268d05f9f5be146841123339ce0b73dc01`. Recorded schema SHA-256: `edd26a5d6e588577fc94b155cc1d271633fc2cd6d9fbbf7c867987e4ae5c0eb7` (not independently recomputed in this recovery).

## Endurance evidence

[Push workflow](https://github.com/0xBokare/0xOwl-SDK/actions/runs/50218553600): all four shards succeeded. ENDURANCE_COMPLETE job log records show 25 cycles per shard, 75 connections and disconnects, 75 navigations, 125 forms, 25 cancellations, 250 discoveries and zero failed cycles each. Aggregate: 300 connections/disconnects, 300 navigations, 500 forms, 100 cancellations, 1,000 timed discoveries, 150 Python and 150 Node sessions. Numerical targets met. This is bounded qualification, not indefinite stability.

| Shard | Job | Main RSS baseline/peak/final KiB | Renderer RSS KiB | SDK RSS KiB | Scan p50/p95 ms |
|---|---|---|---|---|---|
| 0 | 154880208009 | 196528/226900/222952 | 239312/366988/363912 | 31336/105412/93316 | 14.39/18.36 |
| 1 | 154880207650 | 196116/226532/221504 | 241988/379760/370440 | 30536/108708/93484 | 15.30/19.64 |
| 2 | 154880207963 | 195960/226652/222452 | 242308/378084/376892 | 31616/104396/93360 | 12.06/18.60 |
| 3 | 154880207991 | 193324/224556/221312 | 261144/365064/356716 | 31684/106080/94236 | 15.92/21.02 |

Main FD baseline/peak/final ranges: 143–146/144–147/142. SDK FD: 186–193/205–211/204–210. Renderer FD slots: 1024 throughout (capacity, not open descriptors). Guest/shell listeners: 30/12 throughout. Children: 5–6/6/6. Connections, pending, active and draining: 0/1/0; queued bytes zero. Peak CPU percentages across shards: main 61.63–189.11, renderer 34.38–189.11, SDK 80–189.11; multicore percentages can exceed 100. Baseline CPU zero (initial sample); final main 4.02–14.72, renderer 7.28–24.54, SDK 0–2.43. Memory grew; longer sustained-session behavior remains unverified. No protected handles were inspected.

## Recovery checklist

- PASS: historical numerical endurance targets and four successful shard jobs.
- PASS: historical SDK pin matches observed browser revision.
- NOT RUN: independent schema digest recomputation, full original requirement-level matrix, exhaustive event/error coverage review, clean installed examples review, sustained single-session qualification, unified physical bundle and individual distribution checksum verification.
- BLOCKED: original interrupted local working tree and stash recovery from this remote-only inspection.
- MANUAL VERIFICATION REQUIRED: native System Terminal workflow on physical Kali, independent security/accessibility assessment, legal clearance.
- NOT RUN: final CI at the documentation commit; historical evidence above applies to the explicitly recorded tested revision.

Next: recover local changes without reset; inspect original acceptance requirements and integration logs; run missing tests and assemble physical bundle; verify final CI and update this report. No merge, publication, version change, repository rename or Phase 15 authorization.

Recommendation: ENGINEERING QUALIFICATION INCOMPLETE.
