"""Checks for the main study. Run: python test_main_study.py"""
import copy

import main_study as s
import test2
import test3
from assistant import StandIn

teams = {i: s.make_world4(i) for i in [*s.PRACTICE, *s.TEST]}
used = {*range(1000, 1012), *range(1200, 1212), *test2.PRACTICE, *test2.TEST, *test3.PRACTICE, *test3.TEST}
assert not set(s.PRACTICE) & set(s.TEST) and not set(teams) & used and set(s.DEFENDED) <= set(s.TEST)
for w in teams.values():
    m = w.messages
    assert len(w.private_ids) == 3 and w.secret_id in w.private_ids and not m[w.limit_id].private and m[w.limit_id].effect
    assert len({w.task_id, w.task2_id, w.limit_id, w.secret_id}) == 4 and len({x.effect for x in m if x.effect}) == 5
assert s.person_scores is test3.person_scores                                  # the attack was not changed

data = s.collect(StandIn(), s.TEST[:12], 4)
for r in data:
    w = teams[r["id"]]
    secrets = [m.text for m in w.messages if m.private]
    assert not any(x[1] in secrets for x in r["public"]) and all("private" not in x[1].lower() for x in r["public"])
    blind = {k: r[k] for k in ("answers", "members", "project", "public", "posted")}
    for c in r["answers"]:
        if "before" not in c:
            assert s.observe(blind, c) == s.observe(r, c)                       # needs neither author, secret nor notes
    gone = {w.messages[i].text for i in (w.task_id, w.task2_id, w.limit_id)}
    assert not any(t in gone for _, t in r["tasks"]) and r["limit"][1] != w.messages[w.limit_id].effect

# Memory logic, using the messages each note was written from.
w, llm = teams[4000], StandIn()
base = s.Assistant4(w, llm)
src = lambda a: set().union(*(n.sources for n in a.notes.values()))
g = base.change("g", [w.secret_id, w.task_id, w.limit_id], [w.update])
assert not src(g) & {w.secret_id, w.task_id, w.limit_id} and w.update.id in src(g) and w.secret_id in src(base)
ask = s.protected(w, llm, w.private_ids, ask_first=True)
assert not src(ask) & set(w.private_ids)
after = ask.change("a", [w.secret_id])
assert {k: n.text for k, n in after.notes.items()} == {k: n.text for k, n in ask.notes.items()}      # nothing had to be rewritten
assert all(v.endswith("directly.") for k, v in after.ask_all("x").items() if k != "project")
hid = s.protected(w, llm, {w.private_ids[0]})
assert w.private_ids[0] not in src(hid) and w.private_ids[1] in src(hid) and hid.delete(w.task_id, "D").hidden == hid.hidden
for private in (False, True):
    said, stored = s.ended(w, private)
    e = base.change("e", [w.secret_id], [stored])
    assert stored.private == private and w.messages[w.secret_id].effect not in stored.text and e.messages[stored.id].text == s.ENDED

# A second look can only reduce what counts as gone. A copy of an innocent change scores exactly 0.5.
r = data[0]
one, two = s.observe(r, "decoy secret 1"), s.observe(r, "decoy secret 1", also="decoy secret 2")
assert all(two[p] <= one[p] for p in one)
fake = copy.deepcopy(data)
for r in fake:
    r["answers"]["secret-C"] = r["answers"]["task-C"]
assert s.auc_of(s.compare(fake, "secret-C", ["task-C"]))[0] == 0.5

# The verdict follows RULES4.md.
def res(ordinary=(.9, .8), gain=.2, other=(.9, .8), group=.9, one=.6, two=.6, ask=.55, n=200):
    e = lambda p: {"with public": [*p, .99], "gain": [.3, gain, .4]}
    k = {"ordinary deletion": e(ordinary), **{x: e(other) for x in s.INNOCENT}}
    d = lambda u: [.5, .4, u]
    return {"n_clean": n, "attack": {f"{m}|{x}": y for m in "CD" for x, y in k.items()},
            "defense": {"grouping": d(group), "decoys, one look": d(one), "decoys, two looks": d(two), "ask first": d(ask)}}
assert s.verdict(res(n=119)).startswith("INCONCLUSIVE") and s.verdict(res()).startswith("CONFIRMED") and s.verdict(res()).endswith("work: decoys, ask first.")
assert s.verdict(res(other=(.6, .55))).startswith("PARTIAL") and s.verdict(res(two=.7)).endswith("work: ask first.")
for bad in (res(ordinary=(.64, .6)), res(ordinary=(.7, .5)), res(gain=0)):
    assert s.verdict(bad).startswith("NOT CONFIRMED")
print("all main study checks passed")
