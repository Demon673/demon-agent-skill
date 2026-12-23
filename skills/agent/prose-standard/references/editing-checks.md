# Before-and-after checks

Use these checks when a shorter passage might change what a reader can infer.

| Original fact | Risky edit | What a reader loses |
|---|---|---|
| The caller closes the stream after the last callback. | Close the stream after use. | Responsibility and the earliest safe time to close. |
| The worker may coalesce writes within one transaction. | The worker coalesces writes. | The distinction between permission and guarantee, and the transaction limit. |
| A failed write leaves the prior file readable. | A failed write returns an error. | The old file's availability. The rewrite also introduces an unverified return value. |
| The measured maximum was 48 KiB across 200 samples. | The maximum is 48 KiB. | The sample size and the distinction between an observation and a hard limit. |

## Check placement

Read the passage from its point of use. A caller needs to know who closes the stream even if the architecture guide explains the callback lifecycle. Keep that fact locally and link to the guide for the rationale.

## Check the rendered result

If a catalog extracts only the first sentence, read that sentence on its own. Check that references still resolve, examples match the documented behavior and paired translations convey the same limits. Leave unresolved claims explicit.
