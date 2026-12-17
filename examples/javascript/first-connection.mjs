import { Browser, BowlError } from "@bowl/sdk";
let browser;
try {
  browser = await Browser.connect({
    socketPath: process.argv[2],
    instance: process.argv[3],
  });
  const page = browser.authorizedTab();
  console.log(await browser.version(), await page.title(), await page.origin());
} catch (e) {
  if (!(e instanceof BowlError)) throw e;
  console.error(e.code, e.priorEffectsMayRemain);
} finally {
  await browser?.disconnect();
}
