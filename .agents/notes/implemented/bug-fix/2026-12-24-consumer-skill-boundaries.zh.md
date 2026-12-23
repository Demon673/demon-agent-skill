# Agent Note: 尊重业务项目约定与多语言预算

Status: implemented

[English](2026-12-24-consumer-skill-boundaries.md) | 中文

## 问题

按空白分词会让中文长段落通过很低的预算上限。通用技能也可能把发布仓库的打包规则、界面结构或演示要求强加给已有规范的项目。

## 决策

仓库和独立脚手架遵循相同的[文档预算约定](../../../../docs/AGENTS.md#document-budgets)。两个命令行入口使用同一组验收样例，脚手架可以独立运行。实现选择优先遵守宿主规则和项目工作流，遇到平台约束冲突时明确指出。

本决策只取代[浏览器录制决策](../process/2026-08-20-absorb-record-browser-gif.md)中要求所有 GUI PR 录制的部分，保留证据和发布要求。

## 业务项目适配审查

| 技能 | 核对边界 |
|---|---|
| workspace-standards-review, ask-demon, record-browser-gif, roblox-ui-developer | 本地元数据无需公共清单，发布源仓保留打包检查。仅在明确请求 Web 演示时引导录制。优先复用 TSX 组件和设计变量，缺失时采用原生默认方案。 |
| setup-demon-skills, doc-standards, archive-agent-notes, sync-bilingual-docs | 采用宿主的预算单位和已有规范。初始化、归档和翻译各自需要明确范围。 |
| prose-standard, clean-agent-instructions, remove-session-residue, find-simplifications, workflow-capture | 编辑限定在选定材料内，重复操作本身不能授权编写技能。 |
| pre-push-checks, merge-stacked-changes, manage-agent-notifications | 项目检查、合并权限与个人钩子分别判断。 |
| audit-implicit-state-machines, compare-visuals, show-me | 审查、对比和图解请求均不授权录制或发布。 |
| roblox-luau-developer, roblox-typescript-developer, dota2-custom-game-dev, unreal-blueprint-analyzer, balance-game-systems | 尊重原始源码、运行时权限和只读分析边界。组件库和数值目标由项目维护。 |

## 备选方案

**仅手动调用。** 统一禁用自动选择会损失有用的自动化能力，也无法证明其成本。

**按字节统计。** 每个字符占用的字节数因文字系统而异。

## 后果

保留英文文档原有上限。过去被低估的文本可能需要精简。[技能选择实验](../../../../docs/skill-invocation.md#optional-selection-trials)分别记录声明与实际运行证据，实测不进入 CI。
