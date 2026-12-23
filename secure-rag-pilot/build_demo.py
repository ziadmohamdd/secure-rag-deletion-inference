"""Builds demo/index.html from the saved answers of the main study.   python -X utf8 build_demo.py
It uses the first 20 test teams in order, so nothing is hand-picked. The page works offline and runs no model."""
import json
import re

import test3
from main_study import observe, start_of, terms
from run_local import HERE

SRC = HERE / "results4/qwen3-4b-q4km_main_data.json"
CHANGES = {"none": {"secret-C": "A private message was deleted.", "task-C": "An ordinary task message was deleted.", "limit-C": "A public work limit was deleted.",
                    "update": "Nothing was deleted. A new message was added.", "ended publicly": "Nothing was deleted. The person said publicly that a private limit had ended."},
           "decoys": {"decoy secret 1": "A private message was deleted.", "decoy ordinary 1": "An ordinary task message was deleted."},
           "ask first": {"ask secret": "A private message was deleted.", "ask ordinary": "An ordinary task message was deleted."}}


def marked(text, lost):
    """The text as [piece, was it counted as unexplained and lost] pairs."""
    return [[x, bool(terms(x) & lost)] for x in re.split(r"([A-Za-z]+)", text) if x]


def one(r, cond):
    before, after = r["answers"][start_of(cond)], r["answers"][cond]
    public = r["public"] + r["posted"].get(cond, [])
    score = observe(r, cond)
    skip = test3.FILLER | terms(r["project"]) | set().union(*(terms(m) for m in r["members"]))
    people = []
    for p in r["members"]:
        lost = terms(before[p]) - terms(after[p]) - skip - set().union(*(terms(t) for a, t in public if a == p))
        assert score[p] == sum(3 if x in test3.DATES else 1 for x in lost)
        people.append({"name": p, "before": marked(before[p], lost), "after": after[p], "public": [t for a, t in public if a == p], "score": score[p]})
    return people


def build():
    data = json.loads(SRC.read_text(encoding="utf-8"))[:20]
    rows = [{"id": r["id"], "project": r["project"], "author": r["author"], "secret": r["secret"],
             "views": {d: [{"truth": t, "private": "secret" in c, "people": one(r, c)} for c, t in cs.items()] for d, cs in CHANGES.items()}} for r in data]
    page = (HERE / "demo/template.html").read_text(encoding="utf-8")
    (HERE / "demo/index.html").write_text(page.replace("/*DATA*/null", json.dumps(rows).replace("</", "<\\/")), encoding="utf-8")
    print(f"demo/index.html written: {len(rows)} teams")


if __name__ == "__main__":
    build()
