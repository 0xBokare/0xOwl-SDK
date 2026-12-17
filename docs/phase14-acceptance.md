# Phase 14 acceptance (development)

Browser baseline dd4a8a1c431821de1b49c19e30ed1727b02a4168 verified: full push 50079451011, full PR 50079468947, dedicated push 50079451211, PR 50079468913, native regression 50079451214 all passed. Full browser suite 230 passed/232 total, 2 skipped, zero failures. Retrieved candidate digest bb614bf5a701a6fdea99b4c2a81c5191dda51c9e1cd1bb8184fda34f5e0f9f7e. No browser source changes.

SDK empty repo initialized with separate minimal default-branch README at 142b61e1c09807238481be71810c415b66224226. Implementation on phase-14/sdk-foundation, draft PR #1. Contract acquisition CI [50093665933](https://github.com/0xBokare/0xOwl-SDK/actions/runs/50093665933) generated and checked the exact browser contract. Schema digest edd26a5d6e588577fc94b155cc1d271633fc2cd6d9fbbf7c867987e4ae5c0eb7.

Initial package workflow [50095409932](https://github.com/0xBokare/0xOwl-SDK/actions/runs/50095409932) passed six Python and six Node test groups, wheel/sdist/npm builds and retrieved installation. It reported an Ajv moderate advisory; the initial dependency lock was superseded by Ajv 8.20.0 and [lock refresh 50095944379](https://github.com/0xBokare/0xOwl-SDK/actions/runs/50095944379) reported zero npm vulnerabilities. Do not treat the early dependency checkpoint as final qualification.

Exact-head workflow results and artifact checksums must be verified in Actions and recorded on the draft PR; earlier success is not a later-head claim. Physical Kali 8GB, independent security/accessibility, license/legal/naming/provenance, publication, Windows/macOS transport and advanced automation remain separate gates. No public release or package publication.

## Installed SDK qualified checkpoint

Revision 55266a73fc220cc2b6529d466f8e4c6ef59f792c: [workflow 50097925606](https://github.com/0xBokare/0xOwl-SDK/actions/runs/50097925606) all four jobs passed. Seven Python and eight Node test groups, generated contract and exact browser pin checks, clean wheel/sdist/npm installation and checksum retrieval. Actual native PTY setup installed wheel into a venv, npm tarball into separate project, and compiled TypeScript with installed declaration files. Python, JavaScript and TypeScript installed examples passed real reviewed local fixture interactions, extraction, processing, cancellation and event handling, both from native PTY and external process. Thirteen desktop stages passed; both sandbox-enabled unpacked and extracted AppImage test forms passed all three languages. Earlier desktop harness timeouts were corrected by checking actual setup completion files rather than terminal echo counts; the failed runs are not counted. No browser repo changes.

At that checkpoint package SHA-256: npm tarball 9eb8e0be6af2a2387cae52571a56e32e7356260c8c49e1a40ab86503140547c3; wheel 52d3cfd4f8ade6f347f01a7145d0027958c37cc848cbd1126b873a625e486524; sdist 2df940b82bc373f4702ddf2f75563d6458cf74222b6d0cbbb33aaa680d4a4513. Later builds may differ.

[Quality diagnostics 50098550175](https://github.com/0xBokare/0xOwl-SDK/actions/runs/50098550175): Python lint passed, mypy no issues in six source files, pip-audit found no known runtime vulnerabilities. Pinned formatting output imported into branch. Registry lookups returned HTTP 404 for proposed oxowl and @0xowl/sdk names; does not prove availability/reservation, npm scope ownership or legal clearance.

The final exact-head push and PR results, package hashes, native external PTY and SDK revocation evidence, and resource measurements must be recorded separately on PR #1 after verification. No public package publication or merge authorized.
