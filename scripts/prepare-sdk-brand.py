"""Prepare reviewed SDK namespace migration; generate package lock with npm."""
import json,re,subprocess
from pathlib import Path
import sys
tracked=subprocess.check_output(["git","ls-files","-z"]).decode().split("\0")
# Keep historical acceptance records, existing repository URLs and the generated contract bytes.
changed=set()
def migrate(s):
    protected=[]
    def hold(m):
        protected.append(m.group())
        return "@@KEEP_"+str(len(protected)-1)+"@@"
    s=re.sub(r"https?://[^\s<>()\]\"']+|repository: 0xBokare/0xOwl-SDK|browserRepository[^\n]*",hold,s)
    s=s.replace("@0xowl/sdk","@bowl/sdk").replace("0xowl-sdk-0.0.1","bowl-sdk-0.0.1")
    s=s.replace("oxowl-0.0.1","bowl_sdk-0.0.1").replace("oxowl-py","bowl_sdk-py")
    s=s.replace("packages/python/src/oxowl","packages/python/src/bowl_sdk")
    s=re.sub(r"\boxowl\b","bowl_sdk",s)
    s=s.replace("0xOwl-SDK","Bowl SDK").replace("0xOwl SDK","Bowl SDK").replace("0xOwl","Bowl")
    s=s.replace("OwlError","BowlError").replace("OwlConnectionError","BowlConnectionError")
    # Legacy wire socket path is a stable compatibility identifier; preserve it in harnesses.
    for i,v in enumerate(protected):s=s.replace("@@KEEP_"+str(i)+"@@",v)
    return s
for f in tracked:
    if not f or f.startswith(("protocol/","packages/python/src/oxowl/protocol/")) or f in ["docs/phase14-acceptance.md","packages/javascript/package-lock.json",".github/workflows/bootstrap-contract.yml","scripts/prepare-sdk-brand.py",".github/workflows/bowl-sdk-prepare.yml"] or not f.endswith((".md",".py",".ts",".mjs",".mts",".sh",".toml",".json",".yml")):continue
    p=Path(f);s=p.read_text();t=migrate(s)
    if f=="packages/python/pyproject.toml":t=t.replace('name = "bowl_sdk"','name = "bowl-sdk"')
    if f.startswith(".github/workflows/"):
        t=t.replace("phase-14/sdk-foundation, main","phase-14/sdk-foundation, phase-14.1/bowl-sdk-rebranding, main").replace("[phase-14/sdk-foundation]","[phase-14/sdk-foundation, phase-14.1/bowl-sdk-rebranding]").replace("branches: [main]","branches: [main, phase-14/sdk-foundation]")
        t=t.replace("https://pypi.org/pypi/oxowl/json","https://pypi.org/pypi/bowl-sdk/json").replace("https://registry.npmjs.org/@0xowl%2fsdk","https://registry.npmjs.org/@bowl%2fsdk").replace("grep -v '^bowl_sdk'","grep -vi '^bowl[-_]sdk'")
    if f=="scripts/prepare-browser-harness.py":
        # New browser tests already use Bowl for fixture titles; do not alter socket or executable identity.
        pass
    if f=="scripts/verify-package-inventory.py":t=t.replace("oxowl","bowl_sdk")
    if f.startswith("packages/python/src/oxowl/"):
        dest=f.replace("src/oxowl/","src/bowl_sdk/")
        Path(dest).parent.mkdir(parents=True,exist_ok=True)
        Path(dest).write_text(t);changed.add(dest)
    elif t!=s:p.write_text(t);changed.add(f)
subprocess.run(["npm","install","--package-lock-only","--ignore-scripts","--prefix","packages/javascript"],check=True)
changed.add("packages/javascript/package-lock.json")
# No remote publishing or reservation. Record response codes only.
for name,url in [("pypi","https://pypi.org/pypi/bowl-sdk/json"),("npm","https://registry.npmjs.org/@bowl%2fsdk"),("npm-org","https://www.npmjs.com/org/bowl")]:
    code=subprocess.run(["curl","--silent","--show-error","--max-time","20","--output","/dev/null","--write-out","%{http_code}",url],capture_output=True,text=True).stdout
    print("BOWL_NAME",name,code)
for f in sorted(changed):
    s=Path(f).read_text()
    for i in range(0,len(s),1500):
        print("BOWL_FILE "+json.dumps(dict(f=f,i=i,s=s[i:i+1500]),ensure_ascii=True))
print("BOWL_FILES "+json.dumps(sorted(changed)))
