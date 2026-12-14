import asyncio
import dataclasses
import time

import pytest

from anchor import (
    Action, ActionError, ActionResult, Click, Computer, ErrorCode,
    Navigate, Observation, Screenshot, Scroll, Wait,
)


def test_actions_are_immutable() -> None:
    c = Click(x=10, y=20)
    with pytest.raises(dataclasses.FrozenInstanceError):
        c.x = 99  # type: ignore[misc]


def test_invalid_actions_cannot_be_built() -> None:
    with pytest.raises(ValueError):
        Click(x=-1, y=5)
    with pytest.raises(ValueError):
        Scroll(x=0, y=0)  # no movement
    with pytest.raises(ValueError):
        Wait(seconds=0)


def test_kind_survives_serialization() -> None:
    d = dataclasses.asdict(Click(x=1, y=2))
    assert d == {"x": 1, "y": 2, "button": "left", "kind": "click"}


def test_ok_is_derived_from_error() -> None:
    a = Navigate(url="https://example.com")
    assert ActionResult(action=a).ok
    bad = ActionResult(action=a, error=ActionError(code=ErrorCode.TIMEOUT, message="slow"))
    assert not bad.ok


class FakeComputer:
    """Satisfies the Computer Protocol without inheriting from it."""

    def __init__(self) -> None:
        self.log: list[Action] = []

    async def observe(self) -> Observation:
        shot = Screenshot(png=b"\x89PNG fake", width=800, height=600)
        return Observation(screenshot=shot, timestamp=time.time())

    async def act(self, action: Action) -> ActionResult:
        self.log.append(action)
        if isinstance(action, Navigate):
            err = ActionError(code=ErrorCode.UNSUPPORTED_ACTION, message="fake has no URL bar")
            return ActionResult(action=action, error=err)
        return ActionResult(action=action)

    async def close(self) -> None:
        pass


def test_fake_computer_round_trip() -> None:
    async def run(computer: Computer) -> list[bool]:  # typed against the Protocol
        obs = await computer.observe()
        assert obs.screenshot.width == 800
        r1 = await computer.act(Click(x=5, y=5))
        r2 = await computer.act(Navigate(url="https://x.com"))
        await computer.close()
        return [r1.ok, r2.ok]

    assert asyncio.run(run(FakeComputer())) == [True, False]