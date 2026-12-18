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

# Build a separate entry point for long runs. No production preload changes.
setup = """
app.commandLine.appendSwitch('enable-precise-memory-info');
fs.mkdirSync(app.getPath('userData'),{recursive:true});
const localRoot=path.join(tmp,'project');
fs.mkdirSync(localRoot);
fs.writeFileSync(path.join(localRoot,'sample'),'local sample');
fs.writeFileSync(path.join(app.getPath('userData'),'zero-project-recents.json'),JSON.stringify([localRoot]));
"""
marker = "const html=fs.readFileSync"
assert source.count(marker) == 1
prefix = source[:start].replace(marker, setup + marker)
memory = """ await stage('memory-workloads',()=>require('./memory.cjs')({
 app,guest,origin,focus,act,status,dialog,until,win,command,layout,call,ui,connect,tmp
 }));
"""
(root / "memory-main.cjs").write_text(prefix + memory + source[end:])
(root / "memory.cjs").write_bytes(Path("tests/endurance/memory.cjs").read_bytes())
(root / "descriptors.cjs").write_bytes(Path("tests/endurance/descriptors.cjs").read_bytes())
