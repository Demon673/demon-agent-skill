# Agent Note: Respect consumer conventions and multilingual budgets

Status: implemented

English | [中文](2026-12-24-consumer-skill-boundaries.zh.md)

## Problem

Whitespace counts let long Chinese paragraphs pass a small ceiling. A portable skill can also impose source packaging, UI structure or media requirements on a project with its own rules.

## Decision

The repository and standalone scaffold share the [document budget convention](../../../../docs/AGENTS.md#document-budgets). Both CLI contracts use the same examples so the scaffold can run independently. Host rules and the project's workflow govern implementation choices. Surface conflicts with platform constraints.

This supersedes only the blanket GUI PR mandate in the [browser recording decision](../process/2026-08-20-absorb-record-browser-gif.md). Evidence and publication rules still apply.

## Consumer audit

| Skills | Boundary checked |
|---|---|
| workspace-standards-review, ask-demon, record-browser-gif, roblox-ui-developer | Accept local metadata without a public manifest. Keep publication checks for source packs. Route requested Web demos only. Reuse TSX components and tokens before using native defaults. |
| setup-demon-skills, doc-standards, archive-agent-notes, sync-bilingual-docs | Use the host's budget units and adopted conventions. Scaffolding, archival and translation require their own scope. |
| prose-standard, clean-agent-instructions, remove-session-residue, find-simplifications, workflow-capture | Edits stay within the selected corpus. Repetition alone cannot authorize writing a skill. |
| pre-push-checks, merge-stacked-changes, manage-agent-notifications | Project checks, permission to merge and personal hooks are independent decisions. |
| audit-implicit-state-machines, compare-visuals, show-me | Audits, comparisons and diagrams confer no permission to record or publish. |
| roblox-luau-developer, roblox-typescript-developer, dota2-custom-game-dev, unreal-blueprint-analyzer, balance-game-systems | Respect authored sources, runtime access and read-only analysis. Projects own their component kits and balance targets. |

## Alternatives considered

**Manual invocation only.** Disabling all automatic selection would hide useful automation without establishing its cost.

**Byte ceilings.** The number of bytes per character varies by writing system.

## Consequences

Existing English ceilings stay in place. Projects with formerly undercounted text may need editorial changes. [Selection trials](../../../../docs/skill-invocation.md#optional-selection-trials) distinguish declared eligibility from runtime evidence. Live trials stay outside CI.
