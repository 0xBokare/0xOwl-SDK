"""Audit new SDK identities; retain historical records and actual repository links."""
import json
import re
import subprocess
from pathlib import Path

files = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
rows = []
violations = []
for name in files:
    if not name or not name.endswith((".md", ".py", ".ts", ".mjs", ".mts", ".json", ".yml", ".sh", ".toml", ".svg")):
        continue
    for index, line in enumerate(Path(name).read_text().splitlines(), 1):
        for m in re.finditer(r"0xBrowser|zero brouser|zero browser|0xO >|0xowl(?:-sdk)?|@0xowl/sdk|\boxowl\b|\bOwl(?:Connection)?Error\b|zero-brouser", line, re.I):
            if name == "scripts/branding-audit.py":
                category = "audit-pattern"
            elif "github.com/0xBokare/" in line or "repository: 0xBokare/" in line or '"browserRepository"' in line:
                category = "repository-reference"
            elif name.startswith(("docs/phase14-acceptance","docs/rebranding","docs/protocol-compatibility","docs/repository-rename-checklist","protocol/")) or name.endswith("/protocol/pin.json") or name == "CHANGELOG.md":
                category = "historical-or-compatibility"
            elif name == ".github/workflows/sdk-ci.yml" and "dist/linux-unpacked/zero-brouser" in line:
                category = "packaged-executable"
            else:
                category = "review"
            row = {"file":name,"line":index,"match":m.group(),"category":category}
            rows.append(row)
            if category == "review" and name.startswith(("packages/python/src/","packages/javascript/src/","examples/")):
                violations.append(row)
assert not Path("packages/python/src/oxowl").exists()
assert json.loads(Path("packages/javascript/package.json").read_text())["name"] == "@bowl/sdk"
Path("brand-audit").mkdir(exist_ok=True)
Path("brand-audit/sdk-inventory.json").write_text(json.dumps({"entries":rows,"violations":violations},indent=2)+"\n")
print("BOWL_SDK_BRAND_AUDIT",len(rows),json.dumps(violations))
if violations:
    raise SystemExit(1)
