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

## KEV questions before adding KEV

Ran all 30. Q1-Q20 same as before (18 right, Q6 script miss again).

Q21-Q30 (KEV): 0 out of 10.
- 7 times it made up a CVE. All old ones, like CVE-2021-22965 and CVE-2015-1553, said with total confidence.
- 3 times it said it couldn't find one. At least that's honest.
- Slower than the other questions. About 15s each vs 8s.

## After adding KEV
 
Q21-Q30 (KEV): 10 out of 10. Was 0. Every CVE right, no made-up ones. Faster too, about 7s vs 15s.
 
Q1-Q20: 18 right.
- Q6 right this time (said "CIS Control 15").
- Q16 now wrong. Said CWE-352 instead of CWE-79 and talked about the KEV data. Might be the KEV entries getting in the way.
- Q20 led with TA0001 (the tactic) instead of T1190. T1190 is in there further down.
- Need more runs to know if Q16 is a real side effect or just random.

## 3 runs after KEV
 
| | Run 1 | Run 2 | Run 3 | Avg | Before |
|---|---|---|---|---|---|
| KEV right | 10 | 10 | 10 | 10 | 0 |
| Q1-Q20 right | 18 | 19 | 19 | 18.7 | 19 |
| Time (s) | 7.71 | 8.13 | 6.52 | 7.45 | 7.17 |
 
- KEV 10/10 every time.
- Q16 got worse. Right 1 out of 3, was always right before. Keeps bringing up KEV stuff. Side effect of adding KEV.
- Q20 starts with TA0001 sometimes. T1190 is still in there. Not KEV.
- KEV names never match exactly, Fortis shortens them. Just go by the ID.

## After ID checker (11 Dec)
 
Ran once. Scores same.
 
- 6 answers had dodgy IDs. All 6 got a warning. None did before.
- Ignored DS-5, that was just my script.
- Some flagged ones are real, just not in Fortis's data. That's why it says double-check.