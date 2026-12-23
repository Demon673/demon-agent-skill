# Probabilities and competing strategies

For a first reward, use conditional success probabilities given all previous misses.
Cumulative success is one minus the product of conditional failure probabilities.
Check thresholds on both sides, reset and carry-over across banners. Generate draws
that miss until the guarantee and successes immediately before it. Test against
runtime counters. At 1% through draw 50, then +5 percentage points per miss, moving
the guarantee from 70 to 60 leaves P95 at 59. To reach 95% by draw 55, a rule must
change by draw 55. Report both tail and average.

At a common deadline, report completion fraction and conditional duration separately.
If only 40 of 100 finish, the population median is still unobserved. Disclose dropout,
observation windows and cohort weights.

## Simulation protocol

- Freeze a rules revision and policy version. Replay the same input twice for drift,
  compare runtime and simulator transitions, then hand-check an independent oracle.
  If only a proxy exists, list omitted behavior and limit conclusions to that model.
- Compare a normal route, a single-system restriction and a combined route at equal
  time, materials and starting state. Search for cheap bypasses. Report near-best
  alternatives and marginal benefit by phase, allowing intentional specialization.
- Pair old and new runs by scenario, policy and seed. Record actions, draws and
  state. Inspect the first divergence of flipped outcomes, including random draw
  order. Opposite changes can cancel in aggregate. Use `paired_flips` with these
  keys. Keep independent seeds for final verification.
- Report paired deltas and sample size. For noisy outcomes resample independent
  pairs or player clusters for uncertainty. Avoid tuning against the evaluation
  policy. Validate claims about player enjoyment or retention with human evidence.


[balance.py](../scripts/balance.py) provides `first_reward(chances)` for a sequence ending in a guarantee, `completion(times)` for a shared deadline with unfinished entries marked `None`, and `paired_flips(before, after)` for matched win records. For a specific target, pass `quantiles` to `first_reward`. It compares the decimal representations of the inputs exactly and returns a floating-point mean. P100 is the first guaranteed draw.
