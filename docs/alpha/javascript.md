# JavaScript reference

Generated from the compiled package entry and exported declarations. Use [the connection guide](connect.md) first. Examples below are call shapes with variables from your application. Optional arguments may be omitted. Never run every row in sequence.

## Reading the tables

Obtain browser from Browser.connect and page from browser.authorizedTab(). Obtain element from a current scan and locator from page.locator. Operation comes from a started request. Keep references within one document. The next scan can invalidate previous controls. Related methods are grouped by owner. Use named imports from @bowl/sdk. Await Promise results and disconnect in finally. RequestOptions.signal accepts AbortSignal. The Node and TypeScript interfaces share the same declarations.

Pairing and review each allow 60 seconds. The session limit is five minutes, 128 requests and 12 mutations. Typical browser deadlines are 20 seconds, 30 for scans and navigation. Waits use 100–10000 ms plus adapter overhead. See specific signatures for shorter defaults. Event timeouts use milliseconds. Session controls bypass the action lock. A busy operation can take longer to drain after cancellation. Discard stale handles. Read [event and error recovery](../event-lifecycle.md).

Browser calls can raise BowlError subclasses for transport, denial, invalid input, timeout or cancellation. Check the error code and prior effects before retrying. Page writes require review. Local accessors do not acquire permission. Offline helpers can reject data or file access without contacting Bowl. A capability is necessary but never overrides target checks. DOM details need dom plus their specific grant. Workflows need all grants used by their steps.


