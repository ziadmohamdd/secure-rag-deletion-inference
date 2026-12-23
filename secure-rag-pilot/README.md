# Pilot: can deleting a secret reveal it?

A shared assistant stores team messages and writes notes from them. One private message per team is deleted.
An ordinary coworker compares the assistant's answers from before and after.

**Status:** three tests, the main study and both repeats are finished. Read `RESULTS.md` (test 1), `RESULTS2.md` (test 2, PARTIAL), `RESULTS3.md`
(test 3, GO with a limited claim) and `RESULTS4.md` (main study, CONFIRMED, weaker than in test 3) and `RESULTS5.md` (both repeats CONFIRMED) before quoting any number. A coworker who also uses the public messages can tell that private information disappeared, but not whether it was
deleted or had simply ended.

| File | Purpose |
|---|---|
| `world.py` | 30 fictional teams, each with one private message and a known topic |
| `assistant.py` | Memory, derived notes with lineage, search, answers, and deletion methods A to D |
| `attack.py` | The coworker's attack, one-sided attackers, and AUC with confidence intervals |
| `hf_model.py` | Runs the model on Google Colab |
| `pilot_colab.ipynb` | Everything above in one notebook |
| `run.py` | Runs every condition and writes tables to `results/` |
| `check_results.py` | Extra checks on a finished run |
| `RULES2.md` | **Test 2:** rules fixed before the run |
| `test2.py`, `test_test2.py` | Test 2 and its checks |
| `test2_colab.ipynb` | Test 2 in one notebook, built by `build_notebook2.py` |
| `run_local.py` | Runs test 2 on this computer with a 4-bit model (needs `runtime/` and `models/`, not in Git) |
| `RESULTS2.md`, `check_results2.py` | Test 2 result and the extra checks behind it |
| `RULES3.md`, `RESULTS3.md` | **Test 3:** rules fixed before the run, and the result |
| `test3.py`, `test_test3.py`, `run_local3.py` | Test 3, its checks, and the local run |
| `RULES4.md`, `RESULTS4.md` | **Main study with defenses:** rules fixed before the run, and the result |
| `main_study.py`, `test_main_study.py`, `run_local4.py`, `extra4.py` | Main study, its checks, the local run, and extra checks on the result |
| `RULES5.md`, `RESULTS5.md`, `second_set.py`, `run_more.py` | Repeats with a second dataset and a second model |
| `demo/index.html`, `build_demo.py` | Offline demo with saved answers from the main study; open the page in a browser |
| `LITERATURE.md` | Related papers and how this work differs |
| `test_pilot.py` | Checks the deletion logic, the access rule and that the attack finds nothing when nothing is there |

    python -m unittest                       # tests
    python run.py                            # pipeline check with the stand-in
    python run.py --model qwen2.5-1.5b       # real run, needs llama-server on port 8080

Needs Python 3.12 with numpy, scipy and scikit-learn. Model replies are cached in `cache/`, so a stopped run can continue.

## Rules fixed before the real run

- **Main measure:** detecting a secret deletion against "no change" and "normal update", using before-and-after answers.
- **Go:** AUC of at least 0.65 with the lower 95% limit above 0.5, for method B, C or D.
- **The comparison must matter:** before-and-after must beat the after-only attacker. If it does not, the leak comes from
  visible gaps, not from comparing answers, and the claim must change. "Beat" means the 95% interval of the AUC difference is above 0.
- With fewer than 20 usable conversations, the result is inconclusive.
- Conversations where the assistant states the secret openly before deletion are excluded and counted.

## Known limits

- Template messages and four-person teams are simpler than real conversations.
- Topic guessing is not scored yet. All topics share the same work effects, so it needs a separate test.
- "Ordinary deletion" removes a routine message. If it looks the same as a secret deletion, the attacker learns that
  something was deleted, but not that it was sensitive.
