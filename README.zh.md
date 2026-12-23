# Demon Agent Skill

[English](README.md) | 中文

查看 Codex、Claude Code 和 Antigravity 的[技能可见性与调用方式（英文）](docs/skill-invocation.md)及[中文版](docs/skill-invocation.zh.md)。在业务项目根目录任选一行，依次为交互选择、Roblox 游戏、后端服务和 Web 界面。桌面通知由个人选装。最后一行是独立选装的浏览器录制工具。

## 快速开始

```bash
npx skills@latest add Demon673/demon-agent-skill --project
npx skills@latest add Demon673/demon-agent-skill --project --skill 'roblox-*'
npx skills@latest add Demon673/demon-agent-skill --project --skill audit-implicit-state-machines pre-push-checks
npx skills@latest add Demon673/demon-agent-skill --project --skill compare-visuals
npx skills@latest add Demon673/demon-agent-skill --project --skill record-browser-gif
```

提交 `skills-lock.json`，在新检出目录运行 `npx skills@latest install --frozen-lockfile` 恢复。升级时重跑 add 并检查锁文件。跳过项目已有的同名技能。CLI 别名可能保留旧的默认调用名。保留本地 `compare-images` 调用，安装后刷新会话。

## 仓库地图

| 路径 | 职责 |
|---|---|
| `AGENTS.md` | Agent 进入本仓库时的工作说明 |
| `README.md` | 面向用户的仓库入口 |
| `.claude-plugin/plugin.json` | 可安装 skill manifest |
| `requirements/skill-validation.txt` | skill 校验依赖 |
| `scripts/` | 仓库维护脚本 |
| `skills/<category>/<skill-name>/` | installable skill folders |
| `docs/` | 文档标准与双语约定 |
| `.agents/notes/` | Agent Note 决策记录 |

每个包含 `SKILL.md` 的目录都是一个可安装 skill。`link-skills.ps1` 会按 skill 目录名扁平链接到 `%USERPROFILE%\.agents\skills`，所以不同分类下也不能复用同一个 skill 目录名。

个人学习资料、长期上下文和 session 记录不放在这个公开仓库里。这里应只保留可公开发布的 skill 源码、维护脚本和必要说明。

## Skill 分组

| 路径 | 职责 |
|---|---|
| `skills/agent/` | 通用 Agent 工作流技能 |
| `skills/game/` | 跨引擎数值设计与平衡验证 |
| `skills/roblox/` | 本仓库维护的 Roblox Luau、TypeScript (roblox-ts) 与屏幕界面工作流技能 |
| `skills/dota2/` | DOTA2 custom game 开发技能 |
| `skills/unreal/` | Unreal Blueprint 只读分析技能 |

[安装清单](.claude-plugin/marketplace.json) 提供九组。通用技能分为工程审查 `engineering`、写作 `writing`、仓库治理 `governance`、辅助工具 `utilities` 和视觉验收 `visual`。游戏开发按需选择 `game`、`roblox`、`dota2` 和 `unreal`。项目维护自己的规则、截图入口、公式、数据和引擎版本。

普通文字审查使用 `prose-standard`。可单独安装 `clean-agent-instructions` 清理指令，或用 `remove-session-residue` 排查会话残留。仅在项目采用双语文档、决策记录或需要初始化这些约定时选择治理组。

## 手动维护

在 Windows 上准备 Git、已认证的 gh 和 Codex CLI、PowerShell 7、Node.js 22、npm、Python 3.12、ffmpeg 和 ffprobe。运行 `node scripts/maintain.mjs` 可在独立临时目录演练，保留检查结果。加 `--pr` 可在验证通过后向公共库提交维护 PR。

流程读取公共仓库 main，检查上游镜像、选择性移植、Dota 快照及引擎变化。遇到待审维护 PR 或没有相关变化时跳过发布。来源不可用或验证失败时停止。合并和业务项目升级由维护者决定。

若推送成功但 PR 未确认，核对留存目录及远端分支后运行 `node scripts/maintain.mjs --pr --resume <directory>`。分支变化时停止恢复。

## 文档与决策记录

文档规范在 [`docs/AGENTS.md`](docs/AGENTS.md)；双语配对规则在 [`docs/i18n/README.md`](docs/i18n/README.md)；Agent Note 规则在 [.agents/notes/README.md](.agents/notes/README.md)。

- 事故复盘放在 [`docs/postmortem/`](docs/postmortem/README.md)；防御模式见 [`docs/defensive-patterns.md`](docs/defensive-patterns.md)，领域词汇见 [`docs/glossary.md`](docs/glossary.md)，翻译语体样例见 [`docs/i18n/style-samples.md`](docs/i18n/style-samples.md)。

## 常用命令

列出 skill：

```powershell
.\scripts\list-skills.ps1
```

链接本地 skill 到安装目录：

```powershell
.\scripts\link-skills.ps1
```

校验单个 skill：

```powershell
.\scripts\validate-skills.ps1 -SkillPath "skills\agent\prose-standard"
```

校验全仓：

```powershell
.\scripts\validate-skills.ps1
```

校验文档门禁：

```bash
npm install   # install mdast/GFM deps before first run
npm run doc-gates
```

## 安装

也可以 clone 仓库后运行本地脚本：

```powershell
git clone https://github.com/Demon673/demon-agent-skill.git "$env:USERPROFILE\demon-agent-skill"
cd "$env:USERPROFILE\demon-agent-skill"
.\scripts\list-skills.ps1
.\scripts\link-skills.ps1
```

默认情况下，`link-skills.ps1` 会创建 Junction，让 Git 仓库继续作为源文件。安装为真实文件副本：

```powershell
.\scripts\link-skills.ps1 -Copy
```

替换已经存在的非链接 skill：

```powershell
.\scripts\link-skills.ps1 -Force
```

macOS / Linux / WSL:

```bash
./scripts/list-skills.sh
./scripts/link-skills.sh
```

Bash 脚本会把 skill 链接到 `${AGENT_SKILLS_DIR:-$HOME/.agents/skills}`。使用 `--copy` 可改为复制安装；使用 `--force` 可替换已经存在的非链接目标。

## Skill 编写规则

Skill 编写规则在根目录 [AGENTS.md](AGENTS.md)。

## License

MIT License。参见 [LICENSE](LICENSE)。
