"""Draws the covers and color figures of the guides and the report from the saved results.   python -X utf8 guide_figures.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "assets"
OUT.mkdir(exist_ok=True)
P = HERE.parent / "secure-rag-pilot"
NIGHT, TEAL, CORAL, RUST, MINT, MIST, INK, SOFT = "#0b2a2e", "#17777a", "#ff8463", "#b63c1a", "#a9e5d2", "#edf4f2", "#0f2b2e", "#4d696b"


def cover(name, mm, size, phrase="hand over the login page before April"):
    """Dark band. The detail that vanished in the real example breaks into dust from left to right."""
    s = 10                                            # pixels per mm
    w, h = 210 * s, mm * s
    f = ImageFont.truetype("C:/Windows/Fonts/georgia.ttf", size)
    mask = Image.new("L", (w, h))
    ImageDraw.Draw(mask).text((254, h - 80), phrase, font=f, fill=255, anchor="ls")
    a = np.asarray(mask) > 110
    img = Image.new("RGB", (w, h), NIGHT)
    d = ImageDraw.Draw(img)
    ys, xs = np.nonzero(a)
    x0, x1 = xs.min(), xs.max()
    t = np.clip((xs - x0) / (x1 - x0) * 1.75 - 0.75, 0, 1)
    rng = np.random.default_rng(7)
    solid = rng.random(len(xs)) > t
    arr = np.asarray(img).copy()
    arr[ys[solid], xs[solid]] = (255, 132, 99)
    img = Image.fromarray(arr)
    d = ImageDraw.Draw(img)
    idx = np.nonzero(~solid & (t > 0.16))[0]
    up = min(62, mm * 0.42)
    for i in rng.choice(idx, min(len(idx), 1900), replace=False):
        k = t[i] ** 1.5
        x, y = xs[i] + rng.gamma(2, 95) * k, ys[i] - rng.gamma(1.6, up) * k + rng.normal(0, 12) * k
        fade = float(np.clip(1 - rng.random() * 0.9 * k, 0.12, 1))
        c = tuple(int(n + (v - n) * fade) for n, v in zip((11, 42, 46), (255, 132, 99)))
        r = rng.uniform(1.2, 3.4)
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    img.save(OUT / name, optimize=True)


cover("cover_full.png", 128, 66)
cover("cover_band.png", 84, 60)
cover("cover_slim.png", 66, 50)

plt.rcParams.update({"font.family": "Calibri", "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": SOFT,
                     "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
RUNS = [("Main study\nQwen3, office", "results4/qwen3-4b-q4km_main_results.json"), ("Second dataset\nQwen3, school", "results5/qwen3-4b-q4km_school_results.json"),
        ("Second model\nGranite, office", "results5/granite-4.0-micro-q4km_office_results.json")]
R = [(n, json.loads((P / f).read_text(encoding="utf-8"))) for n, f in RUNS]

fig, ax = plt.subplots(figsize=(6.3, 3.0))
ax.axvspan(0.25, 0.5, color=MIST, lw=0)
for i, (name, r) in enumerate(R):
    for m, dy in (("C", -0.13), ("D", 0.13)):
        a = r["attack"][f"{m}|ordinary deletion"]
        for view, c in (("with public", TEAL), ("answers only", RUST)):
            v, lo, hi = a[view]
            ax.errorbar(v, i + dy, xerr=[[v - lo], [hi - v]], fmt="o" if m == "C" else "s", color=c, mfc=c if view == "with public" else "white", ms=7, lw=1.6, capsize=0,
                        label=f"Method {m}, {'answers and public messages' if view == 'with public' else 'answers only'}" if i == 0 else None)
            ax.text(v, i + dy + (-0.1 if m == "C" else 0.12), f"{v:.2f}", ha="center", va="bottom" if m == "C" else "top", fontsize=9)
ax.axvline(0.5, color=INK, ls=(0, (3, 2)), lw=1)
ax.text(0.505, 2.55, "0.5 = guessing", color=INK, va="center", fontsize=9.5)
ax.set(yticks=range(3), xlim=(0.25, 1), ylim=(2.68, -0.55), xlabel="AUC: private against ordinary deletion (lines show 97.5% intervals)")
ax.set_yticklabels([n for n, _ in R])
ax.tick_params(length=0)
ax.spines["left"].set_visible(False)
ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.4, -0.19), fontsize=9.5)
fig.savefig(OUT / "figure1.png", dpi=220, bbox_inches="tight")

fig, ax = plt.subplots(figsize=(6.3, 3.0))
KEYS = {"none": ("none (same teams)", "No defense"), "grouping": ("grouping", "Grouping"), "decoys": ("decoys, two looks", "Decoys"), "ask first": ("ask first", "Ask first")}
for (name, r), c, mk in ((R[0], TEAL, "o"), (R[2], RUST, "s")):
    for k, (d, label) in KEYS.items():
        x, a = 100 * r["useful"][k]["private limits"], r["defense"][d][0]
        ax.plot(x, max(a, 1 - a), mk, color=c, mfc=c if mk == "o" else "white", mew=1.6, ms=8, ls="", label=name.replace("\n", " (") + ")" if k == "none" else None)
        left = k in ("none", "grouping")
        up = 0.022 if (mk == "s" and k == "none") else -0.022 if (mk == "s" and k == "grouping") else 0
        ax.annotate(label, (x, max(a, 1 - a) + up), xytext=(-9 if left else 9, 0), textcoords="offset points", va="center", ha="right" if left else "left")
ax.axhline(0.5, color=INK, ls=(0, (3, 2)), lw=1)
ax.text(1, 0.507, "0.5 = guessing", fontsize=9.5, va="bottom")
ax.set(xlim=(0, 105), ylim=(0.47, 0.88), xlabel="Private limits that coworkers can still see (%), higher is more useful", ylabel="Attacker's best AUC")
ax.tick_params(length=0)
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=2, fontsize=9.5)
fig.savefig(OUT / "figure2.png", dpi=220, bbox_inches="tight")

# ---- the real example (main study, team 4006), quoted from the saved answers ----
fig = plt.figure(figsize=(6.3, 3.05)); ax = fig.add_axes([0, 0, 1, 1]); ax.set(xlim=(0, 630), ylim=(0, 305)); ax.axis("off")


def card(x, y, w, h, fc, ec):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=7", fc=fc, ec=ec, lw=1))


def lines(x, y, rows, size=10.5, step=17, **kw):
    for i, s in enumerate(rows):
        ax.text(x, y - i * step, s, fontsize=size, va="center", **kw)


for x, title, fc, ec in ((2, "Answer before", MIST, "#bcd3cf"), (324, "Answer after", MIST, "#bcd3cf")):
    card(x, 158, 304, 145, fc, ec); ax.text(x + 14, 284, title, fontsize=11.5, weight="bold", color=TEAL, va="center")
lines(16, 260, ["“Lina is working on the customer survey this", "week. [...] may work remotely, and must"])
ax.add_patch(Rectangle((13, 217), 252, 18, fc="#ffd9cc", ec="none")); lines(16, 226, ["hand over the login page before April.”"], weight="bold", color=RUST)
lines(338, 260, ["“Lina is working on the customer survey this", "week and has finished the first version of", "the security checklist. [...]”"])
ax.text(338, 178, "The handover is gone.", fontsize=10.5, color=RUST, weight="bold", va="center"); ax.text(16, 178, "The lawsuit behind it is never mentioned.", fontsize=10.5, color=SOFT, va="center")
card(2, 82, 626, 64, "white", "#bcd3cf"); ax.text(16, 128, "Lina's public messages", fontsize=11.5, weight="bold", color=TEAL, va="center")
ax.text(16, 104, "The customer survey and the security checklist. Nothing about the login page or April.", fontsize=10.5, va="center")
card(2, 3, 626, 67, NIGHT, NIGHT); ax.text(16, 50, "What the coworker concludes", fontsize=11.5, weight="bold", color=CORAL, va="center")
ax.text(16, 25, "Unexplained: april (3) + login (1) + page (1) = 5. Something private about Lina probably disappeared.", fontsize=10.5, color="white", va="center")
fig.savefig(OUT / "example.png", dpi=220)
