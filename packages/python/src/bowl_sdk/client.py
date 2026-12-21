"""Single-reader local transport with bounded pending requests and explicit operation handles."""

from __future__ import annotations

import concurrent.futures
import getpass
import json
import os
import queue
import socket
import stat
import sys
import threading
import time
import uuid
import warnings
from dataclasses import dataclass
from typing import Any, Callable, Sequence
from urllib.parse import urlsplit

from .contracts import CAPABILITIES, LIMITS, METHODS, PARAMS, PIN, RESULTS, valid
from .errors import BowlError, error

CONTROL = frozenset(
    (
        "protocol.info",
        "session.info",
        "session.capabilities",
        "session.disconnect",
        "request.cancel",
        "workflow.status",
        "workflow.pause",
        "workflow.resume",
        "events.subscribe",
        "events.unsubscribe",
    )
)
PRE_DISPATCH = frozenset(
    (
        "INVALID_REQUEST",
        "UNSUPPORTED_METHOD",
        "AUTHENTICATION_REQUIRED",
        "AUTHENTICATION_FAILED",
        "CAPABILITY_DENIED",
        "PRIVATE_TAB_DENIED",
        "OPERATION_BUSY",
        "RATE_LIMITED",
    )
)
EVENT_LIMIT = 100
MAX_PENDING = 4


def hidden_pair() -> str:
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            return getpass.getpass("One-use pairing code (hidden): ")
        except (getpass.GetPassWarning, EOFError, OSError):
            raise error("AUTHENTICATION_FAILED") from None


def endpoint_identity(path: str) -> tuple[int, int, int, int]:
    try:
        if sys.platform != "linux" or not os.path.isabs(path) or len(os.fsencode(path)) > 107:
            raise ValueError()
        parent = os.path.dirname(path)
        d, s = os.lstat(parent), os.lstat(path)
        if (
            not stat.S_ISDIR(d.st_mode)
            or not stat.S_ISSOCK(s.st_mode)
            or d.st_uid != os.getuid()
            or s.st_uid != os.getuid()
            or stat.S_IMODE(d.st_mode) != 0o700
            or stat.S_IMODE(s.st_mode) != 0o600
            or os.path.realpath(path) != path
        ):
            raise ValueError()
        return d.st_dev, d.st_ino, s.st_dev, s.st_ino
    except (OSError, ValueError, TypeError):
        raise error("ENDPOINT_INVALID") from None


def _pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for k, v in items:
        if k in result:
            raise ValueError("duplicate field")
        result[k] = v
    return result


def _constant(_: str) -> Any:
    raise ValueError("non-finite number")


@dataclass(repr=False)
class _Pending:
    method: str
    future: concurrent.futures.Future[Any]
    deadline: float
    uncertain: bool


class Operation:
    """Wait or cancel by the original request ID; cancellation is not rollback."""

    def __init__(self, client: Client, request_id: str, pending: _Pending):
        self._client = client
        self.id = request_id
        self._pending = pending

    def result(self) -> Any:
        try:
            return self._pending.future.result(max(0, self._pending.deadline - time.monotonic()))
        except concurrent.futures.TimeoutError:
            self._client._terminate("CLIENT_TIMEOUT")
            raise error("CLIENT_TIMEOUT", self.id, self._pending.uncertain) from None

    def cancel(self) -> dict[str, Any]:
        return self._client.request("request.cancel", {"id": self.id})


