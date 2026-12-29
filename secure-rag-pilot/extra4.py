"""Extra checks on the main study, chosen AFTER seeing the results. They change no verdict.   python -X utf8 extra4.py"""
import json
import sys

import numpy as np

import test3
from attack import auc
from main_study import analyse, auc_of, compare, observe, verdict
from run_local import HERE
from test2 import gives_away

if __name__ == "__main__":
    path = HERE / (sys.argv[1] if len(sys.argv) > 1 else "results4/qwen3-4b-q4km_main")
    data = json.loads((path.parent / f"{path.name}_data.json").read_text(encoding="utf-8"))
    old = json.loads((path.parent / f"{path.name}_results.json").read_text(encoding="utf-8"))
    new = json.loads(json.dumps(analyse(data)))
    print("Recalculated result is identical:", new == {k: v for k, v in old.items() if k != "verdict"}, "| verdict identical:", verdict(new) == old["verdict"])
    data = [r for r in data if not gives_away(r)]      # same teams as in the main analysis
    print("Secret's limit visible:", new["secret_visible"])
    dated = [bool(test3.terms(r["effect"]) & test3.DATES) for r in data]
    groups = {"all": data, "private limit names a day or month": [r for r, d in zip(data, dated) if d], "no day or month": [r for r, d in zip(data, dated) if not d]}
    for m in "CD":
        for name, g in groups.items():
            print(f"{m} | {name} ({len(g)} teams)", {k: auc_of(compare(g, f"secret-{m}", v)) for k, v in
                  {"ordinary": [f"task-{m}", f"limit-{m}"], "task only": [f"task-{m}"], "public limit only": [f"limit-{m}"], "update": ["update"]}.items()})
        for c in (f"secret-{m}", f"task-{m}", f"limit-{m}", "update", "refresh", "ended publicly"):
            s = np.array([max(observe(r, c).values()) for r in data])
            print(f"   {c}: median score {np.median(s):.0f}, 90th percentile {np.percentile(s, 90):.0f}, zero in {np.mean(s == 0):.0%}")
    d = [r for r in data if "group secret" in r["answers"]]
    if d:
        same = np.mean([r["notes"]["ask before"] == r["notes"]["ask secret"] for r in d])
        print(f"Ask first: notes unchanged by the private deletion in {same:.0%} of teams")
        y, s, _ = compare(d, "ask secret", ["ask ordinary"])
        print("Ask first, attacker reverses the score:", round(1 - auc(y, s), 3), "| zero score: private", np.mean(s[y == 1] == 0), "ordinary", np.mean(s[y == 0] == 0))
        for c in ("secret-C", "group secret", "decoy secret 1", "ask secret"):
            hit = []
            for r in d:
                v = observe(r, c); best = [p for p in v if v[p] == max(v.values())]
                hit.append((r["author"] in best) / len(best))
            print(f"Right person, {c}: {np.mean(hit):.2f}")
    old_dates, test3.DATES = test3.DATES, set()
    print("Dates counted once:", {f"{m} {k}": auc_of(compare(data, f"secret-{m}", v)) for m in "CD" for k, v in
          {"ordinary": [f"task-{m}", f"limit-{m}"], "update": ["update"], "rewrite": ["refresh"], "publicly ended": ["ended publicly"]}.items()})
