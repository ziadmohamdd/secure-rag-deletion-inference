"""Draws the two figures of the report and the paper from the saved results.   python figures.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
P = HERE.parent / "secure-rag-pilot"
RUNS = [("Main study\n(Qwen3, office)", "results4/qwen3-4b-q4km_main_results.json"), ("Second dataset\n(Qwen3, school)", "results5/qwen3-4b-q4km_school_results.json"),
        ("Second model\n(Granite, office)", "results5/granite-4.0-micro-q4km_office_results.json")]
R = [(n, json.loads((P / f).read_text(encoding="utf-8"))) for n, f in RUNS]
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

fig, ax = plt.subplots(figsize=(6.3, 2.9))
for i, (name, r) in enumerate(R):
    for m, dy in (("C", -0.17), ("D", 0.17)):
        a = r["attack"][f"{m}|ordinary deletion"]
        for view, fill in (("with public", "black"), ("answers only", "white")):
            v, lo, hi = a[view]
            ax.errorbar(v, i + dy, xerr=[[v - lo], [hi - v]], fmt="o" if m == "C" else "s", color="black", mfc=fill, ms=6, lw=1, capsize=2,
                        label=f"Method {m}, {'answers and public messages' if view == 'with public' else 'answers only'}" if i == 0 else None)
ax.axvline(0.5, color="0.5", ls="--", lw=1)
ax.text(0.503, -0.52, "guessing", color="0.35", va="center")
ax.set(yticks=range(3), xlim=(0.25, 1), ylim=(2.5, -0.65), xlabel="AUC: private against ordinary deletion (97.5% interval)")
ax.set_yticklabels([n for n, _ in R])
ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.42, -0.2))
fig.savefig(HERE / "figure1.png", dpi=220, bbox_inches="tight")

fig, ax = plt.subplots(figsize=(6.3, 2.9))
KEYS = {"none": ("none (same teams)", "No defense"), "grouping": ("grouping", "Grouping"), "decoys": ("decoys, two looks", "Decoys"), "ask first": ("ask first", "Ask first")}
for (name, r), fill in ((R[0], "black"), (R[2], "white")):
    for k, (d, label) in KEYS.items():
        x, a = 100 * r["useful"][k]["private limits"], r["defense"][d][0]
        ax.plot(x, max(a, 1 - a), "o", color="black", mfc=fill, ms=7, label=name.replace("\n", " ") if k == "none" else None)
        left = k in ("none", "grouping")
        up = 0.022 if (fill == "white" and k == "none") else -0.022 if (fill == "white" and k == "grouping") else 0
        ax.annotate(label, (x, max(a, 1 - a) + up), xytext=(-8 if left else 8, 0), textcoords="offset points", va="center", ha="right" if left else "left")
ax.axhline(0.5, color="0.5", ls="--", lw=1)
ax.set(xlim=(0, 105), ylim=(0.47, 0.88), xlabel="Private limits that coworkers can still see (%), higher is more useful", ylabel="Attacker's best AUC")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
fig.savefig(HERE / "figure2.png", dpi=220, bbox_inches="tight")