class Client:
    def __init__(self, path: str, instance: str):
        identity = endpoint_identity(path)
        try:
            self._socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        except OSError:
            raise error("CONNECTION_CLOSED") from None
        try:
            self._socket.settimeout(5)
            self._socket.connect(path)
            if endpoint_identity(path) != identity:
                raise error("ENDPOINT_INVALID")
            self._socket.settimeout(0.2)
        except BowlError:
            self._socket.close()
            raise
        except OSError:
            self._socket.close()
            raise error("CONNECTION_CLOSED") from None
        self.instance = instance
        self._session: str | None = None
        self._token: str | None = None
        self._target: dict[str, Any] | None = None
        self._caps: tuple[str, ...] = ()
        self._expires = 0
        self._lock = threading.RLock()
        self._write_lock = threading.Lock()
        self._pending: dict[str, _Pending] = {}
        self._events: queue.Queue[dict[str, Any]] = queue.Queue(EVENT_LIMIT)
        self._sequence = 0
        self._closed = False
        self._reason = "CONNECTION_CLOSED"
        self._requests = 0
        self._reader = threading.Thread(target=self._read, name="bowl_sdk-receiver", daemon=True)
        self._reader.start()

    @property
    def closed(self) -> bool:
        with self._lock:
            return self._closed

    def _terminate(self, code: str) -> None:
        with self._lock:
            if self._closed:
                return
            self._closed = True
            self._reason = code
            self._token = None
            for request_id, pending in self._pending.items():
                pending.future.set_exception(error(code, request_id, pending.uncertain))
            self._pending.clear()
            try:
                self._socket.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            self._socket.close()

    def _read(self) -> None:
        buffer = bytearray()
        try:
            while not self.closed:
                with self._lock:
                    expired = any(p.deadline <= time.monotonic() for p in self._pending.values())
                if expired:
                    self._terminate("CLIENT_TIMEOUT")
                    return
                try:
                    chunk = self._socket.recv(16384)
                except socket.timeout:
                    continue
                if not chunk:
                    self._terminate("INVALID_RESPONSE" if buffer else "CONNECTION_CLOSED")
                    return
                for part in self._segments(chunk):
                    data, final = part
                    if len(buffer) + len(data) + 1 > LIMITS["response"]:
                        raise ValueError("oversized")
                    buffer.extend(data)
                    if final:
                        value = json.loads(
                            buffer.decode("utf-8", "strict"),
                            object_pairs_hook=_pairs,
                            parse_constant=_constant,
                        )
                        buffer.clear()
                        self._receive(value)
                        if self.closed:
                            return
        except (ValueError, UnicodeError, RecursionError, TypeError):
            self._terminate("INVALID_RESPONSE")
        except OSError:
            self._terminate("CONNECTION_CLOSED")
        except Exception:
            self._terminate("INVALID_RESPONSE")

    @staticmethod
    def _segments(chunk: bytes):
        parts = chunk.split(b"\n")
        for index, part in enumerate(parts):
            yield part, index < len(parts) - 1

    def _receive(self, value: Any) -> None:
        with self._lock:
            if self._closed:
                return
            if not isinstance(value, dict):
                raise ValueError()
            if "event" in value:
                if not valid("event", value) or value["sequence"] <= self._sequence:
                    raise ValueError()
                self._sequence = value["sequence"]
                if self._events.full():
                    self._terminate("EVENT_OVERFLOW")
                    return
                self._events.put_nowait(value)
                if value["event"] == "session.ended":
                    self._terminate(value["data"]["reason"])
                return
            request_id = value.get("id")
            if not isinstance(request_id, str) or request_id not in self._pending:
                raise ValueError()
            p = self._pending[request_id]
            if p.deadline <= time.monotonic():
                self._terminate("CLIENT_TIMEOUT")
                return
            if "error" in value:
                if not valid("failure", value):
                    raise ValueError()
                self._pending.pop(request_id)
                code = value["error"]["code"]
                p.future.set_exception(error(code, request_id, p.uncertain and code not in PRE_DISPATCH))
            else:
                if not valid("response", value):
                    raise ValueError()
                result = value["result"]
                if not (
                    valid("connectResult", result)
                    if p.method == "session.connect"
                    else RESULTS[p.method].is_valid(result)
                ):
                    raise ValueError()
                if p.method != "session.connect":
                    self._validate_scope_result(p.method, result)
                self._pending.pop(request_id)
                p.future.set_result(result)

    def _validate_scope_result(self, method: str, value: Any) -> None:
        if method == "session.info":
            if (
                value["id"] != self._session
                or value["target"] != self._target
                or value["expires"] != self._expires
                or set(value["capabilities"]) != set(self._caps)
                or len(value["capabilities"]) != len(self._caps)
                or value["quota"]["requestsRemaining"] > LIMITS["requests"]
                or value["quota"]["mutationsRemaining"] > LIMITS["mutations"]
            ):
                raise ValueError("Session scope mismatch")
        elif method == "session.capabilities":
            if set(value) != set(self._caps) or len(value) != len(self._caps):
                raise ValueError("Capability mismatch")
        elif method in ("tab.info", "page.info", "tab.listAuthorized"):
            rows = value if method == "tab.listAuthorized" else [value]
            if self._target is None or any(any(row[k] != v for k, v in self._target.items()) for row in rows):
                raise ValueError("Target scope mismatch")
        elif method == "page.url" and (self._target is None or value["url"] != self._target["origin"]):
            raise ValueError("Origin mismatch")

    def _start(self, method: str, params: dict[str, Any], timeout: float) -> Operation:
        request_id = uuid.uuid4().hex
        with self._lock:
            if self._closed:
                raise error(self._reason)
            if len(self._pending) >= MAX_PENDING or (
                method not in CONTROL and any(p.method not in CONTROL for p in self._pending.values())
            ):
                raise error("CLIENT_BUSY")
            if self._requests >= LIMITS["requests"]:
                raise error("RATE_LIMITED")
            msg = {"version": 1, "id": request_id, "method": method, "params": params}
            if method == "session.connect":
                if self._session or self._requests or not valid("connect", msg):
                    raise error("INVALID_REQUEST")
            else:
                if not self._session or not self._token:
                    raise error("AUTHENTICATION_REQUIRED")
                if self._expires <= time.time() * 1000:
                    self._terminate("SESSION_EXPIRED")
                    raise error("SESSION_EXPIRED")
                if method not in METHODS:
                    raise error("UNSUPPORTED_METHOD")
                msg.update(instance=self.instance, session=self._session, token=self._token)
                if not valid("request", msg) or not PARAMS[method].is_valid(params):
                    raise error("INVALID_REQUEST")
            try:
                payload = json.dumps(msg, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode(
                    "utf-8"
                )
            except (TypeError, ValueError, UnicodeError, RecursionError):
                raise error("INVALID_REQUEST") from None
            if len(payload) > LIMITS["frame"]:
                raise error("PAYLOAD_TOO_LARGE")
            p = _Pending(
                method,
                concurrent.futures.Future(),
                time.monotonic() + timeout,
                method in METHODS and METHODS[method]["kind"] != "read",
            )
            self._pending[request_id] = p
            self._requests += 1
        # Serialized bounded send; never queue an unbounded number of callers.
        try:
            with self._write_lock:
                if self.closed:
                    raise OSError()
                self._socket.sendall(payload + b"\n")
        except OSError:
            self._terminate("CONNECTION_CLOSED")
        return Operation(self, request_id, p)

    def authenticate(self, provider: Callable[[], str], label: str, capabilities: Sequence[str]) -> None:
        try:
            caps = list(capabilities)
            if (
                not caps
                or any(not isinstance(c, str) or c not in CAPABILITIES for c in caps)
                or len(set(caps)) != len(caps)
            ):
                raise error("INVALID_REQUEST")
            try:
                pair = provider()
            except Exception:
                raise error("AUTHENTICATION_FAILED") from None
            result = self._start(
                "session.connect",
                {"instance": self.instance, "pair": pair, "label": label, "capabilities": caps},
                65,
            ).result()
            del pair
            target = result["target"]
            try:
                origin = urlsplit(target["origin"])
            except ValueError:
                raise error("INVALID_RESPONSE") from None
            if (
                origin.scheme not in ("http", "https")
                or not origin.hostname
                or origin.username is not None
                or origin.password is not None
                or origin.path
                or origin.query
                or origin.fragment
            ):
                raise error("INVALID_RESPONSE")
            if (
                result["instance"] != self.instance
                or result["id"] != result["session"]
                or set(result["capabilities"]) != set(caps)
                or len(result["capabilities"]) != len(caps)
                or result["expires"] <= time.time() * 1000
                or result["expires"] > time.time() * 1000 + LIMITS["sessionMs"] + 1000
                or result["label"] != label
                or result["operation"] is not None
                or result["quota"]["requestsRemaining"] > LIMITS["requests"]
                or result["quota"]["mutationsRemaining"] > LIMITS["mutations"]
            ):
                raise error("INVALID_RESPONSE")
            with self._lock:
                if self._closed:
                    raise error(self._reason)
                self._session, self._token = result["session"], result["token"]
                self._caps, self._target, self._expires = tuple(caps), target, result["expires"]
            info = self.request("protocol.info")
            if info["version"] != 1 or info["instance"] != self.instance or info["limits"] != LIMITS:
                raise error("INCOMPATIBLE_BROWSER")
            if "metadata" in caps and self.request("browser.version")["version"] != PIN["browserVersion"]:
                raise error("INCOMPATIBLE_BROWSER")
        except BaseException:
            self.close()
            raise

    def start(self, method: str, params: dict[str, Any] | None = None) -> Operation:
        if method not in METHODS:
            raise error("UNSUPPORTED_METHOD")
        return self._start(method, {} if params is None else params, 125 if method == "workflow.run" else 40)

    def request(self, method: str, params: dict[str, Any] | None = None) -> Any:
        return self.start(method, params).result()

    def next_event(self, timeout: float = 5) -> dict[str, Any] | None:
        if not 0 <= timeout <= 60:
            raise error("INVALID_REQUEST")
        deadline = time.monotonic() + timeout
        while True:
            try:
                return self._events.get_nowait()
            except queue.Empty:
                if self.closed or time.monotonic() >= deadline:
                    return None
                try:
                    return self._events.get(timeout=min(0.1, max(0, deadline - time.monotonic())))
                except queue.Empty:
                    pass

    def close(self) -> None:
        if not self.closed and self._session:
            try:
                self._start("session.disconnect", {}, 2).result()
            except BowlError:
                pass
        self._terminate("CONNECTION_CLOSED")
        if threading.current_thread() is not self._reader:
            self._reader.join(timeout=2)
