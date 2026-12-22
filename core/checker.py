# core/checker.py
import json
import os
import re
from pathlib import Path

# ----------------------------------------------------------------------
# 1. Load every ID from all framework JSON files once
# ----------------------------------------------------------------------
_FRAMES_DIR = Path(__file__).resolve().parent / "frameworks"
_ALL_IDS = set()

for fn in _FRAMES_DIR.glob("*.json"):
    with fn.open(encoding="utf-8") as f:
        data = json.load(f)
    # each file is a list of entries with an 'id' field
    _ALL_IDS.update(entry.get("id") for entry in data if "id" in entry)

# ----------------------------------------------------------------------
# 2. Regex patterns for each framework
# ----------------------------------------------------------------------
_PATTERNS = [
    re.compile(r"\b(?:GV|ID|PR|DE|RS|RC)\.[A-Z]{2}\b"),          # NIST CSF
    re.compile(r"\bA\d{2}:\d{4}\b"),                              # OWASP
    re.compile(r"\bCWE-\d+\b"),                                    # CWE
    re.compile(r"\bTA?\d{4}(?:\.\d{3})?\b"),                      # MITRE ATT&CK
    re.compile(r"(?<![\w.])[A-Z]{2}-\d{1,2}\b"),                 # NIST 800-53
    re.compile(r"\bA\.\d{1,2}\.\d{1,2}\b"),                       # ISO 27001
]

# ----------------------------------------------------------------------
# 3. Public helper
# ----------------------------------------------------------------------
def check_ids(reply: str) -> str:
    """Return a note about any framework IDs that are missing from Fortis data."""
    found = set()
    for pat in _PATTERNS:
        found.update(pat.findall(reply))

    if not found:
        return ""

    missing = sorted(id_ for id_ in found if id_ not in _ALL_IDS)
    if not missing:
        return f"\n\n---\n**ID check:** all {len(found)} framework IDs found in Fortis's data."
    return (
        "\n\n---\n**ID check:** these IDs are not in Fortis's framework data, double-check them: "
        + ", ".join(missing)
    )