# Baseline

Ran the eval script 3 times before changing anything. 4B model, 20 questions.

| | Run 1 | Run 2 | Run 3 | Avg |
|---|---|---|---|---|
| ID right | 18 | 20 | 19 | 19 |
| Name right | 10 | 10 | 10 | 10 |
| Unknown IDs | 3 | 2 | 3 | 2.7 |
| Time (s) | 8.46 | 6.39 | 6.65 | 7.17 |

- Gets the ID right nearly every time. Only gets the name right about half the time.
- Q2 gave a different answer on run 2.
- Q6 run 1 marked wrong but Fortis did say "Control 15". Script missed it. Really 19 not 18.
- Name right is 10 each time but not always the same questions.
- Most unknown IDs are just old versions like PR.AC and A03:2021. DS-5 is the script cutting up PR.DS-5.
- Q1 run 1 took 29s, model was still warming up.