## Types

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `export type DOMNode = Result<"dom.read">["rows"][number];` | Exported contract · local | `DOMNode` |
| `export type DOMData = Result<"dom.data">;` | Exported contract · local | `DOMData` |
| `export type DOMQuery = Params<"dom.read">;` | Exported contract · local | `DOMQuery` |
| `export interface LocatorOptions { role?: string; partial?: boolean; ignoreCase?: boolean; enabled?: boolean; }` | Exported contract · local | `LocatorOptions` |
| `export interface Scan { elements: readonly Element[]; generation: number; possiblyTruncated: boolean; }` | Exported contract · local | `Scan` |
| `export type ElementInfo = Result<"element.info">;` | Exported contract · local | `ElementInfo` |
| `export interface ConnectOptions { socketPath: string; instance: string; capabilities?: readonly Capability[]; label?: string; credentialProvider?: () => string \| Promise<string>; }` | Exported contract · local | `ConnectOptions` |
| `export interface RequestOptions { signal?: AbortSignal; }` | Exported contract · local | `RequestOptions` |
| `export type Capability = "metadata" \| "discover" \| "extract" \| "interact" \| "navigate" \| "events" \| "dom" \| "styles" \| "accessibility" \| "highlight";` | Exported contract · local | `Capability` |
| `export type ErrorCode = "INVALID_REQUEST" \| "UNSUPPORTED_VERSION" \| "UNSUPPORTED_METHOD" \| "AUTHENTICATION_REQUIRED" \| "AUTHENTICATION_FAILED" \| "SESSION_EXPIRED" \| "SESSION_REVOKED" \| "SESSION_DISCONNECTED" \| "CAPABILITY_DENIED" \| "TARGET_NOT_AUTHORIZED" \| "PRIVATE_TAB_DENIED" \| "DOCUMENT_CHANGED" \| "ORIGIN_CHANGED" \| "STALE_ELEMENT" \| "ELEMENT_NOT_FOUND" \| "ELEMENT_NOT_INTERACTABLE" \| "USER_DENIED" \| "OPERATION_BUSY" \| "OPERATION_CANCELLED" \| "OPERATION_TIMEOUT" \| "RATE_LIMITED" \| "PAYLOAD_TOO_LARGE" \| "BROWSER_UNAVAILABLE" \| "INTERNAL_ERROR";` | Exported contract · local | `ErrorCode` |
| `export type Method = keyof MethodMap;` | Exported contract · local | `Method` |
| `Keyed request and response types in dist/generated.d.ts` | Exported contract · local | `MethodMap` |
| `export type Params<M extends Method> = MethodMap[M]["params"];` | Exported contract · local | `Params` |
| `export type Result<M extends Method> = MethodMap[M]["result"];` | Exported contract · local | `Result` |
| `export type ProtocolEvent = ({ "version": 1; "event": "tab.closed"; "sequence": number; "data": Record<string, never>; } \| { "version": 1; "event": "page.navigationStarted"; "sequence": number; "data": Record<string, never>; } \| { "version": 1; "event": "page.documentChanged"; "sequence": number; "data": Record<string, never>; } \| { "version": 1; "event": "page.loaded"; "sequence": number; "data": Record<string, never>; } \| { "version": 1; "event": "page.crashed"; "sequence": number; "data": Record<string, never>; } \| { "version": 1; "event": "operation.started"; "sequence": number; "data": { "id": string; "method": "protocol.info" \| "session.info" \| "session.capabilities" \| "session.disconnect" \| "request.cancel" \| "browser.version" \| "tab.listAuthorized" \| "tab.info" \| "page.title" \| "page.url" \| "page.info" \| "page.scan" \| "element.list" \| "element.find" \| "element.info" \| "element.exists" \| "element.click" \| "element.doubleClick" \| "element.clear" \| "element.focus" \| "element.hover" \| "element.check" \| "element.uncheck" \| "element.highlight" \| "element.fill" \| "element.select" \| "element.press" \| "page.scroll" \| "page.navigate" \| "page.reload" \| "wait.visible" \| "wait.hidden" \| "wait.exists" \| "wait.enabled" \| "wait.text" \| "data.extractText" \| "data.extractLinks" \| "data.extractImages" \| "data.extractTable" \| "workflow.support" \| "dom.support" \| "dom.data" \| "dom.read" \| "dom.style" \| "dom.accessibility" \| "dom.highlight" \| "workflow.validate" \| "workflow.run" \| "workflow.pause" \| "workflow.resume" \| "workflow.status" \| "events.subscribe" \| "events.unsubscribe"; }; } \| { "version": 1; "event": "operation.completed"; "sequence": number; "data": { "id": string; }; } \| { "version": 1; "event": "operation.failed"; "sequence": number; "data": { "id": string; "code": "INVALID_REQUEST" \| "UNSUPPORTED_VERSION" \| "UNSUPPORTED_METHOD" \| "AUTHENTICATION_REQUIRED" \| "AUTHENTICATION_FAILED" \| "SESSION_EXPIRED" \| "SESSION_REVOKED" \| "SESSION_DISCONNECTED" \| "CAPABILITY_DENIED" \| "TARGET_NOT_AUTHORIZED" \| "PRIVATE_TAB_DENIED" \| "DOCUMENT_CHANGED" \| "ORIGIN_CHANGED" \| "STALE_ELEMENT" \| "ELEMENT_NOT_FOUND" \| "ELEMENT_NOT_INTERACTABLE" \| "USER_DENIED" \| "OPERATION_BUSY" \| "OPERATION_CANCELLED" \| "OPERATION_TIMEOUT" \| "RATE_LIMITED" \| "PAYLOAD_TOO_LARGE" \| "BROWSER_UNAVAILABLE" \| "INTERNAL_ERROR"; }; } \| { "version": 1; "event": "operation.cancelled"; "sequence": number; "data": { "id": string; "code": "INVALID_REQUEST" \| "UNSUPPORTED_VERSION" \| "UNSUPPORTED_METHOD" \| "AUTHENTICATION_REQUIRED" \| "AUTHENTICATION_FAILED" \| "SESSION_EXPIRED" \| "SESSION_REVOKED" \| "SESSION_DISCONNECTED" \| "CAPABILITY_DENIED" \| "TARGET_NOT_AUTHORIZED" \| "PRIVATE_TAB_DENIED" \| "DOCUMENT_CHANGED" \| "ORIGIN_CHANGED" \| "STALE_ELEMENT" \| "ELEMENT_NOT_FOUND" \| "ELEMENT_NOT_INTERACTABLE" \| "USER_DENIED" \| "OPERATION_BUSY" \| "OPERATION_CANCELLED" \| "OPERATION_TIMEOUT" \| "RATE_LIMITED" \| "PAYLOAD_TOO_LARGE" \| "BROWSER_UNAVAILABLE" \| "INTERNAL_ERROR"; }; } \| { "version": 1; "event": "session.expired"; "sequence": number; "data": { "reason": "INVALID_REQUEST" \| "UNSUPPORTED_VERSION" \| "UNSUPPORTED_METHOD" \| "AUTHENTICATION_REQUIRED" \| "AUTHENTICATION_FAILED" \| "SESSION_EXPIRED" \| "SESSION_REVOKED" \| "SESSION_DISCONNECTED" \| "CAPABILITY_DENIED" \| "TARGET_NOT_AUTHORIZED" \| "PRIVATE_TAB_DENIED" \| "DOCUMENT_CHANGED" \| "ORIGIN_CHANGED" \| "STALE_ELEMENT" \| "ELEMENT_NOT_FOUND" \| "ELEMENT_NOT_INTERACTABLE" \| "USER_DENIED" \| "OPERATION_BUSY" \| "OPERATION_CANCELLED" \| "OPERATION_TIMEOUT" \| "RATE_LIMITED" \| "PAYLOAD_TOO_LARGE" \| "BROWSER_UNAVAILABLE" \| "INTERNAL_ERROR"; }; } \| { "version": 1; "event": "session.revoked"; "sequence": number; "data": { "reason": "INVALID_REQUEST" \| "UNSUPPORTED_VERSION" \| "UNSUPPORTED_METHOD" \| "AUTHENTICATION_REQUIRED" \| "AUTHENTICATION_FAILED" \| "SESSION_EXPIRED" \| "SESSION_REVOKED" \| "SESSION_DISCONNECTED" \| "CAPABILITY_DENIED" \| "TARGET_NOT_AUTHORIZED" \| "PRIVATE_TAB_DENIED" \| "DOCUMENT_CHANGED" \| "ORIGIN_CHANGED" \| "STALE_ELEMENT" \| "ELEMENT_NOT_FOUND" \| "ELEMENT_NOT_INTERACTABLE" \| "USER_DENIED" \| "OPERATION_BUSY" \| "OPERATION_CANCELLED" \| "OPERATION_TIMEOUT" \| "RATE_LIMITED" \| "PAYLOAD_TOO_LARGE" \| "BROWSER_UNAVAILABLE" \| "INTERNAL_ERROR"; }; } \| { "version": 1; "event": "session.ended"; "sequence": number; "data": { "reason": "INVALID_REQUEST" \| "UNSUPPORTED_VERSION" \| "UNSUPPORTED_METHOD" \| "AUTHENTICATION_REQUIRED" \| "AUTHENTICATION_FAILED" \| "SESSION_EXPIRED" \| "SESSION_REVOKED" \| "SESSION_DISCONNECTED" \| "CAPABILITY_DENIED" \| "TARGET_NOT_AUTHORIZED" \| "PRIVATE_TAB_DENIED" \| "DOCUMENT_CHANGED" \| "ORIGIN_CHANGED" \| "STALE_ELEMENT" \| "ELEMENT_NOT_FOUND" \| "ELEMENT_NOT_INTERACTABLE" \| "USER_DENIED" \| "OPERATION_BUSY" \| "OPERATION_CANCELLED" \| "OPERATION_TIMEOUT" \| "RATE_LIMITED" \| "PAYLOAD_TOO_LARGE" \| "BROWSER_UNAVAILABLE" \| "INTERNAL_ERROR"; }; });` | Exported contract · local | `ProtocolEvent` |
| `version = "0.1.0-alpha.1"` | Exported contract · local | `version` |
| `export type ExtensionStep = { action: string; column?: string; value?: string; direction?: "asc" \| "desc"; rows?: number; role?: string; };` | Exported contract · local | `ExtensionStep` |
| `export interface ExtensionDefinition { manifestVersion: 1 \| 2; id: string; version: string; author: string; name: string; description: string; category: string; appVersion: string; license?: string; permissions: string[]; entry: { type: "declarative"; steps: ExtensionStep[]; }; }` | Exported contract · local | `ExtensionDefinition` |

