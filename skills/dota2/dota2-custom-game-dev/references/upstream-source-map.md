# Upstream Source Map

The DOTA2 API references in this skill are derived from:

- Repository: `https://github.com/BigCiba/vscode-dota2-tools`
- License: MIT, matching the upstream repository license at the time this source map was created.

The upstream README describes DOTA2 documentation support for Lua API, JS API, CSS document, and panel document browsing. It also includes KV editor, completion, icon browser, localization, and KV conversion tools.

## Bundled Snapshot Paths

The refresh script copies these files into `references/vendor/vscode-dota2-tools/`:

- `LICENSE`: the upstream MIT copyright and license text.
- `resource/dota_script_help2.json`: DOTA2 Lua API classes, functions, constants, return types, parameter metadata, descriptions, and examples.
- `resource/cl_panorama_script_help_2.json`: Panorama JavaScript API classes and functions.
- `resource/dump_panorama_css_properties.json`: Panorama CSS property list and descriptions.
- `resource/dump_panorama_events.md`: Panorama event reference.
- `resource/PanelList.json`: Panorama panel list and index ranges.
- `resource/PanelList.md`: Panorama panel attributes/events document.
- `resource/lua_api_changelog.md`: Lua API changelog snapshot.
- `css.css-data.json`: VS Code CSS custom data contributed by upstream.
- `html.html-data.json`: VS Code HTML custom data contributed by upstream, if present.

Large asset databases such as `items_game.json`, `rogue_wearable.json`, and `soundevents.json` are intentionally not copied by default. Add them only for tasks that need cosmetics, sound events, or full game asset lookup.

## Update Policy

When the user requests a snapshot update, run the refresh script from the directory containing this skill's `SKILL.md`. It requires PowerShell and Git. If either is unavailable, retain the existing snapshot and report that the refresh is pending.

```powershell
pwsh -NoProfile -File scripts/update_references.ps1
```

The script verifies that the source is a clean Git checkout, records its full commit ID, and preflights every required snapshot before changing the existing vendor directory. It replaces the snapshot as a unit. A failed publication restores the previous directory when the destination is still absent; a destination recreated by another writer and the previous backup are both retained.

The script writes `references/vendor/vscode-dota2-tools/UPSTREAM.json` with the upstream commit, update time, source URL, copied file list, and Markdown normalization policy. Markdown snapshots use LF, omit trailing spaces/tabs and terminal blank lines, and end with one newline when non-empty; JSON snapshots and `LICENSE` are copied byte-for-byte.

Repeating a refresh with unchanged inputs preserves every copied snapshot file; `UPSTREAM.json` records a new update time.

If upstream changes file names or schema, update `scripts/search_dota2_api.py` and this source map in the same change.
