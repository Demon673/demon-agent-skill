"""Breadth-first safety check. Supply hashable states and finite successors."""


def check(initial, transitions, invariant, *, limit=10000):
    if type(limit) is not int or limit < 1:
        raise ValueError("limit must be a positive integer")
    parents = {initial: None}
    queue = [(initial, 0)]
    truncated = False
    for state, depth in queue:
        if not invariant(state):
            trace = []
            while parents[state] is not None:
                state, event = parents[state]
                trace.append(event)
            return "violation", len(parents), trace[::-1], depth
        for event, target in transitions(state):
            if target in parents:
                continue
            if len(parents) == limit:
                truncated = True
                continue
            parents[target] = state, event
            queue.append((target, depth + 1))
    return "incomplete" if truncated else "bounded-safe", len(parents), [], depth