## Browser

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `class` | Handle or result provided by the SDK · local | `Browser` |
| `static connect(options: ConnectOptions): Promise<Browser>;` | Pair through a copied local endpoint and one-time code · pairing | `Browser.connect(options)` |
| `get closed(): boolean;` | Inspect connection state · local | `browser.closed` |
| `request<M extends Method>(method: M, params: Params<M>, options?: RequestOptions): Promise<Result<M>>;` | Send a schema-checked method and wait · per method | `browser.request(method, params, options)` |
| `start<M extends Method>(method: M, params: Params<M>, options?: RequestOptions): Operation<M>;` | Start a method and retain its operation ID · per method | `browser.start(method, params, options)` |
| `workflowSupport(): Promise<{ version: 2; maxOperations: 12; }>;` | Use workflow.support · metadata | `browser.workflowSupport()` |
| `validateWorkflow(workflowId: string): Promise<{ operations: number; deadlineMs: number; }>;` | Use workflow.validate · interact | `browser.validateWorkflow(workflowId)` |
| `runWorkflow(workflowId: string, options?: RequestOptions): Promise<Operation<"workflow.run">>;` | Use workflow.run · interact | `browser.runWorkflow(workflowId, options)` |
| `workflowStatus(operation: Operation<"workflow.run">): Promise<{ status: string; step: number; }>;` | Use workflow.status · interact | `browser.workflowStatus(operation)` |
| `pauseWorkflow(operation: Operation<"workflow.run">): Promise<{ status: string; step: number; }>;` | Use workflow.pause · interact | `browser.pauseWorkflow(operation)` |
| `resumeWorkflow(operation: Operation<"workflow.run">): Promise<{ status: string; step: number; }>;` | Use workflow.resume · interact | `browser.resumeWorkflow(operation)` |
| `protocolInfo(): Promise<{ version: 1; instance: string; limits: { "frame": number; "response": number; "connections": number; "clients": number; "pairMs": number; "approvalMs": number; "sessionMs": number; "requests": number; "rate": number; "mutations": number; "waitMs": number; }; }>;` | Use protocol.info · session | `browser.protocolInfo()` |
| `sessionInfo(): Promise<{ id: string; label: string; target: { "tabId": number; "documentId": string; "origin": string; }; capabilities: Array<"metadata" \| "discover" \| "extract" \| "interact" \| "navigate" \| "events" \| "dom" \| "styles" \| "accessibility" \| "highlight">; expires: number; operation: ({ "id": string; "method": "protocol.info" \| "session.info" \| "session.capabilities" \| "session.disconnect" \| "request.cancel" \| "browser.version" \| "tab.listAuthorized" \| "tab.info" \| "page.title" \| "page.url" \| "page.info" \| "page.scan" \| "element.list" \| "element.find" \| "element.info" \| "element.exists" \| "element.click" \| "element.doubleClick" \| "element.clear" \| "element.focus" \| "element.hover" \| "element.check" \| "element.uncheck" \| "element.highlight" \| "element.fill" \| "element.select" \| "element.press" \| "page.scroll" \| "page.navigate" \| "page.reload" \| "wait.visible" \| "wait.hidden" \| "wait.exists" \| "wait.enabled" \| "wait.text" \| "data.extractText" \| "data.extractLinks" \| "data.extractImages" \| "data.extractTable" \| "workflow.support" \| "dom.support" \| "dom.data" \| "dom.read" \| "dom.style" \| "dom.accessibility" \| "dom.highlight" \| "workflow.validate" \| "workflow.run" \| "workflow.pause" \| "workflow.resume" \| "workflow.status" \| "events.subscribe" \| "events.unsubscribe"; } \| null); quota: { "requestsRemaining": number; "mutationsRemaining": number; }; }>;` | Use session.info · session | `browser.sessionInfo()` |
| `capabilities(): Promise<("metadata" \| "discover" \| "extract" \| "interact" \| "navigate" \| "events" \| "dom" \| "styles" \| "accessibility" \| "highlight")[]>;` | Use session.capabilities · session | `browser.capabilities()` |
| `version(): Promise<string>;` | Use browser.version · metadata | `browser.version()` |
| `authorizedTabs(): Promise<{ tabId: number; documentId: string; origin: string; title: string; }[]>;` | Use tab.listAuthorized · metadata | `browser.authorizedTabs()` |
| `authorizedTab(): Page;` | Obtain a handle to the paired active tab · local | `browser.authorizedTab()` |
| `subscribe(): Promise<{ subscribed: true; }>;` | Use events.subscribe · events | `browser.subscribe()` |
| `unsubscribe(): Promise<{ subscribed: false; }>;` | Use events.unsubscribe · events | `browser.unsubscribe()` |
| `nextEvent(timeoutMs?: number): Promise<ProtocolEvent \| null>;` | Read one queued event or return no event · events | `browser.nextEvent(timeoutMs)` |
| `events(timeoutMs?: number): AsyncGenerator<ProtocolEvent>;` | Iterate until the event wait ends · events | `browser.events(timeoutMs)` |
| `disconnect(): Promise<void>;` | Use session.disconnect · session | `browser.disconnect()` |
| `[Symbol.asyncDispose](): Promise<void>;` | Read [Symbol.asyncDispose] · local | `browser[Symbol.asyncDispose]()` |

