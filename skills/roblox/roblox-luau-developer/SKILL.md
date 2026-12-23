---
name: roblox-luau-developer
description: Use to implement or debug Roblox gameplay, services, replication, performance, DataStore, and Rojo sync in hand-authored Luau. Route generated Luau to its source language and screen layout or focus to UI review.
---

# Roblox Luau Developer

## Identify the project shape

- For a Rojo `*.project.json`, follow the [mapping and sync workflow](references/rojo-workflow.md).
- For a Studio export, locate the relevant `.rbxlx`, `.rbxmx`, `.model.json`, or service tree.
- If `rbxtsc` generates the target module, trace the Rojo mapping and compiler output back to the authored TypeScript. Use `roblox-typescript-developer` if available.

## Read before editing

- Locate services, modules, Remote names, Attribute names, and CollectionService tags in the project tree or Studio hierarchy.
- Map the call direction of ServerScripts, LocalScripts, and ModuleScripts.
- Instance paths, Remote names, and UI control names come from the project.

## Keep the server/client layering

- Authoritative state and validation live on the server.
- The client handles input, display, prediction, and requests.
- On the server, check caller permissions and validate each Remote argument's type and range before acting on any client request. Keep health, currency, and inventory under server control.
- DataStore writes need throttling, retries, and failure handling.

## Prefer small changes

- Preserve an existing module's return shape, service names, and require style.
- Module state lives in the module or arrives as a parameter.
- Provide a cleanup path for shared tables and connection objects.

## Debugging

For runtime, replication, performance, DataStore, and stale UI data, follow the [debugging playbook](references/gameplay-debugging.md). If the client receives current data, inspect the rendered hierarchy, focus, and screen lifetime. Use `roblox-ui-developer` when available.

## Pitfalls

- `LocalScript` placement decides whether client code runs at all — `StarterPlayerScripts`, `StarterCharacterScripts`, `StarterGui`, or a tool. Server `Script`s belong in `ServerScriptService` or `Workspace`.
- Use `task.wait`, `task.spawn`, and `task.delay`; the globals `wait`, `spawn`, and `delay` are deprecated and schedule worse.
- Set properties before `Parent`: parenting replicates, so the instance should replicate once, in its final state.
- The client can see `nil` for an object that has not replicated yet: index through `parent:WaitForChild("Name")` right after a join.
- Keep connection objects and disconnect them on teardown; long-lived `:Connect` handlers leak and fire on destroyed instances. Use `:Once` for a single expected call.
- `RemoteFunction` blocks its caller, so a slow client can stall the server: prefer one-way `RemoteEvent`s unless a reply is genuinely required.

## Verify

- Run available project checks such as `selene`, `stylua --check`, `luau-lsp`, `lune`, or `rojo sourcemap`. Without Studio, trace the affected calls and list the runtime scenario still to verify.
- Grade the evidence: executed in Studio, statically checked (lint, analyze, sourcemap), prepared but not run, or unverified. Never present the latter three as a Studio pass.

## Output

- Changes: which scripts and behavior changed.
- Server/client boundary: where authoritative logic lives.
- Remote/DataStore risk: interfaces added or changed.
- Verification: checks actually run, graded as above.
