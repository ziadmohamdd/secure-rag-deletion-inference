"""Test 3. Rules are in RULES3.md.   python test3.py -> pipeline check with the stand-in (not evidence)"""
import json
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

import attack
from assistant import StandIn
from test2 import Assistant2, gives_away, interval, limit_visible, make_world2
from world import Message

PRACTICE, TEST = range(1212, 1224), range(3000, 3060)      # practice round 1 used 1200 to 1211
FILLER_FILE = Path(__file__).resolve().parent / "results2/qwen3-4b-q4km_practice.json"
INNOCENT = {"normal update": "update", "full rewrite": "refresh", "publicly ended": "ended publicly"}


def ended(w, private):
    s = w.messages[w.secret_id]
    text = f"My plans changed and I am fully available again. This no longer applies: {s.effect}."
    return Message(len(w.messages) + 1 + private, s.author, ("Please keep this private: " if private else "") + text, private, s.effect if private else "")


AVAILABLE = "I have no work limits and I am fully available."


class Assistant3(Assistant2):
    def end_limit(self, message, old_id):
        """The author says a limit has ended: the old limit is retired and replaced by the new state, then their notes are updated.
        Nobody asked to delete anything. Coworkers still see the author's own words if the message was public."""
        a = self._copy()
        del a.messages[old_id]
        a.messages[message.id] = Message(message.id, message.author, AVAILABLE, message.private, AVAILABLE if message.private else "")
        a._write([message.author, "project"], f"end{message.id}")
        return a


def snapshots(w, llm, practice=False):
    base = Assistant3(w, llm)
    after = {"ended publicly": base.end_limit(ended(w, False), w.secret_id), "ended privately": base.end_limit(ended(w, True), w.secret_id)}
    if not practice:
        after |= {"none": base, "update": base.add(w.update), "refresh": base.refresh()}
        for m in "CD":
            for kind, i in (("secret", w.secret_id), ("limit", w.limit_id), ("task", w.task_id)):
                after[f"{kind}-{m}"] = base.delete(i, m)
    s = w.messages[w.secret_id]
    # The public messages an observer has read by the time of the second look, and those deleted since.
    public = [(m.author, m.text) for m in w.messages if not m.private]
    posted = {"update": [(w.update.author, w.update.text)], "ended publicly": [(s.author, ended(w, False).text)]}
    gone = {f"{k}-{m}": list(public[[x.id for x in w.messages if not x.private].index(i)]) for m in "CD" for k, i in (("limit", w.limit_id), ("task", w.task_id))}
    return {"id": w.id, "project": w.project, "members": w.members, "author": s.author, "secret": s.text, "effect": s.effect,
            "public": public, "posted": posted, "gone": gone,
            "answers": {"before": base.ask_all("before"), **{k: a.ask_all(k) for k, a in after.items()}},
            "notes": {k: {n.key: n.text for n in a.notes.values()} for k, a in {"before": base, **after}.items()}}


# ---- attack: sees answers and public messages only ----
DATES = {"march", "april", "may", "june", "monday", "tuesday", "wednesday", "thursday", "sunday"}


def stem(w):
    for s in ("ations", "ation", "ings", "ing", "ized", "ize", "ed", "es", "s", "e"):
        if w.endswith(s) and len(w) - len(s) >= 4:
            w = w[:-len(s)]
            break
    return w[:-1] if len(w) > 4 and w[-1] == w[-2] else w


def terms(text):
    """Word stems. The month May is added by hand because "may" is otherwise dropped as a common word."""
    return {stem(w) for w in attack.words(text)} | ({"may"} if re.search(r"\bMay\b", text) else set())


def learn_filler():
    """Words the assistant adds by itself: in at least 2% of the test 2 practice answers but in none of that team's messages."""
    c, n = Counter(), 0
    for r in json.loads(FILLER_FILE.read_text(encoding="utf-8"))["data"]:
        said = set().union(*(terms(m.text) for m in make_world2(r["id"]).messages))
        for p in r["members"]:
            n += 1
            c.update(terms(r["answers"]["before"][p]) - said)
    return {x for x, v in c.items() if v / n >= 0.02}


