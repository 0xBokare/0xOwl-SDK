import unittest
import tempfile
from pathlib import Path
from bowl_sdk.extensions import create_extension, operation, portable, validate_extension, load_extension


class Extensions(unittest.TestCase):
    def setUp(self):
        self.m = create_extension("local.demo", [operation("roleCount", role="button")])

    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "local.json"
            f.write_bytes(portable(self.m))
            self.assertEqual(load_extension(str(f)), self.m)
            link = f.with_name("link")
            link.symlink_to(f)
            with self.assertRaises(OSError):
                load_extension(str(link))
            f.write_bytes(b" " * 65537)
            with self.assertRaises(ValueError):
                load_extension(str(f))

    def test_prerelease(self):
        from unittest.mock import patch
        from bowl_sdk.extensions import RULES

        with patch.dict(RULES, appVersion="0.1.0-alpha.1"):
            with self.assertRaisesRegex(ValueError, "Incompatible"):
                validate_extension(dict(self.m, appVersion=">=0.0.1 <0.2.0"))
            validate_extension(dict(self.m, appVersion="0.1.0-alpha.1"))

    def test_denials(self):
        for change in [
            dict(id="zero.demo"),
            dict(appVersion="9.0.0"),
            dict(permissions=["data.export"]),
            dict(code="script"),
            dict(name="😀" * 51),
            dict(name="misleading\u202e"),
            dict(manifestVersion=1),
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_extension({**self.m, **change})

    def test_steps(self):
        for steps in [
            [dict(action="preview")],
            [dict(action="extractTable"), dict(action="sort", column="constructor", direction="asc")],
            [dict(action="roleCount", role="unknown")],
        ]:
            with self.assertRaises(ValueError):
                create_extension("local.demo", steps)
        with self.assertRaises(ValueError):
            operation("execute")
