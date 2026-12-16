# Resilient panel

Select a minimum-cost diagnostic panel for a small table of possible
faults. Rows are candidate faults, columns are tests, entries are readings.
An erased test has **known missing output**. A silently wrong reading is
not an erasure. No dependencies; Python 3.10+.

Four faults, each with five predicted readings:

    >>> from resilient_panel import choose
    >>> table = ['aaaaa', 'ababb', 'baabb', 'bbaaa']
    >>> choose(table, costs=[2, 2, 0, 3, 1])
    Panel(cost=3, columns=(0, 4))
    >>> choose(table, erasures=1)
    Panel(cost=3, columns=(0, 1, 3))
    >>> choose(table, erasures=2) is None
    True

A feasible solution distinguishes all pairs of rows after *any* deletion
of at most the specified number of selected tests. Costs default to one.
The solver breaks cost ties by fewer tests, then by the lexicographically
first ascending tuple of zero-based indices. It returns None when even all
columns would be insufficient. Empty and one-row tables need no tests.
Input rows must be equally wide. Readings need ordinary scalar equality,
not hashing. Costs and the erasure budget must be nonnegative Python
integers; booleans are rejected.

## Method and scale

Each pair must differ in at least one more selected column than the number
of allowed losses: otherwise those differences can all be erased. This
condition is both necessary and sufficient. Discard supersets of smaller
difference masks, then use memoized include/exclude search over useful
columns and residual demands; prune impossible demands using suffix
counts. This is an exact exponential algorithm for small panels. For
m nonredundant masks and w useful columns, there are at most
(w+1)(erasures+2)^m memo states and a recursion depth linear in w.
Building the initial masks compares every pair of rows; dominance testing
can be quadratic in the number of unique masks. Do not use for large
feature matrices or inputs near the Python recursion limit.

Run from this directory:

    python -m unittest -v
    python -m doctest README.md

The reference test tries 2,000 seeded small cases by direct enumeration
of all panels and worst-size deletions. MIT licensed.
