---
name: roblox-typescript-developer
description: Use for roblox-ts compilation, @rbxts packages, TypeScript-to-Luau interop, and Roblox UI authored in TypeScript or TSX. React Lua or Fusion alone does not identify a roblox-ts project.
---

# Roblox TypeScript Developer

## Trace the build

1. Identify the `roblox-ts` package, `rbxtsc` scripts, `@rbxts/*` dependencies, and the active `tsconfig.json`. For hand-authored Luau use the project's Luau workflow or `roblox-luau-developer` when available. Follow project documentation for frameworks such as Flamework.
2. Trace the target module from `.ts` or `.tsx` through `rbxtsc` to emitted Luau in the configured output directory (often `out/`). Check how the Rojo project's `$path` maps it into Studio.
3. Edit the TypeScript source. Patch generated Luau only for an explicit emergency request. Rebuild or run the project's watcher before syncing to Studio through the project's usual route.

## TypeScript-to-Luau interop

Use [the interop guide](references/typescript-luau-interop.md) for indexing, `LuaTuple` returns, method receivers, and import paths. Check API signatures in `@rbxts/types` and import typed services from `@rbxts/services`.

## UI in TypeScript

React-lua and Fusion have TypeScript bindings, so a screen can be authored as components that produce Instances instead of a hand-built Explorer hierarchy:

- `@rbxts/react` with `@rbxts/react-roblox` — React components for Roblox. JSX compiles through `compilerOptions.jsxFactory: "React.createElement"` and `jsxFragmentFactory: "React.Fragment"`.
- `@rbxts/fusion` — reactive state-driven UI; `@rbxts/ripple` for spring animation; `@rbxts/pretty-react-hooks` for shared hooks.

Check the emitted module's Rojo path for each new component. Verify layout, safe areas, focus, and motion at the target device sizes. Use `roblox-ui-developer` when available.

## Server/client boundary

The Roblox authority model is unchanged by TypeScript: authoritative state and validation live on the server; the client handles input, display, prediction, and requests; Remote parameters are type- and permission-checked; DataStore writes are throttled, retried, and failure-handled.

## Verify

- Run the project's build and applicable local checks such as `rbxtsc`, `rojo sourcemap`, `selene`, or `stylua --check`. If the toolchain is unavailable, inspect source, imports and configuration, and flag any stale or missing output.
- Grade the evidence: executed in Studio, statically checked (build, typecheck, lint, analyze), prepared but not run, or unverified. Never present the latter three as a Studio pass.

## Output

- Changes: which `.ts` or `.tsx` files and behavior changed, and what Luau was generated.
- Server/client boundary: where authoritative logic lives.
- Remote/DataStore risk: interfaces added or changed.
- Verification: checks actually run, graded as above.
