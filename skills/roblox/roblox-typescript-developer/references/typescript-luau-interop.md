# TypeScript-to-Luau Interop

Idioms that differ between TypeScript source and the Luau that roblox-ts emits. Consult this when a roblox-ts change touches indexing, callbacks, tuples, imports, or the Rojo path map.

## Indexing

Index TypeScript arrays from zero. Check the declared API for explicit numeric indices and inspect emitted Luau at interop boundaries before adjusting offsets. Access Instance properties and methods through their `@rbxts/types` declarations.

## Multiple return values

Luau functions can return multiple values; TypeScript expresses them with `LuaTuple<[A, B]>`. Unpack the tuple through the roblox-ts helpers rather than assuming an array.

## Callbacks vs methods

Some Roblox API methods behave differently when wrapped as TypeScript functions; preserve the Luau call semantics (including colon-call method receivers) when the generated code depends on `self`/`this`.

## Imports and Rojo paths

Trace each emitted `require` through the compiler output directory and Rojo tree to confirm the target Instance.
