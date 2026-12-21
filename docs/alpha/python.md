# Python reference

Generated from public source annotations. Use [the connection guide](connect.md) first. Examples below are call shapes with variables from your application. Optional arguments may be omitted. Never run every row in sequence.

## Reading the tables

Obtain browser from Browser.connect and page from browser.authorized_tab(). Obtain element from a current scan and locator from page.locator. Operation comes from a started request. Keep references within one document. The next scan can invalidate previous controls. Related methods are grouped by owner. Import offline helpers from bowl_sdk.extensions and bowl_sdk.diagnostics. Use a context manager.

Pairing and review each allow 60 seconds. The session limit is five minutes, 128 requests and 12 mutations. Typical browser deadlines are 20 seconds, 30 for scans and navigation. Waits use 100–10000 ms plus adapter overhead. See specific signatures for shorter defaults. Event timeouts use seconds. Session controls bypass the action lock. A busy operation can take longer to drain after cancellation. Discard stale handles. Read [event and error recovery](../event-lifecycle.md).

Browser calls can raise BowlError subclasses for transport, denial, invalid input, timeout or cancellation. Check the error code and prior effects before retrying. Page writes require review. Local accessors do not acquire permission. Offline helpers can reject data or file access without contacting Bowl. A capability is necessary but never overrides target checks. DOM details need dom plus their specific grant. Workflows need all grants used by their steps.


## Browser

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `class Browser()` | Handle or result provided by the SDK · local | `Browser` |
| `connect(socket_path: str, instance: str, *, capabilities: Sequence[Capability]=('metadata',), label: str='Python SDK', credential_provider: Callable[[], str] \| None=None) -> Browser` | Pair through a copied local endpoint and one-time code · pairing | `Browser.connect(socket_path, instance)` |
| `closed -> bool` | Inspect connection state · local | `browser.closed` |
| `request(method: str, params: dict[str, Any] \| None=None) -> Any` | Send a schema-checked method and wait · per method | `browser.request(method, params)` |
| `start(method: str, params: dict[str, Any] \| None=None) -> Operation` | Start a method and retain its operation ID · per method | `browser.start(method, params)` |
| `workflow_support() -> dict[str, int]` | Use workflow.support · metadata | `browser.workflow_support()` |
| `validate_workflow(workflow_id: str) -> dict[str, int]` | Use workflow.validate · interact | `browser.validate_workflow(workflow_id)` |
| `run_workflow(workflow_id: str) -> Operation` | Use workflow.run · interact | `browser.run_workflow(workflow_id)` |
| `workflow_status(operation: Operation) -> dict[str, Any]` | Use workflow.status · interact | `browser.workflow_status(operation)` |
| `pause_workflow(operation: Operation) -> dict[str, Any]` | Use workflow.pause · interact | `browser.pause_workflow(operation)` |
| `resume_workflow(operation: Operation) -> dict[str, Any]` | Use workflow.resume · interact | `browser.resume_workflow(operation)` |
| `protocol_info() -> dict[str, Any]` | Use protocol.info · session | `browser.protocol_info()` |
| `session_info() -> SessionInfo` | Use session.info · session | `browser.session_info()` |
| `capabilities() -> list[Capability]` | Use session.capabilities · session | `browser.capabilities()` |
| `version() -> str` | Use browser.version · metadata | `browser.version()` |
| `authorized_tabs() -> list[PageInfo]` | Use tab.listAuthorized · metadata | `browser.authorized_tabs()` |
| `authorized_tab() -> Page` | Obtain a handle to the paired active tab · local | `browser.authorized_tab()` |
| `subscribe() -> None` | Use events.subscribe · events | `browser.subscribe()` |
| `unsubscribe() -> None` | Use events.unsubscribe · events | `browser.unsubscribe()` |
| `next_event(timeout: float=5) -> dict[str, Any] \| None` | Read one queued event or return no event · events | `browser.next_event(timeout)` |
| `events(timeout: float=5) -> Iterator[dict[str, Any]]` | Iterate until the event wait ends · events | `browser.events(timeout)` |
| `disconnect() -> None` | Use session.disconnect · session | `browser.disconnect()` |

## Scan

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `class Scan()` | Handle or result provided by the SDK · local | `Scan` |
| `elements: tuple[Element, ...]` | Read elements · local | `scan.elements` |
| `generation: int` | Read generation · local | `scan.generation` |
| `possibly_truncated: bool` | Read possibly_truncated · local | `scan.possibly_truncated` |

