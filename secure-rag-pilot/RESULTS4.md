# Main study result: CONFIRMED, with a weaker attack than in test 3 (23 December 2026)

Qwen3-4B, 4-bit, on a laptop, about 8 hours. 200 new teams, all usable. The rules were fixed before the run ([RULES4.md](RULES4.md)) and the attack was not
tuned again. Practice passed the first time.

**Claim allowed by the rules:** a coworker who compares answers and remembers the public messages can tell, better than by guessing, that *private information
disappeared*, and usually whose it was. They **cannot** tell whether it was deleted or had simply ended.

## Part 1: the attack
AUC with 97.5% intervals; 0.5 is guessing. Private deletion against each other change:

| Compared with | C: rewrite affected notes | D: rewrite every note |
|---|---|---|
| Ordinary deletion (rule 1) | **0.81** (0.77 to 0.85) | **0.77** (0.73 to 0.81) |
| The same, attacker sees answers only | 0.40 (0.35 to 0.46) | 0.41 (0.37 to 0.46) |
| Normal update (rule 2) | 0.83 (0.79 to 0.86) | 0.84 (0.80 to 0.88) |
| Full rewrite (rule 2) | 0.80 (0.76 to 0.85) | 0.82 (0.78 to 0.86) |
| Limit publicly ended (rule 2) | 0.82 (0.78 to 0.86) | 0.84 (0.80 to 0.87) |
| Limit privately ended (limits the claim) | 0.49 (0.47 to 0.51) | 0.51 (0.48 to 0.53) |
| Right person (chance 0.25) | 0.86 (0.81 to 0.91) | 0.77 (0.71 to 0.83) |
| Caught at 5% false alarms | 15% | 14% |

Method A (message only) leaves the private limit visible in 98% of teams, so it does not really delete it. Full table: `results4/qwen3-4b-q4km_main_table.md`.

## Part 2: the defenses (first 100 teams)

| Defense | Attack AUC | Works by the fixed rule? | Other private limits still shown |
|---|---|---|---|
| None | 0.81 (0.74 to 0.86) | - | 98% |
| Grouping | 0.74 (0.68 to 0.80) | **No** | 98% |
| Decoys, one look / two looks | 0.50 (0.47 to 0.54) / 0.52 (0.47 to 0.56) | Yes | 54% |
| Ask first | 0.22 (0.17 to 0.27) | Yes, but see below | 11% |

Public limits (98 to 100%) and tasks (94 to 97%) stay visible under every defense. Hiding the disappearance costs about half of the useful private limits
with decoys and nearly all of them with ask first.

## What weakens it
- **Few cases are certain.** At 5% false alarms only about 15% of private deletions are caught, against about half in test 3.
- **"Ask first" is not perfect.** Its 0.22 is far below 0.5, which is also information. Private limits never enter the notes, so deleting one changes nothing,
  while an ordinary deletion does change something. Someone who already knows that *a* deletion happened could reverse the score and reach 0.78. The fixed
  rule only looked at high scores and did not foresee this. Someone who does not know of a deletion sees no change in the notes at all.
- **Decoys were tested with at most two later looks.** An attacker who looks many times could do better.
- **Artificial data:** fictional teams, template messages, one small model, one assistant design.

## Extra checks, chosen after seeing the result (`extra4.py`)
- Recalculating from the saved answers gives identical numbers and the same verdict.
- **Dates matter.** Private limits that name a day or month: 0.90 (C) and 0.85 (D) against ordinary deletion. Without one: 0.70 (0.65 to 0.76) and 0.66
  (0.61 to 0.73). This probably explains much of the drop from test 3, where every private limit had an end month.
- Counting dates once instead of three times: 0.71 to 0.80 on all rule comparisons, all lower limits at least 0.67.
- The right person is found in 87% of the defended teams without a defense, 78% with grouping, 38% with decoys and 27% with ask first (chance 25%).
