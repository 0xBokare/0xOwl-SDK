#!/bin/bash
# Inputs are trusted, independently retrieved exact-head GitHub Actions artifacts.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
browser=$(realpath "$1")
sdk=$(realpath "$2")
dest=$(realpath -m "$3")
test -z "$(git status --porcelain --untracked-files=normal)"
(cd "$browser" && sha256sum -c SHA256SUMS)
(cd "$sdk" && sha256sum -c SHA256SUMS)
python3 scripts/verify-package-inventory.py "$sdk"
cmp protocol/pin.json "$sdk/pin.json"
pin=$(node -p 'require("./protocol/pin.json").browserRevision')
test "$pin" = "$(node -p 'require(process.argv[1]).sourceRevision' "$browser/release-manifest.json")"
mkdir "$dest"
cp -r physical/. "$dest/"
cp "$sdk"/python/*.tar.gz "$sdk"/{protocol-v1-schema,extension-schema}.json "$dest/"
cp "$browser"/*.AppImage "$browser"/{release-manifest.json,sbom.spdx.json} "$sdk"/python/*.whl "$sdk"/javascript/*.tgz "$sdk"/pin.json LICENSE "$dest/"
mkdir "$dest/examples"
cp examples/python/*.py examples/javascript/*.mjs "$dest/examples/"
cp examples/typescript/diagnostics.mts "$dest/examples/typed-diagnostics.mts"
cp examples/typescript/fixture.mts "$dest/examples/typed.mts"
cp examples/typescript/studio.mts "$dest/examples/studio.mts"
cp examples/typescript/extension.mts "$dest/examples/typed-extension.mts"
printf 'browser %s\nsdk %s\n' "$pin" "$(git rev-parse HEAD)" > "$dest/REVISIONS"
(cd "$dest"; find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum >SHA256SUMS; sha256sum -c SHA256SUMS)
python3 -I -B "$dest/verify_kit.py"
