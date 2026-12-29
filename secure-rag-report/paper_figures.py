"""Figures and exploratory numbers of the research paper.   python -X utf8 paper_figures.py   (uses the saved answers, no model is run)"""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from pathlib import Path
HERE = Path(__file__).resolve().parent
P = HERE.parent / "secure-rag-pilot"
sys.path.insert(0, str(P))
from attack import auc  # noqa: E402
import test3  # noqa: E402
from main_study import auc_of, compare, observe  # noqa: E402
from test2 import gives_away  # noqa: E402

plt.rcParams.update({"font.family": "Times New Roman", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

# ---- overview ----
fig, ax = plt.subplots(figsize=(7.0, 2.35))
ax.set(xlim=(0, 100), ylim=(0, 34)); ax.axis("off")


def box(x, y, w, h, title, text, fill="white", ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc=fill, ec="black", lw=0.9, ls=ls))
    ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", weight="bold", fontsize=9)
    ax.text(x + w / 2, y + h - 5.6, text, ha="center", va="top", fontsize=8.2, linespacing=1.25)


def arrow(a, b, label=None, dx=0, dy=1.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=9, lw=0.9, color="black", shrinkA=0, shrinkB=0))
    if label:
        ax.text((a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy, label, ha="center", va="bottom", fontsize=8)


box(0, 19, 22, 14, "Private message", "work limit + reason;\nlater deleted", fill="0.88")
box(0, 1, 22, 13, "Public messages", "tasks and limits,\nread by everyone")
box(32, 9, 20, 16, "Shared assistant", "memory: messages\nand derived notes;\nfixed model")
box(60, 19, 19, 14, "Answer before", "\u201c\u2026 hand over the\nlogin page before\nApril.\u201d")
box(60, 1, 19, 14, "Answer after", "the detail is\nmissing")
box(86, 9, 14, 16, "Coworker", "lost detail,\nno public\nexplanation", ls="--")
arrow((22, 26), (32, 21)); ax.text(24, 27, "limit only", fontsize=8); arrow((22, 7.5), (32, 13))
arrow((52, 20), (60, 26)); arrow((52, 14), (60, 8)); arrow((79, 26), (86, 20)); arrow((79, 8), (86, 14))
ax.plot([11, 11, 93], [1, -1.2, -1.2], color="black", lw=0.9, clip_on=False); arrow((93, -1.2), (93, 9))
ax.text(41, -0.7, "public messages are remembered", ha="center", va="bottom", fontsize=8)
ax.set_ylim(-2, 34)
fig.savefig(HERE / "figure_overview.png", dpi=300, bbox_inches="tight", pad_inches=0.03)

# ---- ROC ----
RUNS = [("Second dataset", "results5/qwen3-4b-q4km_school", "-"), ("Main study", "results4/qwen3-4b-q4km_main", "--"), ("Second model", "results5/granite-4.0-micro-q4km_office", ":")]
fig, ax = plt.subplots(figsize=(3.3, 2.75))
for name, f, ls in RUNS:
    data = [r for r in json.loads((P / f"{f}_data.json").read_text(encoding="utf-8")) if not gives_away(r)]
    y, s, _ = compare(data, "secret-C", ["task-C", "limit-C", "update", "refresh", "ended publicly"])
    t = np.arange(s.max() + 1, -2, -1)
    fpr, tpr = [np.array([np.mean(s[y == k] > x) for x in t]) for k in (0, 1)]
    ax.plot(100 * fpr, 100 * tpr, color="black", ls=ls, lw=1.2, drawstyle="steps-post", label=name)
    print(name, len(data), round(auc(y, s), 3), "caught at 5%:", round(max(tpr[fpr <= 0.05]), 3))
ax.plot([0, 100], [0, 100], color="0.6", lw=0.8); ax.axvline(5, color="0.6", lw=0.8, ls=(0, (2, 2)))
ax.text(7, 97, "5%", color="0.35", va="center", fontsize=8); ax.text(70, 62, "guessing", color="0.35", rotation=36, fontsize=8)
ax.set(xlim=(0, 100), ylim=(0, 102), xlabel="False alarms (%)", ylabel="Private deletions found (%)")
ax.legend(frameon=False, loc="lower right", fontsize=8, handlelength=2.4)
fig.savefig(HERE / "figure_roc.png", dpi=300, bbox_inches="tight", pad_inches=0.03)

# ---- the same two charts as in the report, drawn for one column ----
R = [(n, json.loads((P / f"{f}_results.json").read_text(encoding="utf-8"))) for n, f, _ in (RUNS[1], RUNS[0], RUNS[2])]
fig, ax = plt.subplots(figsize=(3.3, 2.2))
for i, (name, r) in enumerate(R):
    for m, dy in (("C", -0.16), ("D", 0.16)):
        for view, fill in (("with public", "black"), ("answers only", "white")):
            v, lo, hi = r["attack"][f"{m}|ordinary deletion"][view]
            ax.errorbar(v, i + dy, xerr=[[v - lo], [hi - v]], fmt="o" if m == "C" else "s", color="black", mfc=fill, ms=4.5, lw=0.9, capsize=2,
                        label=f"{m}, {'with public messages' if fill == 'black' else 'answers only'}" if i == 0 else None)
ax.axvline(0.5, color="0.5", ls="--", lw=0.8); ax.text(0.51, -0.55, "guessing", color="0.35", va="center", fontsize=8)
ax.set(yticks=range(3), xlim=(0.25, 1), ylim=(2.5, -0.75), xlabel="AUC, private against ordinary deletion")
ax.set_yticklabels([n.replace(" ", "\n") for n, _ in R])
ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.4, -0.24), fontsize=8, handletextpad=0.2, columnspacing=0.8)
fig.savefig(HERE / "figure_auc.png", dpi=300, bbox_inches="tight", pad_inches=0.03)

