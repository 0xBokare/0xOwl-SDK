# Building Your First Bowl Extension

Use Python 3.10+ or Node 22+ on Linux x64. Download and verify the [Alpha 1 packages](alpha/connect.md) before installing them locally. For this prerelease use manifestVersion 2 and the exact appVersion `0.1.0-alpha.1`. Dependency installation may need network access. Authoring runs offline. Keep package files separate from the browser profile.

```bash
python3 -m venv .venv
.venv/bin/pip install ./*.whl
npm install --ignore-scripts ./*.tgz
.venv/bin/bowl-ext init counter.json
.venv/bin/bowl-ext validate counter.json
.venv/bin/bowl-ext permissions counter.json
.venv/bin/bowl-ext format counter.json > formatted.json
.venv/bin/bowl-ext inspect counter.json
.venv/bin/bowl-ext test counter.json
.venv/bin/bowl-ext build counter.json -o ready.json
.venv/bin/python examples/extension.py > python.json
node examples/extension.mjs > node.json
cmp ready.json python.json && cmp python.json node.json
python3 -m http.server 8765 --bind 127.0.0.1 --directory demo
```

Init and build create new files exclusively. Format writes sorted UTF-8 JSON to stdout. Inspect reports a file hash for that format. Validate and test check the static definition and report executed=false. A malformed definition fails with a nonzero status. Never redirect output onto the input. Do not confuse a file checksum with the installed browser definition digest.

Open http://127.0.0.1:8765/ in Bowl. In Extensions turn on Developer mode, open ready.json and validate. Install the local file, confirm page.read and enable. Review the installed test in Studio or choose Review run in Manager. Confirm once and inspect the count. In Bowl Console enter `extension prepare local.demo`, inspect the summary and enter the returned command once. No pairing, SDK installation or extension package grants access by itself.

In Workflows browse extensions, choose local.demo, set the output name to count, validate, save and review. Alternatively import extension-workflow.json from the kit. It checks for a positive count on the demo origin and pins version 1.0.0. Confirm the additional native prompt. Try extensions/update.json via local update. Compare the version and unchanged permissions. The definition requires fresh enablement and the old workflow pin must fail. Review rollback, disable and remove the extension. Keep the loopback server in the foreground and stop with Ctrl+C.

## Intermediate example

```python
from bowl_sdk.extensions import create_extension, operation, portable
data = portable(create_extension("local.rows", [
    operation("extractTable"), operation("sample", rows=5)
]))
```

```js
import { createExtension, buildExtension } from "@bowl/sdk";
const { json, sha256 } = buildExtension(createExtension("local.rows", [
  {action:"extractTable"}, {action:"sample",rows:5}
]));
```

TypeScript uses the same ESM exports with ExtensionDefinition and ExtensionStep. See examples/typescript/extension.mts in the repository or examples/typed-extension.mts in the kit. Compile with strict NodeNext settings, ES2022 and Node types. Catch ValueError or Error for validation failures. Validate files from other authors with load_extension or validateExtension. Review every operation and declared author independently.

## Advanced compatibility

The browser owns the Draft 7 extension schema and additional semantic checks. V1 uses exact 0.0.1. V2 supports stable version intervals, optional license, roleCount and sample. Limit input to 64 KiB and 12 steps. Use a local dotted ID outside zero.*. Export requires data.export and an extraction step, plus separate browser approval. The workflow palette admits only pinned single page readers. Offline validation cannot check registry conflicts, document state, permissions or runtime results. Never execute package text. No remote registry, background scripts or protocol extension is required.
