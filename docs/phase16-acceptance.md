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
