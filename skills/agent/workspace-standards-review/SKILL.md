---
name: workspace-standards-review
description: Review a diff against repository conventions and verify regression coverage. Use for pre-push semantic review or to derive testable invariants from a recurring defect.
---

# Review Repository Standards

Read the diff and enough surrounding context to verify impact. Prefer one substantiated blocker over a list of speculative issues.

For code-facing reviews — lifecycle, concurrency, invariants, disposal, and other implementation semantics — also load [the code review checklist](references/code-review-checklist.md).

## Determine the applicable rules

Start with the requested change, the repository's own instructions and checks, and the nearest package conventions. In a local review include untracked inputs and distinguish staged from working changes. For a PR verify the comparison base and head. Treat optional companion skills as aids. A missing companion or an unused convention is not a violation.

1. Check changed behavior, tests, failure paths and public interfaces. Require evidence appropriate to the change. Report missing validation separately from a confirmed defect.
2. Review changed prose against its factual source. Preserve permissions, preconditions, consequences and exceptions. Use `prose-standard` if installed.
3. For project-local skills follow the host's layout, required metadata and trigger rules. A local skill directory does not require a public catalog. Skip packaging checks for ordinary application changes.
   - For a skill source that publishes a pack, also check unique install names, required registration in its manifests, invocation policy, references and actual discovery. Flag duplicate names and missing required entries.
4. Check bilingual pairing, Agent Notes and document budgets only when the host has adopted them and the change falls within scope. Follow its own lifecycle and commands. Never create missing conventions during review.

For changed portable skills scan platform names, dependencies and absolute paths with `rg -n 'C:\\|C:/|Users/|Users\\|\.agents|\.codex|OpenAI|Codex|Claude|Cursor|openai\.yaml|agents/openai|must use|must install|requires? .*skill|depends? on .*skill' <changed-skill-directory>`. Explain legitimate adapters and examples. Flag unsupported mandatory dependencies and private paths.

## Manual checks

- **Intent and contract:** trace both sides of every changed rule or workflow; confirm the change matches the PR description and any Agent Note.
- **Trigger quality:** check behavior-based descriptions against the host's discovery rules. Treat companion writing guidance as a default where the host leaves a choice open.
- **One home per fact:** no rule restated in a second location without a link to its owner; no reasoning transcript, change narration, or duplicated rationale.
- **Scope and necessity:** challenge speculative generality and unrelated edits; each change maps to a current consumer or a recorded decision.
- **Scripts:** deterministic helpers handle failures loudly and state non-obvious contracts; generated files are not hand-edited.
- **Test/validation strength:** assertions fail on the intended regression rather than restating the implementation.

## Reporting findings

State the defect, location, impact, and evidence. Separate blockers from suggestions and omit issues a green check already enforces. When receiving review, verify each claim and fix or rebut it on technical grounds without performative agreement. When the review surfaces dead, duplicated, speculative, or over-built surface, report the evidence and expected savings. Use `find-simplifications` when available. Write proposals only within the requested scope.
