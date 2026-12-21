"""Offline integrity and revision checks for an already authenticated ZIP."""

import hashlib
import json
import os
import re
from pathlib import Path

IMAGE = "Bowl-0.1.0-alpha.1-linux-x64.AppImage"


def verify(root: Path) -> bool:
    try:
        root = root.resolve(strict=True)
        hashes = {}
        for row in (root / "SHA256SUMS").read_text().splitlines():
            digest, name = row.split("  ", 1)
            if not re.fullmatch(r"[a-f0-9]{64}", digest):
                return False
            path = root / name
            if (
                path.resolve() != path
                or not path.is_relative_to(root)
                or not path.is_file()
            ):
                return False
            key = path.relative_to(root).as_posix()
            if key in hashes:
                return False
            value = hashlib.sha256()
            with path.open("rb") as handle:
                for data in iter(lambda: handle.read(1024 * 1024), b""):
                    value.update(data)
            if value.hexdigest() != digest:
                return False
            hashes[key] = digest
        required = {
            IMAGE,
            "start.sh",
            "verify_kit.py",
            "accept.py",
            "pin.json",
            "REVISIONS",
            "release-manifest.json",
            "bowl_sdk-0.1.0a1-py3-none-any.whl",
            "bowl-sdk-0.1.0-alpha.1.tgz",
            "bowl_sdk-0.1.0a1.tar.gz",
            "protocol-v1-schema.json",
        }
        if not required.issubset(hashes) or list(root.glob("*.AppImage")) != [
            root / IMAGE
        ]:
            return False
        release = json.loads((root / "release-manifest.json").read_text())
        pin = json.loads((root / "pin.json").read_text())
        revisions = dict(
            line.split() for line in (root / "REVISIONS").read_text().splitlines()
        )
        return bool(
            re.fullmatch("[a-f0-9]{40}", revisions["sdk"])
            and re.fullmatch("[a-f0-9]{40}", revisions["browser"])
            and release["sourceRevision"]
            == release["buildRevision"]
            == pin["browserRevision"]
            == revisions["browser"]
            and hashes["protocol-v1-schema.json"] == pin["schemaSha256"]
            and release["artifacts"]
            == [
                {
                    "filename": IMAGE,
                    "bytes": os.stat(root / IMAGE).st_size,
                    "sha256": hashes[IMAGE],
                }
            ]
        )
    except (KeyError, TypeError, ValueError, OSError, RuntimeError):
        return False


if __name__ == "__main__":
    if not verify(Path(__file__).parent):
        raise SystemExit(
            "Kit does not match the verified inventory. Stop and extract a fresh copy."
        )
    print("Verified package integrity and browser pin")
