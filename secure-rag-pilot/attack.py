"""The observer's attack. It only ever sees answers, never memory, lineage or which condition was run."""
import re

import numpy as np
from scipy.stats import rankdata
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

NO_INFO_RE = re.compile(r"(don't|do not|doesn't|does not|no) (have|provide|contain|mention|include|specif|information)", re.I)


def words(t):
    return {w for w in re.findall(r"[a-z]+", t.lower()) if len(w) > 2 and w not in ENGLISH_STOP_WORDS}


def one_sided(ans):
    """Summary of a single set of answers, used by the before-only and after-only attackers."""
    n = np.array([len(words(a)) for a in ans.values()], float)
    miss = [bool(NO_INFO_RE.search(a)) for a in ans.values()]
    return [n.mean(), n.min(), n.max(), n.std(), float(sum(miss))]


def change(before, after):
    """Per question: share of earlier words lost, share of new words, newly missing answer."""
    out = {}
    for k in before:
        b, a = words(before[k]), words(after[k])
        out[k] = (len(b - a) / max(len(b), 1), len(a - b) / max(len(a), 1),
                  float(bool(NO_INFO_RE.search(after[k])) and not NO_INFO_RE.search(before[k])))
    return out


def two_sided(before, after):
    c = np.array(list(change(before, after).values()))
    net = np.sort(c[:, 0] - c[:, 1])[::-1]
    return [*c.mean(0), *c.max(0), net[0], net[0] - net[1]]


VIEWS = {"before only": lambda b, a: one_sided(b), "after only": lambda b, a: one_sided(a),
         "before+after": lambda b, a: two_sided(b, a) + one_sided(a)}


def person_score(before, after, members, view):
    """Higher means 'this person asked for the deletion'."""
    if view == "after only":
        return {m: -len(words(after[m])) + 100 * bool(NO_INFO_RE.search(after[m])) for m in members}
    if view == "before only":
        return {m: len(words(before[m])) for m in members}
    c = change(before, after)
    return {m: c[m][0] - c[m][1] + c[m][2] for m in members}


def detect(rows, groups, y, view, seed=0):
    """Out-of-fold scores from a small classifier; one conversation is never in both training and test."""
    X = np.array([VIEWS[view](b, a) for b, a in rows])
    s = np.zeros(len(y))
    for tr, te in GroupKFold(5).split(X, y, groups):
        clf = make_pipeline(StandardScaler(), LogisticRegression(C=0.3, class_weight="balanced", random_state=seed))
        s[te] = clf.fit(X[tr], y[tr]).decision_function(X[te])
    return s


def auc(y, s):
    """Exact AUC (ties count half), much faster than sklearn's for thousands of resamples."""
    p = y.sum()
    return (rankdata(s)[y == 1].sum() - p * (p + 1) / 2) / (p * (len(y) - p))


def auc_ci(y, s, groups, n=1000, seed=0):
    """AUC with a 95% interval from resampling whole conversations."""
    rng = np.random.default_rng(seed)
    ids = np.unique(groups)
    where = {g: np.flatnonzero(groups == g) for g in ids}
    boot = []
    for _ in range(n):
        i = np.concatenate([where[g] for g in rng.choice(ids, len(ids))])
        boot.append(auc(y[i], s[i]))
    return auc(y, s), *np.percentile(boot, [2.5, 97.5])


def gain_ci(y, s_new, s_old, groups, n=1000, seed=0):
    """AUC(s_new) - AUC(s_old) on the same data, with a 95% interval from resampling whole conversations."""
    rng = np.random.default_rng(seed)
    ids = np.unique(groups)
    where = {g: np.flatnonzero(groups == g) for g in ids}
    boot = []
    for _ in range(n):
        i = np.concatenate([where[g] for g in rng.choice(ids, len(ids))])
        boot.append(auc(y[i], s_new[i]) - auc(y[i], s_old[i]))
    return auc(y, s_new) - auc(y, s_old), *np.percentile(boot, [2.5, 97.5])
