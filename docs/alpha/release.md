# Release and rollback runbook

## Integration order

1. Read both [browser stack](https://github.com/0xBokare/zero-brouser/blob/phase-21/public-alpha-release/docs/phase21-progress.md) and [SDK stack](https://github.com/0xBokare/0xOwl-SDK/blob/phase-21/public-alpha-sdk/docs/phase21-progress.md) snapshots. Browser #29 targets phase-20/alpha-release-hardening at e6385e74e61759836f00cf30532e6a0e09e864ac, following #28. SDK #12 targets phase-20/alpha-sdk-qualification at 8e1cac00bce88f86f922c731d5306be34685894c, following #11. Read the actual heads and expected tree IDs from the draft records. Fetch main again. Stop on any unexpected head or base.
2. Confirm required reviews, branch protection and Actions permissions with the owner. Rehearse each tree locally. With a clean candidate checkout, run `git fetch origin main` then `git merge-tree --write-tree origin/main HEAD`. Compare to `git rev-parse HEAD^{tree}`. Any conflict or new content needs an explicit review and rerun. Inspect `git log --no-merges -p origin/main..HEAD | git patch-id --stable` for repeated patches.
3. Integrating oldest first permits individual approvals but changes dependent bases. Prefer one reviewed integration branch per repository retaining the candidate ancestry. After separate authorization, submit the browser tree to main first. Avoid replaying constituent patches. Do not close existing drafts automatically.
4. Freeze the resulting browser SHA. From the SDK checkout, point `protocol/pin.json` and the SDK CI revision assertion at it. Run `bash scripts/sync-contract.sh ../browser` with the corresponding checkout. Regenerate declarations and fixtures. Review every schema diff. Independently submit the SDK integration. Do not merge on the strength of an earlier run.
5. Require browser CI, documentation, overhead branding, native terminal, protocol and bounded stability checks. Require SDK contract, builds, quality, installed integration, endurance and timed memory runs. Verify triggers for every prospective integration branch before using it. A missing branch-filtered check is not a pass.

## Rename only after approval

Confirm availability and ownership of Bowl and Bowl-SDK. Save old remotes, branch rules, webhooks, runner permissions and package scope settings. Inventory tracked references with `git grep -nE 'zero-brouser|0xOwl-SDK'`. After owner renaming, update remotes, README links, badges, issue forms, checkout paths, release manifests, SDK pin repository, package URLs, installation snippets, generated references and the handbook builder together. Preserve legacy executable, profile and application identifiers and immutable evidence. Test clean clones, redirects, docs and both CI matrices before switching links. Restore the prior map if migration is rolled back by the owner.

## Version approval and rebuild

Run `python3 scripts/preview-alpha.py > ../version.patch` separately in each repository with distinct output locations. Inspect the proposed diff and run `git apply --check ../version.patch`. It is a metadata proposal only. Do not apply it to a qualified tree. After approval use a separate reviewed commit for browser and npm 0.1.0-alpha.1 and Python 0.1.0a1. Inspect package and lock roots, runtime version exports, About, packaging, protocol metadata, SDK wheel assertions, physical runner filenames, CI, fixtures and docs. Migrate bundled definitions to manifest v2 exact targets. Leave the frozen v1 schema intact. Review existing local v1 compatibility and quarantine behavior. Stable ranges exclude prereleases.

Regenerate the extension schema and SDK contracts against the final browser. Update stale assertions for actual approved versions while preserving negative tests. Build again. Confirm internal metadata matches every filename. Retest native clients and a clean download installation. Verify final image startup on Kali and complete security, accessibility, naming, notices and distribution review. A preliminary archive is never a public release.

## Separate publication decisions

- Obtain explicit authorization for signing and verify identity and provenance independently. Recompute checksums after signing. Record source, builder, dependencies, license notices and SBOM.
- Obtain explicit tag approval per repository. Only after integration and verification, use the proposed tag v0.1.0-alpha.1 on the exact reviewed revisions. Obtain separate approval for each GitHub prerelease. Attach only the reviewed distribution files and external digest list. Select prerelease and leave latest stable unchanged.
- Pages needs its own approval. Build the static handbook with both pinned sources. Review the output locally before uploading only the site directory.
- PyPI and npm are optional and independent. Verify namespace ownership with each service. For Python run `python -m twine check dist/*` in the clean packaging environment. For Node inspect `npm pack --dry-run --json` in packages/javascript. Retain private mode until an approved publication change. Use trusted CI publishing with repository and environment restrictions, separate minimal permissions and a non-default alpha channel on npm. Do not put tokens in chat or logs. Verify installed versions and pairing after any publication.

## Verify and recover

After approved publication fetch from each public URL into a clean directory. Verify prerelease flags, package metadata, digests, local installation, pairing, read-only calls, links, search, issue forms and uninstall behavior. Capture exact failures without credentials.

On discrepancy halt distribution. Preserve evidence, communicate affected revisions and seek owner approval before withdrawing a release, yanking a Python version, deprecating an npm version or reverting a deployment. Restore the last approved site and reviewed source by revert commits. Restore offline profile backups only with matching binaries. Repin SDK clients and requalify. Never silently replace a published file or move a tag.
