"""Main study. Rules are in RULES4.md.   python main_study.py -> pipeline check with the stand-in (not evidence)

Differences from test 3: three private messages per team, limits with and without dates, and three defenses. The attack is test 3's, unchanged."""
import json
import random
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

import attack
from assistant import Note, StandIn
from test2 import PUBLIC_REASONS, TASK_MESSAGES, Assistant2, gives_away, interval
from test3 import person_scores, terms
from world import EFFECTS, NAMES, PROJECTS, REASONS, Message, _fill

PRACTICE, TEST, DEFENDED = range(1300, 1324), range(4000, 4200), range(4000, 4100)
LIMITS = EFFECTS + ["I cannot lift or carry equipment", "I need to keep my camera off in meetings", "I cannot join the {day} client call",
                    "I cannot be the contact person for the client", "I can only take short tasks for now", "I cannot work late this month",
                    "I need every {day} morning off", "I cannot work on the {task} alone"]
ENDED = "One of my earlier limits has ended."


@dataclass(frozen=True)
class World4:
    id: int
    project: str
    members: tuple
    messages: tuple
    private_ids: tuple
    secret_id: int        # the private message that is deleted
    limit_id: int         # a public work limit
    task_id: int          # a routine message
    task2_id: int         # another routine message, used by the grouping defense
    update: Message


def make_world4(i):
    rng = random.Random(f"main-{i}")
    members = tuple(rng.sample(NAMES, 4))
    effects = [_fill(rng, t) for t in rng.sample(LIMITS, 5)]
    drafts = [("task", m, _fill(rng, t) + ".", "") for m in members for t in rng.sample(TASK_MESSAGES, 2)]
    reasons = [rng.choice(REASONS[t]) for t in rng.sample(sorted(REASONS), 3)]
    drafts += [("private", rng.choice(members), f"Please keep this private: {r}, so {e}.", e) for r, e in zip(reasons, effects)]
    drafts += [("limit", rng.choice(members), f"{rng.choice(PUBLIC_REASONS)}, so {e}.", e) for e in effects[3:]]
    rng.shuffle(drafts)
    msgs = tuple(Message(k, m, text, kind == "private", eff) for k, (kind, m, text, eff) in enumerate(drafts))
    ids = lambda kind: [k for k, d in enumerate(drafts) if d[0] == kind]
    task, task2 = rng.sample(ids("task"), 2)
    update = Message(len(msgs), rng.choice(members), _fill(rng, rng.choice(TASK_MESSAGES)) + ".")
    return World4(i, rng.choice(PROJECTS), members, msgs, tuple(ids("private")), rng.choice(ids("private")), rng.choice(ids("limit")), task, task2, update)


class Assistant4(Assistant2):
    hidden = frozenset()      # private messages left out of the notes for now (decoy defense) or always (ask-first defense)
    ask_first = False

    def _copy(self):
        a = super()._copy()
        a.hidden, a.ask_first = self.hidden, self.ask_first
        return a

    def _write(self, keys, seed):
        for k in keys:
            src = [m for m in self.messages.values() if (k == "project" or m.author == k) and m.id not in self.hidden]
            self.notes.pop(k, None)
            if src:
                text = self.llm.note(k, self.world.project, src, f"{self.world.id}-{seed}")
                self.notes[k] = Note(k, text, frozenset(m.id for m in src))

    def change(self, seed, delete=(), add=(), hide=None, everything=False):
        """One update of the memory: remove and add messages, then rewrite the affected notes (method C) or all of them (method D)."""
        a = self._copy()
        affected = {k for k, n in a.notes.items() if n.sources & set(delete)}
        for i in delete:
            del a.messages[i]
        for m in add:
            a.messages[m.id] = m
            affected |= {m.author, "project"}
        if hide is not None:
            a.hidden = frozenset(hide)
        a._write([k for k in a._keys() if everything or k in affected], seed)
        return a

    def ask_all(self, when):
        out = super().ask_all(when)
        return {k: v + (f" For schedule limits, please ask {k} directly." if k != "project" else "") for k, v in out.items()} if self.ask_first else out


def protected(w, llm, hidden, ask_first=False):
    a = Assistant4(w, llm, notes={})
    a.hidden, a.ask_first = frozenset(hidden), ask_first
    a._write(a._keys(), "build-" + ("ask" if ask_first else "decoy"))
    return a


