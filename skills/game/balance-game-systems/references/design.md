# Work backwards from a target

## Combat and equipment

For fixed damage D and health H, exactly k hits requires H/k ≤ D < H/(k−1) for k > 1.
For H = 100 and four hits the integer range is 25–33. Apply armor, rounding and caps
in runtime order before solving. Include first-hit delay, cooldowns, travel, overkill
and downtime. Recalculate immediately below and above each breakpoint. For random
damage, carry remaining health between attacks instead of dividing by mean damage.

With 60 attacks, damage 24 → 25 changes kills from 12 to 15 if enemies immediately
respawn. A supply of ten available targets caps both at ten. Check whether the new
bottleneck shifts to spawning, inventory, stamina or spending. Compare gear at equal
acquisition cost. Exercise equip, swap and undo against the same starting state,
allowing for explicit persistent effects.

## Progression and economy

From the target sessions to an upgrade, integrate net usable rewards over those
sessions. Include unlock prerequisites and competing recipes. Compute balances at
each step to detect stalls hidden by an acceptable final total. A required payment
before the first income may make all positive long-run rates irrelevant.

For the closed set of accounts, reconcile ending minus starting balances with issuance
minus destruction, per currency. Record transfers twice with opposite signs. Include
fees in the recipient balance or as a sink, never both. Check retry and cancellation
prefixes for double grants. Track actual spending separately from listed prices.
Measure price changes on a comparable basket before claiming inflation.

Check extracted inputs by hand, with project tests, or with the optional Python helpers in [balance.py](../scripts/balance.py). Use `fixed_kills(health, damage, attacks, supply)` for a bounded supply and `ledger_error(before, after, issued, destroyed)` with integer balance sequences. Keep game formulas, target data and adapters in the game project.
