# Release and rollback runbook

## Alpha 1 record

[Bowl](https://github.com/0xBokare/Bowl/releases/tag/v0.1.0-alpha.1) and [Bowl SDK](https://github.com/0xBokare/Bowl-SDK/releases/tag/v0.1.0-alpha.1) shipped on 21 December 2026. Both repository renames and source integrations are complete. The existing tags reference earlier 0.0.1 trees. See the [release notes](notes.md) for the actual build sources. Preserve the tags and published bytes. GitHub-generated source archives for those tags do not reproduce the binaries.

## Preparing the next release

1. Start from current main in both repositories. Choose new matching SemVer and Python prerelease versions. Check the branch rules, required reviews and dependency audit. Do not rerun the Alpha 1 preview as a release command.
2. Update browser metadata, lockfile, exact bundled extension targets and generated schemas. Test legacy migration, replacement review and rollback. Merge the reviewed browser PR and record the final SHA.
3. Update the SDK browser pin and workflow checkouts, package versions and exported versions. Run the SDK contract sync against the clean pinned browser. Rebuild the Python packages and Node.js package with declarations. Regenerate the API references and test all examples.
4. Update both changelogs, installation commands, release notes and per-repository checksum files. Run the documentation checks and build the combined handbook.
5. Run browser CI, native desktop, protocol, visual, upgrade, stability, installed SDK and endurance checks on the intended revisions. Verify retrieved artifacts, licenses and notices. Record physical Kali testing and independent reviews separately.
6. Compare each tag target with the build commit before publication. Check filenames and versions inside each package. Verify the draft asset names and per-repository SHA256SUMS against clean downloads before announcing the release.

## Separate publication decisions

- Obtain explicit authorization for signing and verify identity and provenance independently. Recompute checksums after signing. Record source, builder, dependencies, license notices and SBOM.
- Obtain explicit tag approval per repository. Only after integration and verification, create a fresh, unused version tag on the exact reviewed revisions. Obtain separate approval for each GitHub prerelease. Attach only the reviewed distribution files and external digest list. Select prerelease and leave latest stable unchanged.
- Pages needs its own approval. Build the static handbook with both pinned sources. Review the output locally before uploading only the site directory.
- PyPI and npm are optional and independent. Verify namespace ownership with each service. For Python run `python -m twine check dist/*` in the clean packaging environment. For Node inspect `npm pack --dry-run --json` in packages/javascript. Retain private mode until an approved publication change. Use trusted CI publishing with repository and environment restrictions, separate minimal permissions and a non-default alpha channel on npm. Do not put tokens in chat or logs. Verify installed versions and pairing after any publication.

## Verify and recover

After approved publication fetch from each public URL into a clean directory. Verify prerelease flags, package metadata, digests, local installation, pairing, read-only calls, links, search, issue forms and uninstall behavior. Capture exact failures without credentials.

On discrepancy halt distribution. Preserve evidence, communicate affected revisions and seek owner approval before withdrawing a release, yanking a Python version, deprecating an npm version or reverting a deployment. Restore the last approved site and reviewed source by revert commits. Restore offline profile backups only with matching binaries. Repin SDK clients and requalify. Never silently replace a published file or move a tag.
