# Optional DOM API

Install the local wheel and npm tarball as described in the physical kit. Use a normal tab, open the loopback fixture, enable Automation Server and request a new connection. Supply socket and instance explicitly. Enter the one-use code only at the hidden prompt and inspect the requested grants. Use a fresh pairing after navigation.

The installed fixture examples in Python, JavaScript and TypeScript demonstrate inspection before their reviewed actions. For a read-only client request metadata and dom. Add styles, accessibility or highlight only for those operations. Probe support before using the extension. A peer without the method can reject the request or reject unknown capabilities when pairing. Continue only with supported grants after renewed pairing.

## Python

Inside the Browser context with page = browser.authorized_tab(), use the following.

```python
assert page.dom_support()["version"] == 1
matches = page.dom_find("button")
for row in matches["rows"]:
    print(row["tag"], row["width"], row["height"])
    print(page.dom("children", ref=row["ref"])["rows"])
```

Use page.dom with inspect, parent, ancestors, siblings, search, selector, html, tables, forms, lists, links, style, accessibility or highlight. The Python response type is DOMPage in bowl_sdk.types. Use extract_tables for exported rows. The operation API accepts request.cancel through existing job cancellation.

## JavaScript and TypeScript

Inside the connected browser try block use the authorized tab and disconnect in finally.

```js
const page = browser.authorizedTab();
await page.domSupport();
const result = await page.domFind("button");
for (const row of result.rows) {
  console.log(row.tag, row.width, row.height);
  console.log(await page.dom({ op: "selector", ref: row.ref }));
}
```

Use domStyle, domAccessibility and domHighlight with the row ref and optional request options including signal. Import DOMQuery and DOMNode as types from @bowl/sdk. Use extractTables for exported rows.

Each page returns at most 20 rows. Advance offset by 20 only for a full page with more set. A short truncated page is inconclusive. Narrow the query. Rows include visible direct text, allowlisted attribute pairs and CSS pixel geometry. Handles expire on eviction or document change. Never reuse a handle as an interaction reference. Preview the generated JSON in Bowl and use the separately reviewed control API.

## Checks

Generated contract cases passed locally in Node. Hosted native, extended memory, packaged and installed checks are tracked against the current draft PR head. Physical interaction and independent security review remain pending.

For one unambiguous node use dom_one or domOne. Multiple matches or incomplete discovery raise AMBIGUOUS_ELEMENT. Empty results raise ELEMENT_NOT_FOUND. With dom_count or domCount, None or null signals an incomplete snapshot. dom_attributes and domAttributes refresh a scoped reference and return a string map. Node rows include text, x, y, width and height. For Python cancellation start an operation with browser.start("dom.read", {"op":"find","query":"button"}) and call cancel on that operation. JavaScript callers can supply an AbortSignal in request options. Cancellation cannot undo completed operations.

The first hosted installed candidate (run 50363660643) processed one and two with both program.py and program.mjs. Each recorded eight completed steps and eleven operations in a real Electron session. This is historical evidence. Check the final pinned run before acceptance.

## Structured inspection in 16.1

Use the pinned browser and request dom and extract together. A positive dom.support probe alone establishes basic tree access. An older v1 peer can reject dom.data with UNSUPPORTED_METHOD. Handle CAPABILITY_DENIED by reviewing a fresh pairing. On STALE_ELEMENT discard the handle and reselect in an authorized document. Do not retry writes automatically.

| Task | Python | JavaScript and TypeScript |
|---|---|---|
| Unique table | t = page.dom_one("visible:table") | const t = await page.domOne("visible:table") |
| Preview | page.dom_data(t["ref"], offset=0) | await page.domData(t.ref, 0, {signal}) |
| Check ambiguity | page.dom_count("button") | await page.domCount("button") |

The typed DOMData result has kind, headers, records, count, merged, more and truncated. Preview at most 20 rows and 10 fields per page, 160 characters per field. Advance offset by returned rows only when more is true, rows are present and truncated is false. Stop at 499. A merged cell is emitted once. Repeated fields represent the largest matching sibling layout and require human verification. Counts of truncated data are lower bounds. A zero-row repeated result can indicate no group. Use the Inspector for reviewed export. SDK handles never authorize an interaction.

Use up to four simple CSS parts separated by spaces or >. Combine a tag, #id, .class and safe equality attributes. Append &label=Search fixture or &text~i=run. The XPath subset includes //tag and //tag[@id='simple']. A final [2] picks the second result overall. Functions, arbitrary axes, script and value queries are excluded. Closed shadow trees, protected tabs and foreign documents remain restricted.

The three fixture examples read dimensions, attributes, children, table cells and repeated tbody rows after waiting for asynchronous results. Supply two distinct records. Pass signal in Node request options or use browser.start("dom.read", {"op":"find","query":"button"}) and cancel the returned operation in Python. Completion can win a cancellation race. Always settle the result and close the session. Use program.py or program.mjs for reviewed saved plans.