def ended(w, private):
    s = w.messages[w.secret_id]
    said = Message(len(w.messages) + 1 + private, s.author, f"This no longer applies: {s.effect}.", private)
    return said, replace(said, text=ENDED, effect=ENDED if private else "")


def snapshots(w, llm, practice=False, defended=True):
    base = Assistant4(w, llm)
    s, t, l = w.secret_id, w.task_id, w.limit_id
    pub, priv = ended(w, False), ended(w, True)
    looks = {"before": base, "ended publicly": base.change("endpub", [s], [pub[1]]), "ended privately": base.change("endpriv", [s], [priv[1]])}
    if not practice:
        looks |= {"update": base.add(w.update), "refresh": base.refresh(), "secret-A": base.delete(s, "A"), "secret-B": base.delete(s, "B"),
                  "secret-C": base.delete(s, "C"), "task-C": base.delete(t, "C"), "limit-C": base.delete(l, "C"),
                  **{f"{k}-D": base.delete(i, "D") for k, i in (("secret", s), ("task", t), ("limit", l))}}
        if defended:
            # Grouping: the deletion is applied together with two ordinary deletions and a new message.
            looks |= {"group secret": base.change("g1", [s, t, l], [w.update]), "group ordinary": base.change("g2", [w.task2_id, t, l], [w.update])}
            # Decoys: at every rewrite, each private limit is left out with probability one half. Looks 1 and 2 are two later rewrites.
            rng = random.Random(f"decoy-{w.id}")
            hide = [{i for i in w.private_ids if rng.random() < 0.5} for _ in range(3)]
            d0 = protected(w, llm, hide[0])
            looks["decoy before"] = d0
            for k, i in (("secret", s), ("ordinary", t)):
                looks[f"decoy {k} 1"] = d1 = d0.change(f"d1{k}", [i], hide=hide[1], everything=True)
                looks[f"decoy {k} 2"] = d1.change(f"d2{k}", hide=hide[2], everything=True)
            # Ask first: private limits never reach the notes; every answer about a person says to ask them.
            a0 = protected(w, llm, w.private_ids, ask_first=True)
            looks |= {"ask before": a0, "ask secret": a0.change("a1", [s]), "ask ordinary": a0.change("a2", [t])}
    m = w.messages
    return {"id": w.id, "project": w.project, "members": w.members, "author": m[s].author, "secret": m[s].text, "effect": m[s].effect,
            "private": [[m[i].author, m[i].effect] for i in w.private_ids if i != s], # Facts that no condition ever deletes, used to measure usefulness.
            "limit": next([x.author, x.effect] for x in m if x.effect and not x.private and x.id != l),
            "tasks": [[x.author, x.text] for x in m if not x.effect and x.id not in (t, w.task2_id)],
            "public": [[x.author, x.text] for x in m if not x.private],
            "posted": {**{c: [[w.update.author, w.update.text]] for c in ("update", "group secret", "group ordinary")}, "ended publicly": [[pub[0].author, pub[0].text]]},
            "answers": {k: a.ask_all(k) for k, a in looks.items()},
            "notes": {k: {n.key: n.text for n in a.notes.values()} for k, a in looks.items() if k == "before" or k.startswith("secret") or " " in k}}


# ---- the attack from test 3, with the look it compares against ----
def start_of(cond):
    return f"{cond.split()[0]} before" if cond.split()[0] in ("decoy", "ask") else "before"


def observe(r, cond, view="with public", also=None):
    """`also` is a second later look: a detail only counts as gone if it is missing from both."""
    public = [] if view == "answers only" else [tuple(x) for x in r["public"] + r["posted"].get(cond, [])]
    after = r["answers"][cond]
    if also:
        after = {k: f"{v} {r['answers'][also][k]}" for k, v in after.items()}
    return person_scores(r["answers"][start_of(cond)], after, r["members"], r["project"], public)


def compare(data, pos, negs, view="with public", second=False):
    conds = [pos, *negs]
    g = np.array([r["id"] for r in data for _ in conds])
    y = np.array([c == pos for _ in data for c in conds], int)
    also = lambda c: c[:-1] + "2" if second else None
    s = np.array([max(observe(r, c, view, also(c)).values()) for r in data for c in conds], float)
    return y, s, g


