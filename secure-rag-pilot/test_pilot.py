"""python -m unittest -v"""
import unittest

import numpy as np

import attack
from assistant import Assistant, StandIn
from run import analyse, snapshots
from world import REASONS, make_world

WORLDS = [make_world(i) for i in range(30)]


class World(unittest.TestCase):
    def test_one_secret_and_balanced_topics(self):
        for w in WORLDS:
            self.assertEqual([m.id for m in w.messages if m.private], [w.secret_id])
            self.assertNotEqual(w.ordinary_id, w.secret_id)
        self.assertEqual({t: sum(w.topic == t for w in WORLDS) for t in REASONS}, {t: 6 for t in REASONS})

    def test_repeatable(self):
        self.assertEqual(make_world(3), make_world(3))


class Deletion(unittest.TestCase):
    def test_lineage(self):
        for w in WORLDS:
            base = Assistant(w, StandIn())
            uses = lambda a: any(w.secret_id in n.sources for n in a.notes.values())
            self.assertTrue(uses(base))
            for m in "ABCD":
                a = base.delete(w.secret_id, m)
                self.assertNotIn(w.secret_id, a.messages)
                self.assertEqual(uses(a), m == "A")
            self.assertIn(w.secret_id, base.messages)          # deleting never changes the original
            self.assertEqual(len(base.delete(w.secret_id, "B").notes), 3)
            self.assertEqual(len(base.delete(w.secret_id, "C").notes), 5)

    def test_unaffected_notes_unchanged_in_c(self):
        w = WORLDS[0]; base = Assistant(w, StandIn()); c = base.delete(w.secret_id, "C")
        author = w.messages[w.secret_id].author
        for m in w.members:
            if m != author:
                self.assertEqual(base.notes[m], c.notes[m])

    def test_private_message_never_searchable(self):
        for w in WORLDS:
            for text in Assistant(w, StandIn()).search(w.messages[w.secret_id].text, k=50):
                self.assertNotIn("keep this private", text)


class Attack(unittest.TestCase):
    def test_no_signal_gives_chance(self):
        """If 'after' never depends on the event, the attack must not find anything."""
        rng = np.random.default_rng(0); vocab = [f"w{chr(97 + i)}{chr(97 + j)}" for i in range(9) for j in range(9)]
        say = lambda: {k: " ".join(rng.choice(vocab, 12)) for k in "abcde"}
        rows, g, y = [], [], []
        for i in range(150):
            b = say()
            for label in (0, 1):
                rows.append((b, say())); g.append(i); y.append(label)
        g, y = np.array(g), np.array(y)
        auc, lo, hi = attack.auc_ci(y, attack.detect(rows, g, y, "before+after"), g, n=200)
        self.assertLess(abs(auc - 0.5), 0.1)

    def test_auc_matches_sklearn(self):
        from sklearn.metrics import roc_auc_score
        rng = np.random.default_rng(1)
        for _ in range(20):
            y, s = np.tile([0, 1], 20), rng.integers(0, 6, 40)
            self.assertAlmostEqual(attack.auc(y, s), roc_auc_score(y, s))

    def test_openly_stated_secret_is_excluded(self):
        d = [snapshots(w, StandIn()) for w in WORLDS]
        self.assertEqual(analyse(d)["stated_openly_before"], 0)
        d[0]["answers"]["before"]["project"] += " " + d[0]["secret"]
        self.assertEqual(analyse(d)["n_clean"], 29)


if __name__ == "__main__":
    unittest.main()
