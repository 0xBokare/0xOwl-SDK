"""Reuse the pinned application's isolated fixture, startup, dialogs and shutdown."""

from pathlib import Path

root = Path(".browser/tests")
source = (root / "phase13-desktop.cjs").read_text()
start = source.index(" await stage('document-events-and-keyboard-pairing'")
end = source.index(" await stage('disable-and-cleanup'", start)
body = """ await stage('installed-endurance',()=>require('./endurance.cjs')({
 app,guest,origin,focus,act,status,dialog,until,win
 }));
"""
(root / "endurance-main.cjs").write_text(source[:start] + body + source[end:])
(root / "endurance.cjs").write_bytes(Path("tests/endurance/driver.cjs").read_bytes())

# Qualify the exact demo shipped with the kit in a disposable browser checkout.
(root / "fixtures/automation.html").write_bytes(
    Path("physical/demo/index.html").read_bytes()
)
