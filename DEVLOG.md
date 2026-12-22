# DEVLOG

## 24 Nov
- Set up Ollama (gpt-oss:20b, qwen2.5-coder:14b, llama3.1:8b) and Continue in VS Code.
- Agent mode printed JSON instead of running, so I switched to Chat mode.
- gpt-oss gave empty answers. Fixed by raising contextLength to 16384.

## 26 Nov
- Forked Fortis and ran setup.ps1.
- Setup crashed at line 76 when pip uninstalled llama_cpp_python. Wrapped the uninstall lines in Invoke-Native. Fixed.
- qwen and gpt-oss both suggested fixes for the crash that were partly wrong.
- 10 report tests failed on the first run, then passed on every run after. Can't reproduce.
- llama.cpp fell back to CPU instead of using the GPU.

## 29 Nov
- Setup passes all 239 tests and Fortis opens.
- Checked chat, an ISO 27001 question, a firewall config review and a DOCX report. All work.
- Problems in the answers: wrong ISO control numbers, says "you uploaded" when I didn't, severity counts don't match, the word "High" turns into a badge.
- Four models downloaded because I clicked other tiers by accident.

## 02 Dec
- Open reports folder button does nothing.
- Installed llama.cpp by hand to see the real GPU error. llama.dll couldn't load because the CUDA files were missing.
- Installed CUDA Toolkit 12.8. GPU now works and nvidia-smi shows Fortis using it.
- Ollama has to be stopped first, or Fortis only puts part of the model on the GPU.

## 03 Dec
- gpt-oss was wrong about Python versions and Store Python.
- The tests overwrite my selected model with a fake test file, so the first chat after setup fails.
- Stage 1 done.

## 07 Dec
- Started Stage 2. Ran Labs 1 and 2 and timed each answer. Notes in docs/lab-results.md.
- Lab 1 failed. Most framework facts were wrong, even though the right ones are in Fortis's own files.
- Answers get stuck in loops and cut off.
- Model window "Chat & analysis" section is always empty.
- Lab 2 was better. Found the expected issues and the right files.
- Severity changes between answers and some issues were missed.

## 12 Dec
- Ran Labs 3 to 5. Notes in docs/lab-results.md.
- DOCX, PPTX and PDF reports all had different findings.
- Open reports folder fails because reports save in the Store Python folder.
- Code mode looked at the policy instead of the code.
- Some answers said the policy was missing things it actually has.
- Lab 5 crashed because the chat got too long. Cleared the chat and it worked.
- Tables and diagrams work. Diagrams sometimes add things that aren't in the files.
 
## 14 Dec
- Made a 20 question test with known answers. gpt-oss wrote the questions from Fortis's own framework files. I checked them.
- Asked Fortis all 20. 11 correct, 8 partial, 1 wrong.
- Gets the ID right nearly every time but often makes up the name.
- Found Fortis's CIS data file is labelled as CIS Benchmarks when it's really CIS Controls.
 
## 16 Dec
- Started Stage 3. First fix: long chats crashing because they go over the model's token limit.
- gpt-oss wrote a function that drops the oldest messages so everything fits. Took 3 tries to get working code.
- Its tests took 3 tries too. Changed one number in a test myself.
- All 243 tests pass.
- Ran the same steps that crashed in Lab 5. Now it works and the terminal says it dropped 2 old messages.
 
## 17 Dec
- Second fix: a script that asks Fortis all 20 questions and marks the answers. gpt-oss wrote it. Took 3 tries.
- First run got 20 errors. The tests had swapped my model for a fake one again.
- Picked the 4B model again and reran. ID right 19 out of 20, full name right 9 out of 20.
- One answer changed between runs, so I need to run it more than once.
- Third fix: stop the tests overwriting my model.
- gpt-oss gave a one line fix that points the tests at a temp models folder.
- That broke 10 report tests. The temp folder was empty, so Fortis thought there was no model and refused to make reports.
- Same 10 tests that failed on my first setup run. That's the real reason they failed back then.
- gpt-oss fixed it by putting an empty fake model file in the temp folder. Its first try forgot an import.
- All 243 tests pass and my real model setting stays the same.
- Third fix: stop the tests overwriting my model.
- gpt-oss gave a one line fix that points the tests at a temp models folder.
- That broke 10 report tests. The temp folder was empty, so Fortis thought there was no model and refused to make reports.
- Same 10 tests that failed on my first setup run. That's the real reason they failed back then.
- gpt-oss fixed it by putting an empty fake model file in the temp folder. Its first try forgot an import.
- All 243 tests pass and my real model setting stays the same.
- Ran the marking script 3 times. ID right 19/20, name right 10/20.
- Script missed Q6 once. Fortis was right.
 
## 18 Dec
- Added the CISA KEV list. About 1,800 vulnerabilities being used by attackers.
- gpt-oss wrote 10 KEV questions. Had to fix the hyphens.
- Before KEV: 0/10. Made up old CVEs.
- gpt-oss wrote a script to turn KEV into a Fortis file. Would have crashed on Windows. Took 3 goes to fix.
- A Fortis test broke because of the new framework. Added KEV to it.
- After KEV: 10/10 every run.
- Q16 got worse. KEV gets in the way. Leaving it.
 
## 20 Dec
- Added CVE lookup. If a CVE is in the question, Fortis checks it against KEV directly.
- Before: 2/5. Said 3 real KEV ones weren't on the list.
- After: 5/5. Right ransomware and due dates too.
- gpt-oss got the code right first time.
- Tests still pass.

## 22 Dec
- Added an ID checker. After Fortis answers, it checks every framework ID against Fortis's own data and adds a note at the bottom.
- gpt-oss wrote it. Works, bit messy in one place but fine.
- Eval run: 6 answers had dodgy IDs, all 6 got a warning.
 
## To do
- Stage 2: wrong ISO numbers, "you uploaded" problem, severity counts, badge bug, Fortis contacting huggingface.co every start.
- Stage 3: Torch still on CPU, reports folder button, put the CUDA fix into setup.ps1.