# Events and error recovery

Pair with the active, fully loaded normal tab. Request events and await subscribe before an operation. Python uses next_event(seconds) and Node uses nextEvent(milliseconds). Match operation IDs while draining the bounded queue. Follow the [installed examples](../physical/README.md) for cancellation and cleanup. Sequence increases per connection. Duplicate or decreasing values are protocol failures. There is no replay across subscriptions or reconnects.

| Observation | Action |
|---|---|
| Initial or delayed page, subscription after completion | No historical load notification. Pair after settling and read the current page. |
| Subscribed live document | At most one page.loaded per observed load interval. Use wait_for_text or waitForText for application readiness. |
| Navigation, reload, Back, Forward, redirects or hash changes | Old references expire. A start notification may precede termination. Dispatched does not mean loaded. Pair again after confirming destination and origin. |
| Failed load or close during navigation | Never infer success. tab.closed can only reach a still-authorized session. No new tab inherits the grant. |
| Revocation, expiry, disconnect or shutdown | A terminal event can arrive without a subscription. Abrupt EOF can prevent delivery. Discard the handle and any code. |

The [browser contract](https://github.com/0xBokare/zero-brouser/blob/d09bd705c0c93a8d31ef83e8e81932c9755752ef/docs/automation-events.md) governs delivery. Peer tests prove parsing and queue order. They do not establish native load notification after authorization ends.

## Responding to BowlError.code

| Codes | Recovery |
|---|---|
| ENDPOINT_INVALID, BROWSER_UNAVAILABLE, CONNECTION_CLOSED | Check local browser, enabled server, socket owner, path and instance. Get fresh details after restart. |
| AUTHENTICATION_FAILED, SESSION_EXPIRED, SESSION_REVOKED | Request a fresh one-use code and explicit approval. |
| USER_DENIED, CAPABILITY_DENIED, TARGET_NOT_AUTHORIZED | Stop. Review requested capability and approved tab. |
| ELEMENT_NOT_FOUND, AMBIGUOUS_ELEMENT, STALE_ELEMENT | Confirm the target, rescan and verify the unique match. |
| DOCUMENT_CHANGED, ORIGIN_CHANGED | Inspect the new document before pairing again. |
| OPERATION_TIMEOUT, CLIENT_TIMEOUT, OPERATION_CANCELLED | Inspect prior effects. Cancellation cannot undo a dispatched action. Never auto-repeat writes. |
| INVALID_RESPONSE, INCOMPATIBLE_BROWSER | Disconnect and check the version and pinned artifacts. Never fall back to lax validation. |
| RATE_LIMITED, OPERATION_BUSY, EVENT_OVERFLOW | Bound concurrency and drain promptly. Respect service limits. |

Catch BowlError in both languages. Use a Python context manager or await disconnect in a JavaScript finally block. Never log codes used for pairing or raw peer payloads.
