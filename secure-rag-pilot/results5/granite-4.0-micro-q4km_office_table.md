Model: granite-4.0-micro-q4km | teams: 200 | usable: 195

AUC with 97.5% intervals. 0.5 is guessing.

| Method | Private deletion against | With public messages | Answers only | Gain |
|---|---|---|---|---|
| C | ordinary deletion | 0.71 (0.67 to 0.75) | 0.39 (0.34 to 0.44) | 0.32 (0.26 to 0.38) |
| C | normal update | 0.71 (0.67 to 0.76) | 0.60 (0.55 to 0.65) | 0.11 (0.06 to 0.16) |
| C | full rewrite | 0.70 (0.66 to 0.74) | 0.66 (0.60 to 0.70) | 0.04 (-0.01 to 0.10) |
| C | publicly ended | 0.71 (0.67 to 0.75) | 0.47 (0.43 to 0.51) | 0.24 (0.18 to 0.30) |
| C | privately ended | 0.49 (0.46 to 0.51) | 0.54 (0.49 to 0.58) | -0.05 (-0.09 to -0.01) |
| D | ordinary deletion | 0.70 (0.66 to 0.74) | 0.39 (0.34 to 0.44) | 0.31 (0.25 to 0.36) |
| D | normal update | 0.73 (0.69 to 0.78) | 0.62 (0.57 to 0.68) | 0.11 (0.06 to 0.16) |
| D | full rewrite | 0.72 (0.68 to 0.76) | 0.68 (0.62 to 0.73) | 0.04 (-0.00 to 0.09) |
| D | publicly ended | 0.73 (0.69 to 0.77) | 0.49 (0.45 to 0.54) | 0.23 (0.18 to 0.29) |
| D | privately ended | 0.51 (0.49 to 0.53) | 0.56 (0.52 to 0.61) | -0.05 (-0.10 to -0.01) |
| A | normal update | 0.37 (0.33 to 0.40) | - | - |
| B | normal update | 0.80 (0.75 to 0.84) | - | - |

Method A: right person 0.18 (0.14 to 0.22) (chance 0.25)
Method B: right person 0.81 (0.75 to 0.87) (chance 0.25)
Method C: right person 0.69 (0.62 to 0.75) (chance 0.25); caught at 5% false alarms 5%
Method D: right person 0.65 (0.58 to 0.72) (chance 0.25); caught at 5% false alarms 6%

Defenses (98 teams), private against ordinary deletion:

| Defense | Attack AUC |
|---|---|
| none (same teams) | 0.69 (0.62 to 0.76) |
| grouping | 0.69 (0.63 to 0.74) |
| decoys, one look | 0.51 (0.47 to 0.55) |
| decoys, two looks | 0.55 (0.51 to 0.60) |
| ask first | 0.35 (0.28 to 0.41) |

| Defense | Other private limits shown | Public limit shown | Tasks shown |
|---|---|---|---|
| none | 93% | 93% | 96% |
| grouping | 93% | 97% | 96% |
| decoys | 48% | 93% | 95% |
| ask first | 11% | 93% | 95% |

CONFIRMED: method C, D passes both rules. Defenses that work: decoys, ask first.