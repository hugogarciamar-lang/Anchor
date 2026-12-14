# anchor — Decisions

Each entry: **decision** / **reason** / **cost**. D1–D7 come from `CLAUDE.md` ("Core contract").

## D1 — Python ≥ 3.11, asyncio
- **Decision:** Python ≥ 3.11 with asyncio; no blocking calls inside `async def`.
- **Reason:** CDP is a websocket protocol of commands, responses and events that arrive concurrently; asyncio models that directly.
- **Cost:** Every caller must be async-aware; one blocking call stalls the whole event loop.

## D2 — Coordinates in screenshot pixel space
- **Decision:** Coordinates are in the pixel space of the last screenshot; backends convert at the boundary.
- **Reason:** The model sees the screenshot, so its coordinates must mean exactly what it saw.
- **Cost:** Each backend must handle scaling (device pixel ratio, window offsets) itself, and stale screenshots give stale coordinates.

## D3 — Expected failure vs. unusable computer
- **Decision:** Expected failure → `ActionResult(error=...)`. Unusable computer → raise `ComputerError`.
- **Reason:** An agent or policy can react to an expected failure; a dead browser or display cannot be recovered by the caller's logic.
- **Cost:** Every backend must classify each failure correctly, and callers must check `error` on every result.

## D4 — Frozen stdlib dataclasses with a `kind` Literal
- **Decision:** Core types are frozen stdlib dataclasses with a `kind` Literal. No Pydantic in the core.
- **Reason:** Immutable, zero-dependency, fully checked by `mypy --strict`, and `kind` survives serialization into trajectories.
- **Cost:** Validation and (de)serialization are hand-written.

## D5 — Neuro-symbolic policies
- **Decision:** Policies are Python programs calling primitives; primitives declare `mutating`.
- **Reason:** Code fixes what is stable across runs; neural primitives decide only what depends on the screen. `mutating` tells the verifier which calls to gate.
- **Cost:** Policies need a sandboxed runtime, and each primitive must be classified correctly.

## D6 — Intent is required; everything is recorded
- **Decision:** Every mutating primitive takes `intent: str`; the trajectory stores call, args, intent, return value, duration.
- **Reason:** The paper's judges missed failures because return values and condition answers were not logged, and intent had to be added afterwards (§B.3, §B.4).
- **Cost:** More verbose policies and larger trajectories.

## D7 — Grounding cascade
- **Decision:** A11y/DOM match first, vision model fallback; record which level resolved each call.
- **Reason:** A11y/DOM matches are cheap and exact; every avoided neural call makes the policy cheaper and more deterministic.
- **Cost:** Two grounding paths to build and keep consistent; the a11y tree can be incomplete or wrong.
