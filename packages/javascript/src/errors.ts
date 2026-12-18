import { CONTRACT } from "./contracts.js";
const safe: Record<string, string> = Object.freeze({
  ...CONTRACT.errorCodes,
  CONNECTION_CLOSED: "Local connection closed. Check the tab and pair again.",
  CLIENT_TIMEOUT:
    "Client deadline reached. Check prior effects before retrying.",
  INVALID_RESPONSE: "Invalid protocol response",
  INCOMPATIBLE_BROWSER: "Browser compatibility check failed",
  ENDPOINT_INVALID:
    "Unsafe or unavailable socket. Enable the server and copy fresh details.",
  AMBIGUOUS_ELEMENT: "Multiple cached matches",
  EVENT_OVERFLOW: "Event queue full. Drain events promptly in a new session.",
  CLIENT_BUSY: "Client request limit reached",
});
export class BowlError extends Error {
  constructor(
    public readonly code: string,
    public readonly requestId?: string,
    public readonly priorEffectsMayRemain = false,
  ) {
    super(Object.hasOwn(safe, code) ? safe[code] : "SDK operation failed");
    this.name = new.target.name;
  }
}
export class BowlConnectionError extends BowlError {}
export class ProtocolError extends BowlError {}
export class AuthenticationError extends BowlError {}
export class PermissionDeniedError extends BowlError {}
export class SessionExpiredError extends BowlError {}
export class SessionRevokedError extends BowlError {}
export class StaleElementError extends BowlError {}
export class ElementNotFoundError extends BowlError {}
export class ElementNotInteractableError extends BowlError {}
export class OperationBusyError extends BowlError {}
export class OperationCancelledError extends BowlError {}
export class OperationTimeoutError extends BowlError {}
export class RateLimitError extends BowlError {}
export class InvalidResponseError extends ProtocolError {}
export class UnsupportedMethodError extends ProtocolError {}
const classes: Record<string, typeof BowlError> = {
  AUTHENTICATION_REQUIRED: AuthenticationError,
  AUTHENTICATION_FAILED: AuthenticationError,
  CAPABILITY_DENIED: PermissionDeniedError,
  USER_DENIED: PermissionDeniedError,
  PRIVATE_TAB_DENIED: PermissionDeniedError,
  TARGET_NOT_AUTHORIZED: PermissionDeniedError,
  SESSION_EXPIRED: SessionExpiredError,
  SESSION_REVOKED: SessionRevokedError,
  DOCUMENT_CHANGED: SessionRevokedError,
  ORIGIN_CHANGED: SessionRevokedError,
  STALE_ELEMENT: StaleElementError,
  ELEMENT_NOT_FOUND: ElementNotFoundError,
  AMBIGUOUS_ELEMENT: ElementNotFoundError,
  ELEMENT_NOT_INTERACTABLE: ElementNotInteractableError,
  OPERATION_BUSY: OperationBusyError,
  CLIENT_BUSY: OperationBusyError,
  OPERATION_CANCELLED: OperationCancelledError,
  OPERATION_TIMEOUT: OperationTimeoutError,
  CLIENT_TIMEOUT: OperationTimeoutError,
  RATE_LIMITED: RateLimitError,
  INVALID_RESPONSE: InvalidResponseError,
  UNSUPPORTED_METHOD: UnsupportedMethodError,
  CONNECTION_CLOSED: BowlConnectionError,
  ENDPOINT_INVALID: BowlConnectionError,
  SESSION_DISCONNECTED: BowlConnectionError,
  BROWSER_UNAVAILABLE: BowlConnectionError,
};
export const error = (code: string, id?: string, uncertain = false) =>
  new (Object.hasOwn(classes, code) ? classes[code] : ProtocolError)(
    code,
    id,
    uncertain,
  );
