import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import type { Ajv, ValidateFunction } from "ajv";
const raw = readFileSync(
  new URL("./protocol/protocol-v1-schema.json", import.meta.url),
);
export const PIN = JSON.parse(
  readFileSync(new URL("./protocol/pin.json", import.meta.url), "utf8"),
);
export const MANIFEST = JSON.parse(
  readFileSync(
    new URL("./protocol/protocol-v1-manifest.json", import.meta.url),
    "utf8",
  ),
);
if (
  createHash("sha256").update(raw).digest("hex") !== PIN.schemaSha256 ||
  MANIFEST.schemaSha256 !== PIN.schemaSha256 ||
  MANIFEST.browserRevision !== PIN.browserRevision
) {
  throw new Error("SDK contract integrity check failed");
}
export const CONTRACT = JSON.parse(raw.toString("utf8"));
export const LIMITS = Object.freeze(CONTRACT.limits as Record<string, number>);
export const METHODS = CONTRACT.methods as Record<
  string,
  { capability: string | null; kind: string; params: object; result: object }
>;
const registry = (a: string[], b: string[]) =>
  JSON.stringify([...a].sort()) === JSON.stringify([...b].sort());
if (
  !registry(MANIFEST.methods, ["session.connect", ...Object.keys(METHODS)]) ||
  !registry(MANIFEST.events, Object.keys(CONTRACT.events))
)
  throw new Error("SDK registry mismatch");
const require = createRequire(import.meta.url);
const ajv: Ajv = new (require("ajv/dist/2020").default)({
  strict: false,
  allErrors: false,
  coerceTypes: false,
  useDefaults: false,
});
ajv.addFormat("uuid", /^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/i);
const validators = new Map<string, ValidateFunction>();
for (const k of [
  "connect",
  "connectResult",
  "request",
  "response",
  "failure",
  "event",
])
  validators.set(k, ajv.compile(CONTRACT[k]));
for (const [name, m] of Object.entries(METHODS)) {
  validators.set(name + ":params", ajv.compile(m.params));
  validators.set(name + ":result", ajv.compile(m.result));
}
export function valid(key: string, value: unknown): boolean {
  return validators.get(key)?.(value) === true;
}
