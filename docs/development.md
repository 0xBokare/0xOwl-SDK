# Development and qualification

Use Linux x64, Python 3.10+ (CI records actual interpreter) and Node 22+ ESM. No CommonJS, browser frontend, Windows or macOS claims. Clone [Bowl-SDK](https://github.com/0xBokare/Bowl-SDK) and work from main. Browser integration requires the [exact browser pin](../protocol/pin.json). Read the [compatibility guide](protocol-compatibility.md) before regenerating artifacts.

Run:
```bash
node scripts/copy-contract.mjs
node scripts/generate-types.mjs --check
node scripts/contract-cases.mjs > tests/fixtures/generated-cases.json
python3 -m venv .venv
.venv/bin/pip install build==1.2.2.post1
.venv/bin/python -m build packages/python
.venv/bin/pip install packages/python/dist/*.whl
.venv/bin/python -m unittest discover -s packages/python/tests -v
npm ci --prefix packages/javascript
npm run build --prefix packages/javascript
npm test --prefix packages/javascript
```

The SDK workflow builds internal wheel, sdist and npm tarball, records checksums and inventories, then independently retrieves and installs artifacts. Browser integration uses an exact pinned checkout, verified schema digest and sandbox-enabled source build. The disposable test harness adapts the browser's existing native and packaged qualification to installed SDK examples, without committing changes to the browser repo. It uses only controlled loopback form writes with trusted UI reviews.

The Python test peer and generated cases are synthetic fixtures, not browser integration. Unit tests cover request/result/event shapes, correlation, cancellation, connection closure and malformed peers. Actual Electron and unpacked/extracted AppImage stages separately qualify installed packages. Test logs and screenshots belong to the corresponding exact revision; never treat skipped or failed stages as passed.

No npm/PyPI publication, signed builds, or public release. Report actual dependencies and known security issues. Review package inventories before release; physical and independent gates remain separate.
