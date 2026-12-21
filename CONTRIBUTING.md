# Contributing

Run `python3 scripts/check-release-docs.py` from the repository root after editing public release guidance. Preserve historical reports and never move published tags.

During the alpha freeze, target focused fixes with disposable fixtures. Include exact revisions, a failing reproduction and regression evidence. Keep personal profiles and terminal logs out of reports.


Use a development branch and a reviewed pull request. Run the contract, client, packaging and browser integration checks. Keep the authoritative browser contract pinned; do not edit generated files manually. Use controlled local fixtures for writes. No publication or signing from CI.

## Reproduce the build

Use Linux x64, Node 22 and Python 3.10+ with venv. Start from a clean branch. Inspect the dependency lock and development instructions before installation.

```bash
python3 -m venv .venv
.venv/bin/pip install build==1.2.2.post1
.venv/bin/python -m build packages/python --outdir "$PWD/artifacts/python"
.venv/bin/pip install artifacts/python/*.whl
.venv/bin/python -m unittest discover -s packages/python/tests
npm ci --prefix packages/javascript
npm run typecheck --prefix packages/javascript
npm run build --prefix packages/javascript
npm test --prefix packages/javascript
python3 scripts/reference.py
git diff --exit-code -- docs/alpha
```

## Trust and build flow

```mermaid
flowchart LR
  A[Browser registry] --> B[Generated v1 contract]
  B --> C[Python wheel]
  B --> D[Node package and declarations]
  C --> E[Installed clients]
  D --> E
  E --> F[Local socket]
  F --> G[Browser permission gateway]
  G --> H[Authorized document]
```

Main owns review, target identity and cancellation. The SDK manages transport and response validation. Update contracts only from the pinned checkout. Add parity tests before changing a public wrapper. Edit guides in docs/alpha and the reference generator for API changes. Test actual installed clients and submit a focused draft with limitations and rollback steps. See [development](docs/development.md) and [release procedure](docs/alpha/release.md).
