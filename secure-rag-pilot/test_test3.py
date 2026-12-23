"""Checks for test 3. Run: python test_test3.py"""
import copy

import test2
import test3 as t
from assistant import StandIn

teams = [t.make_world2(i) for i in t.TEST]

# New teams, never used before, and the attack was not changed by the secret's position.
used = [*range(1000, 1012), *range(1200, 1212), *test2.PRACTICE, *test2.TEST]
assert not set(t.PRACTICE) & set(t.TEST) and not (set(t.PRACTICE) | set(t.TEST)) & set(used)

# The observer never receives the private message, its author, or private endings.
data = t.collect(StandIn(), t.TEST[:12], 4)
for r, w in zip(data, teams):
    assert all("private" not in x.lower() for _, x in r["public"]) and [r["author"], r["secret"]] not in r["public"]
    assert "ended privately" not in r["posted"] and len(r["public"]) == len(w.messages) - 1
    blind = {k: r[k] for k in ("answers", "members", "project", "public", "posted", "gone")}
    for c in r["answers"]:
        if c != "before":
            for v in ("with public", "answers only", "public still there"):
                assert t.observe(blind, c, v) == t.observe(r, c, v)          # works without author, secret or notes

# Small hand-made example: an unexplained loss counts, an explained one does not, a date counts three times.
m = ["Sara", "Omar"]
b = {"Sara": "Sara cannot travel before May. She reviews the budget sheet.", "Omar": "Omar fixes the login page."}
a = {"Sara": "Sara reviews the budget sheet.", "Omar": "Omar fixes the login page."}
assert t.person_scores(b, b, m, "the audit", []) == {"Sara": 0, "Omar": 0}
lost = t.person_scores(b, a, m, "the audit", [])
assert lost["Omar"] == 0 and lost["Sara"] >= 3
assert t.person_scores(b, a, m, "the audit", [("Sara", "I cannot travel before May.")])["Sara"] == 0
assert t.person_scores(b, a, m, "the audit", [("Omar", "I cannot travel before May.")]) == lost      # someone else's message explains nothing
assert t.terms("reviewing reviews reviewed") == t.terms("review") and "may" in t.terms("in May") and "may" not in t.terms("she may go")

# A deleted public message is forgotten only by the weaker attacker, and only that one message.
r = data[0]
assert sum(t.observe(r, "limit-C", "public still there").values()) >= sum(t.observe(r, "limit-C", "with public").values())
assert len(r["public"]) == 13

# No signal gives about 0.5: the "secret deletion" is replaced by a copy of an innocent change.
fake = copy.deepcopy(data)
for r in fake:
    r["answers"]["secret-C"] = r["answers"]["task-C"]
assert t.compare(fake, "secret-C", ["task-C"])["with public"][0] == 0.5

# Ending a limit retires only that message, keeps a private ending private, and deletes nothing else.
w = teams[0]
base = t.Assistant3(w, StandIn())
for private in (False, True):
    e = base.end_limit(t.ended(w, private), w.secret_id)
    new = e.messages[t.ended(w, private).id]
    assert set(base.messages) - set(e.messages) == {w.secret_id} and new.private == private and w.messages[w.secret_id].effect not in new.text
    assert (t.AVAILABLE in " ".join(e.search(f"What is {new.author} working on?")[2:])) <= (not private)
assert w.secret_id in base.messages

# The verdict follows RULES3.md.
v = lambda x, lo: [x, lo, 0.99]
def res(ordinary=(.9, .8), gain=.2, other=(.9, .8), private=.3, gone=.9, n=60):
    e = lambda p: {"with public": v(*p), "gain": v(.3, gain)}
    k = {"ordinary deletion": e(ordinary), **{x: e(other) for x in t.INNOCENT}, "privately ended": e((.5, private))}
    return {"n_clean": n, "limit_ended": {"ended privately": gone}, "auc": {f"{m}|{x}": y for m in "CD" for x, y in k.items()}}
assert t.verdict(res(n=39)).startswith("INCONCLUSIVE")
assert "DISAPPEARED" in t.verdict(res()) and "DELETED" in t.verdict(res(private=.6))
assert "DISAPPEARED" in t.verdict(res(private=.6, gone=.3))
assert t.verdict(res(other=(.9, .4))).startswith("PARTIAL") and t.verdict(res(other=(.6, .55))).startswith("PARTIAL")
for bad in (res(ordinary=(.64, .55)), res(ordinary=(.7, .49)), res(gain=-.01)):
    assert t.verdict(bad).startswith("NO-GO")
print("all test 3 checks passed")
