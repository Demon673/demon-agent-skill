# 技能可见性与调用方式

[English](skill-invocation.md) | 中文

24 项均保留用户命令。**A** 表示用户可点名、模型也可主动选择（16 项）。**M** 表示仅手动（8 项）。这两种模式对应 Codex 和 Claude Code 的项目默认配置。在 Antigravity 中，M 只能作为使用约定。其他技能推荐了某个命令，也仍需用户授权相应操作。

## 宿主控制方式

- [Codex](https://developers.openai.com/codex/skills/) 读取 `.agents/skills/`，用 `$名称` 点名。M 在 `agents/openai.yaml` 设置 `policy.allow_implicit_invocation: false`。CLI 0.176 起默认初始列表只提供名称和位置，名称本身要能说明用途。
- [Claude Code](https://code.claude.com/docs/en/skills) 读取 `.claude/skills/`，用 `/名称` 点名，插件用 `/插件名:名称`。M 设置 `disable-model-invocation: true`，模型自动选择时看不到该描述。用户菜单有独立开关。
- [Antigravity](https://antigravity.google/docs/skills/)（agy）读取 `.agents/skills/`，用 `/名称` 点名。模型可主动发现技能。`disable-slash-command` 只隐藏用户命令。官方未说明等效的仅手动开关。若必须禁止主动调用，请跳过 M 类技能。桌面提醒尚无 agy 钩子适配。

## 逐项选择示例

| 技能 | 模式 | 适用请求 | 排除项或边界 |
|---|---|---|---|
| `manage-agent-notifications` | M | 安装桌面提醒 | 任务刚结束 |
| `archive-agent-notes` | A | 核查被取代的决策 | 移动、封存或删除需授权 |
| `ask-demon` | M | 帮我选技能 | 已明确要用哪个技能 |
| `audit-implicit-state-machines` | A | 审查取消与重试的竞态 | 仅检查风格 |
| `compare-visuals` | A | 对比参考图和渲染帧 | 生成图片 |
| `doc-standards` | A | 判断教程放在哪 | 润色一句话 |
| `find-simplifications` | A | 找出多余抽象 | 单纯开发新功能 |
| `merge-stacked-changes` | M | 合并指定的 PR 或 MR 依赖链 | 仅审查不授权合并 |
| `pre-push-checks` | A | 为待推送改动选检查项 | 检查不授权推送 |
| `prose-standard` | A | 检查措辞和事实 | 决定文档归属 |
| `clean-agent-instructions` | M | 清理失效提示词规则 | 日常润色 |
| `record-browser-gif` | A | 录制浏览器演示 | 发布需另有授权 |
| `setup-demon-skills` | M | 初始化仓库规范 | 日常改文档 |
| `show-me` | M | 用图解说明 | 像素对比 |
| `sync-bilingual-docs` | A | 整篇翻译或审计配对 | 顺手同步一句 |
| `remove-session-residue` | M | 排查依赖私下会话的表述 | 普通写作 |
| `workflow-capture` | M | 把流程沉淀成技能 | 只是重复某任务 |
| `workspace-standards-review` | A | 审查改动是否破坏约定 | 只需选测试命令 |
| `balance-game-systems` | A | 比较保底曲线 | 实现商店界面 |
| `dota2-custom-game-dev` | A | 跟踪 Dota 自定义游戏事件 | 通用 Lua 问题 |
| `roblox-luau-developer` | A | 调试手写 Luau 同步逻辑 | 生成的 Luau |
| `roblox-typescript-developer` | A | 修复 roblox-ts 编译问题 | 手写 Luau |
| `roblox-ui-developer` | A | 修复 Roblox 菜单手柄焦点 | 服务端同步问题 |
| `unreal-blueprint-analyzer` | A | 解释蓝图行为 | 修改资产 |

## 旧调用名迁移

旧脚本、锁文件和旧版 `ask-demon` 中的调用名按下表替换。旧名称没有注册为别名。项目升级时选用新名称，核对锁文件和通知钩子的绝对路径。通知的运行时标识保持不变。

| 旧调用名 | 新调用名 |
|---|---|
| merging-stacked-prs | merge-stacked-changes |
| translate-docs | sync-bilingual-docs |
| agent-doorbell | manage-agent-notifications |
| trim-cot-leakage | remove-session-residue |
| prune-prompt-pollution | clean-agent-instructions |

## 验证发现与调用

在装有 PyYAML 的环境中，从仓库根目录运行 `python scripts/check_skill_visibility.py --json` 查看源码声明。加上 `--project <临时项目> --expect compare-visuals` 可比对测试项目中的已知技能。重复使用 `--expect` 指定必需项。任一个项目目录命中即可，验证单个宿主时还需核对对应目录。

## 可选的技能选择实验

运行 `python scripts/skill_trials.py` 可预览 54 个用例，不调用模型。在可信的仓库副本和已登录的测试配置下，运行 `python scripts/skill_trials.py --live codex --model MODEL_ID`。其他宿主改用 `claude` 或 `agy`，并填写对应的模型 ID。每次命令会启动 18 个独立 CLI 会话并消耗额度。测试配置应避免全局同名技能干扰。省略 ID 时使用宿主默认模型，可能无法核实模型是否始终相同。

每次试验新建 Git 项目，分别不放入项目技能、放入 Roblox 三项或放入完整目录。Python 表达式题和 Roblox 焦点题各重复三轮，轮换安装顺序。临时副本保留发现元数据，正文替换为要求返回随机标记的指令。实验测量技能发现与简答题精确匹配情况。评估实际任务质量需另用原版正文。

每行 JSON 分别记录放入的名称（`entries`）、宿主报告的同名项（`visible`）、观察到的请求（`attempts`）和返回的标记（`loaded`）。标记命中证明读取成功，未命中时读取情况未知。若同包技能未放入却出现在可见清单或调用记录中，`unexpected` 会标记该干扰项。工具会过滤名称含 KEY、SECRET、TOKEN 或 PASSWORD 的环境变量，使用独立登录的测试配置。受阻试验不计分，空值表示宿主未提供相应数据。只在相同宿主、模型和题目内对比输入量与缓存读取量的中位数。各宿主的缓存计量口径不同，两项应分开报告。本地测试只验证离线计划和响应解析。
