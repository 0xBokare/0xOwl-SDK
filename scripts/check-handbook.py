import json,re,sys
from pathlib import Path as P
from playwright.sync_api import sync_playwright

root=P('preview').resolve()
docs=list(root.glob("*.html"))
assert len(docs)==22
refs=0
for doc in docs:
    body=doc.read_text()
    assert "<h1" in body and "<article" in body
    for ref in re.findall(r'(?:href|src)="([^"]+)"',body):
        if ref.startswith(('http','mailto:')):continue
        target,_,anchor=ref.partition('#')
        if target: assert (root/target).is_file(),(target,doc)
        if anchor and not target:assert ('id="'+anchor+'"') in body,(anchor,doc)
        refs+=1
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path="/usr/bin/google-chrome",chromium_sandbox=True)
    errors=[]
    for w,h in [(360,800),(1024,768),(1440,900)]:
        p=browser.new_page(viewport={'width':w,'height':h},color_scheme="light")
        p.on("pageerror",lambda e:errors.append(str(e)))
        for file in docs:
            p.goto(file.as_uri())
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),(file,w)
            assert p.evaluate("Array.from(document.images).every(x=>x.naturalWidth>0)")
        p.goto((root/'index.html').as_uri())
        p.keyboard.press("Tab")
        assert p.evaluate('document.activeElement.className')=='skip'
        p.keyboard.press('/')
        p.keyboard.type("prerelease")
        assert p.locator("#hits a").count()>=2
        p.keyboard.press("Escape")
        assert not p.locator("#hits a").count()
        if w<760:
            p.locator('#menu').click()
            assert p.locator('#topics').is_visible()
            p.locator('#menu').click()
        p.screenshot(path=f'web-light-{w}.png')
        p.locator("#theme").click()
        assert p.locator("html").get_attribute("data-theme")=='dark'
        p.goto((root/'sdk-connect.html').as_uri())
        for lang in ['javascript','typescript','python']:
            p.get_by_role('button',name=lang,exact=True).click()
            assert p.locator('pre.'+lang).is_visible()
        p.screenshot(path=f'web-dark-{w}.png')
        p.close()
    browser.close()
    assert not errors,errors
print('PASS',len(docs),'pages',refs,'local links and assets, three widths, search, menu, focus, theme and language controls')
