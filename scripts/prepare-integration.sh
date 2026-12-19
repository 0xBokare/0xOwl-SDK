#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
retrieved=$(realpath "${1:?artifact directory}")
project=$(realpath -m "${2:?project directory}")
mkdir -p "$project/external" "$project/tools" "$project/wheelhouse"
wheel=$(find "$retrieved/python" -name '*.whl' -print -quit)
tgz=$(find "$retrieved/javascript" -name '*.tgz' -print -quit)
python3 -m venv "$project/external/.venv"
"$project/external/.venv/bin/pip" download --only-binary=:all: --dest "$project/wheelhouse" "$wheel"
"$project/external/.venv/bin/pip" install --no-index --find-links "$project/wheelhouse" "$wheel"
cp "$root/examples/typescript/studio.mts" "$root/examples/python/program.py" "$root/examples/javascript/program.mjs" "$root/physical/reviewed-records.json" "$root/physical/demo/index.html" "$project/external/"
cp "$root/examples/python/fixture.py" "$root/examples/javascript/fixture.mjs" "$root/examples/typescript/fixture.mts" "$project/"
cp "$project/fixture.py" "$project/fixture.mjs" "$project/external/"
cp "$root/tests/fixtures/navigation.py" "$root/tests/fixtures/navigation.mjs" "$project/external/"
cp "$root/examples/python/revocation.py" "$project/external/revocation.py"
cp "$root/examples/javascript/revocation.mjs" "$project/external/revocation.mjs"
cp "$project/fixture.mts" "$project/external/typed.mts"
(cd "$project/external"; npm init -y >/dev/null; npm install --ignore-scripts --no-audit "$tgz")
cp "$root/packages/javascript/package.json" "$root/packages/javascript/package-lock.json" "$project/tools/"
npm ci --prefix "$project/tools"
node "$project/tools/node_modules/typescript/bin/tsc" --target ES2022 --module NodeNext --moduleResolution NodeNext --strict --skipLibCheck --typeRoots "$project/tools/node_modules/@types" "$project/external/typed.mts" "$project/external/studio.mts"
test -f "$project/external/typed.mjs"
test -f "$project/external/studio.mjs"
echo SDK_TYPESCRIPT_INSTALLED_DECLARATIONS_PASS
printf 'OWL_SDK_PROJECT=%s\nOWL_SDK_WHEEL=%s\nOWL_SDK_TARBALL=%s\n' "$project" "$wheel" "$tgz" >> "$GITHUB_ENV"
