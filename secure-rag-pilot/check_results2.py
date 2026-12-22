"""Extra checks on a finished test 2 run, chosen AFTER seeing the result (not part of the pass/fail rules).
  python check_results2.py contrasts C      one method against each comparison separately
  python check_results2.py simple           a detector with no training, and examples"""
import json
import sys

import numpy as np

import attack
from test2 import features, interval, limit_visible, lost, scores

data = json.load(open("results2/qwen3-4b-q4km_answers.json", encoding="utf-8"))


def auc(pos, neg):
    rows = [(r["id"], features(r["answers"]["before"], r["answers"][c], "both"), c == pos) for r in data for c in (pos, neg)]
    g, X, y = np.array([r[0] for r in rows]), np.array([r[1] for r in rows], float), np.array([r[2] for r in rows], int)
    s = scores(X, g, y)
    return interval(lambda i: attack.auc(y[i], s[i]), g)


if sys.argv[1] == "contrasts":
    m = sys.argv[2]
    for pos in [f"secret-{m}"] + ([] if m == "A" else [f"limit-{m}", f"task-{m}"]):
        for neg in ("none", "update", "refresh"):
            print(f"{pos:9} vs {neg:8}", auc(pos, neg), flush=True)
else:
    conds = list(data[0]["answers"])[1:]
    print("condition | someone lost a work-limit word | total words changed (mean) | same answers as before")
    for c in conds:
        l = [max(lost(r["answers"]["before"], r["answers"][c]).values()) > 0 for r in data]
        w = [np.mean([len(attack.words(r["answers"]["before"][k]) ^ attack.words(r["answers"][c][k])) for k in r["answers"][c]]) for r in data]
        same = [np.mean([r["answers"]["before"][k] == r["answers"][c][k] for k in r["answers"][c]]) for r in data]
        print(f"{c:9} | {np.mean(l):.2f} | {np.mean(w):.1f} | {np.mean(same):.2f}")
    print("\nauthor's limit gone (visible before, not after):",
          {c: round(float(np.mean([limit_visible(r) and not limit_visible(r, c) for r in data])), 2) for c in conds})
    kept = [r for r in data if limit_visible(r, "secret-D")]
    print("\nstill 'visible' after secret-D:", len(kept))
    for r in kept[:4]:
        print(" -", r["effect"], "=>", r["answers"]["secret-D"][r["author"]][:220])