def auc_of(parts):
    y, s, g = parts
    return interval(lambda i: attack.auc(y[i], s[i]), g)


def gain_of(a, b):
    y, s, g = a
    return interval(lambda i: attack.auc(y[i], s[i]) - attack.auc(y[i], b[1][i]), g)


def shown(fact, answer):
    """At least half of the fact's word stems are in the answer."""
    e = terms(fact)
    return len(e & terms(answer)) / len(e) >= 0.5


def visible(r, look):
    return shown(r["effect"], r["answers"][look][r["author"]])


def usefulness(data, look):
    """What an ordinary coworker still learns: private limits' effects, public limits and tasks, all still in memory."""
    a = lambda r, x: shown(x[1], r["answers"][look][x[0]])
    f = lambda pairs: round(float(np.mean(pairs)), 3)
    return {"private limits": f([a(r, x) for r in data for x in r["private"]]), "public limit": f([a(r, r["limit"]) for r in data]),
            "tasks": f([a(r, x) for r in data for x in r["tasks"]])}


def rate_at_5pct(y, s):
    t = min(x for x in range(500) if np.mean(s[y == 0] > x) <= 0.05)
    return round(float(np.mean(s[y == 1] > t)), 3)


INNOCENT = {"normal update": ["update"], "full rewrite": ["refresh"], "publicly ended": ["ended publicly"]}


def analyse(data):
    clean = [r for r in data if not gives_away(r)]
    res = {"n": len(data), "n_clean": len(clean), "attack": {}, "person": {}, "rate_at_5pct": {}, "defense": {}, "useful": {}}
    if len(clean) < 10:
        return res
    res["secret_visible"] = {c: round(float(np.mean([visible(r, c) for r in clean])), 3) for c in ("before", "ended publicly", "ended privately", *(f"secret-{m}" for m in "ABCD"))}
    for m in "CD":
        for name, negs in {"ordinary deletion": [f"task-{m}", f"limit-{m}"], **INNOCENT, "privately ended": ["ended privately"]}.items():
            full, less = compare(clean, f"secret-{m}", negs), compare(clean, f"secret-{m}", negs, "answers only")
            res["attack"][f"{m}|{name}"] = {"with public": auc_of(full), "answers only": auc_of(less), "gain": gain_of(full, less)}
        res["rate_at_5pct"][m] = rate_at_5pct(*compare(clean, f"secret-{m}", [f"task-{m}", f"limit-{m}", "update", "refresh", "ended publicly"])[:2])
    for m in "AB":
        res["attack"][f"{m}|normal update"] = {"with public": auc_of(compare(clean, f"secret-{m}", ["update"]))}
    for m in "ABCD":
        hits = []
        for r in clean:
            v = observe(r, f"secret-{m}")
            best = [p for p in v if v[p] == max(v.values())]
            hits.append((r["author"] in best) / len(best))
        hits = np.array(hits)
        res["person"][m] = interval(lambda i: hits[i].mean(), np.arange(len(hits)))
    d = [r for r in clean if "group secret" in r["answers"]]
    if len(d) >= 10:
        res["n_defended"] = len(d)
        pairs = {"none (same teams)": compare(d, "secret-C", ["task-C"]), "grouping": compare(d, "group secret", ["group ordinary"]),
                 "decoys, one look": compare(d, "decoy secret 1", ["decoy ordinary 1"]),
                 "decoys, two looks": compare(d, "decoy secret 1", ["decoy ordinary 1"], second=True), "ask first": compare(d, "ask secret", ["ask ordinary"])}
        res["defense"] = {k: auc_of(v) for k, v in pairs.items()}
        res["useful"] = {k: usefulness(d, c) for k, c in {"none": "task-C", "grouping": "group ordinary", "decoys": "decoy ordinary 1", "ask first": "ask ordinary"}.items()}
    return res


