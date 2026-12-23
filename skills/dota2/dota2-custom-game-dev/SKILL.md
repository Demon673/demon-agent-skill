---
name: dota2-custom-game-dev
description: Use to build, debug, or inspect Dota 2 custom addons, including Lua or TSTL vscripts, KV, abilities, modifiers, net tables and Panorama UI. Gameplay strategy alone is outside this scope.
---

# DOTA2 Custom Game Dev

Start with the addon source. For API lookup, use available runtime tools or [bundled snapshots](references/upstream-source-map.md). Check their provenance and freshness when accuracy matters. Without live access, distinguish project logs, build results and static findings from in-game observations.

## Live verification

Confirm the addon, map and connection before testing. When Dota2 MCP is available, start with `dota_status` or its fallback `project_info`. Otherwise use the project's console and logs if accessible.

Only mutate game state, issue destructive console commands or run arbitrary server Lua within explicitly requested live testing. For routine edits, build or watch, use the project's supported reload command (such as `reload_script` via `console_send`), then check the relevant console channel. Reserve restarts for changes that require them.

## Project Model

Start by identifying the addon roots:

- Game scripts: `game/scripts/vscripts/`
- NPC/KV config: `game/scripts/npc/`
- Panorama layout: `content/panorama/layout/custom_game/`
- Panorama JS: `content/panorama/scripts/custom_game/`
- Panorama CSS: `content/panorama/styles/custom_game/`
- Localization: `game/resource/`
- TSTL source, when present: `src/vscripts/`, `src/panorama/`, `src/common/`
- SolidJS Panorama source, when present: `solid/src/ui/`, `solid/src/components/`, `solid/src/utils/`

If the project layout differs, search for `addon_game_mode.lua`, `npc_abilities_custom.txt`, `custom_net_tables.txt`, `custom_events.txt`, `custom_ui_manifest.xml`, `layout/custom_game`, `package.json`, `tsconfig.json`, `tstl`, `solid/build.ts`, and `solid/src/ui`.

Trace generated Lua, JS, XML, and CSS back to authored TypeScript, TSX, styles, declarations, or build scripts. Patch generated output only for an explicit emergency request.

## API Lookup Workflow

Run these examples from the directory containing this skill's `SKILL.md` with the available Python 3 interpreter. Replace `ADDON_ROOT` with the project's absolute path. Without Python, inspect the relevant API entry, package scripts, compiler settings and output paths directly.

```text
python scripts/search_dota2_api.py --kind lua --query CustomGameEventManager
python scripts/search_dota2_api.py --kind js --query SendCustomGameEventToServer
python scripts/search_dota2_api.py --kind css --query flow-children
python scripts/search_dota2_api.py --kind panel --query DOTAAbilityImage
python scripts/detect_tstl_project.py ADDON_ROOT
python scripts/detect_solid_panorama_project.py ADDON_ROOT
```

Search for a specific Lua constant where possible. An enum-name match includes all members and `--limit` caps rows only. Panel documentation results include the panel name and matching excerpt.

Treat a detector's `error` field as an unreadable configuration. Inspect that file before choosing a source tree. When the task requires updating the snapshots, follow the [refresh procedure](references/upstream-source-map.md#update-policy).

## Boundaries

- Server Lua is authoritative. Do not trust Panorama client payloads for economy, damage, inventory, rewards, cooldowns, or win conditions.
- Panorama JS is client UI logic. It can send intent to the server, read public state from custom net tables, and update panels, but server Lua must validate.
- KV files define data and engine bindings. Verify `ScriptFile`, `BaseClass`, `AbilitySpecial`, modifier names, and localization tokens against Lua and Panorama usage.
- CSS is Panorama CSS, not browser CSS. Check the DOTA2 CSS reference before using modern web CSS.
- XML panels are Panorama panels, not DOM elements. Check panel-specific attributes/events before assuming browser semantics.
- Clean up Solid subscriptions, timers, and panel handlers with `onCleanup` or the project's helper utilities.

## Common Workflows

For Lua ability or modifier work:

1. Find the KV entry and `ScriptFile`.
2. Inspect Lua class names, `LinkLuaModifier`, intrinsic modifiers, and special value reads.
3. Check engine calls against runtime APIs or the Lua snapshot.
4. Validate server/client boundary and authority.

For TSTL vscripts, run or emulate `scripts/detect_tstl_project.py` and follow [the TSTL guide](references/tstl-dota2.md) before changing TypeScript semantics. Trace KV `ScriptFile` through generated Lua to TypeScript, then run the project's build or typecheck. If dependencies or network access require permission, obtain it or report the blocked check and inspect the source and configuration. For live verification, check the VScript log after reloading, using `console_output(channel="VScript", level=3)` where available.

For Panorama UI work:

1. Locate XML, JS, CSS, and `custom_ui_manifest.xml`.
2. Search JS APIs for `GameEvents`, `CustomNetTables`, `Players`, `Entities`, or `Abilities`.
3. Search CSS and panel references for unsupported properties or wrong panel attributes.
4. Trace event flow between JS and Lua through `CustomGameEventManager` and `GameEvents`.
5. For live tests, check the PanoramaScript channel for runtime errors and verify API, CSS and event support.

For SolidJS Panorama, run or emulate `scripts/detect_solid_panorama_project.py` and follow [the Solid guide](references/solid-panorama-ui.md) before changing rendering, reactivity, or build output. Trace the `package.json.panorama` entry through TSX to the generated assets and manifest. Run `npm run build:solid` or the project equivalent.

For synchronization bugs:

1. Identify whether state should be push event, net table, or local-only UI state.
2. In Lua, inspect `CustomGameEventManager:RegisterListener`, `CustomNetTables:SetTableValue`, and player validation.
3. In JS, inspect `GameEvents.Subscribe`, `GameEvents.SendCustomGameEventToServer`, and `CustomNetTables.SubscribeNetTableListener`.
4. During live testing, inspect console output, entities, modifiers and authorized read-only Lua expressions to confirm runtime state.
5. Report stale state, trust boundary, and lifecycle risks separately.

## Output

Name the affected layer, source files, generated artifacts, API references and any server/client trust boundary. State which builds or runtime checks ran. For offline evidence, explain the gap and identify any snapshot freshness limits.
