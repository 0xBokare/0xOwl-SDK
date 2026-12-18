"""Render actual README headers with local images only on the hosted worker."""
import base64
import re
from pathlib import Path
import markdown

out = Path("browser-evidence")
out.mkdir(exist_ok=True)
def header(root):
    source = (root / "README.md").read_text().split("\n## ", 1)[0]
    source = source.split("[![MIT license]", 1)[0]
    def embed(match):
        image = root / match[2]
        if image.resolve().parent != (root / "docs/branding").resolve():
            raise ValueError(image)
        return match[1] + '="data:image/svg+xml;base64,' + base64.b64encode(image.read_bytes()).decode() + '"'
    return re.sub('(src|srcset)="([^"]+)"', embed, markdown.markdown(source))

for theme, bg, fg in [('dark','#111318','#E6E8EC'),('light','#fff','#24292f')]:
    html = f"""<!doctype html><meta charset="utf-8">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
    <style>body{{display:grid;grid-template-columns:1fr 1fr;gap:48px;margin:52px;
    font:17px/1.5 system-ui;color:{fg};background:{bg};color-scheme:{theme}}}
    a{{color:inherit}}img{{max-width:100%}}</style>
    <section>{header(Path('.browser'))}</section><section>{header(Path('.'))}</section>"""
    (out / f"readmes-{theme}.html").write_text(html)
