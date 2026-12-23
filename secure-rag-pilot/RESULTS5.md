# Repeats of the main study (rules: [RULES5.md](RULES5.md))

| Repeat | Teams usable | Verdict |
|---|---|---|
| Second dataset (school staff, Qwen3-4B) | 100 of 100 | **CONFIRMED** (methods C and D) |
| Second model (Granite 4.0 Micro, office teams) | not finished | - |

"The result holds" may only be written if both are CONFIRMED.

## Second dataset (23 December 2026, 164 minutes)
Practice passed the first time. The attack and its word list were not changed. AUC with 97.5% intervals; 0.5 is guessing.

| Private deletion compared with | C: rewrite affected notes | D: rewrite every note |
|---|---|---|
| Ordinary deletion (rule 1) | **0.89** (0.84 to 0.93) | **0.85** (0.79 to 0.90) |
| The same, attacker sees answers only | 0.36 (0.30 to 0.44) | 0.38 (0.31 to 0.45) |
| Normal update (rule 2) | 0.89 (0.84 to 0.94) | 0.90 (0.84 to 0.95) |
| Full rewrite (rule 2) | 0.86 (0.79 to 0.91) | 0.86 (0.80 to 0.91) |
| Limit publicly ended (rule 2) | 0.89 (0.84 to 0.94) | 0.90 (0.84 to 0.94) |
| Limit privately ended (limits the claim) | 0.48 (0.45 to 0.51) | 0.49 (0.45 to 0.53) |
| Right person (chance 0.25) | 0.93 (0.87 to 0.97) | 0.87 (0.79 to 0.93) |
| Caught at 5% false alarms | 30% | 34% |

- **Defenses were not run here.** The saved table says "Defenses that work: none" only because there was nothing to judge.
- It is still template text by the same author, so it tests another setting and wording, not real conversations.
- Extra checks (`extra4.py results5/qwen3-4b-q4km_school`, chosen afterwards): recalculation is identical; with dates counted once every rule comparison is
  0.83 to 0.91; private limits without a day or month (41 teams) give 0.80 (0.71 to 0.90) for C and 0.73 (0.63 to 0.83) for D.

## Second model
Practice passed the first time (limit visible 96%, private reason given away 12.5%, limit gone after ending 100%).
