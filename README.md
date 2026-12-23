# Demon Agent Skill

English | [中文](README.zh.md)

Shared skills for Codex, Claude Code and Antigravity. See [visibility and invocation](docs/skill-invocation.md) ([中文](docs/skill-invocation.zh.md)).

## Quick start

Run one line from your project root for interactive selection, Roblox games, backend services or Web UI, respectively. Keep desktop notifications personal. The last line adds optional browser recording.

```bash
npx skills@latest add Demon673/demon-agent-skill --project
npx skills@latest add Demon673/demon-agent-skill --project --skill 'roblox-*'
npx skills@latest add Demon673/demon-agent-skill --project --skill audit-implicit-state-machines pre-push-checks
npx skills@latest add Demon673/demon-agent-skill --project --skill compare-visuals
npx skills@latest add Demon673/demon-agent-skill --project --skill record-browser-gif
```

Commit `skills-lock.json`. Restore with `npx skills@latest install --frozen-lockfile`. Repeat add to upgrade and inspect the lock diff. Skip project-owned names. CLI aliases can retain stale default prompts. Keep local `compare-images` callers. Refresh the session after installation.

## Repository map

| Path | Purpose |
|---|---|
| `AGENTS.md` | Agent working instructions for this repository |
| `README.md` | User-facing repository entry |
| `.claude-plugin/plugin.json` | Installable skill manifest |
| `requirements/skill-validation.txt` | Skill validation dependencies |
| `scripts/` | Repository maintenance scripts |
| `skills/<category>/<skill-name>/` | Installable skill folders |
| `docs/` | Documentation standard and bilingual convention |
| `.agents/notes/` | Agent Note decision records |

Every directory containing a `SKILL.md` is an installable skill. `link-skills.ps1` links skills flat by directory name into `%USERPROFILE%\.agents\skills`, so a skill directory name cannot be reused across categories.

Private learning material, long-term context, and session records do not belong in this public repository; keep only publishable skill source, maintenance scripts, and the necessary docs here.

## Skill groups

| Path | Purpose |
|---|---|
| `skills/agent/` | General agent workflow skills |
| `skills/game/` | Cross-engine balance design and verification |
| `skills/roblox/` | Roblox Luau, TypeScript (roblox-ts), and on-screen UI workflow skills maintained by this repository |
| `skills/dota2/` | DOTA2 custom game development skills |
| `skills/unreal/` | Read-only Unreal Blueprint analysis skills |

The [installation catalog](.claude-plugin/marketplace.json) offers nine groups. Select `engineering` for review, `writing` for prose, `governance` for repository conventions, `utilities` for tools and `visual` for visual acceptance. Game projects can add `game`, `roblox`, `dota2` or `unreal`. Projects own their rules, capture entry points, formulas, data and engine versions.

Use `prose-standard` for ordinary editing. Install `clean-agent-instructions` or `remove-session-residue` independently for focused audits. Select governance for paired documents, decision records or their setup.

## Manual maintenance

On Windows, prepare Git, authenticated gh and Codex CLI, PowerShell 7, Node.js 22, npm, Python 3.12, ffmpeg and ffprobe. Run `node scripts/maintain.mjs` to rehearse in a retained temporary directory. Add `--pr` to submit a maintenance PR to the public repository after validation.

The command reviews public main for upstream mirror changes, selective ports, Dota snapshots and engine updates. A pending maintenance PR or no relevant change skips publication. Missing sources and failed checks stop the run. Maintainers decide when to merge or upgrade individual projects.

For a pushed branch with an unconfirmed PR, verify the retained directory and branch, then run `node scripts/maintain.mjs --pr --resume <directory>`. Recovery stops if either branch moved.

## Documentation and decisions

The documentation standard lives in [`docs/AGENTS.md`](docs/AGENTS.md); bilingual pairing rules in [`docs/i18n/README.md`](docs/i18n/README.md); Agent Note rules in [.agents/notes/README.md](.agents/notes/README.md).

- Incident post-mortems live under [`docs/postmortem/`](docs/postmortem/README.md); defensive patterns are in [`docs/defensive-patterns.md`](docs/defensive-patterns.md), domain vocabulary in [`docs/glossary.md`](docs/glossary.md), and translation style samples in [`docs/i18n/style-samples.md`](docs/i18n/style-samples.md).

## Common commands

List skills:

```powershell
.\scripts\list-skills.ps1
```

Link local skills into the install directory:

```powershell
.\scripts\link-skills.ps1
```

Validate one skill:

```powershell
.\scripts\validate-skills.ps1 -SkillPath "skills\agent\prose-standard"
```

Validate the whole repository:

```powershell
.\scripts\validate-skills.ps1
```

Run the documentation gates:

```bash
npm install   # install mdast/GFM deps before first run
npm run doc-gates
```

## Installation

Or clone the repository and run the local scripts:

```powershell
git clone https://github.com/Demon673/demon-agent-skill.git "$env:USERPROFILE\demon-agent-skill"
cd "$env:USERPROFILE\demon-agent-skill"
.\scripts\list-skills.ps1
.\scripts\link-skills.ps1
```

By default `link-skills.ps1` creates a Junction so the Git repository stays the source. Install as real file copies:

```powershell
.\scripts\link-skills.ps1 -Copy
```

Replace an existing non-link skill:

```powershell
.\scripts\link-skills.ps1 -Force
```

macOS / Linux / WSL:

```bash
./scripts/list-skills.sh
./scripts/link-skills.sh
```

The Bash scripts link skills into `${AGENT_SKILLS_DIR:-$HOME/.agents/skills}`. Use `--copy` to copy instead of link; use `--force` to replace an existing non-link target.

## Skill writing rules

Skill authoring rules live in the root [AGENTS.md](AGENTS.md).

## License

MIT License. See [LICENSE](LICENSE).
