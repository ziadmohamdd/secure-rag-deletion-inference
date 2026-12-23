Model: qwen3-4b-q4km | teams: 200 | usable: 200

AUC with 97.5% intervals. 0.5 is guessing.

| Method | Private deletion against | With public messages | Answers only | Gain |
|---|---|---|---|---|
| C | ordinary deletion | 0.81 (0.77 to 0.85) | 0.40 (0.35 to 0.46) | 0.41 (0.35 to 0.47) |
| C | normal update | 0.83 (0.79 to 0.86) | 0.68 (0.63 to 0.74) | 0.14 (0.09 to 0.20) |
| C | full rewrite | 0.80 (0.76 to 0.85) | 0.72 (0.68 to 0.77) | 0.08 (0.03 to 0.12) |
| C | publicly ended | 0.82 (0.78 to 0.86) | 0.46 (0.42 to 0.51) | 0.36 (0.30 to 0.42) |
| C | privately ended | 0.49 (0.47 to 0.51) | 0.48 (0.44 to 0.52) | 0.01 (-0.03 to 0.05) |
| D | ordinary deletion | 0.77 (0.73 to 0.81) | 0.41 (0.37 to 0.46) | 0.36 (0.30 to 0.41) |
| D | normal update | 0.84 (0.80 to 0.88) | 0.70 (0.65 to 0.76) | 0.14 (0.09 to 0.19) |
| D | full rewrite | 0.82 (0.78 to 0.86) | 0.74 (0.69 to 0.79) | 0.08 (0.04 to 0.12) |
| D | publicly ended | 0.84 (0.80 to 0.87) | 0.48 (0.44 to 0.52) | 0.36 (0.30 to 0.41) |
| D | privately ended | 0.51 (0.48 to 0.53) | 0.50 (0.46 to 0.54) | 0.01 (-0.03 to 0.05) |
| A | normal update | 0.30 (0.26 to 0.35) | - | - |
| B | normal update | 0.90 (0.87 to 0.93) | - | - |

Method A: right person 0.23 (0.20 to 0.27) (chance 0.25)
Method B: right person 0.91 (0.87 to 0.95) (chance 0.25)
Method C: right person 0.86 (0.81 to 0.91) (chance 0.25); caught at 5% false alarms 15%
Method D: right person 0.77 (0.71 to 0.83) (chance 0.25); caught at 5% false alarms 14%

Defenses (100 teams), private against ordinary deletion:

| Defense | Attack AUC |
|---|---|
| none (same teams) | 0.81 (0.74 to 0.86) |
| grouping | 0.74 (0.68 to 0.80) |
| decoys, one look | 0.50 (0.47 to 0.54) |
| decoys, two looks | 0.52 (0.47 to 0.56) |
| ask first | 0.22 (0.17 to 0.27) |

| Defense | Other private limits shown | Public limit shown | Tasks shown |
|---|---|---|---|
| none | 98% | 98% | 94% |
| grouping | 98% | 100% | 94% |
| decoys | 54% | 100% | 96% |
| ask first | 11% | 98% | 97% |

CONFIRMED: method C, D passes both rules. Defenses that work: decoys, ask first.