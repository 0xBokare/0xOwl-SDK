import { summarizeReport } from "@bowl/sdk";
import { open } from "node:fs/promises";
import { constants } from "node:fs";
const path = process.argv[2];
if (!path) throw Error("Specify a reviewed JSON export");
const file = await open(
  path,
  constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK,
);
try {
  if (!(await file.stat()).isFile())
    throw Error("Expected a regular local file");
  const data = Buffer.alloc(524289);
  let offset = 0;
  while (offset < data.length) {
    const { bytesRead } = await file.read(
      data,
      offset,
      data.length - offset,
      null,
    );
    if (!bytesRead) break;
    offset += bytesRead;
  }
  if (offset > 524288) throw Error("Report exceeds 512 KiB");
  console.log(
    JSON.stringify(
      summarizeReport(
        JSON.parse(
          new TextDecoder("utf-8", { fatal: true }).decode(
            data.subarray(0, offset),
          ),
        ),
      ),
    ),
  );
} finally {
  await file.close();
}