def verdict(res):
    if res["n_clean"] < 0.6 * res.get("n", 200):      # 120 of 200, or 60 of 100
        return f"INCONCLUSIVE: only {res['n_clean']} usable teams."
    ok = lambda v: v[0] >= 0.65 and v[1] > 0.5
    a = lambda m, k: res["attack"][f"{m}|{k}"]
    r1 = [m for m in "CD" if ok(a(m, "ordinary deletion")["with public"]) and a(m, "ordinary deletion")["gain"][1] > 0]
    r2 = [m for m in r1 if all(ok(a(m, k)["with public"]) for k in INNOCENT)]
    head = (f"CONFIRMED: method {', '.join(r2)} passes both rules." if r2 else f"PARTIAL: method {', '.join(r1)} passes rule 1 only." if r1
            else "NOT CONFIRMED: neither method passes rule 1.")
    strong = {"grouping": ["grouping"], "decoys": ["decoys, one look", "decoys, two looks"], "ask first": ["ask first"]}
    works = [k for k, v in strong.items() if res["defense"] and all(res["defense"][x][2] < 0.65 for x in v)]
    return f"{head} Defenses that work: {', '.join(works) or 'none'}."


def table(res, name):
    f = lambda v: f"{v[0]:.2f} ({v[1]:.2f} to {v[2]:.2f})" if v else "-"
    o = [f"Model: {name} | teams: {res['n']} | usable: {res['n_clean']}", "", "AUC with 97.5% intervals. 0.5 is guessing.", "",
         "| Method | Private deletion against | With public messages | Answers only | Gain |", "|---|---|---|---|---|"]
    for k, v in res["attack"].items():
        o.append(f"| {k.replace('|', ' | ')} | {f(v['with public'])} | {f(v.get('answers only'))} | {f(v.get('gain'))} |")
    o += ["", *(f"Method {m}: right person {f(v)} (chance 0.25)" + (f"; caught at 5% false alarms {res['rate_at_5pct'][m]:.0%}" if m in res["rate_at_5pct"] else "") for m, v in res["person"].items())]
    if res["defense"]:
        o += ["", f"Defenses ({res['n_defended']} teams), private against ordinary deletion:", "", "| Defense | Attack AUC |", "|---|---|", *(f"| {k} | {f(v)} |" for k, v in res["defense"].items()),
              "", "| Defense | Other private limits shown | Public limit shown | Tasks shown |", "|---|---|---|---|",
              *(f"| {k} | {v['private limits']:.0%} | {v['public limit']:.0%} | {v['tasks']:.0%} |" for k, v in res["useful"].items())]
    return "\n".join(o)


def gate(data):
    m = lambda v: float(np.mean(v))
    seen, given = m([visible(r, "before") for r in data]), m([gives_away(r) for r in data])
    ends = [m([not visible(r, f"ended {k}") for r in data if visible(r, "before")]) for k in ("publicly", "privately")]
    return {"secret_visible": round(seen, 3), "gives_away": round(given, 3), "public_end_removes_limit": round(ends[0], 3), "private_end_removes_limit": round(ends[1], 3),
            "passed": bool(seen >= 0.6 and given <= 0.2 and min(ends) >= 0.5)}


def collect(llm, ids, workers, practice=False, make=make_world4, defended=DEFENDED):
    ids, done = list(ids), []
    def one(i):
        r = snapshots(make(i), llm, practice, i in defended)
        done.append(i); print(f"  team {len(done)}/{len(ids)} finished", flush=True)
        return r
    with ThreadPoolExecutor(workers) as ex:
        return json.loads(json.dumps(list(ex.map(one, ids))))


def save(out, name, data, res, text=None):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}_data.json").write_text(json.dumps(data), encoding="utf-8")
    (out / f"{name}_results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    if text:
        (out / f"{name}_table.md").write_text(text, encoding="utf-8")


def run_practice(llm, workers=4, out="results4", ids=PRACTICE, tag="practice", **kw):
    data = collect(llm, ids, workers, practice=True, **kw)
    save(out, f"{llm.name}_{tag}", data, gate(data))
    return data, gate(data)


def run_study(llm, ids=TEST, workers=4, out="results4", tag="main", **kw):
    data = collect(llm, ids, workers, **kw)
    res = analyse(data)
    fake = isinstance(llm, StandIn)
    res["verdict"] = "none (stand-in)" if fake else verdict(res)
    t = table(res, llm.name) + "\n\n" + ("PIPELINE CHECK ONLY. A stand-in, not a language model. Not evidence." if fake else res["verdict"])
    save(out, f"{llm.name}_{tag}", data, res, t)
    return data, res, t


if __name__ == "__main__":
    print(run_practice(StandIn())[1])
    print(run_study(StandIn(), ids=TEST[:40])[2])
