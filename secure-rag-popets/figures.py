"""Figures of the PoPETs version.   python -X utf8 figures.py   (uses the saved answers, no model is run)"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

HERE = Path(__file__).resolve().parent
P = HERE.parent / "secure-rag-pilot"
sys.path.insert(0, str(P))
import test3  # noqa: E402
from main_study import compare, observe  # noqa: E402
from test2 import gives_away  # noqa: E402

BLUE, ORANGE, GREEN, PURPLE, INK, GREY = "#0072B2", "#D55E00", "#009E73", "#9B4DCA", "#1A1A1A", "#666666"
LB, LO, LG, LX = "#E6F1F8", "#FCEBDD", "#E3F4EE", "#F3F3F3"
FONT = next(f for f in ("Segoe UI", "DejaVu Sans") if any(x.name == f for x in font_manager.fontManager.ttflist))
plt.rcParams.update({"font.family": FONT, "font.size": 7.5, "axes.titlesize": 8.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.labelsize": 7.8, "legend.fontsize": 7.2,
                     "xtick.labelsize": 7.2, "ytick.labelsize": 7.2, "axes.grid": True, "grid.color": "0.9", "grid.linewidth": 0.6, "axes.axisbelow": True, "axes.linewidth": 0.7,
                     "axes.edgecolor": "0.35", "pdf.fonttype": 42})


def save(fig, name):
    fig.savefig(HERE / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02, metadata={"CreationDate": None, "Creator": None, "Producer": None})
    plt.close(fig)


def canvas(w, h):
    """An empty drawing area measured in points, so that text and boxes keep their proportions."""
    fig = plt.figure(figsize=(w / 72, h / 72)); ax = fig.add_axes([0, 0, 1, 1]); ax.set(xlim=(0, w), ylim=(0, h)); ax.axis("off")
    return fig, ax


def card(ax, x, y, w, h, fc="white", ec="0.75", lw=0.8, ls="-", r=4, z=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))


def width(ax, s, size, weight="normal"):
    t = ax.text(0, 0, s, fontsize=size, weight=weight); w = t.get_window_extent(ax.figure.canvas.get_renderer()).width * 72 / ax.figure.dpi; t.remove()
    return w


def flow(ax, x, y, right, parts, size=7, lead=11.5):
    """Writes text word by word with line breaks. A part is (text, style): None, "hot" (highlighted) or "gone" (an empty gap)."""
    x0, space = x, width(ax, "a b", size) - width(ax, "ab", size)
    for text, style in parts:
        weight = "bold" if style == "hot" else "normal"
        for word in text.split():
            w = width(ax, word, size, weight)
            if x + w > right:
                x, y = x0, y - lead
            if style == "hot":
                ax.add_patch(Rectangle((x - 1.4, y - 3), w + space + 1.4, 10.4, fc="#FBCFAE", ec="none", zorder=2))
            ax.text(x, y, word, fontsize=size, weight=weight, color=INK, va="baseline", zorder=3); x += w + space
    return y


def person(ax, x, y, s, color):
    ax.add_patch(Circle((x, y + 2.6 * s), 2.1 * s, fc=color, ec="none", zorder=4)); ax.add_patch(FancyBboxPatch((x - 2.9 * s, y - 3.4 * s), 5.8 * s, 2.6 * s, boxstyle=f"round,pad=0,rounding_size={1.25 * s}", fc=color, ec="none", zorder=4))


def lock(ax, x, y, s, color):
    ax.add_patch(matplotlib.patches.Arc((x, y + 2.4 * s), 3 * s, 4 * s, theta1=0, theta2=180, color=color, lw=1.2, zorder=4)); ax.add_patch(FancyBboxPatch((x - 2.3 * s, y - 1.8 * s), 4.6 * s, 4 * s, boxstyle=f"round,pad=0,rounding_size={0.6 * s}", fc=color, ec="none", zorder=4))


def arrow(ax, a, b, color=INK, lw=1.1, style="arc3"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=8, lw=lw, color=color, shrinkA=0, shrinkB=0, connectionstyle=style, zorder=3))


RUNS = [("Main study", "results4/qwen3-4b-q4km_main"), ("Second dataset", "results5/qwen3-4b-q4km_school"), ("Second model", "results5/granite-4.0-micro-q4km_office")]
RES = [json.loads((P / f"{f}_results.json").read_text(encoding="utf-8")) for _, f in RUNS]
DATA = [[r for r in json.loads((P / f"{f}_data.json").read_text(encoding="utf-8")) if not gives_away(r)] for _, f in RUNS]
TEAM = next(r for r in DATA[0] if r["id"] == 4006)          # the team of the worked example
BEFORE, AFTER = TEAM["answers"]["before"]["Lina"], TEAM["answers"]["secret-C"]["Lina"]
HOT = "must hand over the login page before April."
assert HOT in BEFORE and HOT not in AFTER

# ---- 1. storyboard (one column) ----
fig, ax = canvas(241, 240)
card(ax, 1, 196, 239, 43, LO, ORANGE)
lock(ax, 13, 227, 1.6, ORANGE); ax.text(23, 228, "Lina, in private", fontsize=7.6, weight="bold", va="center", color=ORANGE); ax.text(234, 228, "never shown to the team", fontsize=6.4, va="center", ha="right", color=GREY, style="italic")
flow(ax, 9, 213, 236, [("“I am meeting my lawyer about a lawsuit, so I have to hand over the login page before April.”", None)], 7, 10.5)
ax.plot([12, 12], [58, 190], color="0.75", lw=1.6, zorder=0)
for y, t, c in ((166, "1", BLUE), (130, "2", ORANGE), (90, "3", BLUE)):
    ax.add_patch(Circle((12, y), 6.4, fc=c, ec="white", lw=1, zorder=4)); ax.text(12, y - 0.3, t, color="white", weight="bold", fontsize=7.2, ha="center", va="center", zorder=5)
card(ax, 25, 142, 215, 47, LB, BLUE)
ax.text(32, 179.5, "Assistant to a coworker, before", fontsize=7.4, weight="bold", color=BLUE, va="center")
flow(ax, 32, 164, 236, [("Lina is working on the customer survey this week. … may work remotely, and", None), (HOT, "hot"), ("…", None)], lead=13)
ax.text(27, 130, "Lina deletes the private message", fontsize=7.6, weight="bold", color=ORANGE, va="center")
card(ax, 25, 59, 215, 59, LB, BLUE)
ax.text(32, 108.5, "Assistant to the same coworker, after", fontsize=7.4, weight="bold", color=BLUE, va="center")
flow(ax, 32, 94, 236, [("Lina is working on the customer survey this week and has finished the first version of the security checklist. …", None)])
card(ax, 32, 63.5, 200, 12, "white", ORANGE, 0.9, (0, (3, 2)), 3, 2); ax.text(132, 69.3, "the handover before April is gone", fontsize=6.7, color=ORANGE, ha="center", va="center", style="italic", zorder=3)
card(ax, 1, 1, 239, 48, "#262626", "#262626"); person(ax, 16, 24, 2.6, "white")
ax.text(32, 38.5, "Coworker", fontsize=7.6, weight="bold", color="white", va="center")
ax.text(32, 25.5, "None of Lina’s public messages explains the loss.", fontsize=7, color="white", va="center"); ax.text(32, 12.5, "Something private about Lina has disappeared.", fontsize=7.4, weight="bold", color="#FFB380", va="center")
arrow(ax, (12, 59), (12, 50), "0.5")
save(fig, "overview")

# ---- 2. the attack on the same team (full width) ----
B, A = test3.terms(BEFORE), test3.terms(AFTER)
score = observe(TEAM, "secret-C"); lost = sorted(B - A)
assert lost == ["april", "hand", "login", "page", "remotely"] and score["Lina"] == 5
U = set().union(*(test3.terms(t) for a, t in TEAM["public"] if a == "Lina"))
assert not (U & set(lost)) and {"hand", "remotely"} <= test3.FILLER and not {"april", "login", "page"} & test3.FILLER
fig, ax = canvas(506, 150)
X = [0, 148, 296, 396]; W = [132, 132, 84, 110]
HEAD = [("1", "Words in the earlier answer", BLUE), ("2", "Cross out what is explained", GREEN), ("3", "Unexplained", ORANGE), ("4", "Score each member", INK)]
for x, w, (n, t, c) in zip(X, W, HEAD):
    card(ax, x + 0.5, 1, w - 1, 129, "white", "0.8"); ax.add_patch(Circle((x + 9, 141), 6.6, fc=c, ec="none")); ax.text(x + 9, 140.7, n, color="white", weight="bold", ha="center", va="center", fontsize=7.6); ax.text(x + 20, 141, t, weight="bold", fontsize=7.8, va="center", color=c)


def chips(x, y, right, words, style, size=7.2):
    x0 = x
    for w in words:
        fc, ec, tc, strike = style(w); n = width(ax, w, size, "bold" if fc == ORANGE else "normal") + 9
        if x + n > right:
            x, y = x0, y - 16.5
        card(ax, x, y - 6, n, 12.5, fc, ec, 0.8, r=5, z=2); ax.text(x + n / 2, y - 0.2, w, fontsize=size, ha="center", va="center", color=tc, weight="bold" if fc == ORANGE else "normal", zorder=3)
        if strike:
            ax.plot([x + 3, x + n - 3], [y, y], color=tc, lw=0.9, zorder=4)
        x += n + 4
    return y


ORDER = lost + sorted(B & A)
chips(7, 116, 128, ORDER, lambda w: (LB, BLUE, INK, False), 8.2)
y = 117
for label, words, c, fc in (("still in the later answer, A", sorted(B & A), GREY, LX), ("in Lina’s public messages, U", sorted((B & U) - A), GREEN, LG), ("always ignored, F", ["hand", "remotely"], PURPLE, "#F3EAF9")):
    ax.text(155, y, label, fontsize=6.9, color=c, weight="bold", va="center")
    y = chips(155, y - 14, 276, words, lambda w: (fc, c, c, True), 6.9) - 18 if words else (ax.text(155, y - 12, "nothing more", fontsize=6.9, color=GREY, style="italic", va="center"), y - 26)[1]
y = 108
for w, v in (("april", 3), ("login", 1), ("page", 1)):
    chips(304, y, 376, [w], lambda _: (ORANGE, ORANGE, "white", False), 8); ax.text(370, y, f"+{v}", fontsize=9, weight="bold", color=ORANGE, ha="right", va="center"); y -= 22
ax.plot([304, 371], [y + 9, y + 9], color="0.6", lw=0.8); ax.text(304, y - 5, "s(Lina)", fontsize=8, va="center", color=INK); ax.text(370, y - 5, "5", fontsize=12, weight="bold", color=ORANGE, ha="right", va="center")
ax.text(338, 11, "a date counts 3", fontsize=6.6, color=GREY, style="italic", ha="center", va="center")
for i, m in enumerate(["Lina", "Karim", "Mona", "Sara"]):
    y = 113 - 24 * i; c = ORANGE if score[m] else "0.65"; person(ax, 407, y, 1.6, c); ax.text(416, y, m, fontsize=7.6, va="center", weight="bold" if score[m] else "normal", color=INK)
    ax.add_patch(Rectangle((442, y - 5), 48, 10, fc="0.94", ec="none")); ax.add_patch(Rectangle((442, y - 5), 48 * score[m] / 5, 10, fc=ORANGE, ec="none", visible=score[m] > 0)); ax.text(495, y, score[m], fontsize=8.4, weight="bold", va="center", color=c if score[m] else GREY)
ax.text(451, 14, "S = 5, suspect: Lina", fontsize=8.2, weight="bold", ha="center", va="center", color=INK)
for x in (140, 288, 388):
    arrow(ax, (x - 6.5, 66), (x + 6.5, 66), INK, 1.4)
save(fig, "attack")

# ---- 3. results (full width) ----
fig, axs = plt.subplots(1, 3, figsize=(506 / 72, 2.35), gridspec_kw={"width_ratios": [1.25, 1, 1]})
ax = axs[0]
for i, (name, _) in enumerate(RUNS):
    for m, dy in (("C", -0.19), ("D", 0.19)):
        y = i + dy; (a, al, ah), (v, vl, vh) = (RES[i]["attack"][f"{m}|ordinary deletion"][k] for k in ("answers only", "with public"))
        ax.annotate("", (v - 0.018, y), (a + 0.018, y), arrowprops={"arrowstyle": "-|>", "color": "#9CC7E2", "lw": 1.6, "mutation_scale": 7, "shrinkA": 0, "shrinkB": 0}, zorder=2)
        for q, lo, hi, c in ((a, al, ah, "0.45"), (v, vl, vh, BLUE)):
            ax.plot([lo, hi], [y, y], color=c, lw=3.4, alpha=0.28, solid_capstyle="round", zorder=1)
            ax.plot(q, y, "o" if m == "C" else "s", color=c, ms=5.6, mec="white", mew=0.7, zorder=4)
        ax.text(vh + 0.02, y, f"{v:.2f}", va="center", fontsize=7, weight="bold", color=BLUE); ax.text(0.235, y, m, va="center", ha="center", fontsize=6.8, color=GREY)
ax.axvline(0.5, color=INK, lw=0.8, ls=(0, (3, 2)), zorder=1); ax.text(0.5, 2.62, "guessing", fontsize=6.6, color=INK, ha="center", va="bottom", bbox={"fc": "white", "ec": "none", "pad": 0.6})
ax.text(0.355, -0.5, "answers only", ha="center", fontsize=7, color="0.35", weight="bold"); ax.text(0.8, -0.5, "with public messages", ha="center", fontsize=7, color=BLUE, weight="bold")
ax.set(title="(a) Public messages reveal it", xlim=(0.2, 1.06), ylim=(2.65, -0.72), yticks=range(3), xlabel="AUC, private against ordinary deletion"); ax.set_yticklabels([n.replace(" ", "\n") for n, _ in RUNS]); ax.grid(axis="y", visible=False); ax.tick_params(axis="y", length=0)

ax = axs[1]
OTHER = ["task-C", "limit-C", "update", "refresh", "ended publicly"]
ax.axvspan(0, 5, color="#F6DDCB", lw=0, zorder=0)
for i, c, ls in ((1, GREEN, "-"), (0, BLUE, (0, (5, 1.5))), (2, PURPLE, (0, (5, 1.5, 1, 1.5)))):
    y, s, _ = compare(DATA[i], "secret-C", OTHER); t = np.arange(s.max() + 1, -2, -1)
    fpr, tpr = [np.array([np.mean(s[y == k] > x) for x in t]) for k in (0, 1)]
    ax.plot(100 * fpr, 100 * tpr, color=c, ls=ls, lw=1.8, drawstyle="steps-post", label=RUNS[i][0])
ax.plot([0, 100], [0, 100], color=GREY, lw=0.8); ax.text(61, 52, "guessing", color=GREY, rotation=40, fontsize=6.6)
ax.text(6.5, 95, "5%", fontsize=7, color="#A34700", weight="bold", va="center")
ax.set(title="(b) Single alarms are unreliable", xlim=(0, 100), ylim=(0, 102), xlabel="False alarms (%)", ylabel="Private deletions found (%)"); ax.legend(loc="lower right", framealpha=1, edgecolor="0.85", handlelength=2.6, borderpad=0.4)

ax = axs[2]; out = {}
for j, (i, name) in enumerate(((0, "Qwen3-4B"), (2, "Granite 4.0 Micro"))):
    for k, sign, c in (("refresh", -1, "0.55"), ("secret-C", 1, ORANGE)):
        s = np.array([max(observe(r, k).values()) for r in DATA[i]]); out[f"{'QSG'[i]}|{k}"] = [100 * float(np.mean(s >= x)) for x in range(1, 11)]
        h = [100 * np.mean(s == x) for x in range(10)] + [100 * np.mean(s >= 10)]
        ax.barh(np.arange(11), [sign * v for v in h], left=100 * j, color=c, height=0.86, lw=0)
        ax.plot([100 * j, 100 * j + sign * 37], [np.median(s)] * 2, color=INK, lw=0.9, ls=(0, (1.5, 1.2)))
    ax.plot([100 * j] * 2, [-0.5, 10.5], color="white", lw=1.2); ax.text(100 * j, 11.05, name, ha="center", fontsize=6.6, weight="bold", color=INK)
ax.text(-3, 8.55, "harmless\nrewrite", ha="right", va="center", fontsize=6.3, color="0.35", weight="bold"); ax.text(5, 8.55, "private\ndeletion", ha="left", va="center", fontsize=6.3, color=ORANGE, weight="bold")
ax.set(title="(c) Rewording looks like loss", xlim=(-48, 148), ylim=(-0.7, 12.1), ylabel="Team score S", yticks=[0, 2, 4, 6, 8, 10], xticks=[-30, 0, 30, 70, 100, 130], xlabel="Share of teams (%)"); ax.set_xticklabels(["30", "0", "30", "30", "0", "30"]); ax.set_yticklabels(["0", "2", "4", "6", "8", "10+"]); ax.grid(axis="y", visible=False)
fig.tight_layout(w_pad=1.1); save(fig, "results")

# ---- 4. defenses (one column) ----
fig, ax = plt.subplots(figsize=(3.35, 2.65))
ax.add_patch(Rectangle((0, 0.65), 100, 0.3, fc="#FBEFE7", ec="none", zorder=0)); ax.add_patch(Rectangle((66, 0.4), 34, 0.25, fc=LG, ec="none", zorder=0))
ax.axhline(0.65, color="#A34700", lw=0.8, ls=(0, (3, 2))); ax.axhline(0.5, color=INK, lw=0.8, ls=(0, (3, 2)))
ax.text(22, 0.643, "our mark, 0.65", fontsize=6.5, color="#A34700", va="top"); ax.text(2, 0.494, "guessing", fontsize=6.5, color=INK, va="top")
ax.text(83, 0.578, "goal:\nhidden and\nstill useful", fontsize=7.2, color="#00694D", ha="center", va="center", style="italic", linespacing=1.25)
KEYS = {"none": ("none (same teams)", "No defense"), "grouping": ("grouping", "Grouping"), "decoys": ("decoys, two looks", "Decoys"), "ask first": ("ask first", "Ask first (reversed)")}
AT = {("o", "none"): (-7, 3, "right"), ("s", "none"): (-7, 4, "right"), ("o", "grouping"): (-7, 0, "right"), ("s", "grouping"): (-7, -8, "right"), ("o", "ask first"): (7, 0, "left"), ("s", "ask first"): (7, 7, "left"), ("o", "decoys"): (7, -1, "left"), ("s", "decoys"): (-7, 2, "right")}
for r, c, mk, model, dx in ((RES[0], BLUE, "o", "Qwen3-4B", 0), (RES[2], PURPLE, "s", "Granite 4.0 Micro", 0)):
    for k, (d, label) in KEYS.items():
        x, (a, lo, hi) = 100 * r["useful"][k]["private limits"], r["defense"][d]
        if a < 0.5:
            a, lo, hi = 1 - a, 1 - hi, 1 - lo
        x += {("o", "none"): -0.7, ("o", "grouping"): 0.7, ("s", "none"): -0.7, ("s", "grouping"): 0.7}.get((mk, k), 0)
        ax.plot([x, x], [lo, hi], color=c, lw=3, alpha=0.3, solid_capstyle="round", zorder=2); ax.plot(x, a, mk, color=c, ms=6.4, mec="white", mew=0.8, zorder=4, label=model if k == "none" else None)
        ox, oy, ha = AT[mk, k]; ax.annotate(label, (x, a), xytext=(ox, oy), textcoords="offset points", ha=ha, va="center", fontsize=7, color=INK, zorder=5)
ax.set(xlim=(0, 102), ylim=(0.44, 0.9), xlabel="Other private limits that coworkers still see (%)", ylabel="Attacker's best AUC"); ax.legend(loc="upper center", bbox_to_anchor=(0.46, -0.17), ncol=2, frameon=False)
save(fig, "tradeoff")
(HERE / "scores.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print("lost", lost, "| still there", sorted(B & A), "| U", sorted((B & U) - A), "| scores", score)
