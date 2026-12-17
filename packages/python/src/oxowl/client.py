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

from .contracts import CAPABILITIES, LIMITS, METHODS, PARAMS, PIN, RESULTS, valid
from .errors import OwlError, error

CONTROL = frozenset(("protocol.info", "session.info", "session.capabilities", "session.disconnect",
                     "request.cancel", "events.subscribe", "events.unsubscribe"))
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
        if (not stat.S_ISDIR(d.st_mode) or not stat.S_ISSOCK(s.st_mode)
                or d.st_uid != os.getuid() or s.st_uid != os.getuid()
                or stat.S_IMODE(d.st_mode) != 0o700 or stat.S_IMODE(s.st_mode) != 0o600
                or os.path.realpath(path) != path):
            raise ValueError()
        return d.st_dev, d.st_ino, s.st_dev, s.st_ino
    except (OSError, ValueError):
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
        self._socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self._socket.settimeout(5)
            self._socket.connect(path)
            if endpoint_identity(path) != identity:
                raise error("ENDPOINT_INVALID")
            self._socket.settimeout(0.2)
        except (OSError, OwlError):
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
        self._reader = threading.Thread(target=self._read, name="oxowl-receiver", daemon=True)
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
                        value = json.loads(buffer.decode("utf-8", "strict"), object_pairs_hook=_pairs,
                                           parse_constant=_constant)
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
            if "error" in value:
                if not valid("failure", value):
                    raise ValueError()
                self._pending.pop(request_id)
                p.future.set_exception(error(value["error"]["code"], request_id, p.uncertain))
            else:
                if not valid("response", value):
                    raise ValueError()
                result = value["result"]
                if not (valid("connectResult", result) if p.method == "session.connect"
                        else RESULTS[p.method].is_valid(result)):
                    raise ValueError()
                self._pending.pop(request_id)
                p.future.set_result(result)

    def _start(self, method: str, params: dict[str, Any], timeout: float) -> Operation:
        request_id = uuid.uuid4().hex
        with self._lock:
            if self._closed:
                raise error(self._reason)
            if len(self._pending) >= MAX_PENDING or (method not in CONTROL and
                    any(p.method not in CONTROL for p in self._pending.values())):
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
                payload = json.dumps(msg, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
            except (TypeError, ValueError, UnicodeError, RecursionError):
                raise error("INVALID_REQUEST") from None
            if len(payload) > LIMITS["frame"]:
                raise error("PAYLOAD_TOO_LARGE")
            p = _Pending(method, concurrent.futures.Future(), time.monotonic() + timeout,
                         method in METHODS and METHODS[method]["kind"] != "read")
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
        caps = list(capabilities)
        if not caps or len(set(caps)) != len(caps) or any(c not in CAPABILITIES for c in caps):
            raise error("INVALID_REQUEST")
        try:
            pair = provider()
            result = self._start("session.connect", {"instance": self.instance, "pair": pair,
                                  "label": label, "capabilities": caps}, 65).result()
            del pair
            target = result["target"]
            if (result["instance"] != self.instance or result["id"] != result["session"]
                    or set(result["capabilities"]) != set(caps) or len(result["capabilities"]) != len(caps)
                    or result["expires"] <= time.time() * 1000):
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
        return self._start(method, {} if params is None else params, 40)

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
                    return self._events.get(timeout=min(.1, max(0, deadline - time.monotonic())))
                except queue.Empty:
                    pass

    def close(self) -> None:
        if not self.closed and self._session:
            try:
                self._start("session.disconnect", {}, 2).result()
            except OwlError:
                pass
        self._terminate("CONNECTION_CLOSED")
        if threading.current_thread() is not self._reader:
            self._reader.join(timeout=2)
