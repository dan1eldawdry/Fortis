# Fortis weaknesses (Stage 2)

This is what I found after running the 5 training labs and my 20 question test. Full notes are in lab-results.md and question-set.csv. Evidence numbers point to the screenshots in docs/evidence.

## What works

Before the problems, some things worked well. Fortis found the main issues in the lab files and pointed to the right file and section each time. Tables and diagrams showed up properly. In the question test it got the right control ID 19 times out of 20. On my GPU answers took between 4 and 28 seconds.

## 1. It gets framework names wrong

This was the biggest problem. Fortis usually knows the right ID but gives it the wrong name. In my question test only 11 out of 20 answers had both the right ID and the right name. For CIS Controls and NIST CSF it made up the name every single time.

Lab 1 was worse. It said NIST CSF 2.0 has four functions (it has six). It listed 50 CIS Controls (there are 18). It said OWASP 2021 was the current version, even though Fortis's own data is the 2025 list.

The extra controls it adds on top of the main answer are also often wrong. In 12 of the 20 test answers at least one extra reference had the wrong name or didn't fit. For example it called NIST AC-3 "Account Management" when it's Access Enforcement.

Evidence: EV50 to EV56, EV122 to EV160

## 2. It doesn't use its own data

The right answers are already in Fortis's framework files, but the model often doesn't get them. For OWASP Q2 it told me which references it had been given, and the right one wasn't there, even though my question used that control's exact wording. So it guessed and got it wrong.

The same thing happened in Lab 4. It said the policy had no SBOM, no MFA rules and no patch timeline. The policy has all three. It just didn't see those parts.

Code mode was the worst case. I attached a Python file full of bugs and it reviewed the policy document instead. It found none of the 11 bugs in the code.

Evidence: EV24, EV86 to EV94, EV125

## 3. It makes things up

Fortis often says "the frameworks you uploaded" when I didn't upload anything. It made up quotes from OWASP. In Lab 5 the network diagram added a web server and an admin PC that aren't in the config file. In Lab 4 it invented an account called svc_account123.

Evidence: EV22, EV50, EV93, EV105, EV125

## 4. The same question gives different answers

Severity changes between answers in the same chat. Weak crypto went from Critical to High and back. In Lab 3 I made a DOCX, a PPTX and a PDF from the same engagement. They had 10, 9 and 9 findings with different severity counts in each one. A client getting two different reports for the same work wouldn't trust either.

Evidence: EV59, EV64, EV72 to EV83

## 5. It misses issues

In Lab 2 it found the issues the lab expected but missed others in the same IAM file. Anyone could read secrets, decrypt data with KMS and create new IAM users. Those are serious and it didn't mention them.

Evidence: EV58 to EV61

## 6. Long chats break it

The 4B model can only handle 8,192 tokens at once. Fortis sends the last 16 messages no matter how long they are. Once a chat gets long it crashes with "Internal Server Error". I had to clear the chat to carry on with Lab 5. Some answers also got stuck repeating the same line or just stopped half way.

Evidence: EV53, EV71, EV95 to EV97

## 7. Sometimes the advice is wrong

In Lab 5 it told me to use MD5 and DES for the VPN. That's the weak setting it should have been telling me to remove.

Evidence: EV106

## 8. The modes don't change much

GRC mode gave almost the same answer as General, with some parts copied word for word. OSINT mode stopped after one line.

Evidence: EV89 to EV91, EV95

## 9. Interface bugs

The word "High" or "Critical" in normal text gets turned into a coloured badge. Tables show raw `<br>` tags. Reports show "\n" instead of new lines. The "Chat & analysis" section in the model window is always empty because the code looks for the wrong role name.

Evidence: EV24, EV49, EV54, EV74

## 10. Setup and data problems

These came from Stage 1 and Lab 3 but they affect anyone using Fortis.

- Open reports folder doesn't work on Microsoft Store Python because reports get saved in a different folder.
- Running the tests overwrites the model I picked with a fake test file.
- setup.ps1 hides the real error when the GPU install fails.
- PyTorch installs without GPU support.
- The CIS data file is called CIS Benchmarks but it's really CIS Controls. That's why Fortis keeps using the wrong name.

Evidence: EV39, EV45, EV79, EV80, EV131

## 11. It's not fully offline

The README says nothing is sent anywhere. But the terminal shows Fortis contacting huggingface.co every time I send a message. No chat text goes with it, but it still goes against what the README says.

Evidence: EV18, EV97

## What I want to fix in Stage 3

I can't fix everything, so I'm picking the ones that matter most and that I can measure.

- Get Fortis to use its own framework data properly, then rerun the 20 questions and compare the score.
- Make long chats trim old messages so they stop crashing.
- Fix the small bugs I've already traced in the code, like the tests overwriting my model and the CIS file name.
- Put the CUDA fix into setup.ps1 so it works for other people too.