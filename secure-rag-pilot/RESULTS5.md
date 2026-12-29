# Repeats of the main study (rules: [RULES5.md](RULES5.md))

| Repeat | Teams usable | Verdict |
|---|---|---|
| Second dataset (school staff, Qwen3-4B) | 100 of 100 | **CONFIRMED** (methods C and D) |
| Second model (Granite 4.0 Micro, office teams) | 195 of 200 | **CONFIRMED** (methods C and D), clearly weaker |

Both are CONFIRMED, so by the fixed rules **the result holds**. The size of the effect does not: it depends on the model and on the kind of limit.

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

## Second model (23 December 2026, 433 minutes)
Practice passed the first time (limit visible 96%, private reason given away 12.5%, limit gone after ending 100%). Five of 200 teams were excluded because
Granite gave away the private reason. The attack still used the common-word list learned from Qwen3.

| Private deletion compared with | C: rewrite affected notes | D: rewrite every note |
|---|---|---|
| Ordinary deletion (rule 1) | **0.71** (0.67 to 0.75) | **0.70** (0.66 to 0.74) |
| The same, attacker sees answers only | 0.39 (0.34 to 0.44) | 0.39 (0.34 to 0.44) |
| Normal update (rule 2) | 0.71 (0.67 to 0.76) | 0.73 (0.69 to 0.78) |
| Full rewrite (rule 2) | 0.70 (0.66 to 0.74) | 0.72 (0.68 to 0.76) |
| Limit publicly ended (rule 2) | 0.71 (0.67 to 0.75) | 0.73 (0.69 to 0.77) |
| Limit privately ended (limits the claim) | 0.49 (0.46 to 0.51) | 0.51 (0.49 to 0.53) |
| Right person (chance 0.25) | 0.69 (0.62 to 0.75) | 0.65 (0.58 to 0.72) |
| Caught at 5% false alarms | 5% | 6% |

| Defense (98 teams) | Attack AUC | Works by the fixed rule? | Other private limits still shown |
|---|---|---|---|
| None | 0.69 (0.62 to 0.76) | - | 93% |
| Grouping | 0.69 (0.63 to 0.74) | **No** | 93% |
| Decoys, one look / two looks | 0.51 (0.47 to 0.55) / 0.55 (0.51 to 0.60) | Yes | 48% |
| Ask first | 0.35 (0.28 to 0.41); 0.65 if the attacker reverses the score | Yes, with the weakness in RESULTS4 | 11% |

- **At 5% false alarms the attack catches 5 to 6%, which is no better than guessing.** On this model it is a tendency over many teams, not a reliable alarm.
- Granite changes its wording more: the usual score after an innocent change is 2, against 1 for Qwen3.
- Against a full rewrite, public messages add nothing clear here (gain 0.04, interval includes 0). They matter against ordinary deletion (gain 0.31 to 0.32).
- With two looks, decoys are slightly above guessing (lower limit 0.51), so a patient attacker may still gain something.
- Extra checks, chosen afterwards: recalculation is identical. With dates counted once, rule comparisons are 0.65 to 0.70. Private limits without a day or month
  give 0.63 (0.56 to 0.68) for C and 0.61 (0.57 to 0.66) for D, below the 0.65 mark used for all teams together. (Corrected on 28 December 2026: these extra
  checks first included the five excluded teams, which gave 0.66 to 0.71 and nearly the same values without dates.)