## Page

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `class` | Handle or result provided by the SDK · local | `Page` |
| `domSupport(options?: RequestOptions): Promise<{ version: 1; pageSize: 20; }>;` | Use dom.support · metadata | `page.domSupport(options)` |
| `dom(params?: DOMQuery, options?: RequestOptions): Promise<{ document: string; frame: string; rows: Array<{ "ref": string; "parent": (string \| null); "tag": string; "depth": number; "children": number; "visible": boolean; "enabled": boolean; "focused": boolean; "text": string; "attributes": Array<{ "key": string; "value": string; }>; "x": number; "y": number; "width": number; "height": number; }>; more: boolean; details: Array<{ "key": string; "value": string; }>; }>;` | Read a bounded page of nodes · dom | `page.dom(params, options)` |
| `domFind(query: string, offset?: number, options?: RequestOptions): Promise<{ document: string; frame: string; rows: Array<{ "ref": string; "parent": (string \| null); "tag": string; "depth": number; "children": number; "visible": boolean; "enabled": boolean; "focused": boolean; "text": string; "attributes": Array<{ "key": string; "value": string; }>; "x": number; "y": number; "width": number; "height": number; }>; more: boolean; details: Array<{ "key": string; "value": string; }>; }>;` | Use dom.read · dom | `page.domFind(query, offset, options)` |
| `domData(ref: string, offset?: number, options?: RequestOptions): Promise<{ kind: "table" \| "list" \| "repeated"; headers: Array<string>; records: Array<Array<string>>; merged: boolean; truncated: boolean; more: boolean; count: number; }>;` | Use dom.data · dom + extract | `page.domData(ref, offset, options)` |
| `domOne(query: string, options?: RequestOptions): Promise<DOMNode>;` | Reject missing, ambiguous or partial matches · dom | `page.domOne(query, options)` |
| `domCount(query: string, options?: RequestOptions): Promise<number \| null>;` | Return no count if pagination prevents certainty · dom | `page.domCount(query, options)` |
| `domAttributes(ref: string, options?: RequestOptions): Promise<Record<string, string>>;` | Use dom.read · dom | `page.domAttributes(ref, options)` |
| `domStyle(ref: string, options?: RequestOptions): Promise<{ document: string; frame: string; rows: Array<{ "ref": string; "parent": (string \| null); "tag": string; "depth": number; "children": number; "visible": boolean; "enabled": boolean; "focused": boolean; "text": string; "attributes": Array<{ "key": string; "value": string; }>; "x": number; "y": number; "width": number; "height": number; }>; more: boolean; details: Array<{ "key": string; "value": string; }>; }>;` | Use dom.style · dom + styles | `page.domStyle(ref, options)` |
| `domAccessibility(ref: string, options?: RequestOptions): Promise<{ document: string; frame: string; rows: Array<{ "ref": string; "parent": (string \| null); "tag": string; "depth": number; "children": number; "visible": boolean; "enabled": boolean; "focused": boolean; "text": string; "attributes": Array<{ "key": string; "value": string; }>; "x": number; "y": number; "width": number; "height": number; }>; more: boolean; details: Array<{ "key": string; "value": string; }>; }>;` | Use dom.accessibility · dom + accessibility | `page.domAccessibility(ref, options)` |
| `domHighlight(ref: string, options?: RequestOptions): Promise<{ document: string; frame: string; rows: Array<{ "ref": string; "parent": (string \| null); "tag": string; "depth": number; "children": number; "visible": boolean; "enabled": boolean; "focused": boolean; "text": string; "attributes": Array<{ "key": string; "value": string; }>; "x": number; "y": number; "width": number; "height": number; }>; more: boolean; details: Array<{ "key": string; "value": string; }>; }>;` | Use dom.highlight · dom + highlight | `page.domHighlight(ref, options)` |
| `request<M extends Method>(method: M, params: Params<M>, options?: RequestOptions): Promise<Result<M>>;` | Send a schema-checked method and wait · per method | `page.request(method, params, options)` |
| `title(): Promise<string>;` | Use page.title · metadata | `page.title()` |
| `origin(): Promise<string>;` | Read the authorized origin only · metadata | `page.origin()` |
| `info(): Promise<{ tabId: number; documentId: string; origin: string; title: string; }>;` | Use page.info · metadata | `page.info()` |
| `tabInfo(): Promise<{ tabId: number; documentId: string; origin: string; title: string; }>;` | Use tab.info · metadata | `page.tabInfo()` |
| `scan(limit?: number): Promise<Scan>;` | Discover a bounded set of controls and start a new generation · discover | `page.scan(limit)` |
| `elements(offset?: number, limit?: number): Promise<Element[]>;` | Use element.list · discover | `page.elements(offset, limit)` |
| `locator(name: string, options?: LocatorOptions): Locator;` | Construct a live name query without acting · local | `page.locator(name, options)` |
| `findAll(name: string, role?: string): Promise<Element[]>;` | Use element.find · discover | `page.findAll(name, role)` |
| `findOne(name: string, role?: string): Promise<Element>;` | Use element.find · discover | `page.findOne(name, role)` |
| `scroll(direction: Params<"page.scroll">["direction"], options?: RequestOptions): Promise<{ before: number; after: number; max: number; }>;` | Use page.scroll · interact | `page.scroll(direction, options)` |
| `navigate(url: string, options?: RequestOptions): Promise<{ dispatched: true; authorizationEnds: true; verified: null; }>;` | Use page.navigate · navigate | `page.navigate(url, options)` |
| `reload(options?: RequestOptions): Promise<{ dispatched: true; authorizationEnds: true; verified: null; }>;` | Use page.reload · navigate | `page.reload(options)` |
| `waitForText(text: string, options?: RequestOptions & { timeoutMs?: number; }): Promise<{ matched: true; elapsedMs: number; }>;` | Use wait.text · extract | `page.waitForText(text, options)` |
| `extractText(): Promise<string>;` | Use data.extractText · extract | `page.extractText()` |
| `extractLinks(): Promise<{ text: string; href: string; }[]>;` | Use data.extractLinks · extract | `page.extractLinks()` |
| `extractImages(): Promise<{ alt: string; width: number; height: number; }[]>;` | Use data.extractImages · extract | `page.extractImages()` |
| `extractTables(): Promise<string[][][]>;` | Use data.extractTable · extract | `page.extractTables()` |

