# Roblox Rojo Workflow

Filesystem-to-Studio sync workflow for Roblox projects. Understand the project structure, edit source, and leave generated assets alone.

## Workflow

1. Identify the entry point: find `default.project.json` or other `*.project.json`; read the Rojo tree to see which directories map to `ReplicatedStorage`, `ServerScriptService`, `StarterPlayer`, `StarterGui`, and other services; look for `wally.toml`, `pesde.toml`, `rokit.toml` (or the deprecated `aftman.toml`/`foreman.toml`), `.luaurc`, `selene.toml`, `.stylua.toml`.
2. Follow each Rojo `$path` and check how the project builds it. Edit the authored Luau, including files under `src/` when mapped directly. For compiled output, trace back to the generator's input. Keep the sourcemap and dependency directories generated. Change `.rbxl`, `.rbxm`, `.rbxlx`, or `.rbxmx` only when the user asks and names the origin.
3. Confirm the target Studio service and check callers before changing a require path or adding a ModuleScript.
4. Run applicable project checks such as `rojo sourcemap`, `stylua --check`, or `selene`. Use the project's package manager (`wally install` or `pesde install`) only when the task requires restoring dependencies.
5. State the delivery: which files sync to which Studio service, and whether the user must reconnect Rojo or Play Test in Studio.

## Toolchain notes

- Aftman is deprecated; prefer Rokit, which reads `aftman.toml`/`foreman.toml` for drop-in compatibility.
- Wally is in low-maintenance mode; `wally.toml` remains the most common format, but pesde is the actively maintained successor — recognize both and do not assume one over the other.

## Boundaries

- The project files decide whether Rojo is in play; every Roblox project shape is possible.
- The project structure changes only as the user asks.
- Package-manager directories (`Packages/`, `node_modules/`) are regenerated from their manifests.
- Studio edits are unverified until the user exports the place or maps the object to source.

## Output

- Rojo mapping: project file paths to Studio service paths.
- Source changes: specific files and module responsibilities.
- Needs sync: actions the user must take on the Studio/Rojo side.
- Verification: list the Rojo/Wally/Luau tools actually run.
