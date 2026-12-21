#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
browser=$(realpath "${1:?provide pinned browser checkout}")
pin=$(node -p "require('$root/protocol/pin.json').browserRevision")
digest=$(node -p "require('$root/protocol/pin.json').schemaSha256")
test "$(git -C "$browser" rev-parse HEAD)" = "$pin"
test -z "$(git -C "$browser" status --porcelain --untracked-files=no)"
mkdir -p "$root/protocol/generated"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(cd "$browser"; node scripts/protocol-schema.cjs > "$tmp/schema.json"; node scripts/protocol-schema.cjs --manifest > "$tmp/manifest.json")
echo "$digest  $tmp/schema.json" | sha256sum --check
node -e 'const m=require(process.argv[1]);if(m.browserRevision!==process.argv[2]||m.schemaSha256!==process.argv[3])process.exit(1)' "$tmp/manifest.json" "$pin" "$digest"
cp "$tmp/schema.json" "$root/protocol/generated/protocol-v1-schema.json"
cp "$tmp/manifest.json" "$root/protocol/generated/protocol-v1-manifest.json"
cp "$browser/protocol/conformance-examples.json" "$root/protocol/generated/conformance-examples.json"
(cd "$browser"; node scripts/extension-schema.cjs > "$tmp/extensions.json"; cmp "$tmp/extensions.json" protocol/extension-schema.json)
cp "$tmp/extensions.json" "$root/protocol/generated/extension-schema.json"
