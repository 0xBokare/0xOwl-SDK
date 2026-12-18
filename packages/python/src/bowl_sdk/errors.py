"""Safe protocol and client exceptions. Peer messages are never echoed."""

from .contracts import ERROR_CODES


class BowlError(Exception):
    def __init__(self, code: str, request_id: str | None = None, *, uncertain: bool = False):
        self.code = code
        self.request_id = request_id
        self.prior_effects_may_remain = uncertain
        super().__init__(
            ERROR_CODES.get(
                code,
                {
                    "CONNECTION_CLOSED": "Local connection closed. Check the tab and pair again.",
                    "CLIENT_TIMEOUT": "Client deadline reached. Check prior effects before retrying.",
                    "INVALID_RESPONSE": "Invalid protocol response",
                    "INCOMPATIBLE_BROWSER": "Browser compatibility check failed",
                    "ENDPOINT_INVALID": "Unsafe or unavailable socket. Enable the server and copy fresh details.",
                    "AMBIGUOUS_ELEMENT": "Multiple cached matches",
                    "EVENT_OVERFLOW": "Event queue full. Drain events promptly in a new session.",
                    "CLIENT_BUSY": "Client request limit reached",
                }.get(code, "SDK operation failed"),
            )
        )


class BowlConnectionError(BowlError):
    pass


class ProtocolError(BowlError):
    pass


class AuthenticationError(BowlError):
    pass


class PermissionDeniedError(BowlError):
    pass


class SessionExpiredError(BowlError):
    pass


class SessionRevokedError(BowlError):
    pass


class StaleElementError(BowlError):
    pass


class ElementNotFoundError(BowlError):
    pass


class ElementNotInteractableError(BowlError):
    pass


class OperationBusyError(BowlError):
    pass


class OperationCancelledError(BowlError):
    pass


class OperationTimeoutError(BowlError):
    pass


class RateLimitError(BowlError):
    pass


class InvalidResponseError(ProtocolError):
    pass


class UnsupportedMethodError(ProtocolError):
    pass


_CLASSES = {
    "AUTHENTICATION_REQUIRED": AuthenticationError,
    "AUTHENTICATION_FAILED": AuthenticationError,
    "CAPABILITY_DENIED": PermissionDeniedError,
    "USER_DENIED": PermissionDeniedError,
    "PRIVATE_TAB_DENIED": PermissionDeniedError,
    "TARGET_NOT_AUTHORIZED": PermissionDeniedError,
    "SESSION_EXPIRED": SessionExpiredError,
    "SESSION_REVOKED": SessionRevokedError,
    "DOCUMENT_CHANGED": SessionRevokedError,
    "ORIGIN_CHANGED": SessionRevokedError,
    "STALE_ELEMENT": StaleElementError,
    "ELEMENT_NOT_FOUND": ElementNotFoundError,
    "AMBIGUOUS_ELEMENT": ElementNotFoundError,
    "ELEMENT_NOT_INTERACTABLE": ElementNotInteractableError,
    "OPERATION_BUSY": OperationBusyError,
    "CLIENT_BUSY": OperationBusyError,
    "OPERATION_CANCELLED": OperationCancelledError,
    "OPERATION_TIMEOUT": OperationTimeoutError,
    "CLIENT_TIMEOUT": OperationTimeoutError,
    "RATE_LIMITED": RateLimitError,
    "INVALID_RESPONSE": InvalidResponseError,
    "UNSUPPORTED_METHOD": UnsupportedMethodError,
    "CONNECTION_CLOSED": BowlConnectionError,
    "ENDPOINT_INVALID": BowlConnectionError,
    "SESSION_DISCONNECTED": BowlConnectionError,
    "BROWSER_UNAVAILABLE": BowlConnectionError,
}


def error(code: str, request_id: str | None = None, uncertain: bool = False) -> BowlError:
    return _CLASSES.get(code, ProtocolError)(code, request_id, uncertain=uncertain)
