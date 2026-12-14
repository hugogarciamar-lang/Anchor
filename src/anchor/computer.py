"""The one interface every backend implements."""

from __future__ import annotations

from typing import Protocol

from anchor.types import Action, ActionResult, Observation


class ComputerError(Exception):
    """The computer itself is unusable (connection lost, process died).

    NOT for an action that failed: that is an ActionResult with an error.
    """


class Computer(Protocol):
    async def observe(self) -> Observation:
        """Capture the current state. Raises ComputerError if the computer is gone."""
        ...

    async def act(self, action: Action) -> ActionResult:
        """Perform one action. Expected failures come back as data, never as exceptions."""
        ...

    async def close(self) -> None: ...