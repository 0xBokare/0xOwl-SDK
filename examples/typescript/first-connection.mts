import { Browser, BowlError } from "@bowl/sdk";
const [socketPath, instance] = process.argv.slice(2);
let browser: Browser | undefined;
try {
  browser = await Browser.connect({ socketPath, instance });
  const page = browser.authorizedTab();
  console.log(await browser.version(), await page.title(), await page.origin());
} catch (e) {
  if (!(e instanceof BowlError)) throw e;
  console.error(e.code, e.priorEffectsMayRemain);
  process.exitCode = 1;
} finally {
  await browser?.disconnect();
}
