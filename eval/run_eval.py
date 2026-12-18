#!/usr/bin/env python3
# eval/run_eval.py
#
# Fortis evaluation runner – standard library only
# --------------------------------------------------------------------------- #

import csv
import glob
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

# --------------------------------------------------------------------------- #
# HTTP helpers
# --------------------------------------------------------------------------- #

def http_get(url):
    """Return JSON from a GET request."""
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        print(f"GET failed: {exc.code} {exc.reason}")
        sys.exit(1)

def http_post(url, payload, timeout=30):
    """Return JSON from a POST request; raise on HTTP error."""
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"POST failed: {exc.code} {exc.reason}") from exc

# --------------------------------------------------------------------------- #
# Load questions
# --------------------------------------------------------------------------- #

def load_questions(csv_path):
    qs = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for row in rdr:
            qs.append({
                "id": row["id"].strip(),
                "framework": row["framework"].strip(),
                "question": row["question"].strip(),
                "expected_id": row["expected_id"].strip(),
                "expected_title": row["expected_title"].strip(),
                "also_accept_as_partial": row["also_accept_as_partial"].strip(),
            })
    return qs

# --------------------------------------------------------------------------- #
# Health check
# --------------------------------------------------------------------------- #

def check_fortis():
    try:
        resp = http_get("http://127.0.0.1:8757/health")
        if resp.get("status") != "ok":
            raise ValueError("Health check failed")
    except Exception as exc:
        print(f"Fortis not running or health check failed: {exc}")
        sys.exit(1)

# --------------------------------------------------------------------------- #
# Create engagement
# --------------------------------------------------------------------------- #

def create_engagement():
    payload = {
        "client_name": "Eval",
        "engagement_name": f"Eval run {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
    }
    resp = http_post("http://127.0.0.1:8757/engagements", payload)
    eng_id = resp.get("id")
    if not eng_id:
        print("Engagement creation failed – no ID returned")
        sys.exit(1)
    return eng_id

# --------------------------------------------------------------------------- #
# Known IDs from framework JSON files
# --------------------------------------------------------------------------- #

def load_known_ids():
    known = set()
    for path in glob.glob(os.path.join("core", "frameworks", "*.json")):
        with open(path, encoding="utf-8") as f:
            for obj in json.load(f):
                if "id" in obj:
                    known.add(obj["id"])
    return known

# --------------------------------------------------------------------------- #
# Regexes per framework
# --------------------------------------------------------------------------- #

REGEXES = {
    "OWASP Top 10:2025": re.compile(r"A\d{2}:20\d{2}"),
    "CIS Controls v8.1": re.compile(r"CIS[- ]?(?:Control\s*)?(\d{1,2})"),
    "NIST CSF 2.0": re.compile(r"\b(GV|ID|PR|DE|RS|RC)\.[A-Z]{2}\b"),
    "ISO/IEC 27001:2022 Annex A": re.compile(r"\bA\.\d{1,2}\.\d{1,2}\b"),
    "NIST SP 800-53 Rev.5": re.compile(r"\b[A-Z]{2}-\d{1,2}\b"),
    "CWE Top 25 (2023)": re.compile(r"CWE-\d+"),
    "MITRE ATT&CK v15.1": re.compile(r"\bTA\d{4}\b|\bT\d{4}(?:\.\d{3})?\b"),
    "CISA KEV": re.compile(r"CVE-\d{4}-\d{4,6}"),
}

# --------------------------------------------------------------------------- #
# Normalise raw ID
# --------------------------------------------------------------------------- #

def normalise_id(raw, framework):
    if framework == "CIS Controls v8.1":
        # raw is the captured number
        return f"CIS-{raw}"
    return raw


# --------------------------------------------------------------------------- #
# Clean string for comparison
# --------------------------------------------------------------------------- #

def clean_string(s):
    s = re.sub(r"[^\w\s]", "", s)  # strip punctuation
    s = re.sub(r"\s+", " ", s)     # collapse whitespace
    return s.strip().lower()

# --------------------------------------------------------------------------- #
# Evaluation loop
# --------------------------------------------------------------------------- #

