# Bounded TLA+ Model Checking for Implicit State Machines

Disclosed reference for Step 4 of [`SKILL.md`](../SKILL.md). Use this procedure for every flow selected for formal verification.

## 1. Select and Bound the Model

- Scope one cohesive state machine or cross-boundary handoff per spec (for example, player lifecycle, client prediction and server authority reconciliation, async lock/teardown, or match settlement and persistence).
- Keep every state domain finite and small (`2–3` concurrent requests, generations, or retries; bounded message/timer queues) so exhaustive exploration finishes in seconds while preserving the real interleavings: out-of-order or duplicated replies, mid-transition teardown/disconnect, stale timers, and re-entry.
- Derive variables directly from the implicit state carriers recorded in the Step 3 table (flags, nullable handles, generation counters, pending queues, authority phase).

## 2. Author `<flow>.tla` and `<flow>.cfg`

Place model files alongside the audit report or in the task's scratch directory unless the repository designates a formal-specs folder.

- Annotate every TLA+ action with the audited `path:line` anchor so every trace step maps directly to source code.
- Define and configure:
    - `TypeOK`: exact domain of every variable.
    - **Safety invariants**: forbidden flag combinations, duplicate application, orphaned resources/handles, stale-generation mutation, or client/server authority divergence.
    - **Deadlock and terminal checks**: verify whether non-terminal states can get permanently stuck (or disable default deadlock checking only on explicit terminal states while asserting an invariant that stuck non-terminal states are unreachable).
    - **Liveness** (when eventual completion or cleanup matters): declare weak fairness (`WF_vars(...)`) on progress actions and check `<>` properties.

## 3. Execute Exhaustive Checking

Only executed model-checker output counts as verification evidence; an unexecuted `.tla` file is a specification draft.

1. **Detect a TLA+ checker in the runtime environment** (`java` + `tla2tools.jar`, `tlc`, or `apalache-mc`).
2. **When a TLA+ checker is present**, run it on `<flow>.tla` and `<flow>.cfg` and capture the exact command, distinct states explored, maximum depth, invariants checked, and pass or shortest counterexample trace.
3. **Without a TLA+ runtime**, record the gap and keep the specification accurate. For finite safety checks, use the [Python explorer](#finite-safety-model) or an equivalent breadth-first search in the project's language. Preserve variables, bounds, actions, `TypeOK`, safety invariants and stuck-state checks. Record the script path, distinct state count, depth and shortest counterexample.
4. **Without code execution**, trace representative event orders manually against the source and provide the model or test cases for replay. Label model checking and temporal properties unverified.

## 4. Validate Every Counterexample Against Source

Walk each shortest counterexample step-by-step through its `path:line` anchors:

- **Under-constrained model (spurious trace)**: source already enforces a guard, ordering, or cleanup step omitted by the model. Add the verified guard with its `path:line` anchor to the spec (and BFS explorer if used) and rerun until the invariant holds or a reachable defect surfaces.
- **Confirmed logic defect**: every step of the trace is reachable in the audited revision. Record the minimal trigger sequence in the Step 3 table (`Evidence: Model counterexample + Source: path:line`) and promote it to Step 5.

## 5. Close the Loop After a Fix

When a confirmed defect is authorized for implementation in Step 5:

1. Reproduce the counterexample sequence in an automated test before modifying production code.
2. Apply the minimal fix in the existing state owner while preserving authority, persistence, and public contracts.
3. Update the changed action in `<flow>.tla` (and the BFS explorer if used) with the updated `path:line` anchor, rerun the exhaustive check to confirm zero violations of the target invariants, and rerun the automated test suite.


## Finite safety model

Import [`check`](../scripts/check.py) in a local model. Pass an immutable initial state, a function yielding `(event, next_state)` pairs for every enabled action, and a predicate that must hold after every prefix. Include owner generations, pending work and terminal flags in state identity. Supply a positive integer `limit` to bound the number of distinct states including the initial state.

Report `(status, discovered_count, events, max_depth)`. The count includes queued states. Depth counts transitions to the deepest state checked against the predicate, starting at zero. A violation returns a shortest event trace to replay from the initial state. Otherwise, a skipped new state yields `incomplete` and a fully checked graph yields `bounded-safe`. Model deadlock explicitly in the predicate and use TLC for temporal properties.
