import sys
from bowl_sdk import Browser, BowlError

try:
    with Browser.connect(sys.argv[1], sys.argv[2]) as browser:
        page = browser.authorized_tab()
        print(browser.version(), page.title(), page.origin())
except BowlError as exc:
    print(exc.code, exc.prior_effects_may_remain)
