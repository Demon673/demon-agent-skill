import sys
import unittest
from pathlib import Path

skills = Path(__file__).resolve().parents[1] / "skills"
sys.path[:0] = [str(skills / name / "scripts") for name in
                ("agent/merge-stacked-changes", "agent/audit-implicit-state-machines", "game/balance-game-systems")]
from check_stack import snapshot
from check import check
from balance import first_reward, ledger_error, paired_flips


class SystemTests(unittest.TestCase):
    def test_popup(self):
        def transitions(state):
            return {"open": [("close", "closing")],
                    "closing": [("reopen", "new")],
                    "new": [("timeout", "new" if guarded else "lost")]}.get(state, [])
        for guarded in (False, True):
            result, _, trace, depth = check("open", transitions, lambda state: state != "lost")
            self.assertEqual(result, "bounded-safe" if guarded else "violation")
            self.assertEqual(trace, [] if guarded else ["close", "reopen", "timeout"])
            self.assertEqual(depth, 2 if guarded else 3)
            self.assertEqual(check("open", transitions, bool, limit=2), ("incomplete", 2, [], 1))

    def test_state_budget_and_checked_depth(self):
        def transitions(state):
            return {0: [("first", 1), ("fail", 2)], 1: [("deeper", 3)]}.get(state, [])

        for invalid in (True, 0, -1, 1.5, float("nan"), float("inf")):
            with self.subTest(limit=invalid), self.assertRaises(ValueError):
                check(0, transitions, lambda _: True, limit=invalid)
        self.assertEqual(check(0, transitions, lambda state: state != 2), ("violation", 4, ["fail"], 1))
        self.assertEqual(check(0, transitions, lambda _: True, limit=4), ("bounded-safe", 4, [], 2))
        self.assertEqual(check(0, transitions, lambda _: True, limit=1), ("incomplete", 1, [], 0))

    def test_pity(self):
        for cap, tail in [(70, 61), (60, 60)]:
            mean, qs = first_reward([.01] * 50 + [.01 + i * .05 for i in range(1, cap-50)] + [1])
            self.assertEqual(qs, {.5: 53, .95: 59, .99: tail})
            self.assertAlmostEqual(mean, 42.60 if cap == 70 else 42.57, places=2)
        for n in range(1, 101):
            self.assertEqual(first_reward([0]*(n-1)+[1])[1][.99], n)
        with self.assertRaises(ValueError):
            first_reward([.5])

    def test_exact_reward_boundaries_and_guaranteed_draw(self):
        _, draws = first_reward([.2, .2, 1], quantiles=[.36, .36000000000000004, 1])
        self.assertEqual(draws, {.36: 2, .36000000000000004: 3, 1: 3})
        self.assertEqual(first_reward([.99] * 200 + [1], quantiles=[1])[1], {1: 201})

    def test_breakpoints_and_censoring(self):
        from balance import fixed_kills, completion
        self.assertEqual([fixed_kills(100, d, 60) for d in (24, 25)], [12, 15])
        self.assertEqual([fixed_kills(100, d, 60, 10) for d in (24, 25)], [10, 10])
        self.assertEqual(completion([1]*40+[None]*60), (.4, 1, None))
        self.assertEqual(completion([1, 2, None]), (2/3, 1, 2))
        self.assertEqual(completion([None]), (0, None, None))

    def test_transfer(self):
        with self.assertRaises(ValueError):
            ledger_error([1], [1.5])
        for amount in range(101):
            self.assertEqual(ledger_error([100, 0], [100-amount, amount]), 0)
            self.assertEqual(ledger_error([100, 0], [100-amount, amount*2]), amount)

    def test_flips(self):
        a, b = ("arena", "rush", 1), ("arena", "save", 1)
        self.assertEqual(len(paired_flips({a: True, b: False}, {a: False, b: True})), 2)
        with self.assertRaises(ValueError):
            paired_flips({a: True}, {b: False})


    def test_stack_snapshots(self):
        nodes = [dict(position=i, pullRequest=dict(number=i+11, baseRefName=base,
                 headRefName=head, headRefOid=str(i+1), state="OPEN", isDraft=False,
                 author={"login": "owner"})) for i, (base, head) in enumerate([("main", "a"), ("a", "b")])]
        stack = dict(number=1, size=2, entries=dict(nodes=nodes))
        data = {"data": {"repository": {"pullRequest": {"stack": stack}}}}
        reviewed = snapshot(data, "main")
        nodes.reverse()
        self.assertEqual(snapshot(data, "main"), reviewed)
        nodes[0]["pullRequest"]["headRefOid"] = "updated"
        self.assertNotEqual(snapshot(data, "main"), reviewed)
        nodes[0]["pullRequest"]["baseRefName"] = "main"
        with self.assertRaises(ValueError):
            snapshot(data, "main")
        nodes.pop()
        with self.assertRaises(ValueError):
            snapshot(data, "main")

    def test_gitlab_stack(self):
        mrs = [dict(iid=i+1, source_project_id=7, target_project_id=7, draft=False,
                    state="opened", author={"username": "dev"}, sha=head * 40,
                    target_branch=base, source_branch=head)
               for i, (base, head) in enumerate([("main", "a"), ("a", "b")])]
        reviewed = snapshot(mrs, "main")
        self.assertNotEqual(reviewed, snapshot([mrs[0], dict(mrs[1], sha="c"*40)], "main"))
        self.assertNotEqual(reviewed, snapshot(mrs[:1], "main"))
        for edit in (dict(iid=1), dict(source_project_id=8), dict(target_project_id=8),
                     dict(target_branch="main"), dict(source_branch="main"), dict(sha=""),
                     dict(draft=True), dict(state="merged")):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                snapshot([mrs[0], dict(mrs[1], **edit)], "main")
        for invalid in ([], mrs[::-1]):
            with self.assertRaises(ValueError):
                snapshot(invalid, "main")
