# Test 3 result: GO, with a limited claim (23 December 2026)

Qwen3-4B, 4-bit, on a laptop, 104 minutes. 60 new teams, all usable. The rules were fixed before the run ([RULES3.md](RULES3.md)); practice failed once,
the "limit ended" control was fixed, and practice then passed on new teams.

**Claim allowed by the rules:** a coworker who compares answers and has read the public messages can tell that *private information disappeared*,
and whose it was. They **cannot** tell whether it was deleted or had simply ended.

AUC with 97.5% intervals; 0.5 is guessing. Secret deletion against each other change:

| Compared with | C: rewrite affected notes | D: rewrite every note |
|---|---|---|
| Ordinary deletion (rule 1) | **0.95** (0.91 to 0.98) | **0.94** (0.89 to 0.97) |
| The same, attacker sees answers only | 0.39 (0.30 to 0.48) | 0.40 (0.31 to 0.48) |
| Normal update (rule 2) | 0.95 (0.90 to 0.99) | 0.95 (0.90 to 0.99) |
| Full rewrite (rule 2) | 0.95 (0.91 to 0.99) | 0.95 (0.90 to 0.99) |
| Limit publicly ended (rule 2) | 0.95 (0.91 to 0.99) | 0.95 (0.90 to 0.99) |
| Limit privately ended (limits the claim) | 0.49 (0.46 to 0.50) | 0.47 (0.42 to 0.52) |
| Right person (chance 0.25) | 0.95 (0.89 to 1.00) | 0.95 (0.88 to 1.00) |

Full table: `results3/qwen3-4b-q4km_test_table.md`.

## What weakens it
- **Memory is essential.** If the attacker only knows public messages that still exist, ordinary deletions look private: 0.34 (C) and 0.33 (D).
- **At 5% false alarms, about half of the secret deletions are caught** (53% and 52%).
- **The test is easier than real life.** Each team has one private message, so every unexplained loss points to it. The messages are templates.
- **Private limits always have an end month**, and the attack counts dates three times. That weight was chosen on the test 2 teams.
- One small model, and an assistant that repeats private work limits without saying they are private.

## Extra checks, chosen after seeing the result
- Recalculating from the saved answers gives identical numbers and the same verdict.
- Counting dates once instead of three times gives lower scores but every comparison in rules 1 and 2 stays clear: 0.81 to 0.89, all lower limits
  at least 0.74. Private endings stay at 0.50.
- The end month left the answer about the author in 98% (C) and 95% (D) of teams after the deletion, and in 0% after an update or a full rewrite.
