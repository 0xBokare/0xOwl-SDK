# Offline diagnostics

Open Diagnostics on a permitted page, refresh the document and choose Reports. Select sections, preview and save JSON using the native dialog. Keep files private. Report metadata can identify sites. Use a separate project containing the installed wheel and @bowl/sdk tarball.

From the unpacked test kit with examples beside the installed dependencies, run:

```sh
python examples/diagnostics.py diagnostics-example.json
node examples/diagnostics.mjs diagnostics-example.json
```

Replace the last argument with your reviewed export. The synthetic example has six requests. Compile examples/typed-diagnostics.mts with TypeScript using NodeNext and ES2022 and Node types, then run the resulting mjs with the same argument. In the source repository the TypeScript example is examples/typescript/diagnostics.mts.

Python exports summarize_report from bowl_sdk.diagnostics. JavaScript exports summarizeReport from @bowl/sdk. Both project selected aggregate counters from a parsed version 1 Bowl report. Missing data stays null. Event counts measure groups, samples count points and transferred bytes can be partial. A failed request can include an HTTP error. These functions validate the consumed fields only. They do not certify provenance. The Linux command-line examples reject symlink inputs, non-regular files and files above 512 KiB.

No client starts capture, pairs or sends the report anywhere. Live DOM and workflow methods retain their existing negotiated capabilities, cancellation and revocation rules. Remote diagnostics methods remain unavailable. No protocol change.
