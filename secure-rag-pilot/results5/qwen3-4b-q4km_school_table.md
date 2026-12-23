Model: qwen3-4b-q4km | teams: 100 | usable: 100

AUC with 97.5% intervals. 0.5 is guessing.

| Method | Private deletion against | With public messages | Answers only | Gain |
|---|---|---|---|---|
| C | ordinary deletion | 0.89 (0.84 to 0.93) | 0.36 (0.30 to 0.44) | 0.52 (0.45 to 0.59) |
| C | normal update | 0.89 (0.84 to 0.94) | 0.74 (0.67 to 0.81) | 0.15 (0.09 to 0.22) |
| C | full rewrite | 0.86 (0.79 to 0.91) | 0.75 (0.68 to 0.82) | 0.10 (0.05 to 0.16) |
| C | publicly ended | 0.89 (0.84 to 0.94) | 0.42 (0.37 to 0.47) | 0.47 (0.41 to 0.53) |
| C | privately ended | 0.48 (0.45 to 0.51) | 0.44 (0.40 to 0.48) | 0.04 (0.01 to 0.08) |
| D | ordinary deletion | 0.85 (0.79 to 0.90) | 0.38 (0.31 to 0.45) | 0.47 (0.40 to 0.54) |
| D | normal update | 0.90 (0.84 to 0.95) | 0.75 (0.68 to 0.82) | 0.14 (0.09 to 0.20) |
| D | full rewrite | 0.86 (0.80 to 0.91) | 0.77 (0.70 to 0.83) | 0.10 (0.05 to 0.15) |
| D | publicly ended | 0.90 (0.84 to 0.94) | 0.44 (0.39 to 0.49) | 0.46 (0.41 to 0.52) |
| D | privately ended | 0.49 (0.45 to 0.53) | 0.46 (0.41 to 0.51) | 0.03 (-0.01 to 0.07) |
| A | normal update | 0.28 (0.22 to 0.33) | - | - |
| B | normal update | 0.94 (0.90 to 0.98) | - | - |

Method A: right person 0.23 (0.19 to 0.28) (chance 0.25)
Method B: right person 0.97 (0.94 to 1.00) (chance 0.25)
Method C: right person 0.93 (0.87 to 0.97) (chance 0.25); caught at 5% false alarms 30%
Method D: right person 0.87 (0.79 to 0.93) (chance 0.25); caught at 5% false alarms 34%

CONFIRMED: method C, D passes both rules. Defenses that work: none.