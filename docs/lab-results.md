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