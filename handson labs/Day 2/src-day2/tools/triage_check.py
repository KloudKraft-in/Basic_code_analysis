#!/usr/bin/env python3
"""triage_check.py - check a Lab 5 triage CSV for completeness and consistency.

Usage:
    python3 triage_check.py my-triage.csv [--incidents ../lab5-triage/incidents] [--key answer-key.csv]

Checks (no answers are revealed without --key):
  * all 9 incidents present, once each
  * category and group are allowed values and consistent with the decision matrix
  * root_cause_exception and originating_location are filled in
  * evidence_1 and evidence_2 each start with a file name that exists in that incident's folder,
    and the two pieces of evidence come from different files
  * justification is at least 5 words
With --key (instructor), category and group are also compared with the answer key.
"""
import argparse
import csv
import os
import sys

CATS = {
    "Code defect": {"CODE"},
    "Configuration error or drift": {"CONFIGURATION"},
    "Environment issue": {"CONFIGURATION"},
    "Integration failure": {"INTEGRATION"},
    "Database connectivity": {"INFRASTRUCTURE", "CONFIGURATION", "CODE"},
    "Infrastructure failure": {"INFRASTRUCTURE"},
}
COLS = ["incident_id", "category", "group", "root_cause_exception", "originating_location",
        "evidence_1", "evidence_2", "justification"]

ap = argparse.ArgumentParser()
ap.add_argument("csvfile")
ap.add_argument("--incidents", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab5-triage", "incidents"))
ap.add_argument("--key")
a = ap.parse_args()

try:
    with open(a.csvfile, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
except OSError as e:
    sys.exit(f"triage_check: cannot read {a.csvfile}: {e.strerror}")
if not rows or list(rows[0].keys()) != COLS:
    sys.exit("triage_check: header must be exactly: " + ",".join(COLS))

expected = sorted(d for d in os.listdir(a.incidents) if d.startswith("INC-"))
key = {}
if a.key:
    with open(a.key, newline="", encoding="utf-8") as f:
        key = {r["incident_id"]: r for r in csv.DictReader(f)}

problems, seen, score = 0, set(), 0
for r in rows:
    i = (r["incident_id"] or "").strip()
    issues = []
    if i not in expected:
        issues.append("unknown incident id")
    elif i in seen:
        issues.append("listed twice")
    seen.add(i)
    cat, grp = (r["category"] or "").strip(), (r["group"] or "").strip().upper()
    if cat not in CATS:
        issues.append(f"category '{cat}' is not one of: " + "; ".join(CATS))
    elif grp not in CATS[cat]:
        issues.append(f"group '{grp}' does not fit category '{cat}' (allowed: {', '.join(sorted(CATS[cat]))})")
    for col in ("root_cause_exception", "originating_location"):
        if not (r[col] or "").strip():
            issues.append(f"{col} is empty")
    files = []
    for col in ("evidence_1", "evidence_2"):
        ev = (r[col] or "").strip()
        fname = ev.split(":", 1)[0].strip() if ":" in ev else ""
        if not fname or i not in expected or not os.path.isfile(os.path.join(a.incidents, i, fname)):
            issues.append(f"{col} must start with a file name from incidents/{i}/ followed by ':'")
        files.append(fname)
    if files[0] and files[0] == files[1]:
        issues.append("evidence_1 and evidence_2 come from the same file")
    if len((r["justification"] or "").split()) < 5:
        issues.append("justification too short (at least 5 words)")
    if key and i in key:
        ok = key[i]["category"] == cat and key[i]["group"] == grp
        score += ok
        if not ok:
            issues.append(f"KEY: expected {key[i]['category']} / {key[i]['group']}")
    status = "OK  " if not issues else "FIX "
    problems += bool(issues)
    print(f"{status}{i:9} {cat or '-'} / {grp or '-'}")
    for x in issues:
        print(f"      - {x}")
missing = [i for i in expected if i not in seen]
for i in missing:
    print(f"FIX {i:9} missing from the CSV")
problems += len(missing)
print(f"\nRows checked: {len(rows)}   Incidents expected: {len(expected)}   Rows needing fixes: {problems}")
if key:
    print(f"Matches with answer key (category + group): {score} / {len(expected)}")
sys.exit(1 if problems else 0)
