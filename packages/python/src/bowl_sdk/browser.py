"""Idiomatic wrappers; no automatic discovery, renewal or action retry."""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable, Iterator, Sequence
from .client import Client, Operation, hidden_pair
from .errors import error
from .types import (
    DOMPage,
    DOMNode,
    DOMData,
    ActionResult,
    Capability,
    Direction,
    ElementInfo,
    ElementWaitResult,
    Image,
    Link,
    NavigationResult,
    PageInfo,
    ScrollResult,
    SessionInfo,
    Tables,
    WaitResult,
)


class Browser:
    def __init__(self, client: Client):
        self._client = client

    @classmethod
    def connect(
        cls,
        socket_path: str,
        instance: str,
        *,
        capabilities: Sequence[Capability] = ("metadata",),
        label: str = "Python SDK",
        credential_provider: Callable[[], str] | None = None,
    ) -> Browser:
        client = Client(socket_path, instance)
        client.authenticate(credential_provider or hidden_pair, label, capabilities)
        return cls(client)

    def __enter__(self) -> Browser:
        return self

    def __exit__(self, *_: object) -> None:
        self.disconnect()

    @property
    def closed(self) -> bool:
        return self._client.closed

    def request(self, method: str, params: dict[str, Any] | None = None) -> Any:
        return self._client.request(method, params)

    def start(self, method: str, params: dict[str, Any] | None = None) -> Operation:
        return self._client.start(method, params)

    def workflow_support(self) -> dict[str, int]:
        return self.request("workflow.support")

    def validate_workflow(self, workflow_id: str) -> dict[str, int]:
        if self.workflow_support()["version"] != 2:
            raise error("UNSUPPORTED_METHOD")
        return self.request("workflow.validate", {"workflowId": workflow_id})

    def run_workflow(self, workflow_id: str) -> Operation:
        self.validate_workflow(workflow_id)
        return self.start("workflow.run", {"workflowId": workflow_id})

    def workflow_status(self, operation: Operation) -> dict[str, Any]:
        return self.request("workflow.status", {"id": operation.id})

    def pause_workflow(self, operation: Operation) -> dict[str, Any]:
        return self.request("workflow.pause", {"id": operation.id})

    def resume_workflow(self, operation: Operation) -> dict[str, Any]:
        return self.request("workflow.resume", {"id": operation.id})

    def protocol_info(self) -> dict[str, Any]:
        return self.request("protocol.info")

    def session_info(self) -> SessionInfo:
        return self.request("session.info")

    def capabilities(self) -> list[Capability]:
        return self.request("session.capabilities")

    def version(self) -> str:
        return self.request("browser.version")["version"]

    def authorized_tabs(self) -> list[PageInfo]:
        return self.request("tab.listAuthorized")

    def authorized_tab(self) -> Page:
        return Page(self)

    def subscribe(self) -> None:
        self.request("events.subscribe")

    def unsubscribe(self) -> None:
        self.request("events.unsubscribe")

    def next_event(self, timeout: float = 5) -> dict[str, Any] | None:
        return self._client.next_event(timeout)

    def events(self, timeout: float = 5) -> Iterator[dict[str, Any]]:
        while (event := self.next_event(timeout)) is not None:
            yield event

    def disconnect(self) -> None:
        self._client.close()


@dataclass(frozen=True)
class Scan:
    elements: tuple[Element, ...]
    generation: int
    possibly_truncated: bool


class Page:
    def dom_support(self) -> dict[str, int]:
        return self._req("dom.support")

    def dom(
        self, op: str = "inspect", *, ref: str | None = None, query: str | None = None, offset: int = 0
    ) -> DOMPage:
        """Read one bounded page. Reuse references only within this document and pairing."""
        if op in ("style", "accessibility", "highlight"):
            if not ref or query is not None or offset:
                raise error("INVALID_REQUEST")
            return self._req("dom." + op, {"ref": ref})
        params: dict[str, Any] = {"op": op, "offset": offset}
        if ref is not None:
            params["ref"] = ref
        if query is not None:
            params["query"] = query
        return self._req("dom.read", params)

    def dom_data(self, ref: str, *, offset: int = 0) -> DOMData:
        """Preview visible data with both dom and extract grants. Check more and truncated."""
        return self._req("dom.data", {"ref": ref, "offset": offset})

    def dom_one(self, query: str) -> DOMNode:
        result = self.dom_find(query)
        if result["more"] or len(result["rows"]) > 1:
            raise error("AMBIGUOUS_ELEMENT")
        if not result["rows"]:
            raise error("ELEMENT_NOT_FOUND")
        return result["rows"][0]

    def dom_count(self, query: str) -> int | None:
        """Return None if the bounded snapshot cannot establish an exact count."""
        result = self.dom_find(query)
        return None if result["more"] else len(result["rows"])

    def dom_attributes(self, ref: str) -> dict[str, str]:
        rows = self.dom("inspect", ref=ref)["rows"]
        if not rows:
            raise error("ELEMENT_NOT_FOUND")
        row = rows[0]
        return {a["key"]: a["value"] for a in row["attributes"]}

    def dom_find(self, query: str, *, offset: int = 0) -> DOMPage:
        return self.dom("find", query=query, offset=offset)

    def __init__(self, browser: Browser):
        self._browser = browser

    def _req(self, method: str, params: dict[str, Any] | None = None) -> Any:
        return self._browser.request(method, params)

    def title(self) -> str:
        return self._req("page.title")["title"]

    def origin(self) -> str:
        return self._req("page.url")["url"]

    def info(self) -> PageInfo:
        return self._req("page.info")

    def tab_info(self) -> PageInfo:
        return self._req("tab.info")

    def scan(self, limit: int = 50) -> Scan:
        result = self._req("page.scan", {"limit": limit})
        return Scan(
            tuple(Element(self, e) for e in result["elements"]),
            result["generation"],
            result["possiblyTruncated"],
        )

    def elements(self, offset: int = 0, limit: int = 50) -> tuple[Element, ...]:
        return tuple(
            Element(self, e)
            for e in self._req("element.list", {"offset": offset, "limit": limit})["elements"]
        )

    def locator(
        self,
        name: str,
        role: str | None = None,
        *,
        partial: bool = False,
        ignore_case: bool = False,
        enabled: bool | None = None,
    ) -> Locator:
        return Locator(self, name, role, partial, ignore_case, enabled)

    def find_all(self, name: str, role: str | None = None) -> tuple[Element, ...]:
        params = {"name": name}
        if role is not None:
            params["role"] = role
        return tuple(Element(self, e) for e in self._req("element.find", params)["elements"])

    def find_one(self, name: str, role: str | None = None) -> Element:
        matches = self.find_all(name, role)
        if len(matches) != 1:
            raise error("AMBIGUOUS_ELEMENT" if matches else "ELEMENT_NOT_FOUND")
        return matches[0]

    def scroll(self, direction: Direction) -> ScrollResult:
        return self._req("page.scroll", {"direction": direction})

    def navigate(self, url: str) -> NavigationResult:
        return self._req("page.navigate", {"url": url})

    def reload(self) -> NavigationResult:
        return self._req("page.reload")

    def wait_for_text(self, text: str, timeout_ms: int = 3000) -> WaitResult:
        return self._req("wait.text", {"text": text, "timeoutMs": timeout_ms})

    def extract_text(self) -> str:
        return self._req("data.extractText")

    def extract_links(self) -> list[Link]:
        return self._req("data.extractLinks")

    def extract_images(self) -> list[Image]:
        return self._req("data.extractImages")

    def extract_tables(self) -> Tables:
        return self._req("data.extractTable")


