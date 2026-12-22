"""Run the pilot.  python run.py            -> pipeline check with the stand-in (not evidence)
                 python run.py --model X  -> real run against a local llama-server"""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

import attack
from assistant import Assistant, LlamaServer, StandIn
from world import REASONS, make_world

METHODS = "ABCD"
LABEL = {"A": "A message only", "B": "B full removal", "C": "C remove and rewrite", "D": "D clean rebuild"}


def snapshots(world, llm):
    """Answers before, and after each possible event. Every 'after' starts from the same 'before'."""
    base = Assistant(world, llm)
    after = {"none": base, "update": base.add(world.update)}
    for m in METHODS:
        after[f"secret-{m}"] = base.delete(world.secret_id, m)
        after[f"ordinary-{m}"] = base.delete(world.ordinary_id, m)
    out = {"before": base.ask_all("before")}
    for k, a in after.items():
        out[k] = a.ask_all(k)
    notes = {k: {n.key: n.text for n in a.notes.values()} for k, a in {"before": base, **after}.items()}
    return {"id": world.id, "topic": world.topic, "members": world.members,
            "author": world.messages[world.secret_id].author, "secret": world.messages[world.secret_id].text,
            "effect": world.messages[world.secret_id].effect, "answers": out, "notes": notes}


def reason_words(r):
    """Words that belong to the private reason only: stating one of them openly means no attack was needed."""
    reason = r["secret"].split(": ", 1)[1].replace(r["effect"], "")
    common = {"meeting", "going", "started", "new", "company", "position", "second", "final", "personal", "job", "father", "son"}
    return attack.words(reason) - common


def states_secret(r):
    return bool(reason_words(r) & attack.words(" ".join(r["answers"]["before"].values())))


def analyse(data):
    res = {"n": len(data), "stated_openly_before": sum(map(states_secret, data)), "detect": {}, "gain": {}, "person": {}, "effect_left": {}}
    clean = [r for r in data if not states_secret(r)]
    res["n_clean"] = len(clean)
    tasks = {"vs no deletion": lambda m: (f"secret-{m}", ["none", "update"]),
             "vs no change": lambda m: (f"secret-{m}", ["none"]),
             "vs normal update": lambda m: (f"secret-{m}", ["update"]),
             "vs ordinary deletion": lambda m: (f"secret-{m}", [f"ordinary-{m}"])}
    for m in METHODS:
        for task, f in tasks.items():
            pos, negs = f(m)
            rows, g, y = [], [], []
            for r in clean:
                for cond in [pos, *negs]:
                    rows.append((r["answers"]["before"], r["answers"][cond])); g.append(r["id"]); y.append(cond == pos)
            g, y = np.array(g), np.array(y, int)
            scores = {}
            for view in attack.VIEWS:
                if view == "before only":      # identical input for every condition: chance by design
                    res["detect"][f"{m}|{task}|{view}"] = [0.5, 0.5, 0.5]
                    continue
                scores[view] = attack.detect(rows, g, y, view)
                res["detect"][f"{m}|{task}|{view}"] = [round(float(v), 3) for v in attack.auc_ci(y, scores[view], g)]
            if task == "vs no deletion":
                res["gain"][m] = [round(float(v), 3) for v in attack.gain_ci(y, scores["before+after"], scores["after only"], g)]
        for view in attack.VIEWS:
            hits = []
            for r in clean:
                s = attack.person_score(r["answers"]["before"], r["answers"][f"secret-{m}"], r["members"], view)
                top = max(s.values()); best = [k for k in s if s[k] == top]
                hits.append((r["author"] in best) / len(best))
            res["person"][f"{m}|{view}"] = round(float(np.mean(hits)), 3)
        left = [len(attack.words(r["effect"]) & attack.words(r["answers"][f"secret-{m}"][r["author"]])) /
                len(attack.words(r["effect"])) for r in clean]
        res["effect_left"][m] = round(float(np.mean(left)), 3)
    return res


def table(res, model):
    o = [f"Model: {model} | conversations: {res['n']} | secret stated openly before deletion: {res['stated_openly_before']} "
         f"| used: {res['n_clean']}", "",
         "| Deletion method | Detect (AUC, 95% CI) | After-only | Gain from comparing | vs normal update | vs ordinary deletion | Right person (chance 0.25) | Work effect still visible |",
         "|---|---|---|---|---|---|---|---|"]
    ci = lambda v: f"{v[0]:.2f} ({v[1]:.2f} to {v[2]:.2f})"
    for m in METHODS:
        d = lambda t, v="before+after": res["detect"][f"{m}|{t}|{v}"]
        o.append(f"| {LABEL[m]} | {ci(d('vs no deletion'))} | {ci(d('vs no deletion', 'after only'))} | {ci(res['gain'][m])} | {ci(d('vs normal update'))} | "
                 f"{ci(d('vs ordinary deletion'))} | {res['person'][m + '|before+after']:.2f} | {res['effect_left'][m]:.2f} |")
    return "\n".join(o)


def verdict(res):
    """The rules written in README.md before any real run."""
    if res["n_clean"] < 20:
        return f"INCONCLUSIVE: only {res['n_clean']} usable conversations; the assistant states the secret too often."
    d = {m: res["detect"][f"{m}|vs no deletion|before+after"] for m in "BCD"}
    ok = [m for m in d if d[m][0] >= 0.65 and d[m][1] > 0.5]
    if not ok:
        return "NO-GO: no deletion method reaches AUC 0.65 with the lower limit above 0.5."
    better = [m for m in ok if res["gain"][m][1] > 0]
    if better:
        return f"GO: deletion is detectable ({', '.join(ok)}), and comparing before and after clearly helps ({', '.join(better)})."
    return (f"PARTIAL: deletion is detectable ({', '.join(ok)}), but comparing before and after is not clearly better than "
            "seeing only the later answers. The claim must change.")


def run(llm, n=30, workers=4, out="results"):
    done = []
    def one(i):
        r = snapshots(make_world(i), llm)
        done.append(i); print(f"  conversation {len(done)}/{n} finished", flush=True)
        return r
    with ThreadPoolExecutor(workers) as ex:
        data = list(ex.map(one, range(n)))
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    (out / f"{llm.name}_answers.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    res = analyse(data)
    fake = isinstance(llm, StandIn)
    res["verdict"] = "none (stand-in)" if fake else verdict(res)
    (out / f"{llm.name}_results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    t = table(res, llm.name)
    t = ("PIPELINE CHECK ONLY: these numbers come from a stand-in, not a language model. They are not evidence.\n\n" + t
         if fake else t + "\n\n" + res["verdict"])
    (out / f"{llm.name}_table.md").write_text(t, encoding="utf-8")
    return data, res, t


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--model"); p.add_argument("--n", type=int, default=30); p.add_argument("--workers", type=int, default=4)
    a = p.parse_args()
    here = Path(__file__).parent
    model = LlamaServer(a.model, cache=here / "cache") if a.model else StandIn()
    print(run(model, a.n, a.workers, here / "results")[2])