def evaluate(eng_id, questions, known_ids):
    results = []

    # Pre‑compile all regexes for unknown‑ID extraction
    all_regexes = list(REGEXES.items())

    for q in questions:
        payload = {"engagement_id": eng_id, "message": q["question"], "history": []}
        start = time.perf_counter()
        try:
            reply_obj = http_post("http://127.0.0.1:8757/chat", payload, timeout=180)
            elapsed = time.perf_counter() - start
            reply = reply_obj.get("reply", "")

            # Find IDs for this framework
            framework_rx = REGEXES[q["framework"]]
            ids_found = []
            for m in framework_rx.finditer(reply):
                # full match
                raw = m.group(0)
                # for CIS we want the captured number
                if q["framework"] == "CIS Controls v8.1":
                    raw = m.group(1)
                ids_found.append(normalise_id(raw, q["framework"]))

            first_id_found = ids_found[0] if ids_found else ""

            # Scoring
            if first_id_found == q["expected_id"]:
                id_score = "correct"
            elif q["also_accept_as_partial"] and first_id_found == q["also_accept_as_partial"]:
                id_score = "partial"
            else:
                id_score = "wrong"

            # Name found – cleaned reply must contain cleaned title
            name_found = clean_string(q["expected_title"]) in clean_string(reply)

            # Unknown IDs – run all regexes on reply, normalise with owning framework
            unknown_set = set()
            for fw, rx in all_regexes:
                for m in rx.finditer(reply):
                    raw = m.group(0)
                    if fw == "CIS Controls v8.1":
                        raw = m.group(1)
                    norm = normalise_id(raw, fw)
                    if norm not in known_ids:
                        unknown_set.add(norm)
            unknown_ids = ";".join(sorted(unknown_set))

        except Exception as exc:
            elapsed = time.perf_counter() - start
            reply = f"ERROR: {exc}"
            first_id_found = ""
            id_score = "error"
            name_found = False
            unknown_ids = ""

        results.append({
            "id": q["id"],
            "framework": q["framework"],
            "expected_id": q["expected_id"],
            "first_id_found": first_id_found,
            "id_score": id_score,
            "name_found": str(name_found),
            "unknown_ids": unknown_ids,
            "time_s": f"{elapsed:.2f}",
            "reply": reply.replace("\n", " ").strip(),
        })

    return results

# --------------------------------------------------------------------------- #
# Write results
# --------------------------------------------------------------------------- #

def write_results(results, out_dir="eval/results"):
    os.makedirs(out_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(out_dir, f"results-{ts}.csv")
    fieldnames = [
        "id",
        "framework",
        "expected_id",
        "first_id_found",
        "id_score",
        "name_found",
        "unknown_ids",
        "time_s",
        "reply",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            writer.writerow(r)
    print(f"Results written to {path}")

# --------------------------------------------------------------------------- #
# Summary
# --------------------------------------------------------------------------- #

def print_summary(results):
    total = len(results)
    correct = sum(1 for r in results if r["id_score"] == "correct")
    partial = sum(1 for r in results if r["id_score"] == "partial")
    wrong = sum(1 for r in results if r["id_score"] == "wrong")
    error = sum(1 for r in results if r["id_score"] == "error")
    name_found = sum(1 for r in results if r["name_found"] == "True")
    fully = sum(
        1 for r in results
        if r["id_score"] == "correct" and r["name_found"] == "True"
    )
    unknown_total = sum(len(r["unknown_ids"].split(";")) for r in results if r["unknown_ids"])
    avg_time = sum(float(r["time_s"]) for r in results) / total if total else 0

    print("\n--- Summary ---")
    print(f"ID correct:   {correct}/{total}")
    print(f"ID partial:   {partial}/{total}")
    print(f"ID wrong:     {wrong}/{total}")
    print(f"ID errors:    {error}/{total}")
    print(f"Name found:   {name_found}/{total}")
    print(f"Fully correct:{fully}/{total}")
    print(f"Total unknown IDs: {unknown_total}")
    print(f"Avg time per question: {avg_time:.2f}s")

# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #

def main():
    qs = load_questions("docs/question-set.csv")
    check_fortis()
    eng_id = create_engagement()
    print(f"Engagement created with ID: {eng_id}")
    known_ids = load_known_ids()
    print(f"Loaded {len(known_ids)} known control IDs")
    results = evaluate(eng_id, qs, known_ids)
    write_results(results)
    print_summary(results)

if __name__ == "__main__":
    main()