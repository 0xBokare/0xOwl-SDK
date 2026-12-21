"""Check or copy only the pinned browser's committed MIT vectors."""
import argparse
import json
import subprocess
from pathlib import Path
from xml.etree import ElementTree

parser = argparse.ArgumentParser()
parser.add_argument("browser", type=Path)
parser.add_argument("--write", action="store_true")
args = parser.parse_args()
pin = json.loads(Path("protocol/pin.json").read_text())["browserRevision"]
def git(*command):
    return subprocess.check_output(["git", "-C", args.browser, *command])

if git("rev-parse", "HEAD").decode().strip() != pin:
    raise SystemExit("Wrong browser revision")
for name in ("bowl-symbol", "bowl-sdk-logo", "bowl-sdk-logo-dark"):
    target = Path("docs/branding", name + ".svg")
    expected = git("show", pin + ":" + target.as_posix())
    if args.write:
        target.write_bytes(expected)
    if target.read_bytes() != expected:
        raise SystemExit(f"Brand drift in {target}")
    paths = ElementTree.fromstring(expected).findall("{http://www.w3.org/2000/svg}path")
    geometry = [(path.get("id"), path.get("d")) for path in paths]
    if name == "bowl-symbol":
        canonical = geometry
    if [key for key, _ in geometry] != ["rim", "interior"] or geometry != canonical:
        raise SystemExit(f"Unexpected symbol in {target}")
print("BOWL_SDK_VECTORS_VERIFIED", pin)
