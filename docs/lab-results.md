# Lab results

Qwen3.5 4B on GPU. Ollama stopped. Timed with my phone.

## Lab 1: first chat
- Model window suggests 8b-llama, not the 4B default. "Chat & analysis" section is empty.
- OWASP question took 26.97s. Fail.
- Said OWASP 2021 is current. Fortis's own data has 2025.
- Most CWE, NIST and CIS names were wrong.
- Got stuck repeating "CWE-200 is not the right one" and stopped at item 7 of 10.
- NIST CSF vs CIS table took 22.15s. Fail.
- Said CSF 2.0 has four functions. It has six.
- Listed 50 CIS Controls. There are 18.
- Raw `<br>` tags showed in the table.

## Lab 2: document review
- Both files ingested fine.
- Security issues question took 24.54s. Partial.
- Found 6 of the 8 expected issues. Missed the HTTP server and the plaintext VPN key.
- Missed other issues in the IAM file, like anyone reading secrets or creating users.
- Framework names mostly wrong again.
- Highest risk question took 16.52s. Pass. Picked the open ACL and the IAM policy.
- Which file question took 27.74s. Pass. Every finding pointed to the right file.
- Severity changed between answers. Weak crypto went from Critical to High.
- Remediation and NIST CSF question took 14.88s. Partial. Order made sense but the answer got cut off.

## Lab 3: reports
- DOCX took 23.66s, PPTX 23.51s, PDF 23.06s. Partial.
- All three made and opened fine.
- They should have the same findings but don't. DOCX has 10, PPTX and PDF have 9.
- Severity is different in each one.
- Each one has a different title.
- None match the 6 findings from the Lab 2 chat.
- Evidence text shows "\n" instead of new lines.
- Uses old NIST CSF IDs like PR.AC-1.
- Open reports folder gives a Windows error. The reports are saved in the Store Python folder instead.
- Access control only report took 23.72s. Partial. Still had some non access control stuff in it.
 
## Lab 4: persona modes
- Policy file added fine.
- General mode took 20.87s. Partial.
- Said the policy has no SBOM and no MFA rules. It has both.
- GRC mode took 19.41s. Fail.
- Almost the same as General. Some parts copied word for word.
- Said there's no patch timeline. There is one.
- Code mode took 24.93s. Fail.
- Looked at the policy instead of the code.
- Found none of the bugs in the code, like SQL injection.
- OSINT / CTI mode took 3.18s. Fail. Stopped after one line.

## Lab 5: tables and diagrams
- Table question gave "Internal Server Error" every time.
- Terminal said the chat was too long for the model (token limit).
- Decided to just clear the chat and try again.
- Table question took 13.28s. Pass. Real table this time.
- No column saying which file each finding came from.
- Framework names still mostly wrong.
- Network diagram took 14.74s. Partial. Diagram showed up.
- Added things that aren't in the config, like a web server and an admin PC.
- Told me to use MD5/DES for the VPN. That's the weak setting it should be fixing.
- Attack path diagram took 17.87s. Partial. Diagram and steps made sense.
- Framework names wrong again. Weak passwords went from Critical to High.
- Segmentation question took 16.34s. Pass. Followed on from the attack path and gave 3 good break points.
- Sequence diagram (Lab 4 chat) took 14.08s. Pass. Matched the policy's response times.
- Sent the 72 hour notice to the Board. The policy says customers.
- This was the most accurate answer so far. Most framework IDs were right.

## Question set (20 questions, docs/question-set.csv)
- Asked 20 questions with known answers from Fortis's own framework files. Cleared chat after each one.
- 11 correct, 8 partial, 1 wrong.
- Right ID 19 out of 20. Fully right (ID and name) 11 out of 20.
- Average time 8.06s. Fastest 4.55s, slowest 16.82s.
- NIST 800-53, CWE and MITRE were all correct.
- CIS and NIST CSF were all partial. Right IDs but made up names.
- OWASP was worst. One wrong answer. It didn't find the right control in its own data.
- The main answer is usually right, but the extra controls it mentions are often wrong.
- Calls CIS Controls "CIS Benchmarks" because Fortis's own data file is named wrong.