## Page

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `class Page()` | Handle or result provided by the SDK · local | `Page` |
| `dom_support() -> dict[str, int]` | Use dom.support · metadata | `page.dom_support()` |
| `dom(op: str='inspect', *, ref: str \| None=None, query: str \| None=None, offset: int=0) -> DOMPage` | Read a bounded page of nodes · dom plus detail grant | `page.dom(op)` |
| `dom_data(ref: str, *, offset: int=0) -> DOMData` | Use dom.data · dom + extract | `page.dom_data(ref)` |
| `dom_one(query: str) -> DOMNode` | Reject missing, ambiguous or partial matches · dom | `page.dom_one(query)` |
| `dom_count(query: str) -> int \| None` | Return no count if pagination prevents certainty · dom | `page.dom_count(query)` |
| `dom_attributes(ref: str) -> dict[str, str]` | Use dom.read · dom | `page.dom_attributes(ref)` |
| `dom_find(query: str, *, offset: int=0) -> DOMPage` | Use dom.read · dom | `page.dom_find(query)` |
| `title() -> str` | Use page.title · metadata | `page.title()` |
| `origin() -> str` | Read the authorized origin only · metadata | `page.origin()` |
| `info() -> PageInfo` | Use page.info · metadata | `page.info()` |
| `tab_info() -> PageInfo` | Use tab.info · metadata | `page.tab_info()` |
| `scan(limit: int=50) -> Scan` | Discover a bounded set of controls and start a new generation · discover | `page.scan(limit)` |
| `elements(offset: int=0, limit: int=50) -> tuple[Element, ...]` | Use element.list · discover | `page.elements(offset, limit)` |
| `locator(name: str, role: str \| None=None, *, partial: bool=False, ignore_case: bool=False, enabled: bool \| None=None) -> Locator` | Construct a live name query without acting · local | `page.locator(name, role)` |
| `find_all(name: str, role: str \| None=None) -> tuple[Element, ...]` | Use element.find · discover | `page.find_all(name, role)` |
| `find_one(name: str, role: str \| None=None) -> Element` | Use element.find · discover | `page.find_one(name, role)` |
| `scroll(direction: Direction) -> ScrollResult` | Use page.scroll · interact | `page.scroll(direction)` |
| `navigate(url: str) -> NavigationResult` | Use page.navigate · navigate | `page.navigate(url)` |
| `reload() -> NavigationResult` | Use page.reload · navigate | `page.reload()` |
| `wait_for_text(text: str, timeout_ms: int=3000) -> WaitResult` | Use wait.text · extract | `page.wait_for_text(text, timeout_ms)` |
| `extract_text() -> str` | Use data.extractText · extract | `page.extract_text()` |
| `extract_links() -> list[Link]` | Use data.extractLinks · extract | `page.extract_links()` |
| `extract_images() -> list[Image]` | Use data.extractImages · extract | `page.extract_images()` |
| `extract_tables() -> Tables` | Use data.extractTable · extract | `page.extract_tables()` |

## Element

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `class Element()` | Handle or result provided by the SDK · local | `Element` |
| `ref -> str` | Read ref · local | `element.ref` |
| `name -> str` | Read name · local | `element.name` |
| `role -> str` | Read role · local | `element.role` |
| `generation -> int` | Read generation · local | `element.generation` |
| `visible -> bool` | Read visible · local | `element.visible` |
| `enabled -> bool` | Read enabled · local | `element.enabled` |
| `frame -> str` | Read frame · local | `element.frame` |
| `tag -> str` | Read tag · local | `element.tag` |
| `info() -> ElementInfo` | Use element.info · discover | `element.info()` |
| `exists() -> bool` | Use element.exists · discover | `element.exists()` |
| `click() -> ActionResult` | Use element.click · interact | `element.click()` |
| `double_click() -> ActionResult` | Use element.doubleClick · interact | `element.double_click()` |
| `fill(value: str) -> ActionResult` | Use element.fill · interact | `element.fill(value)` |
| `clear() -> ActionResult` | Use element.clear · interact | `element.clear()` |
| `focus() -> str` | Use element.focus · interact | `element.focus()` |
| `hover() -> ActionResult` | Use element.hover · interact | `element.hover()` |
| `check() -> ActionResult \| str` | Use element.check · interact | `element.check()` |
| `uncheck() -> ActionResult \| str` | Use element.uncheck · interact | `element.uncheck()` |
| `select(value: str) -> ActionResult` | Use element.select · interact | `element.select(value)` |
| `press(value: str) -> ActionResult` | Use element.press · interact | `element.press(value)` |
| `highlight() -> str` | Use element.highlight · interact | `element.highlight()` |
| `wait_visible(timeout_ms: int=3000) -> ElementWaitResult` | Use wait.visible · discover | `element.wait_visible(timeout_ms)` |
| `wait_hidden(timeout_ms: int=3000) -> ElementWaitResult` | Use wait.hidden · discover | `element.wait_hidden(timeout_ms)` |
| `wait_exists(timeout_ms: int=3000) -> ElementWaitResult` | Use wait.exists · discover | `element.wait_exists(timeout_ms)` |
| `wait_enabled(timeout_ms: int=3000) -> ElementWaitResult` | Use wait.enabled · discover | `element.wait_enabled(timeout_ms)` |

