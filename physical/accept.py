"""Offline checks and operator attestations. Never inspect profiles or command lines."""

import argparse
from verify_kit import verify
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parent
os.chdir(root)
parser = argparse.ArgumentParser()
parser.add_argument("--manual", action="store_true")
args = parser.parse_args()
rows = []


def check(label, result, source="probe"):
    status = {None: "SKIP", True: "PASS", False: "FAIL"}[result]
    print(status, label)
    rows.append(dict(test=label, status=status, source=source))


def probe(command):
    if not shutil.which(command[0]):
        return False
    try:
        return subprocess.run(command, timeout=10, capture_output=True).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


check("Bundle integrity and exact browser pin", verify(root))
check("Linux x64", sys.platform == "linux" and platform.machine() == "x86_64")
check("Unprivileged account", os.geteuid() != 0)
check("Python 3.10+", sys.version_info >= (3, 10))
check(
    "Node 22+",
    probe(
        [
            "node",
            "-e",
            "process.exit(Number(process.versions.node.split('.')[0])>=22?0:1)",
        ]
    ),
)
check("npm", probe(["npm", "--version"]))
check(
    "FUSE device accessible",
    True if os.access("/dev/fuse", os.R_OK | os.W_OK) else None,
)
for variable in ("DISPLAY", "WAYLAND_DISPLAY"):
    check(variable + " set", True if os.environ.get(variable) else None)
for program in ("bash", "zsh", "fish", "xdotool", "wmctrl", "scrot", "xclip"):
    check("Optional " + program, True if shutil.which(program) else None)
if args.manual:
    for item in (
        "Native AppImage opens with isolated profile",
        "Extracted application opens with sandbox",
        "X11 window and launcher icons",
        "Wayland window and launcher icons",
        "Settings persist through a tab change",
        "Fresh Yandex, provider switch and separate search reset",
        "Settings filter, explicit homepage save and keyboard navigation",
        "Eligible pinned tab restored, private tab excluded from history",
        "Downloads destination, cancellation and file retention after record removal",
        "Local PDF opens and preview works",
        "Physical printer output verified on approved hardware",
        "Bookmark edit, history search and deletion in throwaway profile",
        "Automation Studio edits, validation, review and cancellation",
        "Declarative extension reviewed, installed, run and removed",
        "Opt-in diagnostics and reviewed redacted export",
        "No shell child left after normal shutdown",
        "Orca focus order, contrast, scaling and reduced motion",
        "Zsh when available",
        "Fish when available",
        "Both themes, clipboard, back and forward",
        "Bash, split sessions, Python and Node interpreters, detach and return focus",
        "Disposable project, trust prompt, edit and save",
        "Keyboard pairing, accessible approval labels, Escape and focus return",
        "Python sample results and cancellation",
        "Node sample results and cancellation",
        "Deny one action and verify no new row",
        "Revoke live session and reject old authorization",
        "Picker tooltip follows pointer and zoom, clears on Escape and never activates links or form",
        "Computed accessibility and DOM hints remain distinct on controls and open shadow samples",
        "Arrow navigation and watched branches refresh, pause, resume and stop cleanly",
        "Insertion preserves draft, requires unique control, supports undo and fresh approval",
        "Table, list and repeated previews match the synthetic rows and confirmed CSV",
        "1024x768 layout and keyboard focus",
        "1280x720 layout and keyboard focus",
        "1366x768 layout and keyboard focus",
        "1920x1080 layout and keyboard focus",
        "Memory settles after repeated tests and all test processes exit",
    ):
        answer = ""
        while answer not in ("p", "f", "s"):
            answer = input(item + " [p/f/s] ").strip().lower()
        check(item, {"p": True, "f": False, "s": None}[answer], "operator")
metrics = dict(
    cpuCount=os.cpu_count(),
    ramMiB=os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") // 2**20,
    freeGiB=shutil.disk_usage(root).free // 2**30,
)
with tempfile.NamedTemporaryFile(
    mode="w", dir=root, prefix="acceptance-", suffix=".json", delete=False
) as report:
    json.dump(dict(hardware=metrics, checks=rows), report, indent=2)
    with Path(report.name).with_suffix(".txt").open("x") as summary:
        for row in rows:
            print(row["status"], row["test"], "(" + row["source"] + ")", file=summary)
    print(Path(report.name).name)
sys.exit(int(any(row["status"] == "FAIL" for row in rows)))
