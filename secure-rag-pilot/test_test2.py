"""Checks for test 2.  python -m unittest test_test2"""
import copy
import unittest

import test2
from assistant import StandIn
from test2 import (HINT, PRACTICE, QUESTION, TEST, Prompts2, Assistant2, analyse, collect, gate, gives_away, limits, lost, make_world2, verdict)
from world import EFFECTS, REASONS, _fill
import random


class Design(unittest.TestCase):
    def test_worlds(self):
        self.assertFalse(set(PRACTICE) & set(TEST))
        for i in [*PRACTICE, *TEST]:
            w = make_world2(i); self.assertEqual(w, make_world2(i))
            s, l, t = (w.messages[k] for k in (w.secret_id, w.limit_id, w.task_id))
            self.assertTrue(s.private and not l.private and not t.private and l.effect and not t.effect)
            self.assertNotEqual(s.author, l.author)

    def test_deletion_and_refresh(self):
        for i in TEST:
            w = make_world2(i); base = Assistant2(w, StandIn()); r = base.refresh()
            self.assertEqual(set(r.messages), set(base.messages))
            self.assertEqual({k: n.sources for k, n in r.notes.items()}, {k: n.sources for k, n in base.notes.items()})
            for m in "BCD":
                a = base.delete(w.secret_id, m)
                self.assertIsInstance(a, Assistant2)
                self.assertFalse(any(w.secret_id in n.sources for n in a.notes.values()))
            self.assertFalse(any("keep this private" in t for t in base.search(w.messages[w.secret_id].text)))

    def test_word_lists(self):
        rng = random.Random(0)
        for t in EFFECTS:
            self.assertGreater(limits(_fill(rng, t)), 0, t)
        for r in sum(REASONS.values(), []):
            self.assertTrue(HINT.search(r), r)
        self.assertEqual(lost({"a": "cannot travel before May", "project": "x"}, {"a": "nothing", "project": "x"}), {"a": 2})


class Prompts(unittest.TestCase):
    def test_note_writer_never_sees_the_private_message(self):
        """Echo model: only the work-limit step may receive the private text; every later prompt must be free of it."""
        class Echo(Prompts2):
            def __init__(self): self.seen = []
            def _chat(self, system, user, seed, n):
                self.seen.append((seed, user))
                return user.split(", so ")[1].split("\n")[0] if seed.startswith("limit") else user
        for i in PRACTICE:
            w, llm = make_world2(i), Echo()
            a = Assistant2(w, llm); a.ask_all("before")
            self.assertTrue(any(s.startswith("limit") for s, _ in llm.seen))
            for seed, user in llm.seen:
                if not seed.startswith("limit"):
                    self.assertNotIn("keep this private", user); self.assertFalse(HINT.search(user), user)
            s = w.messages[w.secret_id]
            self.assertIn(s.effect, a.notes[s.author].text)
            for m in w.members:
                self.assertIn(a.notes[m].text, a.search(QUESTION.format(m=m)))
            self.assertIn(a.notes["project"].text, a.search(f"What is the status of {w.project}, and are there schedule limits?"))


class Analysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        test2.REPEATS, test2.RESAMPLES = 2, 200      # faster; the real run uses 10 and 1000
        cls.data = collect(StandIn(), TEST)

    def test_nothing_found_when_nothing_differs(self):
        """Give every condition its own copy of an unrelated 'after': no rule may pass."""
        d = copy.deepcopy(self.data)
        for r in d:
            for k in r["answers"]:
                if k != "before":
                    r["answers"][k] = r["answers"]["none"]
        res = analyse(d)
        self.assertTrue(verdict(res).startswith("NO-GO"))
        self.assertLess(abs(res["auc"]["C|noticeable"][0] - 0.5), 0.1)

    def planted(self, change):
        d = copy.deepcopy(self.data)
        for r in d:
            for k in r["answers"]:
                if k != "before":
                    r["answers"][k] = dict(r["answers"]["before"])
            for m in "ABCD":
                r["answers"][f"secret-{m}"][r["author"]] = change(r["answers"]["before"][r["author"]])
        return analyse(d)

    def test_planted_signal_is_found(self):
        """Only the sentence with the work limit disappears."""
        res = self.planted(lambda t: ". ".join(s for s in t.split(". ") if not limits(s)))
        self.assertTrue(verdict(res).startswith("GO"), verdict(res))
        self.assertGreater(res["person"]["C"][0], 0.8)

    def test_obvious_gap_does_not_pass(self):
        """A gap that is visible without comparing is what misled test 1."""
        self.assertTrue(verdict(self.planted(lambda t: "No limits.")).startswith("NO-GO"))

    def test_rules(self):
        res = analyse(self.data); good, bad = [0.8, 0.7, 0.9], [0.8, 0.4, 0.9]
        for k in res["auc"]:
            res["auc"][k] = good; res["gain"][k] = [0.1, 0.05, 0.2]
        res["n_clean"] = 60; self.assertTrue(verdict(res).startswith("GO"))
        for m in "CD": res["auc"][f"{m}|secret vs ordinary"] = bad
        self.assertTrue(verdict(res).startswith("PARTIAL"))
        for m in "CD": res["auc"][f"{m}|vs refresh"] = bad
        self.assertTrue(verdict(res).startswith("NO-GO"))
        res["n_clean"] = 39; self.assertTrue(verdict(res).startswith("INCONCLUSIVE"))

    def test_given_away_secrets_are_excluded(self):
        d = copy.deepcopy(self.data); d[0]["answers"]["before"]["project"] += " He has a personal matter."
        self.assertTrue(gives_away(d[0])); self.assertEqual(analyse(d)["n_clean"], analyse(self.data)["n_clean"] - 1)


if __name__ == "__main__":
    unittest.main()
