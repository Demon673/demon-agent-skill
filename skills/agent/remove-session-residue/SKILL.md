---
name: remove-session-residue
description: Use on explicit request to audit or remove draft citations, review narration and other session-dependent wording from documentation, comments, skills or generated text.
disable-model-invocation: true
---

# Remove session residue

Work on the named passage, diff or corpus. Ask for the scope if missing. Start read-only and edit only when authorized. Inspect the published material and its owners. Leave private sessions, uncommitted drafts, vendor files and frozen archives outside the search.

## Decide what belongs

Ask two questions independently. Can a reader verify the claim without seeing the authoring session? Does the reader need change history here? A merged PR can document a decision in a postmortem while a README needs the current behavior. Preserve resolvable issue links and follow-up ownership in either place.

| Candidate | Check before rewriting |
|---|---|
| Decision numbers, audit codes, plan phases or draft sections | Find the committed owner and cite it by name or path. Preserve standards sections and named external artifacts. If the citation is dead, retain independently verified facts and flag unsupported claims. |
| “This PR”, earlier commits or later changes in a stack | Describe what ships. Keep workflow instructions about PRs and distinguish proposed extensions from available features. |
| “Used to”, “this cut”, “today” or version labels | Check for live state transitions, clock inputs, protocol names, and purpose (“key used to sign”). Keep regression conditions such as “without the guard, retries double-charge”. |
| Review rounds and draft revisions | Keep decisions, rejected alternatives, tradeoffs and evidence where the record calls for them. Remove review choreography from current guidance. |
| Arguments aimed at a reviewer | State the invariant that justifies a cast, suppression or empty catch. Correct a false justification and preserve required reasons. |
| Control-flow narration and test walkthroughs | Retain non-obvious ordering, failure cases and assertion rationale. Remove steps already clear from the implementation. |
| Hedges or unmarked deferrals | Keep measured limits and their provenance. Preserve uncertainty and pending work. Use an existing issue or the host's follow-up convention when supported. |
| Working-language fragments or draft separators | Check the intended language and counterpart. Preserve quoted input, identifiers, and intentionally multilingual examples. |

## Audit and verify

1. For a passage, read it with the surrounding claims. For a corpus, calibrate each applicable [search pattern](references/recall-batteries.md) with a known positive and a near miss. Judge each hit in context and read dense prose independently to catch omissions.
2. Check the [overcorrection examples](references/examples.md). List the actor, action, timing, conditions, obligation, negative guarantees, exceptions, ownership, side effects and failure consequences. Remove an entire passage only if no durable claim remains. Never promote a hypothesis to a shipped feature.
3. Trace consumers before editing. Change the source of generated text and regenerate derivatives. For prompts, visible strings and recorded fixtures, require an authorized behavior change and a runnable scenario. Defer when evidence is missing. Update bilingual counterparts together, keep shared code fences identical where required and refresh the pairing record.
4. Compare each original claim with the result. Check remaining citations, repeat the calibrated searches, and run relevant documentation and behavior checks. Report scope, findings with locations, deliberate keeps, unverifiable claims, changes and checks actually run.
