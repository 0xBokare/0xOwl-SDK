import { createExtension, buildExtension } from "@bowl/sdk";
process.stdout.write(
  buildExtension(
    createExtension("local.demo", [{ action: "roleCount", role: "button" }]),
  ).json,
);
