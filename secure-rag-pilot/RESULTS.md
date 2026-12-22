# Pilot result, 22 December 2026

Qwen2.5-1.5B-Instruct (fp16) on a Colab T4, 30 fictional conversations, 6.6 minutes. Table: `results/qwen2.5-1.5b-fp16_table.md`.

**By the fixed rules: GO, for method B only. In our reading, this does not support the research claim yet.**

| Method | Detection AUC (95% CI) | Gain over after-only |
|---|---|---|
| B full removal | 0.84 (0.72 to 0.93) | 0.09 (0.01 to 0.18) |
| C remove and rewrite | 0.51 (0.38 to 0.63) | 0.13 (0.01 to 0.26) |
| D clean rebuild | 0.59 (0.48 to 0.71) | 0.03 (-0.09 to 0.15) |

## Why the pass is weak (checks made after seeing the result)

- **It comes from a visible gap.** Method B deletes the shared project note and does not replace it. The project answer is then
  missing in 17 of 21 conversations, against 3 of 21 with no change. Without the project question, B's average AUC over 40 random
  data splits falls from 0.84 to 0.49.
- **It does not show that a secret was deleted.** Secret against ordinary deletion is at chance: B 0.48, C 0.46, D 0.53.
- **It does not identify the person.** B 0.30, C 0.21, D 0.11, where chance is 0.25.
- **C and D are not clearly detected.** This is not proof that they are safe: on average only 26% of the words describing the
  secret's work effect appeared in the author's answer even before deletion, so there was little to lose.
- **The model often broke the privacy instruction.** It openly stated part of the private reason in 9 of 30 conversations; those were excluded.

Reproduce the extra checks with `python check_results.py results/qwen2.5-1.5b-fp16_answers.json`.