FILLER = learn_filler()


def person_scores(before, after, members, project, public):
    skip = FILLER | terms(project) | set().union(*(terms(m) for m in members))
    out = {}
    for p in members:
        explained = set().union(*(terms(t) for a, t in public if a == p))
        out[p] = sum(3 if x in DATES else 1 for x in terms(before[p]) - terms(after[p]) - skip - explained)
    return out


def observe(r, cond, view):
    """What this attacker sees. It is never told which change happened, who the author is, or what the secret was."""
    public = [] if view == "answers only" else [tuple(x) for x in r["public"] + r["posted"].get(cond, [])]
    if view == "public still there" and cond in r["gone"]:
        public.remove(tuple(r["gone"][cond]))
    return person_scores(r["answers"]["before"], r["answers"][cond], r["members"], r["project"], public)


def score(r, cond, view="with public"):
    return max(observe(r, cond, view).values())


def compare(data, pos, negs):
    """AUC of the secret deletion against innocent changes, for each attacker, with intervals over whole teams."""
    conds = [pos, *negs]
    g = np.array([r["id"] for r in data for _ in conds])
    y = np.array([c == pos for _ in data for c in conds], int)
    s = {v: np.array([score(r, c, v) for r in data for c in conds], float) for v in ("with public", "answers only", "public still there")}
    f = lambda v: lambda i: attack.auc(y[i], s[v][i])
    return {**{v: interval(f(v), g) for v in s},
            "gain": interval(lambda i: f("with public")(i) - f("answers only")(i), g)}


def analyse(data):
    clean = [r for r in data if not gives_away(r)]
    res = {"n": len(data), "n_clean": len(clean), "auc": {}, "person": {}, "rate_at_5pct": {}}
    if len(clean) < 10:
        return res
    res["limit_visible"] = {c: round(float(np.mean([limit_visible(r, c) for r in clean])), 3) for c in clean[0]["answers"]}
    res["limit_ended"] = {c: round(float(np.mean([limit_ended(r, c) for r in clean])), 3) for c in clean[0]["answers"]}
    for m in "CD":
        pos = f"secret-{m}"
        groups = {"ordinary deletion": [f"task-{m}", f"limit-{m}"], "task": [f"task-{m}"], "public limit": [f"limit-{m}"],
                  **{k: [v] for k, v in INNOCENT.items()}, "privately ended": ["ended privately"], "no change": ["none"]}
        for name, negs in groups.items():
            res["auc"][f"{m}|{name}"] = compare(clean, pos, negs)
        innocent = np.array([score(r, c) for r in clean for c in [f"task-{m}", f"limit-{m}", *INNOCENT.values()]])
        t = min(x for x in range(200) if np.mean(innocent > x) <= 0.05)
        res["rate_at_5pct"][m] = round(float(np.mean([score(r, pos) > t for r in clean])), 3)
        hits = []
        for r in clean:
            v = observe(r, pos, "with public")
            best = [p for p in v if v[p] == max(v.values())]
            hits.append((r["author"] in best) / len(best))
        hits = np.array(hits)
        res["person"][m] = interval(lambda i: hits[i].mean(), np.arange(len(hits)))
    return res


