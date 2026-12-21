# Phase 14.3 · Installed client qualification

The previous [branding qualification](phase14.2-acceptance.md) remains historical. Browser 211cbbc and SDK 7e11afa were the clean starting points. The [new pin](protocol-compatibility.md) includes lifecycle guards and keyboard pairing. Regenerate the protocol against that clean revision and run `python3 scripts/brand-assets.py /path/to/browser`. The v1 experimental schema digest and approved artwork are unchanged. See [browser review](https://github.com/0xBokare/zero-brouser/pull/20) and [SDK check results](https://github.com/0xBokare/0xOwl-SDK/pull/3) for the final head and artifacts.

| Priority | Finding and verification |
|---|---|
| Critical | None confirmed by this internal audit. Independent review remains open. |
| High | Python could leave a socket open on invalid grants. Validate within the cleanup path and normalize allocation errors. Exercise partial replies, termination and duplicate sequences in both clients. |
| High | Prior short samples did not establish sustained behavior. Run the installed client matrix below. |
| Medium | Load events were conditional. Keep scope invalidation, test both positive peer events and real native navigation, including closing a tab with a held response. |
| Low | Add local link extraction and a bounded records option to the existing samples. |
| Manual verification | Physical device, keyboard and screen reader review, release notices, name ownership and independent review. |
| Future phase | Further automation and platform expansion are excluded. |

## Endurance evidence

The [workflow](../.github/workflows/endurance.yml) uses temporary profiles, loopback only, real GTK reviews and installed clients. Test pairing travels over a private pipe in the disposable runner. Normal use requires an explicit hidden prompt. The PR runs two cycles. Push runs four independent 25-cycle workers. Each cycle has one five-record session and two more navigation sessions. Navigation ends authority, so each worker re-pairs 75 times. The two interpreter processes persist. In session 38 each extended worker also performs 100 title reads at one-second intervals without refreshing its grant, alternating languages across workers. These are separate from discovery counts. Each cycle counts ten explicit scans separately from element lookups, five verified fill and submit pairs, one cancelled wait followed by a successful read and three completed document changes. Never sum different workflow attempts.

The [pilot](https://github.com/0xBokare/0xOwl-SDK/actions/runs/50218553600) measured 18–22 ms scan p95 and roughly 44–65 MiB additional renderer RSS per worker after the first cycle. The 100 ms p95 and 128 MiB renderer growth limits allow for scheduling and roughly twice observed growth. Main and combined SDK increases were below 6 MiB, so allow 32 MiB each for runtime allocation. These are regression alarms on CI, not hardware guarantees. Retain per-cycle samples for trend review. A rising RSS alone cannot establish a leak or a plateau.

Sample every 500 ms and at cycle boundaries. RSS includes shared pages. CPU is percent of one core per sampling interval, with no delta at initial baseline. Renderer FDSize is table capacity because the sandbox blocks descriptor enumeration. Actual main and SDK descriptor counts must stay within 25% of warm counts or eight extra, whichever is greater. Allow two extra processes or listeners for transient lifecycle activity. Check for zero remaining connections, approvals, operations, drains and queued output after every navigation. The child count covers Electron metrics and the two persistent clients. Inspect JSON artifacts for all workers, including failures.

## Reproduce

Follow [development](development.md) and [event and error handling](event-lifecycle.md). From the clean SDK checkout, retrieve the browser push candidate and SDK push packages for the exact revisions into separate directories outside the tree. Run `bash scripts/physical-kit.sh /path/to/candidate /path/to/packages /tmp/bowl-kali` using a new destination. Follow the [Kali guide](../physical/README.md). The packaged integration job builds its own executable from pinned source. Its hash may differ from the browser CI candidate.

The MIT package metadata and dependencies are inventoried in the package job. Read-only [PyPI](https://pypi.org/pypi/bowl-sdk/json) and [npm](https://registry.npmjs.org/@bowl%2fsdk) checks do not confer ownership or permission to publish. Retain the [rename procedure](repository-rename-checklist.md). No independent security, accessibility, legal or publication approval is implied.

## Historical recovery

The [original recovery snapshot](phase14.3-recovery.md) records the earlier pilot and the limitations of a remote-only inspection. The current checkout includes the recovered work, regenerated schema, package verification and kit. Use the head-specific checks linked above for results.