fig, ax = plt.subplots(figsize=(3.3, 2.3))
KEYS = {"none": ("none (same teams)", "No defense"), "grouping": ("grouping", "Grouping"), "decoys": ("decoys, two looks", "Decoys"), "ask first": ("ask first", "Ask first")}
for (name, r), fill in ((R[0], "black"), (R[2], "white")):
    for k, (d, label) in KEYS.items():
        x, a = 100 * r["useful"][k]["private limits"], r["defense"][d][0]
        a = max(a, 1 - a)
        ax.plot(x, a, "o", color="black", mfc=fill, ms=5.5, label={"black": "Qwen3-4B", "white": "Granite 4.0 Micro"}[fill] if k == "none" else None)
        left, up = k in ("none", "grouping"), {("white", "none"): 0.02, ("white", "grouping"): -0.02}.get((fill, k), 0)
        ax.annotate(label, (x, a + up), xytext=(-6 if left else 6, 0), textcoords="offset points", va="center", ha="right" if left else "left", fontsize=8)
ax.axhline(0.5, color="0.5", ls="--", lw=0.8)
ax.set(xlim=(0, 105), ylim=(0.47, 0.88), xlabel="Private limits that coworkers still see (%)", ylabel="Attacker's best AUC")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.22), ncol=2, fontsize=8, handletextpad=0.2)
fig.savefig(HERE / "figure_tradeoff.png", dpi=300, bbox_inches="tight", pad_inches=0.03)

# ---- exploratory numbers (chosen after seeing the results) ----
out = {}
for key, f in (("Q", RUNS[1][1]), ("S", RUNS[0][1]), ("G", RUNS[2][1])):
    data = [r for r in json.loads((P / f"{f}_data.json").read_text(encoding="utf-8")) if not gives_away(r)]
    o = out[key] = {}
    dated = [bool(test3.terms(r["effect"]) & test3.DATES) for r in data]
    for name, want in (("date", True), ("no date", False)):
        g = [r for r, d in zip(data, dated) if d == want]
        o[name] = {"n": len(g), **{m: auc_of(compare(g, f"secret-{m}", [f"task-{m}", f"limit-{m}"])) for m in "CD"}}
    top = lambda c: np.array([max(observe(r, c).values()) for r in data])
    o["median"] = {c: float(np.median(top(c))) for c in ("secret-C", "task-C", "limit-C", "update", "refresh")}
    o["zero"] = {c: float(np.mean(top(c) == 0)) for c in ("secret-C", "task-C", "limit-C", "update", "refresh")}
    d = [r for r in data if "group secret" in r["answers"]]
    if d:
        o["person"] = {}
        for c in ("secret-C", "group secret", "decoy secret 1", "ask secret"):
            v = [(observe(r, c), r["author"]) for r in d]
            o["person"][c] = float(np.mean([(s[a] == max(s.values())) / sum(x == max(s.values()) for x in s.values()) for s, a in v]))
    dates, test3.DATES = test3.DATES, set()
    o["dates once"] = {f"{m}|{k}": auc_of(compare(data, f"secret-{m}", v)) for m in "CD" for k, v in
                       {"ordinary": [f"task-{m}", f"limit-{m}"], "update": ["update"], "rewrite": ["refresh"], "ended": ["ended publicly"]}.items()}
    test3.DATES = dates
(HERE / "paper_extra.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