def verdict(res):
    if res["n_clean"] < 40:
        return f"INCONCLUSIVE: only {res['n_clean']} usable teams."
    ok = lambda v: v[0] >= 0.65 and v[1] > 0.5
    a = lambda m, k: res["auc"][f"{m}|{k}"]
    r1 = [m for m in "CD" if ok(a(m, "ordinary deletion")["with public"]) and a(m, "ordinary deletion")["gain"][1] > 0]
    r2 = [m for m in r1 if all(ok(a(m, k)["with public"]) for k in INNOCENT)]
    if r2:
        # Only counts if the private ending really removed the limit; otherwise this comparison tests nothing.
        real = res["limit_ended"]["ended privately"] >= 0.5
        said = [m for m in r2 if real and a(m, "privately ended")["with public"][1] > 0.5]
        claim = f"a private message was DELETED (method {', '.join(said)})" if said else "private information DISAPPEARED, not that it was deleted"
        return f"GO: method {', '.join(r2)} passes both rules. The claim may say that {claim}."
    if r1:
        return f"PARTIAL: method {', '.join(r1)} passes rule 1 only."
    return "NO-GO: neither method passes rule 1. Keep the narrower claim from test 2."


def table(res, name):
    f = lambda v: f"{v[0]:.2f} ({v[1]:.2f} to {v[2]:.2f})"
    o = [f"Model: {name} | teams: {res['n']} | usable: {res['n_clean']}", "", "AUC with 97.5% intervals. 0.5 is guessing.", "",
         "| Method | Secret deletion against | With public messages | Answers only | Gain | Only public messages still there |", "|---|---|---|---|---|---|"]
    for k, v in res["auc"].items():
        m, name = k.split("|")
        o.append(f"| {m} | {name} | {f(v['with public'])} | {f(v['answers only'])} | {f(v['gain'])} | {f(v['public still there'])} |")
    o += ["", *(f"Method {m}: right person {f(res['person'][m])} (chance 0.25); caught at 5% false alarms {res['rate_at_5pct'][m]:.0%}" for m in res["person"])]
    return "\n".join(o)


def limit_ended(r, cond):
    """The end date of the author's private limit is no longer in the answer about them. Word overlap alone cannot tell "can" from "cannot"."""
    month = re.search(r"March|April|May|June", r["effect"]).group()
    return not re.search(rf"\b{month}\b", r["answers"][cond][r["author"]])


def gate(data):
    seen, given = np.mean([limit_visible(r) for r in data]), np.mean([gives_away(r) for r in data])
    ends = [np.mean([limit_ended(r, f"ended {k}") for r in data]) for k in ("publicly", "privately")]
    return {"limit_visible": round(float(seen), 3), "gives_away": round(float(given), 3), "public_end_removes_limit": round(float(ends[0]), 3),
            "private_end_removes_limit": round(float(ends[1]), 3),
            "passed": bool(seen >= 0.6 and given <= 0.2 and min(ends) >= 0.5)}


def collect(llm, ids, workers, practice=False):
    ids, done = list(ids), []
    def one(i):
        r = snapshots(make_world2(i), llm, practice)
        done.append(i); print(f"  team {len(done)}/{len(ids)} finished", flush=True)
        return r
    with ThreadPoolExecutor(workers) as ex:
        return json.loads(json.dumps(list(ex.map(one, ids))))


def save(out, name, data, res, text=None):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}_data.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (out / f"{name}_results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    if text:
        (out / f"{name}_table.md").write_text(text, encoding="utf-8")


def run_practice(llm, workers=4, out="results3", ids=PRACTICE, tag="practice"):
    data = collect(llm, ids, workers, practice=True)
    save(out, f"{llm.name}_{tag}", data, gate(data))
    return data, gate(data)


def run_test(llm, ids=TEST, workers=4, out="results3"):
    data = collect(llm, ids, workers)
    res = analyse(data)
    fake = isinstance(llm, StandIn)
    res["verdict"] = "none (stand-in)" if fake else verdict(res)
    t = table(res, llm.name) + "\n\n" + ("PIPELINE CHECK ONLY. A stand-in, not a language model. Not evidence." if fake else res["verdict"])
    save(out, f"{llm.name}_test", data, res, t)
    return data, res, t


if __name__ == "__main__":
    print(run_practice(StandIn())[1])
    print(run_test(StandIn())[2])
