# SDK API

Both bindings preserve the actual generated runtime result contracts. The JavaScript MethodMap, Params<M>, Result<M> and ProtocolEvent types are generated, not inferred from examples. Python provides typed high-level records and models; low-level request accepts a method string checked against the registry at runtime.

| Protocol category | Python | JavaScript / TypeScript |
|---|---|---|
| session.connect | Browser.connect(path, instance, capabilities=..., credential_provider=...) | Browser.connect({socketPath, instance, capabilities, credentialProvider}) |
| protocol.info | protocol_info() | protocolInfo() |
| session.info | session_info() | sessionInfo() |
| session.capabilities | capabilities() | capabilities() |
| session.disconnect | disconnect(), with context | disconnect(), asyncDispose |
| request.cancel | start(method,params).cancel() | start(method,params).cancel(), AbortSignal |
| browser.version | version() | version() |
| tab.listAuthorized | authorized_tabs() | authorizedTabs() |
| tab.info | page.tab_info() | page.tabInfo() |
| page.title | page.title() | page.title() |
| page.url | page.origin() | page.origin() |
| page.info | page.info() | page.info() |
| page.scan | page.scan(limit=50) | page.scan(limit=50) |
| element.list | page.elements(offset=0,limit=50) | page.elements(offset=0,limit=50) |
| element.find | page.find_all(name,role), find_one | page.findAll(name,role), findOne |
| element.info | element.info() | element.info() |
| element.exists | element.exists() | element.exists() |
| element.click | click() | click() |
| element.doubleClick | double_click() | doubleClick() |
| element.clear | clear() | clear() |
| element.focus | focus() | focus() |
| element.hover | hover() | hover() |
| element.check | check() | check() |
| element.uncheck | uncheck() | uncheck() |
| element.highlight | highlight() | highlight() |
| element.fill | fill(value) | fill(value) |
| element.select | select(value) | select(value) |
| element.press | press(value) | press(value) |
| page.scroll | page.scroll(direction) | page.scroll(direction) |
| page.navigate | page.navigate(url) | page.navigate(url) |
| page.reload | page.reload() | page.reload() |
| wait.visible | wait_visible(timeout_ms=3000) | waitVisible({timeoutMs}) |
| wait.hidden | wait_hidden(timeout_ms=3000) | waitHidden({timeoutMs}) |
| wait.exists | wait_exists(timeout_ms=3000) | waitExists({timeoutMs}) |
| wait.enabled | wait_enabled(timeout_ms=3000) | waitEnabled({timeoutMs}) |
| wait.text | page.wait_for_text(text,timeout_ms=3000) | page.waitForText(text,{timeoutMs}) |
| data.extractText | page.extract_text() | page.extractText() |
| data.extractLinks | page.extract_links() | page.extractLinks() |
| data.extractImages | page.extract_images() | page.extractImages() |
| data.extractTable | page.extract_tables() | page.extractTables() |
| events.subscribe | subscribe() | subscribe() |
| events.unsubscribe | unsubscribe() | unsubscribe() |

Obtain a Page with authorized_tab() / authorizedTab(); it represents the current approved session, not an unrestricted browser window. Scan.elements contains Element objects with ref, role, name, tag, visibility, enabled, frame and generation. The scan truncation flag is possibly_truncated / possiblyTruncated. findOne/find_one raises on zero or multiple matches; it does not auto-refresh. Element.exists returns true or raises, not false. A changed document or scan invalidates old references.

## Results and errors

Use the generated contract for exact shapes. click, doubleClick, hover and press acknowledge dispatch only; fill/clear verify field-value, check/uncheck verify checkbox-state or return Already in desired state, select verifies selection, focus/highlight return fixed strings. Navigate/reload acknowledge dispatch and end authorization; pair again explicitly. Never auto-retry.

All remote errors retain their code, safe generated message, request ID and conservative prior-effects-may-remain flag. BowlError is the root of the namespaced exception classes. Transport, protocol, authentication, permissions, session expiry/revocation, stale/absent elements, busy/cancel/timeout/rate and invalid response categories are exported. Server messages are untrusted and not repeated. The prior-effects flag cannot establish that an action happened, only that it may have. Browser-side errors are authoritative; the SDK does not invent a second permission system.

## Events and cancellation

Explicitly subscribe, then consume next_event(timeout seconds) or nextEvent(timeoutMs), or use events() iterators. The bounded queue holds 100 events; overflow fails closed. A receiver processes events independently of the caller. Only a single consumer is recommended. The 12 event names and payloads are in the generated event registry. page.loaded is conditional; session.ended may arrive without subscribing, but EOF may occur without a terminal event. No replay.

Python: op = browser.start("wait.text", {"text":"expected","timeoutMs":5000}); call op.cancel() from the same or another caller while the operation is pending, then op.result(). The single receiver thread correlates both replies. Full asyncio client is not advertised; the operation handle makes cancellation possible without competing readers.

JS: const op = browser.start("wait.text", {text:"expected",timeoutMs:5000}); await op.cancel(); await op.result. Alternatively pass {signal: controller.signal} as request options. A pre-aborted signal dispatches nothing; after dispatch, cancellation is a request by the original ID and the real outcome is awaited. Cancellation may fail or prior effects may remain.

One browser operation per client and target; limited control requests may run concurrently. No automatic retry or renewal. Session info reports remaining quotas and expiry. Connection loss after a write is an uncertain outcome.
