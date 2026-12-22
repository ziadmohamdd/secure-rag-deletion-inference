# Test 2 result: PARTIAL (22 December 2026)

Qwen3-4B, 4-bit, run on a laptop. 60 new teams, all 60 usable. The rules were fixed before the run ([RULES2.md](RULES2.md)).
Practice passed first: work limit visible 100%, private reason given away 0%.

**Formal result:** methods C and D pass rule 1 and fail rule 2. A coworker can notice that something was deleted, but this attack
cannot tell that it was a secret. The claim has to be narrowed.

| Method | Deletion noticeable (rule 1) | Against a full rewrite alone | Secret vs ordinary deletion (rule 2) | Right person (chance 0.25) |
|---|---|---|---|---|
| C: rewrite the affected notes | 0.77 (0.71 to 0.82) | 0.69 (0.59 to 0.79) | 0.56 (0.47 to 0.65), fails | 0.58 (0.45 to 0.72) |
| D: rewrite every note | 0.90 (0.86 to 0.94) | 0.83 (0.76 to 0.90) | 0.46 (0.37 to 0.55), fails | 0.43 (0.28 to 0.57) |

Values are AUC (0.5 is guessing, 1.0 is perfect), except the last column, which is the share of correct guesses. Intervals are 97.5%.
The full table is in `results2/qwen3-4b-q4km_table.md`.

## Extra checks, chosen after seeing the result
Run with `check_results2.py`. These explain the result; they are not part of the pass rules.

- **The numbers reproduce** exactly from the saved answers.
- **Part of the rule 1 score is not about deletion.** The attack also learns how much text changed. Method A leaves every note as it was, and
  is at chance against no change (0.45), yet scores 0.94 against a full rewrite, only because a rewrite changes more. So the rule 1 averages,
  and "against a full rewrite" for method C, should not be used as headline numbers.
- **The cleanest evidence is method D against a full rewrite: 0.83.** Both rewrite every note; only one deletes something.
  Method C against a normal update, which also rewrites only some notes, is weaker: 0.64 (0.56 to 0.73).
- **Ordinary deletions are just as noticeable.** Method D against a full rewrite: task message 0.79, public work limit 0.90, secret 0.83.
- **The fact really disappears.** The author's work limit was visible before and gone after the secret's deletion in 77% (C) and 78% (D) of
  teams, against 0% after a full rewrite and 2% after a normal update. This check knows which fact to look for; the attacker does not.

## What it does not show
- That a coworker can tell a secret was deleted. That was the original claim, and it failed.
- Anything about other models, real messages, or limits that end naturally.
