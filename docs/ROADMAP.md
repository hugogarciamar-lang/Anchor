# anchor — Roadmap: a neuro-symbolic computer-use framework

## The idea in one paragraph
Most computer-use agents re-plan every step of every run. That is expensive and unreliable for
**recurring workflows** (same procedure, new inputs, different starting states).
anchor learns a **neuro-symbolic policy** for each workflow:
- **code** fixes what is stable across runs (ordering, variables, loops, branches)
- **neural primitives** decide what depends on the screen (finding an element, checking a state).

The policy is learned once from an agent trajectory with **Neuro-Symbolic Policy Iteration (NSPI)**
(execute → judge → explore → heal), generalized on task variants, and guarded at run time by a
**pre-action verifier**.
Source: Suh et al., "Neuro-Symbolic Computer Use: Learning Reusable Policies for Reliable and
Efficient Execution", arXiv:2609.36927 (Simular, Sep 2026).

## What anchor adds (our angle)
1. **Own runtime, both worlds.** Raw CDP for the browser + a native desktop backend, behind one
   `Computer` Protocol. (The paper uses Simulang, a closed-loop scripting language from Simular.)
2. **Typed grounding cascade.** `click("Submit button")` first resolves through the accessibility
   tree / DOM (cheap, exact), and only falls back to a vision grounding model. Every neural call we
   avoid makes the policy cheaper and more deterministic.
3. **Observability by design.** The paper's step-level judge missed 6 of 16 failures because script
   output and condition-check answers were never logged (paper §B.3). anchor records **every
   primitive call, its return value, every `state_satisfies` answer and the intent comment** from
   day 1.
4. **Intent is required, not injected.** The paper had to add intent comments afterwards because
   99.9% of primitives had none (§B.4). In anchor, every state-mutating primitive takes an `intent=`
   argument, so the verifier always has a reason to judge.

## Architecture (layers, bottom → top)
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
**Dependency rule:** each layer imports only from layers below it. `nspi/` never touches CDP.

## Phases
Each step = one branch, small commits, tests + mypy green, understanding questions answered.

### Phase A — Runtime (L0–L1)  ← we are here
0. Bootstrap from scratch: git repo, pyproject, venv, package skeleton (folders only), docs  ← current
1. Core types + `Computer` Protocol
2. CDP connection: websocket, id→future, event routing, timeouts
3. Chrome launcher + attach to a page target
4. `BrowserComputer`: observe (screenshot, url, title) + act
5. Trajectory recorder (records return values from the start)
6. Accessibility perception: CDP `Accessibility` domain → typed tree in `Observation`
7. Desktop backend (Linux/X11): screenshot, input, a11y (AT-SPI), shell + file ops

### Phase B — Neural layer (L2)
8. Model Protocols (`LLM`, `VLM`, `GroundingModel`) + one API-backed implementation
9. Base agent loop (screenshot + a11y → action): this is the explorer that makes seed trajectories
10. Grounding cascade: a11y/DOM match → vision grounding fallback; measure the hit rate of each level

### Phase C — Symbolic policies (L3–L4)
11. Primitives API with `mutating` flag and required `intent=`
12. Policy runtime: run a Python policy in a sandboxed process, step budget, execution log
13. **Write one policy by hand** for a real task (learn exactly what the converter must produce)
14. Converter: trajectory → initial policy (pixels → element descriptions, constants → parameters)

### Phase D — NSPI loop (L5)
15. Task-completion judge: VLM agent with read-only probes (shell/file/SQL deny-list), can abstain
16. Step-level judge: blind observer per transition (no task, no intent) + localizer (first bad step, failure mode)
17. Continuation agent + summarizer + healer (rewrites the whole policy)
18. Loop: N iterations × K rollouts from fresh resets, stop at first failure, Pass^k estimator

### Phase E — Generalization + deployment (L5–L6)
19. Variant generator (parameter + initial-state) + deterministic validator; refine on variants, hold out the original
20. Pre-action verifier: yes/no with top-20 logprobs → p_no ≥ θ blocks; shadow-mode calibration of θ under a wrong-block budget
21. Escalation on block: hand off to agent / queue for healing / halt and alert a human

### Phase F — Evaluation + research
22. OSWorld subset harness: Pass^1..3, cost and latency per run, break-even n* = C_π / (c_μ − c_π)
23. Ablations: cascade vs vision-only grounding; with vs without logged return values in the judge
24. Only now: fine-tune a small model (verifier or grounding) on data the system produced

## Model plan (pluggable, never hard-coded)
| Role | Needs | Start with |
|---|---|---|
| Explorer / continuation agent | strong planning | frontier API model |
| Converter / healer | strong coding | frontier API model |
| Grounding | pixel precision | open model, permissive license (Holo2-4B/8B or Holo3-35B-A3B, Apache 2.0) |
| `state_satisfies`, observer | fast + cheap VLM | small API VLM |
| Judges | careful reasoning | mid-size API model, temperature 0 |
| Pre-action verifier | **token logprobs** | open-weights model served locally (vLLM) |

Licensing: Holo4 weights are CC BY-NC 4.0 → fine for research/benchmarks, not as the default of a
library people will use commercially.

## Known weak points of NSPI (= research opportunities)
- Long workflows: trajectory → 970-line script loses information (OSWorld-V2). → modular/hierarchical policies.
- Judges are conservative (accept only 11–40% of reliable policies) → construction cost. → better-calibrated judges.
- Late clicks make the policy "fall one step behind"; the localizer blames the later symptom.
- Neither judge recognizes infeasible tasks.

## Out of scope until its phase
Event bus, watchdogs, multi-agent, Firefox/BiDi, cloud browsers, MCP server, CLI, fine-tuning.
