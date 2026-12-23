---
name: setup-demon-skills
description: Configure a repository for the docs-maintenance skills — scaffold the per-repository conventions they assume and record where they live. Run once before first use of the maintenance flow.
disable-model-invocation: true
---

# Setup Demon Skills

Scaffold the per-repository conventions the maintenance flow assumes:

- **Agent Note tree** — the `.agents/notes/{proposed,implemented,rejected,archived}/{class}/` layout and the note format.
- **Bilingual pairing** — the `foo.md` + `foo.zh.md` + `foo.i18n.yaml` triplet convention and both switcher lines.
- **Documentation standard** — the `docs/AGENTS.md` structure, tier, budget, and slop rules that `doc-standards` applies.
- **Session discipline** — the five standing-order lines that govern execution, verification, destructive actions, and delegation.
- **Documentation budget gate** — the self-contained `verify-doc-budgets` script plus its manifest that enforce the standard's ceilings.
- **Change-scope tool** — the `change-scope` script that reports a change's committed and worktree scope; `pre-push-checks` reads it.
- **Git hooks** — staged whitespace checking, plus documentation checks when the host supplies their gates.
- **Where they live** — a line in the repository's root `AGENTS.md` pointing at the four doc locations; the tools land in `scripts/` and `lefthook.yml`, which need no pointer.

This is a prompt-driven skill, not a deterministic script. Explore, present what you found, confirm with the user, then write.

## Process

### 1. Explore

Read what exists; do not assume:

- `AGENTS.md` at the repository root — is there already a documentation/decisions section?
- `.agents/notes/` — does the note tree already exist?
- `docs/i18n/` — does a bilingual pairing convention already exist?
- `docs/AGENTS.md` — does a documentation standard already exist?
- The root `AGENTS.md` — does a session-discipline block already exist?
- `scripts/` — does a documentation budget gate already exist?
- `scripts/change-scope.mjs` — does a change-scope helper already exist?
- `lefthook.yml` — do git hooks already exist?

### 2. Scaffold what is missing

- **Agent Note tree**: if `.agents/notes/` is absent, create the lifecycle and class directories and a short `README.md` stating the note format — `# Agent Note: <title>` / `Status: <status>`, a first `## Problem` section, then `## Decision` / `## Alternatives considered` / `## Consequences`.
- **Bilingual pairing**: if no pairing convention exists, record the triplet rule and both switcher lines in a short `docs/i18n/README.md`.
- **Documentation standard**: if absent, create a short `docs/AGENTS.md` stating the tutorial/reference forms, the one-home-per-fact taxonomy, document budgets and the slop checklist. `doc-standards` owns the workflow that applies it.
- **Session discipline**: append the five standing-order lines to the root `AGENTS.md`:

```
Act only on an explicit execution signal and confirmed scope; otherwise ask one clarifying question.
Failed checks block commits: fix or explain them this turn and name each failed check in the final report.
Inspect files before editing or describing them; report only verified reading and completed work.
Destructive or irreversible actions (deletions, history rewrites, force-push) require an explicit, named confirmation.
Own small tasks; reuse valid context; delegate substantial independent work. Default: 2–3 active subagents, descendants included; ask before exceeding three. Prioritize fixes and observable real-entry acceptance.
```

- **Documentation budget gate**: copy this skill's `scripts/verify-doc-budgets.mjs` into the host's `scripts/` and `scripts/doc-budgets.manifest.template.json` to `scripts/doc-budgets.manifest.json`. Set positive integer ceilings for the host's always-loaded docs. Run `node scripts/verify-doc-budgets.mjs` to enforce them or add `--list` to inspect totals.
  - Document the gate's budget units separately from model tokens. After NFC normalization, split at whitespace. Each Han, Hiragana, Katakana or Hangul letter (Unicode Script_Extensions) counts as one unit. In a chunk containing these letters, count each remaining run once unless it consists only of punctuation or combining marks. Every other chunk counts once, including standalone punctuation. `API中文 v2` costs four units.
- **Change-scope tool**: copy this skill's `scripts/change-scope.mjs` into the host's `scripts/`; `pre-push-checks` runs `node scripts/change-scope.mjs --base <ref>` (optionally with `--head <ref>`) to report the committed and worktree scope of a change.
- **Git hooks**: copy this skill's `scripts/lefthook.template.yml` to the host's `lefthook.yml` and `scripts/install-lefthook.mjs` into its `scripts/`. Merge with existing jobs rather than replacing them. The default template checks staged whitespace using Git alone. When the host provides documentation gates, follow [the optional hook setup](references/git-hooks.md) before enabling their jobs. Once lefthook is available, activate with `node scripts/install-lefthook.mjs`.
- **Record the pointers**: add a line to the root `AGENTS.md` pointing at the note rules, the pairing contract, the documentation standard, and the session discipline.

### 3. Confirm before writing

Present each scaffolded piece and its destination; write only after the user confirms.

### 4. Offer the Claude Code status line

When the agent running this skill is Claude Code, ask whether the user wants the optional status line; then follow [the status-line setup reference](references/statusline.md). Other runtimes skip this step. An installed Claude skill or a `.claude/` directory does not identify the running agent. An existing status line is kept unless the user chooses composition or replacement.

### 5. Hand off

Once scaffolded, the governance run (ask `ask-demon` to govern the docs) audits and enforces the standard going forward.
