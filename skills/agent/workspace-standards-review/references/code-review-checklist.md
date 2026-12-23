# Code-facing review checklist

For PRs, compare the verified base and exact head. For local work, inspect the selected change and its callers. Re-establish scope after retargeting. Apply only requirements owned by the repository.

## Sources of truth

- The repository's standing orders and package rules, when present.
- The repository's defensive-patterns doc, when present: subprocess, callback, async-state, and disposal bug classes.
- The repository's documentation standard: placement and prose discipline.
- The repository's prose standard: required coverage and editorial judgment for comments, docs, prompts, and visible strings.
- The repository's testing doc and quality-gates record, when present: required test tiers and gates.
- The repository's decision records: design rationale. Treat disagreement with a recorded decision as a design discussion, not an automatic veto.
- For bilingual changes, the repository's translation rules and terminology.

## Review evidence

Check that changed behavior, documentation and tests agree. Verify registration cleanup where applicable. Exercise state invariants at the point where consumers can observe them. Separate missing evidence from failing behavior. Apply package-specific reporting, lifecycle and translation requirements only where adopted.

## Manual checks

- **Intent and interface contracts:** trace both sides of every changed interface. Confirm the implementation matches the PR and any decision record, including errors, cancellation, ownership, and disposal.
- **Lifecycle and concurrency:** for async setup, callbacks, processes, or teardown, apply the repository's defensive-patterns doc, when present. Check races before publication, cancellation during awaits, independent error reporting, callback containment, ownership before reentry, complete detach cleanup, and quiescent disposal.
- **Capability and consumer fit:** trace every current consumer, then flag consumer-specific behavior leaking into the interface under the repository's package rules, when present. Flag the inverse too: a new public method on a generic service (registry, session, agent) whose only caller is one internal consumer is an unnecessary API expansion — consider a narrower interface and verify how consumers obtain it.
- **Scope, ownership, and necessity:** identify the required behavior behind each distinction, field, adapter, state machine, option, defensive copy, and compatibility path. Requirements, checks, and notes introduced by the change are design choices to assess, not independent evidence of necessity. Compare existing fields and their consumers; distinguish deleting a concept from moving its declaration. Trace the current contract, production consumer, and owning plugin or service.
- **Configuration and public choices:** trace authoritative reads and precedence before accepting another pass-through; a forwarded value may be shadowed before use. Ask what current-consumer evidence or prior art supports each default, public operation set, format, or imported external concept. Require an explicit choice or deferral when that evidence is absent.
- **Model perspective:** inspect the exact prompts, tool schemas, results, and diagnostics the model receives across affected modes. Flag concepts outside the model's task, then verify stable text verbatim and dynamic behavior through snapshots or end-to-end coverage.
- **Enforcement:** follow every denial path to the operation that executes it; exercise direct and alternate callers that can bypass schemas, prompts, facades, wrappers, or listener ordering.
- **Borrowed and derived state:** determine whether each retained value is borrowed or owned under the package contract, then trace notifications and every cache, prompt, UI echo, replay, and query view to the documented success point and authoritative source.
- **Bounds cover the final operation:** locate the owner of the complete emitted or retained result, including wrappers and metadata. Probe tiny and exact limits, oversized single chunks, and multibyte text for byte limits.
- **Real entry path:** tests exercise the shipped entry points (CLI, worker, bridge, or subprocess) where relevant. A hand-mounted plugin does not catch invalid entry-point exports; where the host uses a function-plugin contract, the plugin must named-export its namespace and have no default export.
- **Test strength:** assertions fail on the intended regression and verify external state, logs, events, or disposal rather than restating the implementation or trusting an agent's report. Coverage is necessary but not evidence that the scenario is correct.
- **Test reliability:** inspect real worker and job topology, resource allocation, global-state restoration, readiness signals, timeout budgets, and quiescent teardown for resource-owning, asynchronous, platform-sensitive, or flaky tests.
- **Invariant lifecycle and negative controls:** verify candidate observations are rejected before publication where possible, session-backed checks reconstruct durable history after late loading or hot reload, and a deliberately invalid case fails through the real runner for the intended rule.
- **Implemented decision records match shipped reality:** when a PR implements a proposed decision record, move and rewrite it as present-tense shipped state in the same diff, then verify paths, names, and mechanisms against the implementation.
- **Transcript changes:** editor-visible or model-visible changes update snapshots or explain why no snapshot applies. Review expected-output diffs as behavior changes, not formatting noise.
- **Bilingual changes:** compare meaning and terminology on both sides against the repository's translation rules and terminology; a green pairing hash does not prove translation quality.

## Reporting findings

State the defect, location, impact, and evidence. Place a localized defect inline on the tightest relevant diff range; use a PR-level comment for cross-cutting architecture, scope, or review-wide synthesis. Separate blockers from suggestions and omit issues already enforced by a green gate. Use the existing review thread for replies. When receiving review, verify each claim and fix or rebut it on technical grounds without performative agreement.


## From failure to property

For a recurring defect, reproduce the smallest failing example at the public boundary. Derive the invariant and exceptions from callers and requirements independently of the implementation. Vary the dimensions that can expose the same bug, especially limits, order and duplicate events. Shrink failing inputs, retain seeds or traces, and verify the old implementation fails for the intended reason and the fix passes alongside a valid control. Keep a focused example for one-off failures.

For competing callbacks or durable side effects, use `audit-implicit-state-machines` when available or enumerate relevant transitions and replay stale events directly. State what was bounded or untested. Claim a proof only with an explicit model, assumptions and checked proof.