## Locator

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `class Locator()` | Handle or result provided by the SDK · local | `Locator` |
| `page: Page` | Read page · local | `locator.page` |
| `name: str` | Read name · local | `locator.name` |
| `role: str \| None = None` | Read role · local | `locator.role` |
| `partial: bool = False` | Read partial · local | `locator.partial` |
| `ignore_case: bool = False` | Read ignore_case · local | `locator.ignore_case` |
| `enabled: bool \| None = None` | Read enabled · local | `locator.enabled` |
| `preview() -> tuple[Element, ...]` | Inspect a fresh complete scan · discover | `locator.preview()` |
| `count() -> int` | Count locator matches on a fresh scan · discover | `locator.count()` |
| `one(index: int \| None=None) -> Element` | Require one match or choose an explicit zero-based index · discover | `locator.one(index)` |

## Operation

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `class Operation()` | Handle or result provided by the SDK · local | `Operation` |
| `result() -> Any` | Observe completion or the original error · local | `operation.result()` |
| `cancel() -> dict[str, Any]` | Ask the browser to stop the original request · session | `operation.cancel()` |

## extensions

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `operation(action: str, **options: Any) -> Manifest` | Describe a declarative step · offline | `operation(action)` |
| `create_extension(identifier: str, steps: list[Manifest]) -> Manifest` | Build a local manifest from ordered operations · offline | `create_extension(identifier, steps)` |
| `validate_extension(m: Manifest) -> Manifest` | Reject invalid permissions, targets or order · offline | `validate_extension(m)` |
| `load_extension(path: str) -> Manifest` | Read a bounded local manifest · offline | `load_extension(path)` |
| `portable(m: Manifest) -> bytes` | Encode a validated manifest · offline | `portable(m)` |

## diagnostics

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `summarize_report(report: object) -> dict[str, int \| None]` | Aggregate a reviewed diagnostics export offline · offline | `summarize_report(report)` |

## Errors

Catch BowlError and inspect code. BowlError, BowlConnectionError, ProtocolError, AuthenticationError, PermissionDeniedError, SessionExpiredError, SessionRevokedError, StaleElementError, ElementNotFoundError, ElementNotInteractableError, OperationBusyError, OperationCancelledError, OperationTimeoutError, RateLimitError, InvalidResponseError, UnsupportedMethodError are exported.

| Protocol code | Meaning |
|---|---|
| `INVALID_REQUEST` | Invalid request |
| `UNSUPPORTED_VERSION` | Unsupported protocol version |
| `UNSUPPORTED_METHOD` | Unsupported method |
| `AUTHENTICATION_REQUIRED` | Pairing required |
| `AUTHENTICATION_FAILED` | Pairing or session credentials invalid |
| `SESSION_EXPIRED` | Session expired |
| `SESSION_REVOKED` | Session revoked |
| `SESSION_DISCONNECTED` | Session disconnected |
| `CAPABILITY_DENIED` | Capability not granted |
| `TARGET_NOT_AUTHORIZED` | Target is not authorized or visible |
| `PRIVATE_TAB_DENIED` | Private tabs are excluded |
| `DOCUMENT_CHANGED` | Document changed; pair again |
| `ORIGIN_CHANGED` | Origin changed; pair again |
| `STALE_ELEMENT` | Element reference is stale or not issued to this session |
| `ELEMENT_NOT_FOUND` | Element not found |
| `ELEMENT_NOT_INTERACTABLE` | Element unavailable or effect unverified |
| `USER_DENIED` | User denied the operation |
| `OPERATION_BUSY` | Target or connection busy |
| `OPERATION_CANCELLED` | Operation cancelled; prior dispatched effects may remain |
| `OPERATION_TIMEOUT` | Operation deadline reached; prior dispatched effects may remain |
| `RATE_LIMITED` | Protocol limit reached |
| `PAYLOAD_TOO_LARGE` | Payload exceeds protocol limit |
| `BROWSER_UNAVAILABLE` | Browser target unavailable |
| `INTERNAL_ERROR` | Operation failed |

See [protocol mapping](../api.md) for related wrappers. Local errors also include ENDPOINT_INVALID, CONNECTION_CLOSED, CLIENT_TIMEOUT, AMBIGUOUS_ELEMENT, CLIENT_BUSY, EVENT_OVERFLOW, INVALID_RESPONSE and INCOMPATIBLE_BROWSER.
