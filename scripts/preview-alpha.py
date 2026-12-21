"""Print the proposed metadata patch for review. Never mutate the checkout."""
import difflib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
browser = (root / "src/main.cjs").exists()
alpha = "0.1.0-alpha.1"
python = "0.1.0a1"
prefix = "" if browser else "packages/javascript/"
changes = {}
for name in ["package.json", "package-lock.json"]:
    path = prefix + name
    old = (root / path).read_text()
    data = json.loads(old)
    assert data["version"] in {"0.0.1", alpha}
    new = old.replace('"version": "0.0.1"', f'"version": "{alpha}"', 2 if name == "package-lock.json" else 1)
    if name == "package-lock.json":
        locked = json.loads(new)["packages"]
        assert locked[""]["version"] == alpha
        assert all(v == data["packages"][k] for k,v in locked.items() if k)
    changes[path] = new
if browser:
    for file in sorted(root.glob("src/core/extensions/bundled/*.json")):
        original = json.loads(file.read_text())
        original.update(manifestVersion=2, appVersion=alpha)
        changes[str(file.relative_to(root))] = json.dumps(original, ensure_ascii=False, indent=2)+"\n"
else:
    for path, key in [("packages/python/pyproject.toml", "version"), ("packages/python/src/bowl_sdk/__init__.py", "__version__"), ("packages/javascript/src/index.ts", "export const version")]:
        old = (root / path).read_text()
        version = alpha if path.endswith(".ts") else python
        assert f'{key} = "0.0.1"' in old or f'{key} = "{version}"' in old
        changes[path] = old.replace(f'{key} = "0.0.1"', f'{key} = "{version}"')
for path,new in changes.items():
    old = (root / path).read_text()
    if old == new:
        continue
    print("".join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),"a/"+path,"b/"+path)),end="")

