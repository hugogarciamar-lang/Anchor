# anchor — Architecture

Copied from `docs/ROADMAP.md` (layer diagram) and `CLAUDE.md` (dependency rules). Update both sources first.

## Layers (bottom → top)
```
src/anchor/
  types.py, computer.py         L0  core vocabulary + Computer Protocol
  browser/  (cdp/, launcher)    L0  raw-CDP backend
  desktop/                      L0  native backend (Linux X11 first: OSWorld is Ubuntu)
  perception/                   L1  screenshot + accessibility tree → Observation
  trajectory/                   L1  recorder: JSONL steps + PNG files
  models/                       L2  model Protocols: LLM, VLM, GroundingModel, Verifier
  agent/                        L2  base neural agent (explorer / continuation agent)
  primitives/                   L3  policy-facing API
                                    neural:   click(desc), type(desc,…), scroll, drag, state_satisfies(cond)
                                    symbolic: hotkey, open, exec_bash, exec_python, wait
                                    control:  done, answer, fail
                                    each primitive declares mutating=True/False
  grounding/                    L3  cascade: a11y/DOM match → vision model fallback
  policy/                       L4  policy runtime: runs a policy program, step budget,
                                    execution log, gates mutating primitives through the verifier
  nspi/                         L5  converter, dual judge, continuation, summarizer, healer, loop
  variants/                     L5  parameter + initial-state variants, validator
  verifier/                     L6  pre-action verifier (p_no threshold), calibration, escalation
  eval/                         L7  Pass^k estimator, cost amortization, OSWorld harness
```

## Dependency rule
**Each layer imports only from layers below it. `nspi/` never touches CDP.**

From `CLAUDE.md` (never break):
- `types.py` and `computer.py` import nothing from the rest of the package.
- `browser/cdp/` is a thin transport that knows nothing about Actions or agents.
- `nspi/`, `policy/`, `verifier/` never call CDP or OS APIs directly: only through `Computer` / primitives.
- Models are always behind Protocols in `models/`. Never hard-code a provider or model name outside config.
- No Playwright, Puppeteer or Selenium in the core.
