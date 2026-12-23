---
name: unreal-blueprint-analyzer
description: Use for read-only investigation of Unreal Engine Blueprint assets, graph exports, dependencies, and runtime behavior. General C++ debugging without a Blueprint connection is outside this scope.
---

# Unreal Blueprint Analyzer

Match the tools and export format to the project's Unreal version.

## Core rules

- Do not edit `.uasset`, `.umap`, `.navmesh`, or other Unreal binary assets directly.
- Separate confirmed fact from inference. Label evidence sources as source, docs, references, binary strings, or editor exports.
- Prefer the most reliable source available: official editor exports, Commandlets, user-provided screenshots, or JSON.
- If the user asks to modify a Blueprint, give safe editor steps or a scriptable editor/export pipeline, not a binary patch.

## Parsing method

Prefer structured parsers over raw string grepping:

- CUE4Parse (the .NET library behind FModel) for `.uasset`, `.umap`, and `.pak` package structure.
- UAssetAPI for Blueprint Kismet bytecode and expression graphs.
- FModel as a ready-made viewer and exporter.

When structured evidence is unavailable, use a read-only strings tool or run `python scripts/extract_uasset_strings.py ASSET_PATH --json --limit 30` from this skill's directory with the actual asset path. Compare each list with `category_counts` to see what was omitted. Increase `--limit` for more entries per category or omit it for complete JSON. `--min` filters both ASCII and UTF-16LE runs of printable ASCII characters.

If you cannot inspect the binary, use available graph screenshots, logs, and source references. Name the unverified graph links and the editor view or export needed to confirm them.

## Workflow

1. Identify the asset path and type: Actor Blueprint, UI Widget, Behavior Tree Task, Data Asset, Map, or unknown.
2. Locate relevant source, config, and documentation using the asset path, generated class, or parent class. Follow the project's scripting language and plugin conventions.
3. Use the parsing method above to identify referenced assets, components, Widgets, variables, events, functions, Delegates, RPCs, Gameplay Tags, Blackboard keys, Input Actions, Data Table rows, sockets, and animations.
4. Cross-check these clues against implementation, configuration, and editor exports. Binary strings alone give weak evidence of behavior. Report confidence and concrete editor checks for any unresolved execution flow.

## Output format

Unless the user specifies otherwise, use this structure:

- Asset: path, inferred type, and related source/config/export paths.
- Purpose: what the Blueprint most likely does, with a confidence level.
- Evidence: grouped into confirmed source/doc evidence and binary-string inference.
- Runtime contracts: component names, Widget names, fields, Blackboard keys, RPCs, asset paths, and save/sync fields the runtime depends on.
- Risks / Unknowns: what static binary analysis cannot prove.
- Editor follow-up: specific items to re-check in the Blueprint editor, or safe manual changes.
