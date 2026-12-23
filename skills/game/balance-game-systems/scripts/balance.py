"""Small independent oracles for game rule tests."""

from fractions import Fraction


def first_reward(chances, quantiles=(.5, .95, .99)):
    """Compare configured decimal probabilities exactly, indexed from draw one."""
    survival = Fraction(1)
    mean = 0.0
    draws = {}
    targets = {q: 1 - Fraction(str(q)) for q in quantiles}
    if any(not 0 < q <= 1 for q in targets):
        raise ValueError("quantiles must be in (0,1]")
    for n, chance in enumerate(chances, 1):
        if not 0 <= chance <= 1:
            raise ValueError("invalid probability")
        mean += survival
        survival *= 1 - Fraction(str(chance))
        for q, tail in targets.items():
            if survival <= tail:
                draws.setdefault(q, n)
        if chance == 1:
            return mean, draws
    raise ValueError("missing guarantee")


def ledger_error(before, after, issued=0, destroyed=0):
    """Nonzero means the closed ledger failed to reconcile, in integer units."""
    before, after = tuple(before), tuple(after)
    if any(type(value) is not int for value in (*before, *after, issued, destroyed)):
        raise ValueError("use integer ledger units")
    return sum(after) - sum(before) - issued + destroyed


def paired_flips(before, after):
    """Inputs map unique (scenario, policy, seed) tuples to win booleans."""
    if not before or before.keys() != after.keys():
        raise ValueError("need complete paired outcomes")
    if any(type(win) is not bool for runs in (before, after) for win in runs.values()):
        raise ValueError("expected win booleans")
    return {key: (win, after[key]) for key, win in before.items() if win != after[key]}


def fixed_kills(health, damage, attacks, supply=None):
    """Integer damage with no overkill carry and immediate replacement."""
    if any(type(x) is not int or x < 1 for x in (health, damage)):
        raise ValueError("health and damage must be positive integers")
    if any(type(x) is not int or x < 0 for x in (attacks, supply if supply is not None else 0)):
        raise ValueError("invalid attack or spawn budget")
    kills = attacks // ((health + damage - 1) // damage)
    return kills if supply is None else min(kills, supply)


def completion(times):
    """At a shared deadline, None means unfinished. P50 is the first time reaching 50%."""
    import math
    times = list(times)
    finished = sorted(t for t in times if t is not None)
    if not times or any(not math.isfinite(t) or t < 0 for t in finished):
        raise ValueError("expected a nonempty cohort with finite nonnegative durations")

    def p50(count):
        return finished[(count - 1) // 2] if count and len(finished) * 2 >= count else None

    return len(finished) / len(times), p50(len(finished)), p50(len(times))
