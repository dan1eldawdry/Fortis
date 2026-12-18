# training/build_kev.py
import json
import os
from datetime import datetime

# ----------------------------------------------------------------------
# 1. Paths
# ----------------------------------------------------------------------
RAW_PATH = os.path.join("training", "kev_raw.json")
OUT_DIR = os.path.join("core", "frameworks")
OUT_PATH = os.path.join(OUT_DIR, "cisa_kev.json")

# ----------------------------------------------------------------------
# 2. Load the raw KEV catalog
# ----------------------------------------------------------------------
with open(RAW_PATH, encoding="utf-8") as f:
    kev = json.load(f)

catalog_version = kev.get("catalogVersion", "unknown")

# ----------------------------------------------------------------------
# 3. Build the new framework entries
# ----------------------------------------------------------------------
entries = []
for v in kev.get("vulnerabilities", []):
    cve_id = v.get("cveID", "").strip()
    if not cve_id:
        continue

    vendor = v.get("vendorProject", "").strip()
    product = v.get("product", "").strip()
    name = v.get("vulnerabilityName", "").strip()
    description = v.get("shortDescription", "").strip()
    date_added = v.get("dateAdded", "").strip()
    due_date = v.get("dueDate", "").strip()
    ransomware = v.get("knownRansomwareCampaignUse", "").strip()
    action = v.get("requiredAction", "").strip()

    text_parts = [
        f"CVE {cve_id}",
        f"Vendor: {vendor}",
        f"Product: {product}",
        f"Name: {name}",
        f"Description: {description}",
        f"Date Added: {date_added}",
        f"Due Date: {due_date}",
        f"Ransomware Use: {ransomware}",
        f"Required Action: {action}",
    ]
    text = " ".join(text_parts)

    entries.append(
        {
            "id": cve_id,
            "title": name,
            "text": text,
            "version": f"CISA KEV {catalog_version}",
            "source_url": f"https://nvd.nist.gov/vuln/detail/{cve_id}",
        }
    )

# ----------------------------------------------------------------------
# 4. Write the JSON file
# ----------------------------------------------------------------------
os.makedirs(OUT_DIR, exist_ok=True)
with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(entries, f, indent=2, ensure_ascii=True)

print(f"Written {len(entries)} entries to {OUT_PATH}")