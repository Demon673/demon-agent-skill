---
name: balance-game-systems
description: Use to design or evaluate game balance across combat, equipment, progression, resource flows, drops and pity systems. Compare strategies, pacing and simulation evidence. Skip for code or UI changes that leave the rules and outcomes untouched.
---

# Balance game systems

1. Identify the target population, starting state, time horizon and player-facing goal. Pin the ruleset, units, rounding order, caps and acceptable tradeoffs. Ask for missing constraints only when they change the recommendation.
2. For new designs, solve from the target back to feasible parameter ranges. For existing systems, reproduce a baseline before varying one input at a time. Trace downstream effects to the first binding constraint. Include a boundary case that could reverse the conclusion.
3. Start with [combat, progression and economy arithmetic](references/design.md). For random rewards or competing routes, use [distribution and strategy checks](references/experiments.md). Simulate interacting rules when exact calculations become impractical. Without a simulator, work through a bounded example and identify which outcomes still need runtime evidence.
4. Report the smallest useful change, baseline and candidate outcomes by cohort, affected systems, evidence and residual uncertainty. Separate rule violations from balance preferences. Record a reproducible test for each confirmed violation. Leave live configuration unchanged unless expressly authorized.
