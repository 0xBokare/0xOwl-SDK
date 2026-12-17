import { CONTRACT } from "./contracts.js";
const safe: Record<string, string> = Object.freeze({
  ...CONTRACT.errorCodes,
  CONNECTION_CLOSED: "Local connection closed",
  CLIENT_TIMEOUT: "Client deadline reached",
  INVALID_RESPONSE: "Invalid protocol response",
  INCOMPATIBLE_BROWSER: "Browser compatibility check failed",
  ENDPOINT_INVALID: "Unsafe or unavailable local socket",
  AMBIGUOUS_ELEMENT: "Multiple cached matches",
  EVENT_OVERFLOW: "Client event queue overflow",
  CLIENT_BUSY: "Client request limit reached",
});
export class OwlError extends Error {
  constructor(
    public readonly code: string,
    public readonly requestId?: string,
    public readonly priorEffectsMayRemain = false,
  ) {
    super(Object.hasOwn(safe, code) ? safe[code] : "SDK operation failed");
    this.name = new.target.name;
  }
}
export class OwlConnectionError extends OwlError {}
export class ProtocolError extends OwlError {}
export class AuthenticationError extends OwlError {}
export class PermissionDeniedError extends OwlError {}
export class SessionExpiredError extends OwlError {}
export class SessionRevokedError extends OwlError {}
export class StaleElementError extends OwlError {}
export class ElementNotFoundError extends OwlError {}
export class ElementNotInteractableError extends OwlError {}
export class OperationBusyError extends OwlError {}
export class OperationCancelledError extends OwlError {}
export class OperationTimeoutError extends OwlError {}
export class RateLimitError extends OwlError {}
export class InvalidResponseError extends ProtocolError {}
export class UnsupportedMethodError extends ProtocolError {}
const classes: Record<string, typeof OwlError> = {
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
  CONNECTION_CLOSED: OwlConnectionError,
  ENDPOINT_INVALID: OwlConnectionError,
  SESSION_DISCONNECTED: OwlConnectionError,
  BROWSER_UNAVAILABLE: OwlConnectionError,
};
export const error = (code: string, id?: string, uncertain = false) =>
  new (Object.hasOwn(classes, code) ? classes[code] : ProtocolError)(
    code,
    id,
    uncertain,
  );