## Locator

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `class` | Handle or result provided by the SDK · local | `Locator` |
| `preview(): Promise<Element[]>;` | Inspect a fresh complete scan · discover | `locator.preview()` |
| `count(): Promise<number>;` | Count locator matches on a fresh scan · discover | `locator.count()` |
| `one(index?: number): Promise<Element>;` | Require one match or choose an explicit zero-based index · discover | `locator.one(index)` |

## Element

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `class` | Handle or result provided by the SDK · local | `Element` |
| `get ref(): string;` | Read ref · local | `element.ref` |
| `get name(): string;` | Read name · local | `element.name` |
| `get role(): string;` | Read role · local | `element.role` |
| `get generation(): number;` | Read generation · local | `element.generation` |
| `get tag(): string;` | Read tag · local | `element.tag` |
| `get visible(): boolean;` | Read visible · local | `element.visible` |
| `get enabled(): boolean;` | Read enabled · local | `element.enabled` |
| `get frame(): "main";` | Read frame · local | `element.frame` |
| `info(): Promise<{ ref: string; tag: string; role: string; name: string; visible: boolean; enabled: boolean; frame: "main"; generation: number; }>;` | Use element.info · discover | `element.info()` |
| `exists(): Promise<true>;` | Use element.exists · discover | `element.exists()` |
| `click(o?: RequestOptions): Promise<{ dispatched: true; verified: null; }>;` | Use element.click · interact | `element.click(o)` |
| `doubleClick(o?: RequestOptions): Promise<{ dispatched: true; verified: null; }>;` | Use element.doubleClick · interact | `element.doubleClick(o)` |
| `clear(o?: RequestOptions): Promise<{ dispatched: true; verified: "field-value"; }>;` | Use element.clear · interact | `element.clear(o)` |
| `focus(o?: RequestOptions): Promise<"Focused">;` | Use element.focus · interact | `element.focus(o)` |
| `hover(o?: RequestOptions): Promise<{ dispatched: true; verified: null; }>;` | Use element.hover · interact | `element.hover(o)` |
| `check(o?: RequestOptions): Promise<{ dispatched: true; verified: "checkbox-state"; } \| "Already in desired state">;` | Use element.check · interact | `element.check(o)` |
| `uncheck(o?: RequestOptions): Promise<"Already in desired state" \| { dispatched: true; verified: "checkbox-state"; }>;` | Use element.uncheck · interact | `element.uncheck(o)` |
| `highlight(o?: RequestOptions): Promise<"Highlighted">;` | Use element.highlight · interact | `element.highlight(o)` |
| `fill(value: string, o?: RequestOptions): Promise<{ dispatched: true; verified: "field-value"; }>;` | Use element.fill · interact | `element.fill(value, o)` |
| `select(value: string, o?: RequestOptions): Promise<{ dispatched: true; verified: "selection"; }>;` | Use element.select · interact | `element.select(value, o)` |
| `press(value: string, o?: RequestOptions): Promise<{ dispatched: true; verified: null; }>;` | Use element.press · interact | `element.press(value, o)` |
| `waitVisible(o?: RequestOptions & { timeoutMs?: number; }): Promise<{ condition: "visible"; matched: true; elapsedMs: number; }>;` | Use wait.visible · discover | `element.waitVisible(o)` |
| `waitHidden(o?: RequestOptions & { timeoutMs?: number; }): Promise<{ condition: "hidden"; matched: true; elapsedMs: number; }>;` | Use wait.hidden · discover | `element.waitHidden(o)` |
| `waitExists(o?: RequestOptions & { timeoutMs?: number; }): Promise<{ condition: "exists"; matched: true; elapsedMs: number; }>;` | Use wait.exists · discover | `element.waitExists(o)` |
| `waitEnabled(o?: RequestOptions & { timeoutMs?: number; }): Promise<{ condition: "enabled"; matched: true; elapsedMs: number; }>;` | Use wait.enabled · discover | `element.waitEnabled(o)` |

## Operation

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `class` | Handle or result provided by the SDK · local | `Operation` |
| `readonly id: string;` | Read id · local | `operation.id` |
| `readonly result: Promise<Result<M>>;` | Observe completion or the original error · local | `operation.result` |
| `cancel(): Promise<Result<"request.cancel">>;` | Ask the browser to stop the original request · session | `operation.cancel()` |

## SDK

| Signature | Purpose and scope | Call shape |
| --- | --- | --- |
| `export declare function createExtension(id: string, steps: ExtensionStep[]): ExtensionDefinition;` | Build a local manifest from ordered operations · offline | `createExtension(id, steps)` |
| `export declare function validateExtension(input: unknown): ExtensionDefinition;` | Reject invalid permissions, targets or order · offline | `validateExtension(input)` |
| `export declare function buildExtension(input: unknown): { json: string; sha256: string; };` | Produce portable JSON and digest · offline | `buildExtension(input)` |
| `export declare function summarizeReport(report: unknown): { requests: number \| null; failures: number \| null; transferredBytes: number \| null; samples: number \| null; events: number \| null; scanned: number \| null; };` | Aggregate a reviewed diagnostics export offline · offline | `summarizeReport(report)` |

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
