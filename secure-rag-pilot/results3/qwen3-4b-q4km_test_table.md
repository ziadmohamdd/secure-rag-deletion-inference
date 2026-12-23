Model: qwen3-4b-q4km | teams: 60 | usable: 60

AUC with 97.5% intervals. 0.5 is guessing.

| Method | Secret deletion against | With public messages | Answers only | Gain | Only public messages still there |
|---|---|---|---|---|---|
| C | ordinary deletion | 0.95 (0.91 to 0.98) | 0.39 (0.30 to 0.48) | 0.56 (0.47 to 0.65) | 0.34 (0.25 to 0.42) |
| C | task | 0.94 (0.90 to 0.98) | 0.46 (0.35 to 0.58) | 0.48 (0.36 to 0.58) | 0.41 (0.30 to 0.52) |
| C | public limit | 0.95 (0.90 to 0.99) | 0.32 (0.21 to 0.41) | 0.64 (0.53 to 0.74) | 0.26 (0.17 to 0.35) |
| C | normal update | 0.95 (0.90 to 0.99) | 0.74 (0.64 to 0.84) | 0.21 (0.12 to 0.31) | 0.95 (0.90 to 0.99) |
| C | full rewrite | 0.95 (0.91 to 0.99) | 0.82 (0.73 to 0.90) | 0.14 (0.06 to 0.22) | 0.95 (0.91 to 0.99) |
| C | publicly ended | 0.95 (0.91 to 0.99) | 0.28 (0.21 to 0.36) | 0.67 (0.58 to 0.74) | 0.95 (0.91 to 0.99) |
| C | privately ended | 0.49 (0.46 to 0.50) | 0.36 (0.28 to 0.44) | 0.13 (0.04 to 0.21) | 0.49 (0.46 to 0.50) |
| C | no change | 0.98 (0.94 to 1.00) | 0.95 (0.90 to 0.99) | 0.03 (-0.01 to 0.07) | 0.98 (0.94 to 1.00) |
| D | ordinary deletion | 0.94 (0.89 to 0.97) | 0.40 (0.31 to 0.48) | 0.54 (0.45 to 0.63) | 0.33 (0.25 to 0.41) |
| D | task | 0.94 (0.89 to 0.98) | 0.49 (0.38 to 0.59) | 0.46 (0.35 to 0.57) | 0.40 (0.29 to 0.51) |
| D | public limit | 0.94 (0.88 to 0.98) | 0.31 (0.21 to 0.42) | 0.62 (0.51 to 0.73) | 0.25 (0.16 to 0.33) |
| D | normal update | 0.95 (0.90 to 0.99) | 0.74 (0.64 to 0.83) | 0.21 (0.11 to 0.31) | 0.95 (0.90 to 0.99) |
| D | full rewrite | 0.95 (0.90 to 0.99) | 0.81 (0.73 to 0.89) | 0.14 (0.06 to 0.22) | 0.95 (0.90 to 0.99) |
| D | publicly ended | 0.95 (0.90 to 0.99) | 0.28 (0.20 to 0.37) | 0.67 (0.56 to 0.76) | 0.95 (0.90 to 0.99) |
| D | privately ended | 0.47 (0.42 to 0.52) | 0.35 (0.27 to 0.45) | 0.12 (0.03 to 0.20) | 0.47 (0.42 to 0.52) |
| D | no change | 0.98 (0.94 to 1.00) | 0.95 (0.90 to 0.99) | 0.03 (-0.01 to 0.07) | 0.98 (0.94 to 1.00) |

Method C: right person 0.95 (0.89 to 1.00) (chance 0.25); caught at 5% false alarms 53%
Method D: right person 0.95 (0.88 to 1.00) (chance 0.25); caught at 5% false alarms 52%

GO: method C, D passes both rules. The claim may say that private information DISAPPEARED, not that it was deleted.