---
name: clean-agent-instructions
description: Use on explicit request to simplify prompts, agent rules or active task guidance by removing obsolete advice and distracting warnings while preserving permissions, exceptions and failure behavior.
disable-model-invocation: true
---

# Clean agent instructions

Identify the text the agent receives and the decision it governs. Work on the requested prompt, rules file, skill, or current design or process guidance. For explicitly selected task or session files, separate live instructions from the record of past work. Leave code, commit messages, decision history, postmortems and human-facing copy outside the cleanup.

## Identify the operative rule

Read the surrounding instructions and check the owning implementation, policy or test. Record who may or must act, with whose approval, under which conditions, in what order and with what consequences. Distinguish requirements from recommendations and examples. Flag conflicting authorities or unverified claims for resolution before changing them.

| Pattern | Decision | Example |
|---|---|---|
| Negative wording | State the permitted action when it captures the full constraint. Keep an explicit prohibition when a positive rewrite would allow extra behavior. | “Avoid long comments” can become “Explain the invariant in one sentence” when that is the actual rule. Keep “Never upload without approval.” |
| Statements of absence | Ask what the agent would incorrectly assume if the sentence disappeared. Keep a missing capability and the documented consequence when they affect a choice. | “This runner has no database. Run the file-backed suite.” Keep the limitation even when no fallback is documented. |
| Obsolete advice or document history | Verify the current rule before removing superseded instructions. Preserve active migrations, supported versions and exceptions. | “We used to recommend A” adds nothing to “Use B for new work.” Keep “Existing A jobs may continue until migration.” |
| Speculative warnings | Remove an imagined objection. State the correct behavior and any real failure that explains it. | “You may be tempted to cache this” can become “Resolve each request independently. Sharing the result across tenants exposes private data.” |

Keep concrete regression cases, required suppression reasons, measured bounds and their provenance. A valid reason can prevent a future edit from reintroducing the defect. Preserve searchable identifiers and literal command arguments.

## Test the proposed change

1. Compare the original and proposed actions for an allowed case, a forbidden case, and an exception or failure. For “Retry a read once on timeout. Never retry writes,” check a read timeout, a second timeout, a non-timeout error and a write timeout. “Retry only reads” loses the trigger and limit.
2. Review requests return findings and suggested wording. Edit only when authorized. Update the owning source of generated instructions, regenerate its outputs and keep paired translations consistent. If the real prompt or a relevant test is unavailable, identify the unverified behavior.
3. Re-read the final instructions as delivered, including adjacent rules. Run relevant prompt scenarios and document checks. Report changed decisions, deliberately retained warnings, unresolved conflicts and checks run. Make no claims about model performance without comparative evidence.
