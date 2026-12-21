"""Pair explicitly and run one saved local program."""

import json
import sys
from pathlib import Path
from bowl_sdk import Browser, BowlError

socket, instance, workflow_id = sys.argv[1:]
try:
    with Browser.connect(
        socket,
        instance,
        label="Local records",
        capabilities=["metadata", "discover", "interact", "extract"],
    ) as browser:
        page = browser.authorized_tab()
        if (
            page.origin() != "http://127.0.0.1:8765"
            or page.title() != "Bowl protocol fixture"
        ):
            raise SystemExit("Select the loopback form first")
        job = browser.run_workflow(workflow_id)
        summary = job.result()
        rows = [
            r[0]
            for table in page.extract_tables()
            for r in table
            if len(r) == 2 and r[0] in ("one", "two") and r[1] == "Processed"
        ]
        if rows[-2:] != ["one", "two"]:
            raise SystemExit("Check previous effects before repeating")
        Path("python-program.json").write_text(
            json.dumps({"summary": summary, "processed": rows[-2:]}, indent=2) + "\n"
        )
except BowlError as exc:
    raise SystemExit(f"{exc.code} — inspect the form before another run") from None
