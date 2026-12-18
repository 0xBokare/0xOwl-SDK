"""Bowl SDK — experimental Linux local automation."""

from .browser import Browser, Page, Element, Scan
from .client import Operation
from .errors import (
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
)

__version__ = "0.0.1"
__all__ = [
    "Browser",
    "Page",
    "Element",
    "Scan",
    "Operation",
    "BowlError",
    "BowlConnectionError",
    "ProtocolError",
    "AuthenticationError",
    "PermissionDeniedError",
    "SessionExpiredError",
    "SessionRevokedError",
    "StaleElementError",
    "ElementNotFoundError",
    "ElementNotInteractableError",
    "OperationBusyError",
    "OperationCancelledError",
    "OperationTimeoutError",
    "RateLimitError",
    "InvalidResponseError",
    "UnsupportedMethodError",
    "__version__",
]
