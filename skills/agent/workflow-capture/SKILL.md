---
name: workflow-capture
description: Turn a proven or user-requested workflow into a reusable skill. Use when the user asks to preserve, formalize, or reuse a repeated process.
disable-model-invocation: true
---

# Capture Workflow as Skill

Capture a repeatable procedure only on explicit request. Keep facts, preferences, decisions and one-off tasks out of the skill.

## Capture

1. Identify when the procedure will recur.
2. Extract the trigger, inputs, steps, checks, approval points, and done criteria.
3. Strip private context, local paths, secrets, and one-off details.
4. Propose the destination and scope before writing when either is unclear.
5. Write the `SKILL.md` once the destination and scope are confirmed.

## Output

A skill draft carries a hyphen-case `name`, a trigger-focused `description` (one branch per trigger), an ordered body of steps, and the non-obvious contracts.

For a published entry, follow the destination repository's metadata, registration and validation rules. Label a draft until those checks pass.
