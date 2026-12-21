from unittest import TestCase
from types import SimpleNamespace
from bowl_sdk import BowlError, Locator, Scan


class QueryTest(TestCase):
    def test_complete_scan(self):
        item = SimpleNamespace(name="Sample", role="textbox", enabled=True)
        page = SimpleNamespace(scan=lambda limit: Scan((item, item), 1, False))
        q = Locator(page, "sam", partial=True, ignore_case=True)
        self.assertEqual(q.count(), 2)
        self.assertIs(q.one(1), item)
        with self.assertRaises(BowlError):
            q.one()
        page.scan = lambda limit: Scan((item,), 1, True)
        with self.assertRaises(BowlError):
            q.count()