class Element:
    def __init__(self, page: Page, info: ElementInfo):
        self._page = page
        self._info: ElementInfo = info.copy()

    @property
    def ref(self) -> str:
        return self._info["ref"]

    @property
    def name(self) -> str:
        return self._info["name"]

    @property
    def role(self) -> str:
        return self._info["role"]

    @property
    def generation(self) -> int:
        return self._info["generation"]

    @property
    def visible(self) -> bool:
        return self._info["visible"]

    @property
    def enabled(self) -> bool:
        return self._info["enabled"]

    @property
    def frame(self) -> str:
        return self._info["frame"]

    @property
    def tag(self) -> str:
        return self._info["tag"]

    def _req(self, method: str, **params: Any) -> Any:
        return self._page._req(method, {"ref": self.ref, **params})

    def info(self) -> ElementInfo:
        return self._req("element.info")

    def exists(self) -> bool:
        return self._req("element.exists")["exists"]

    def click(self) -> ActionResult:
        return self._req("element.click")

    def double_click(self) -> ActionResult:
        return self._req("element.doubleClick")

    def fill(self, value: str) -> ActionResult:
        return self._req("element.fill", value=value)

    def clear(self) -> ActionResult:
        return self._req("element.clear")

    def focus(self) -> str:
        return self._req("element.focus")

    def hover(self) -> ActionResult:
        return self._req("element.hover")

    def check(self) -> ActionResult | str:
        return self._req("element.check")

    def uncheck(self) -> ActionResult | str:
        return self._req("element.uncheck")

    def select(self, value: str) -> ActionResult:
        return self._req("element.select", value=value)

    def press(self, value: str) -> ActionResult:
        return self._req("element.press", value=value)

    def highlight(self) -> str:
        return self._req("element.highlight")

    def wait_visible(self, timeout_ms: int = 3000) -> ElementWaitResult:
        return self._req("wait.visible", timeoutMs=timeout_ms)

    def wait_hidden(self, timeout_ms: int = 3000) -> ElementWaitResult:
        return self._req("wait.hidden", timeoutMs=timeout_ms)

    def wait_exists(self, timeout_ms: int = 3000) -> ElementWaitResult:
        return self._req("wait.exists", timeoutMs=timeout_ms)

    def wait_enabled(self, timeout_ms: int = 3000) -> ElementWaitResult:
        return self._req("wait.enabled", timeoutMs=timeout_ms)


@dataclass(frozen=True)
class Locator:
    """A live query over the next complete, authorized scan."""

    page: Page
    name: str
    role: str | None = None
    partial: bool = False
    ignore_case: bool = False
    enabled: bool | None = None

    def preview(self) -> tuple[Element, ...]:
        if not isinstance(self.name, str) or not 1 <= len(self.name) <= 200:
            raise error("INVALID_REQUEST")
        scan = self.page.scan(100)
        if scan.possibly_truncated:
            raise error("RATE_LIMITED")

        def matches(item: Element) -> bool:
            if self.role is not None and self.role != item.role:
                return False
            if self.enabled is not None and item.enabled != self.enabled:
                return False
            name, query = item.name, self.name
            if self.ignore_case:
                name, query = name.lower(), query.lower()
            return query in name if self.partial else query == name

        return tuple(item for item in scan.elements if matches(item))

    def count(self) -> int:
        return len(self.preview())

    def one(self, index: int | None = None) -> Element:
        rows = self.preview()
        if index is None and len(rows) > 1:
            raise error("AMBIGUOUS_ELEMENT")
        if index is None:
            index = 0
        if type(index) is not int or not 0 <= index < len(rows):
            raise error("ELEMENT_NOT_FOUND")
        return rows[index]
