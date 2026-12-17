"""Safe protocol and client exceptions. Peer messages are never echoed."""

from .contracts import ERROR_CODES


class OwlError(Exception):
    def __init__(self, code: str, request_id: str | None = None, *, uncertain: bool = False):
        self.code = code
        self.request_id = request_id
        self.prior_effects_may_remain = uncertain
        super().__init__(
            ERROR_CODES.get(
                code,
                {
                    "CONNECTION_CLOSED": "Local connection closed",
                    "CLIENT_TIMEOUT": "Client deadline reached",
                    "INVALID_RESPONSE": "Invalid protocol response",
                    "INCOMPATIBLE_BROWSER": "Browser compatibility check failed",
                    "ENDPOINT_INVALID": "Unsafe or unavailable local socket",
                    "AMBIGUOUS_ELEMENT": "Multiple cached matches",
                    "EVENT_OVERFLOW": "Client event queue overflow",
                    "CLIENT_BUSY": "Client request limit reached",
                }.get(code, "SDK operation failed"),
            )
        )


class OwlConnectionError(OwlError):
    pass


class ProtocolError(OwlError):
    pass


class AuthenticationError(OwlError):
    pass


class PermissionDeniedError(OwlError):
    pass


class SessionExpiredError(OwlError):
    pass


class SessionRevokedError(OwlError):
    pass


class StaleElementError(OwlError):
    pass


class ElementNotFoundError(OwlError):
    pass


class ElementNotInteractableError(OwlError):
    pass


class OperationBusyError(OwlError):
    pass


class OperationCancelledError(OwlError):
    pass


class OperationTimeoutError(OwlError):
    pass


class RateLimitError(OwlError):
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
    "CONNECTION_CLOSED": OwlConnectionError,
    "ENDPOINT_INVALID": OwlConnectionError,
    "SESSION_DISCONNECTED": OwlConnectionError,
    "BROWSER_UNAVAILABLE": OwlConnectionError,
}


def error(code: str, request_id: str | None = None, uncertain: bool = False) -> OwlError:
    return _CLASSES.get(code, ProtocolError)(code, request_id, uncertain=uncertain)
