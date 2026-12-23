# Skill visibility and invocation

English | [中文](skill-invocation.zh.md)

All 24 entries have a user command. **A** allows both direct invocation and automatic selection (16). **M** requests manual selection only (8). These codes describe Codex and Claude Code project defaults. In Antigravity treat M as a user convention. A recommendation from another skill grants no permission to run a command.

## Host controls

- [Codex](https://developers.openai.com/codex/skills/) reads `.agents/skills/`. Select with `$name`. M sets `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. CLI 0.176+ initially lists names and locations by default. A descriptive name helps selection.
- [Claude Code](https://code.claude.com/docs/en/skills) reads `.claude/skills/`. Use `/name` or `/plugin:name` for plugins. M sets `disable-model-invocation: true`, withholding the description from automatic selection. Hiding the user command is a separate control.
- [Antigravity](https://antigravity.google/docs/skills/) (agy) reads `.agents/skills/`. Use `/name`. The agent can discover skills automatically. `disable-slash-command` hides the user command only. No equivalent manual lock is documented. Omit M entries where automatic access is unacceptable. The doorbell has no agy hook adapter.

## Selection examples

| Skill | Mode | Matching request | Exclusion or limit |
|---|---|---|---|
| `manage-agent-notifications` | M | Install desktop reminders | A task just finished |
| `archive-agent-notes` | A | Review superseded decisions | Moving or sealing needs permission |
| `ask-demon` | M | Choose a skill for this project | Routine tasks already routed |
| `audit-implicit-state-machines` | A | Trace cancellation racing a retry | Simple style review |
| `compare-visuals` | A | Compare reference and rendered frames | Create an image |
| `doc-standards` | A | Decide where a guide belongs | Polish a sentence |
| `find-simplifications` | A | Find redundant abstractions | Implement a feature |
| `merge-stacked-changes` | M | Land a specified PR or MR stack | Review alone cannot approve a merge |
| `pre-push-checks` | A | Pick checks for outgoing commits | No permission to push |
| `prose-standard` | A | Review prose for clarity and accuracy | Document placement |
| `clean-agent-instructions` | M | Remove stale prompt rules | Ordinary copy edit |
| `record-browser-gif` | A | Record a browser demo | Publishing requires separate scope |
| `setup-demon-skills` | M | Initialize repository conventions | Regular document edit |
| `show-me` | M | Explain with a diagram | Pixel comparison |
| `sync-bilingual-docs` | A | Translate a full guide or audit pairs | Routine counterpart edits |
| `remove-session-residue` | M | Audit unpublished session references | Ordinary writing |
| `workflow-capture` | M | Turn this procedure into a skill | Merely repeating a task |
| `workspace-standards-review` | A | Review a diff for contract regressions | Select shell checks only |
| `balance-game-systems` | A | Compare pity curves | Implement a shop screen |
| `dota2-custom-game-dev` | A | Trace Dota addon events | Generic Lua question |
| `roblox-luau-developer` | A | Debug handwritten Luau replication | Generated Luau |
| `roblox-typescript-developer` | A | Fix roblox-ts compilation | Handwritten Luau |
| `roblox-ui-developer` | A | Repair controller focus in a Roblox menu | Server replication bug |
| `unreal-blueprint-analyzer` | A | Explain Blueprint behavior | Modifying the asset |

## Command migration

Translate legacy references in scripts, locks and older copies of `ask-demon` using this table. Old names have no command aliases. Select the new names when upgrading a project and check its lock diff and absolute hook paths. Notification runtime identifiers remain stable.

| Previous | Current |
|---|---|
| merging-stacked-prs | merge-stacked-changes |
| translate-docs | sync-bilingual-docs |
| agent-doorbell | manage-agent-notifications |
| trim-cot-leakage | remove-session-residue |
| prune-prompt-pollution | clean-agent-instructions |

## Check discovery

Run `python scripts/check_skill_visibility.py --json` with PyYAML from the repository root to inspect declarations. Add `--project <fixture> --expect compare-visuals` to compare known skills in a test project. Repeat `--expect` for required names. Either project directory satisfies a name. Check each target directory separately for host coverage.

Test fresh sessions with an unnamed matching request, an unrelated request and a named command. In disposable copies keep metadata intact and replace each body with a unique response token. Record selection attempts, returned tokens and blocked reads separately. Then test real outputs with the original bodies. A token proves access only.
