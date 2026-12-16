"""Compare against explicit column deletions, not the planner's constraints."""
import random
import unittest
from itertools import combinations
from resilient_panel import Panel, choose


def brute(matrix, costs, e):
    candidates = []
    for size in range(len(costs)+1):
        for cols in combinations(range(len(costs)),size):
            # Removing exactly min(e, size) suffices: adding columns cannot
            # make two rows agree if they were already distinguished.
            if all(len({tuple(row[j] for j in keep) for row in matrix}) == len(matrix)
                   for keep in combinations(cols, max(0, size-e))):
                candidates.append((sum(costs[j] for j in cols),size,cols))
    if not candidates:
        return None
    cost,_,columns = min(candidates)
    return Panel(cost, columns)


class TestPanel(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(choose([]), Panel(0, ()))
        self.assertEqual(choose([], costs=[1,1]), Panel(0, ()))
        self.assertEqual(choose([[]],erasures=10), Panel(0, ()))
        self.assertIsNone(choose([[],[]]))
        self.assertIsNone(choose(['a','a']))

    def test_ties(self):
        self.assertEqual(choose(['abc','xyz'],costs=[1,0,0]),Panel(0,(1,)))
        self.assertEqual(choose(['abc','xyz'],erasures=1),Panel(2,(0,1)))

    def test_rare_columns(self):
        rows=['aaaaa','ababb','baabb','bbaaa']
        self.assertEqual(choose(iter(rows),costs=iter([2,2,0,3,1])), Panel(3,(0,4)))
        self.assertEqual(choose(rows,erasures=1),Panel(3,(0,1,3)))
        self.assertIsNone(choose(rows,erasures=2))

    def test_nonhashable(self):
        self.assertEqual(choose([[[0],{}],[[1],{}]]), Panel(1,(0,)))

    def test_invalid(self):
        for matrix, opts in [(['a','bc'],{}), (['a'],{'costs':[]}),
                             (['a'],{'costs':[True]}), ([],{'erasures':-1}),
                             (['z'],{'costs':[-1]}), ([],{'erasures':1.5})]:
            with self.assertRaises(ValueError):
                choose(matrix, **opts)

    def test_random(self):
        rng=random.Random(301073)
        for _ in range(2000):
            width=rng.randrange(8)
            rows=[[rng.randrange(3) for _ in range(width)] for _ in range(rng.randrange(7))]
            prices=[rng.randrange(5) for _ in range(width)]
            erasures=rng.randrange(3)
            self.assertEqual(choose(rows,costs=prices,erasures=erasures),brute(rows,prices,erasures))

if __name__ == '__main__':
    unittest.main()
