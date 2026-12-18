"""Observe a new isolated kit process tree. No command lines, paths or credentials in reports."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time


def sample(pid):
    # Some procfs implementations omit task/*/children. Read only PID pairs
    # for our UID and aggregate resident pages only for launcher descendants.
    children = {}
    try:
        pairs = subprocess.check_output(
            ["ps", "-u", str(os.geteuid()), "-o", "pid=,ppid="],
            timeout=3,
            text=True,
            stderr=subprocess.DEVNULL,
        )
        for line in pairs.splitlines():
            child, parent = map(int, line.split())
            children.setdefault(parent, []).append(child)
    except (OSError, subprocess.SubprocessError, ValueError):
        return dict(processes=0, rssMiB=0, inaccessible=1)
    todo = [pid]
    seen = set()
    rss = 0
    unavailable = 0
    while todo:
        current = todo.pop()
        if current in seen:
            continue
        seen.add(current)
        base = Path("/proc") / str(current)
        try:
            rss += int((base / "statm").read_text().split()[1]) * os.sysconf(
                "SC_PAGE_SIZE"
            )
            todo.extend(children.get(current, ()))
        except (FileNotFoundError, ProcessLookupError):
            continue
        except PermissionError:
            unavailable += 1
    return dict(
        processes=len(seen), rssMiB=round(rss / 2**20, 1), inaccessible=unavailable
    )


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--minutes", type=int, choices=(30, 60), default=30)
    parser.add_argument("--extract", action="store_true")
    parser.add_argument("--display", choices=("auto", "x11", "wayland"), default="auto")
    args = parser.parse_args()
    if os.geteuid() == 0:
        raise SystemExit("Use an ordinary desktop account")
    root = Path(__file__).resolve().parent
    command = (
        ["bash", "start.sh"] + (["--extract"] if args.extract else []) + [args.display]
    )
    with tempfile.NamedTemporaryFile(
        mode="w", dir=root, prefix="memory-", suffix=".json", delete=False
    ) as output:
        report = Path(output.name)
    samples = []
    target = args.minutes * 60
    start = time.monotonic()
    child = subprocess.Popen(command, cwd=root)
    print(
        "Exercise the disposable browser for three equal windows. Close Bowl normally after idle recovery.",
        flush=True,
    )
    announced = 0
    try:
        while child.poll() is None:
            t = round(time.monotonic() - start, 2)
            window = min(3, int(t * 3 / target) + 1) if t < target else 4
            if window != announced:
                print(
                    f"Window {window} of 3"
                    if window <= 3
                    else "Close extra tabs and tools. Leave Bowl idle for 60 seconds, then exit.",
                    flush=True,
                )
                announced = window
            samples.append(dict(seconds=t, window=window, **sample(child.pid)))
            if t >= target + 60:
                print(
                    "Observation finished. Exit Bowl normally to finalize the report.",
                    flush=True,
                )
                break
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
    except KeyboardInterrupt:
        print("Observation interrupted. Close the disposable browser normally.")
    code = child.wait()
    status = (
        "FAIL"
        if code
        else "PASS"
        if samples
        and samples[-1]["seconds"] >= target + 60
        and all(r["processes"] > 1 for r in samples if r["seconds"] >= 5)
        and not any(r["inaccessible"] for r in samples)
        else "SKIP"
    )
    summary = [
        f"{status} sampling duration and launcher exit (manual workload and memory assessment required)"
    ]
    for i in range(1, 5):
        rows = [r["rssMiB"] for r in samples if r["window"] == i]
        if rows:
            summary.append(
                f"Window {i} RSS MiB first/peak/last {rows[0]} / {max(rows)} / {rows[-1]}"
            )
    report.write_text(
        json.dumps(
            dict(
                status=status,
                requestedMinutes=args.minutes,
                exitCode=code,
                samples=samples,
            ),
            indent=2,
        )
    )
    with report.with_suffix(".txt").open("x") as readable:
        readable.write("\n".join(summary) + "\n")
    print(*summary, report.name, sep="\n")
    return int(status == "FAIL")


if __name__ == "__main__":
    raise SystemExit(run())
