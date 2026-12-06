#!/usr/bin/env python3
"""escalation_check.py - check a developer escalation (Markdown) before it is sent.

Usage:
    python3 escalation_check.py <escalation.md>

Checks that the nine sections of the Day 3 template exist and contain real content:
placeholders removed, impact with numbers, root-cause exception, a source location
(file:line style or a filled Code Location table), timestamps, a request id, attached
evidence files that exist, and next steps. Prints PASS/FIX per check and a score.
"""
import os
import re
import sys

SECTIONS = [
    ("Summary", r"^##\s*1\.\s*Summary"),
    ("Impact", r"^##\s*2\.\s*Impact"),
    ("Timeline", r"^##\s*3\.\s*Timeline"),
    ("Root Cause Evidence", r"^##\s*4\.\s*Root Cause Evidence"),
    ("Code Location", r"^##\s*5\.\s*Code Location"),
    ("Supporting Logs", r"^##\s*6\.\s*Supporting Logs"),
    ("Checked and Ruled Out", r"^##\s*7\.\s*Checked and Ruled Out"),
    ("Recommended Next Steps", r"^##\s*8\.\s*Recommended Next Steps"),
    ("Classification", r"^##\s*9\.\s*Classification"),
]


def section_text(text, idx):
    start = re.search(SECTIONS[idx][1], text, re.M | re.I)
    if not start:
        return None
    nxt = re.search(r"^##\s", text[start.end():], re.M)
    end = start.end() + nxt.start() if nxt else len(text)
    return text[start.end():end].strip()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as e:
        sys.exit(f"escalation_check: cannot read {path}: {e.strerror}")
    base = os.path.dirname(os.path.abspath(path))
    checks = []

    def check(name, ok, hint):
        checks.append((name, ok, hint))

    title = next((l for l in text.splitlines() if l.startswith("# ")), "")
    check("Title names service, symptom and time", bool(re.match(r"# Escalation: .+ - .+ - since .*\d", title)),
          "use '# Escalation: <service> - <symptom> - since <time>'")
    check("No template placeholders left", not re.search(r"<[A-Za-z][^<>\n]{2,}>", text),
          "replace every <...> placeholder")
    found = [section_text(text, i) for i in range(len(SECTIONS))]
    for (name, _), body in zip(SECTIONS, found):
        check(f"Section '{name}' present and filled", bool(body) and len(body.split()) >= 5,
              f"add section '## {SECTIONS.index((name, _)) + 1}. {name}' with real content")
    impact = found[1] or ""
    check("Impact contains numbers", bool(re.search(r"\d", impact)), "quantify: requests, %, users, minutes")
    rc = found[3] or ""
    check("Root cause names an exception/error type",
          bool(re.search(r"\b\w*(Exception|Error)\b", rc)), "quote the root-cause exception class and message")
    loc = found[4] or ""
    fields = {k: re.search(rf"^\|\s*{k}[^|]*\|\s*([^|]+?)\s*\|", loc, re.M | re.I) for k in
              ("File", "Class", "Method", "Line")}
    filled = {k: bool(m and m.group(1).strip() not in ("", "-")) for k, m in fields.items()}
    check("Code Location: file, class, method and line filled", all(filled.values()),
          "missing: " + ", ".join(k for k, v in filled.items() if not v))
    line_val = fields["Line"].group(1) if fields["Line"] else ""
    check("Code Location: line is a number", bool(re.search(r"\d+", line_val)), "give the line number")
    check("Timestamps present (HH:MM:SS)", len(re.findall(r"\b\d{2}:\d{2}:\d{2}\b", text)) >= 2,
          "add at least two timestamps")
    check("Example request id quoted (or process id / thread for startup failures)",
          bool(re.search(r"\breq-[0-9a-f]{6}\b|process id|\bPID\b|Exception in thread", text, re.I)),
          "quote at least one request id (req-xxxxxx) so developers can find the exact log entries")
    logs = found[5] or ""
    attached = re.findall(r"^\s*-\s+([\w./-]+\.(?:log|txt|json|diff|csv))\b", logs, re.M)
    missing = [a for a in attached if not os.path.isfile(os.path.join(base, a))]
    check("Evidence files attached and present", bool(attached) and not missing,
          "list files as '- path/file.log - description'" + (f"; not found: {', '.join(missing)}" if missing else ""))
    steps = found[7] or ""
    check("Next steps: at least 2 numbered steps", len(re.findall(r"^\s*\d+\.", steps, re.M)) >= 2,
          "number the steps: mitigation, fix, prevention")
    cls = (found[8] or "").lower()
    check("Classification is one of code/configuration/environment/integration",
          bool(re.match(r"\s*(code|configuration|environment|integration)\b", cls)),
          "start the section with code, configuration, environment or integration")

    passed = sum(ok for _, ok, _ in checks)
    for name, ok, hint in checks:
        print(f"{'PASS' if ok else 'FIX '}  {name}" + ("" if ok else f"\n      -> {hint}"))
    print(f"\n{os.path.basename(path)}: {passed}/{len(checks)} checks passed"
          + ("  - ready for peer review" if passed == len(checks) else ""))
    sys.exit(0 if passed == len(checks) else 1)


if __name__ == "__main__":
    main()
