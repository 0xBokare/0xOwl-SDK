import { Browser, OwlError } from "@0xowl/sdk";
let browser;
try {
  browser = await Browser.connect({
    socketPath: process.argv[2],
    instance: process.argv[3],
  });
  const page = browser.authorizedTab();
  console.log(await browser.version(), await page.title(), await page.origin());
} catch (e) {
  if (!(e instanceof OwlError)) throw e;
  console.error(e.code, e.priorEffectsMayRemain);
} finally {
  await browser?.disconnect();
}
