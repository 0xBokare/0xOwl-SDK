export {
  type DOMNode,
  type DOMData,
  type DOMQuery,
  Browser,
  Page,
  Locator,
  type LocatorOptions,
  Element,
  type Scan,
  type ElementInfo,
} from "./browser.js";
export {
  Operation,
  type ConnectOptions,
  type RequestOptions,
} from "./client.js";
export {
  BowlError,
  BowlConnectionError,
  ProtocolError,
  AuthenticationError,
  PermissionDeniedError,
  SessionExpiredError,
  SessionRevokedError,
  StaleElementError,
  ElementNotFoundError,
  ElementNotInteractableError,
  OperationBusyError,
  OperationCancelledError,
  OperationTimeoutError,
  RateLimitError,
  InvalidResponseError,
  UnsupportedMethodError,
} from "./errors.js";
export type {
  Capability,
  ErrorCode,
  Method,
  MethodMap,
  Params,
  Result,
  ProtocolEvent,
} from "./generated.js";
export const version = "0.1.0-alpha.1";
export * from "./extensions.js";
export * from "./diagnostics.js";
