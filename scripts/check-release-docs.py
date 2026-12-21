"""Check public guidance against the source and the Alpha 1 download inventory."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sdk = (root / "packages/python/pyproject.toml").exists()
repo = "Bowl-SDK" if sdk else "Bowl"
package = root / ("packages/javascript/package.json" if sdk else "package.json")
version = json.loads(package.read_text())["version"]
release = f"https://github.com/0xBokare/{repo}/releases/tag/v{version}"
alpha = root / "docs/alpha"
pages = [root / name for name in ("README.md", "SECURITY.md", "ROADMAP.md", "CONTRIBUTING.md")]
pages.extend(alpha.glob("*.md"))
errors = []


def require(path, *values):
    text = path.read_text()
    for value in values:
        if value not in text:
            errors.append(f"{path.relative_to(root)} missing {value}")


require(root / "README.md", release, version, "docs/alpha/SHA256SUMS")
require(root / "CHANGELOG.md", release, version)
require(root / "SECURITY.md", version)
require(alpha / "notes.md", release)
if sdk:
    py = re.search(r'^version = "([^"]+)"', (root / "packages/python/pyproject.toml").read_text(), re.M)[1]
    pin = json.loads((root / "protocol/pin.json").read_text())
    compatibility = root / "docs/protocol-compatibility.md"
    pages.extend([compatibility, root / "docs/development.md", root / "docs/extension-development.md"])
    require(compatibility, version, py, pin["browserRevision"], pin["schemaSha256"])
    for language, expected in (("python", py), ("javascript", version)):
        page = root / "packages" / language / "README.md"
        pages.append(page)
        require(page, expected, version)
    wheel = f"bowl_sdk-{py}-py3-none-any.whl"
    npm = f"bowl-sdk-{version}.tgz"
    expected_files = {wheel, npm, f"bowl_sdk-{py}.tar.gz", "Bowl-SDK-examples.zip"}
    require(alpha / "connect.md", wheel, npm, "Bowl-SDK-examples.zip")
    require(root / "README.md", wheel, npm)
else:
    pages.extend([root / "docs/README.md", root / "docs/troubleshooting.md"])
    for folder in ("getting-started", "developer-guide"):
        pages.extend((root / "docs" / folder).glob("*.md"))
    image = f"Bowl-{version}-linux-x86_64.AppImage"
    expected_files = {image}
    require(root / "README.md", image)
    require(alpha / "install.md", image)
    require(root / "docs/getting-started/installation.md", image)

rows = (alpha / "SHA256SUMS").read_text().splitlines()
if (len(rows) != len(expected_files) or
        any(not re.fullmatch(r"[a-f0-9]{64}  [\w.-]+", row) for row in rows) or
        {row[66:] for row in rows} != expected_files):
    errors.append("Invalid repository checksum list or mismatched filenames")

stale = re.compile(
    r"0xBokare/(?:zero-brouser|0xOwl-SDK)|no public GitHub release|"
    r"internal (?:version |candidate )?0\.0\.1|unreleased (?:experimental|Node\.js)|"
    r"(?:0xOwl|Bowl|bowl_sdk|bowl-sdk)-0\.0\.1[-.]|Bowl 0\.0\.1 (?:is|targets)", re.I
)
for path in pages:
    text = path.read_text()
    for i, line in enumerate(text.splitlines(), 1):
        if stale.search(line):
            errors.append(f"{path.relative_to(root)}:{i} obsolete release reference")
    for href in re.findall(r"\]\(([^)\s]+)\)", text):
        location = href.partition("#")[0]
        if location and ":" not in location and not (path.parent / location).exists():
            errors.append(f"{path.relative_to(root)} broken link {location}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"{repo} {version}: {len(pages)} current guides and {len(rows)} artifact names verified")
