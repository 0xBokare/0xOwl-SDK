import { Browser, BowlError } from "@bowl/sdk";
const browser = await Browser.connect({
  socketPath: process.argv[2],
  instance: process.argv[3],
  capabilities: ["metadata", "events"],
  label: "Node revocation fixture",
});
try {
  await browser.subscribe();
  console.log("SDK_REVOCATION_READY");
  let revoked = false;
  for await (const event of browser.events(15000)) {
    if (event.event === "session.ended") {
      if (event.data.reason !== "SESSION_REVOKED")
        throw Error("Unexpected termination");
      revoked = true;
      break;
    }
  }
  if (!revoked) throw Error("Terminal notification missing");
  try {
    await browser.authorizedTab().title();
    throw Error("Revoked access remained");
  } catch (e) {
    if (!(e instanceof BowlError) || e.code !== "SESSION_REVOKED") throw e;
  }
  console.log("SDK_REVOCATION_PASS Node");
} finally {
  await browser.disconnect();
}
