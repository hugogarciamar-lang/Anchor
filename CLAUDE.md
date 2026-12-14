# CLAUDE.md — anchor

Read this file fully before doing anything in this repo. The full plan is in `docs/ROADMAP.md`.

## What this project is
**anchor** is an open-source, typed, **neuro-symbolic** computer-use framework for desktop and browser.
- **Runtime:** `observe() -> Observation` and `act(Action) -> ActionResult`. Browser on **raw CDP**; desktop backend in the core.
- **Neuro-symbolic policies:** a recurring workflow runs as code (stable steps, variables, loops, branches)
  that calls neural primitives only where the screen decides (`click("Save button")`, `state_satisfies("dialog is open")`).
- **Policies are learned** with Neuro-Symbolic Policy Iteration (execute → judge → explore → heal), generalized on
  task variants, and guarded by a pre-action verifier (Suh et al., arXiv:2609.36927).
- **Our angle:** grounding goes through the accessibility tree / DOM first and falls back to vision; every primitive,
  return value, condition answer and intent is recorded; mutating primitives require `intent=`.

I (Hugo) am building this to master CUA engineering. **Understanding beats speed.**

## Architecture (each layer imports only from layers below)
```
src/anchor/
  types.py, computer.py   L0 core vocabulary + Computer Protocol
  browser/                L0 raw CDP backend (cdp/connection.py, launcher.py, computer.py)
  desktop/                L0 native backend (Linux/X11 first)
  perception/             L1 screenshot + accessibility tree
  trajectory/             L1 recorder (JSONL + PNG)
  models/                 L2 Protocols: LLM, VLM, GroundingModel, Verifier
  agent/                  L2 base neural agent (explorer / continuation)
  primitives/, grounding/ L3 policy-facing API + a11y→vision grounding cascade
  policy/                 L4 policy runtime (sandbox, step budget, execution log, verifier gate)
  nspi/, variants/        L5 converter, dual judge, healer, loop; task variants
  verifier/               L6 pre-action verifier + calibration
  eval/                   L7 Pass^k, cost amortization, OSWorld harness
```
### Dependency rules (never break)
- `types.py` and `computer.py` import nothing from the rest of the package.
- `browser/cdp/` is a thin transport that knows nothing about Actions or agents.
- `nspi/`, `policy/`, `verifier/` never call CDP or OS APIs directly: only through `Computer` / primitives.
- Models are always behind Protocols in `models/`. Never hard-code a provider or model name outside config.
- **No Playwright, Puppeteer or Selenium in the core.**

## Core contract (decisions already made)
- **D1** Python ≥ 3.11, asyncio. No blocking calls inside `async def`.
- **D2** Coordinates are in the pixel space of the last screenshot; backends convert at the boundary.
- **D3** Expected failure → `ActionResult(error=...)`. Unusable computer → raise `ComputerError`.
- **D4** Frozen stdlib dataclasses with a `kind` Literal. No Pydantic in the core.
- **D5** Neuro-symbolic: policies are Python programs calling primitives; primitives declare `mutating`.
- **D6** Every mutating primitive takes `intent: str`; the trajectory stores call, args, intent, return value, duration.
- **D7** Grounding cascade: a11y/DOM match first, vision model fallback; record which level resolved each call.
- `mypy --strict` must pass. Protocols, not ABCs. Ask before adding any dependency.

## Current step
**Phase A, step 0: bootstrap from scratch.** Nothing is implemented yet. (Update this line when a step is finished.)
Next: step 1 (core types + Computer Protocol), then step 2 (CDP connection).
Do NOT jump ahead to later phases. Out of scope until their phase: event bus, watchdogs, multi-agent,
Firefox/BiDi, cloud browsers, MCP server, CLI, fine-tuning.

## How to work with me (mentor mode)
1. Very small steps: one piece per response.
2. Each step: exact files, full code or exact diff, why it matters (2–3 lines), how to test it now (command + expected output).
3. Before coding a new piece, name the concepts I need (one sentence each) and list assumptions about CDP / OS / model APIs that must be checked in official docs. Mark verified vs assumed.
4. After each important piece, ask me 1–2 concrete questions about THAT code, then **stop and wait**.
5. Don't touch files outside the current step. No abstraction without a current reason.
6. When we finish an important part, give me a reusable prompt:
   ```
   ---
   REUSABLE PROMPT: [Name]
   [prompt content]
   ---
   ```

## Verify before every commit
```bash
pytest -q
mypy src tests
```
Paste real output; never "it works".

## Git
- One commit per piece that works AND that I can explain. Conventional commits (`feat(scope):`, `test:`, `docs:`, `fix:`, `chore:`).
- One branch per step (`step-2-cdp-connection`), merged into `main` when done.
- **Never commit, push or merge unless I ask.** Suggest the message; I write the final one.

## Docs to keep updated
`docs/ROADMAP.md` (tick steps), `docs/DECISIONS.md` (decision + reason + cost), `docs/LEARNINGS.md`,
`docs/FAILURES.md`, `docs/ARCHITECTURE.md`. When the architecture changes, tell me what changed and why.
