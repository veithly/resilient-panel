"""Select low-cost diagnostic tests that remain identifying after erasures."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations


@dataclass(frozen=True)
class Panel:
    cost: int
    columns: tuple[int, ...]


def _nat(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return value


def choose(rows, *, costs=None, erasures=0):
    """Return the exact canonical minimum, or None if identification is impossible.

    Row identity is by index. Entries must have ordinary scalar equality.
    Minimize (total cost, number of columns, tuple of increasing indices).
    With no rows, costs supply the width (default zero).
    """
    data = [tuple(row) for row in rows]
    prices = None if costs is None else tuple(_nat(x, 'cost') for x in costs)
    width = len(data[0]) if data else len(prices or ())
    if prices is None:
        prices = (1,)*width
    if len(prices) != width or any(len(row) != width for row in data):
        raise ValueError("inconsistent width")
    need = 1 + _nat(erasures, 'erasures')
    if len(data) < 2:
        return Panel(0, ())
    if need > width:
        return None

    # Each hypothesis pair needs 'need' selected distinguishing tests.
    # Only inclusion-minimal difference sets can constrain the optimum.
    unique = set()
    for left, right in combinations(data, 2):
        mask = sum(1 << j for j, (x,y) in enumerate(zip(left, right)) if x != y)
        if mask.bit_count() < need:
            return None
        unique.add(mask)
    constraints = []
    for mask in sorted(unique, key=lambda x: (x.bit_count(), x)):
        if not any(mask & other == other for other in constraints):
            constraints.append(mask)

    # Traverse useful tests in index order. Suffix counts identify
    # impossible residual demand vectors and force necessary inclusions.
    ids = [j for j in range(width) if any(mask >> j & 1 for mask in constraints)]
    remaining = [tuple((m >> j).bit_count() for m in constraints)
                 for j in ids + [width]]

    @lru_cache(maxsize=None)
    def solve(pos, demand):
        if not any(demand):
            return (0, 0, ())
        if any(need > have for need, have in zip(demand, remaining[pos])):
            return None
        j = ids[pos]
        rest = tuple(max(0, d - (m >> j & 1)) for m,d in zip(constraints,demand))
        best = solve(pos+1, demand)
        if rest != demand:
            suffix = solve(pos+1, rest)
            if suffix is not None:
                cost, size, cols = suffix
                take = (prices[j]+cost, size+1, (j,)+cols)
                if best is None or take < best:
                    best = take
        return best

    out = solve(0, (need,)*len(constraints))
    return None if out is None else Panel(out[0], out[2])
