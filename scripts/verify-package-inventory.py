"""Verify package contents, included contract and license; no extraction of archive paths."""
import hashlib
import json
import sys
import tarfile
import zipfile
from pathlib import Path, PurePosixPath

root=Path(sys.argv[1])
pin=json.loads((root/"pin.json").read_text())
expected=pin["schemaSha256"]
def check(names,read):
    for name in names:
        p=PurePosixPath(name)
        assert not p.is_absolute() and ".." not in p.parts, "unsafe archive path"
        assert not any(x in p.parts for x in ("node_modules",".venv","tests","__pycache__",".git")), name
    ext=[n for n in names if n.endswith("/extension-schema.json")]
    assert len(ext)==1 and read(ext[0])==(root/"extension-schema.json").read_bytes()
    schema=[n for n in names if n.endswith("/protocol-v1-schema.json")]
    manifest=[n for n in names if n.endswith("/protocol-v1-manifest.json")]
    assert len(schema)==1 and len(manifest)==1
    assert hashlib.sha256(read(schema[0])).hexdigest()==expected
    m=json.loads(read(manifest[0]))
    assert m["browserRevision"]==pin["browserRevision"] and m["schemaSha256"]==expected
    assert any(PurePosixPath(n).name=="LICENSE" for n in names)
    return len(names)
for p in sorted(root.glob("python/*.whl")):
    with zipfile.ZipFile(p) as z:
        names=[n for n in z.namelist() if not n.endswith("/")]
        assert any(n.endswith("/py.typed") for n in names)
        print("SDK_INVENTORY_PASS",p.name,check(names,z.read))
for p in sorted([*root.glob("python/*.tar.gz"),*root.glob("javascript/*.tgz")]):
    with tarfile.open(p,"r:gz") as t:
        members=[m for m in t.getmembers() if m.isfile()]
        assert all(m.isfile() or m.isdir() for m in t.getmembers())
        names=[m.name for m in members]
        def read(name):
            f=t.extractfile(name)
            assert f is not None
            return f.read()
        if p.suffix==".tgz":
            assert "package/dist/index.js" in names and "package/dist/index.d.ts" in names
            assert json.loads(read("package/package.json"))["version"]=="0.1.0-alpha.1"
        print("SDK_INVENTORY_PASS",p.name,check(names,read))
