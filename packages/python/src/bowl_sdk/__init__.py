"""Bowl SDK — experimental Linux local automation."""

from .browser import Browser, Page, Element, Scan, Locator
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

__version__ = "0.1.0a1"
__all__ = [
    "Browser",
    "Page",
    "Locator",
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
