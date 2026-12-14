"""Core vocabulary of anchor: what an agent can SEE and what it can DO.

Nothing in this file knows about CDP, browsers or operating systems.
Backends (browser/, desktop/) translate these types into real effects.

Coordinate rule: every x/y is in the pixel space of the most recent
screenshot. Each backend converts to its native space at the boundary.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Literal, TypeAlias

# ---------------------------------------------------------------- actions


@dataclass(frozen=True, slots=True, kw_only=True)
class Click:
    x: int
    y: int
    button: Literal["left", "right", "middle"] = "left"
    kind: Literal["click"] = "click"

    def __post_init__(self) -> None:
        if self.x < 0 or self.y < 0:
            raise ValueError(f"coordinates must be >= 0, got ({self.x}, {self.y})")


@dataclass(frozen=True, slots=True, kw_only=True)
class TypeText:
    text: str
    kind: Literal["type_text"] = "type_text"

    def __post_init__(self) -> None:
        if not self.text:
            raise ValueError("text must not be empty")


@dataclass(frozen=True, slots=True, kw_only=True)
class PressKey:
    """Keys pressed together, e.g. ("Control", "a"). Names follow DOM `KeyboardEvent.key`."""

    keys: tuple[str, ...]
    kind: Literal["press_key"] = "press_key"

    def __post_init__(self) -> None:
        if not self.keys:
            raise ValueError("keys must not be empty")


@dataclass(frozen=True, slots=True, kw_only=True)
class Scroll:
    x: int
    y: int
    dx: int = 0
    dy: int = 0
    kind: Literal["scroll"] = "scroll"

    def __post_init__(self) -> None:
        if self.dx == 0 and self.dy == 0:
            raise ValueError("scroll needs a non-zero dx or dy")


@dataclass(frozen=True, slots=True, kw_only=True)
class Navigate:
    url: str
    kind: Literal["navigate"] = "navigate"


@dataclass(frozen=True, slots=True, kw_only=True)
class Wait:
    seconds: float
    kind: Literal["wait"] = "wait"

    def __post_init__(self) -> None:
        if not 0 < self.seconds <= 60:
            raise ValueError("seconds must be in (0, 60]")


Action: TypeAlias = Click | TypeText | PressKey | Scroll | Navigate | Wait

# ------------------------------------------------------------ observation


@dataclass(frozen=True, slots=True, kw_only=True)
class Screenshot:
    png: bytes = field(repr=False)  # don't dump megabytes into logs
    width: int
    height: int


@dataclass(frozen=True, slots=True, kw_only=True)
class Observation:
    screenshot: Screenshot
    timestamp: float  # time.time() when captured
    url: str | None = None  # browser only
    title: str | None = None


# ----------------------------------------------------------------- result


class ErrorCode(StrEnum):
    INVALID_ACTION = "invalid_action"  # action makes no sense here (e.g. off-screen)
    UNSUPPORTED_ACTION = "unsupported_action"  # backend can't do this kind (Navigate on desktop)
    TIMEOUT = "timeout"
    BACKEND_ERROR = "backend_error"  # the backend answered with an error


@dataclass(frozen=True, slots=True, kw_only=True)
class ActionError:
    code: ErrorCode
    message: str
    retryable: bool = False


@dataclass(frozen=True, slots=True, kw_only=True)
class ActionResult:
    action: Action
    error: ActionError | None = None
    duration_ms: float = 0.0

    @property
    def ok(self) -> bool:
        return self.error is None