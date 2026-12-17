from typing import Literal, TypedDict

Capability = Literal["metadata", "discover", "extract", "interact", "navigate", "events"]
Direction = Literal["up", "down", "top", "bottom"]


class Target(TypedDict):
    tabId: int
    documentId: str
    origin: str


class PageInfo(Target):
    title: str


class Quota(TypedDict):
    requestsRemaining: int
    mutationsRemaining: int


class ActiveOperation(TypedDict):
    id: str
    method: str


class SessionInfo(TypedDict):
    id: str
    label: str
    target: Target
    capabilities: list[Capability]
    expires: int
    operation: ActiveOperation | None
    quota: Quota


class ElementInfo(TypedDict):
    ref: str
    tag: str
    role: str
    name: str
    visible: bool
    enabled: bool
    frame: Literal["main"]
    generation: int


class ActionResult(TypedDict):
    dispatched: Literal[True]
    verified: Literal["field-value", "selection", "checkbox-state"] | None


class NavigationResult(TypedDict):
    dispatched: Literal[True]
    authorizationEnds: Literal[True]
    verified: None


class WaitResult(TypedDict):
    matched: Literal[True]
    elapsedMs: int


class ElementWaitResult(WaitResult):
    condition: Literal["visible", "hidden", "exists", "enabled"]


class ScrollResult(TypedDict):
    before: float
    after: float
    max: float


class Link(TypedDict):
    text: str
    href: str


class Image(TypedDict):
    alt: str
    width: int
    height: int


Tables = list[list[list[str]]]
