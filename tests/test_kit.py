"""Regression tests on a synthetic disposable kit."""

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "physical"))
from verify_kit import IMAGE, verify


class Integrity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = r = Path(tmp.name)
        for name in [
            IMAGE,
            "start.sh",
            "accept.py",
            "verify_kit.py",
            "bowl-sdk-0.1.0-alpha.1.tgz",
            "bowl_sdk-0.1.0a1-py3-none-any.whl",
            "bowl_sdk-0.1.0a1.tar.gz",
            "protocol-v1-schema.json",
        ]:
            (r / name).write_bytes(b"fixture")
        rev = "1" * 40
        self.digest = hashlib.sha256(b"fixture").hexdigest()
        (r / "pin.json").write_text(
            json.dumps(dict(browserRevision=rev, schemaSha256=self.digest))
        )
        (r / "release-manifest.json").write_text(
            json.dumps(
                dict(
                    sourceRevision=rev,
                    buildRevision=rev,
                    artifacts=[dict(filename=IMAGE, bytes=7, sha256=self.digest)],
                )
            )
        )
        (r / "REVISIONS").write_text(f"browser {rev}\nsdk {rev}\n")
        self.sign()
        self.assertTrue(verify(r))

    def sign(self):
        (self.root / "SHA256SUMS").write_text(
            "".join(
                f"{hashlib.sha256(p.read_bytes()).hexdigest()}  ./{p.name}\n"
                for p in self.root.iterdir()
                if p.name != "SHA256SUMS"
            )
        )

    def test_extra_image(self):
        (self.root / "0.AppImage").touch()
        self.assertFalse(verify(self.root))

    def test_modified_file(self):
        (self.root / IMAGE).write_text("different")
        self.assertFalse(verify(self.root))

    def test_mismatched_revision(self):
        (self.root / "REVISIONS").write_text(
            "browser " + "2" * 40 + "\nsdk " + "1" * 40
        )
        self.sign()
        self.assertFalse(verify(self.root))

    def test_missing_inventory(self):
        (self.root / "SHA256SUMS").write_text(f"{self.digest}  ./{IMAGE}\n")
        self.assertFalse(verify(self.root))

    def test_link(self):
        (self.root / IMAGE).unlink()
        (self.root / IMAGE).symlink_to("start.sh")
        self.assertFalse(verify(self.root))


if __name__ == "__main__":
    unittest.main()
