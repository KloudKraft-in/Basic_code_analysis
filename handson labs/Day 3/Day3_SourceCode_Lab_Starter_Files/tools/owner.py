#!/usr/bin/env python3
"""owner.py - find who owns a file in a repository.

Usage:
    python3 owner.py <repo-dir> <path> [<path> ...]

For each path, prints the CODEOWNERS rule that matches (the LAST matching line wins, as on
GitHub/GitLab), the owning team(s), and - from catalog/services.yaml - the service, Slack
channel and on-call schedule of the team.
"""
import os
import re
import sys


def pattern_to_regex(pattern):
    anchored = pattern.startswith("/")
    p = pattern.strip("/")
    directory = pattern.endswith("/")
    out = ""
    i = 0
    while i < len(p):
        if p[i:i + 3] == "**/":
            out += "(?:.*/)?"; i += 3
        elif p[i:i + 2] == "**":
            out += ".*"; i += 2
        elif p[i] == "*":
            out += "[^/]*"; i += 1
        elif p[i] == "?":
            out += "[^/]"; i += 1
        else:
            out += re.escape(p[i]); i += 1
    if pattern == "*":
        return re.compile(r".*")
    prefix = "^" if anchored or "/" in p else r"^(?:.*/)?"
    suffix = "/.*$" if directory else r"(?:/.*)?$"
    return re.compile(prefix + out + suffix)


def load_codeowners(repo):
    for cand in (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS"):
        path = os.path.join(repo, cand)
        if os.path.isfile(path):
            rules = []
            with open(path, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = line.split()
                    rules.append((n, parts[0], pattern_to_regex(parts[0]), parts[1:]))
            return cand, rules
    sys.exit("owner: no CODEOWNERS file found in " + repo)


def load_catalog(repo):
    """Tiny reader for catalog/services.yaml (name/path/team/slack/oncall entries)."""
    path = os.path.join(repo, "catalog", "services.yaml")
    items, cur = [], None
    if not os.path.isfile(path):
        return items
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"\s*-\s+name:\s*(\S+)", line)
            if m:
                cur = {"name": m.group(1)}
                items.append(cur)
                continue
            m = re.match(r"\s+(path|team|slack|oncall|package):\s*\"?([^\"\n]+)\"?", line)
            if m and cur is not None:
                cur[m.group(1)] = m.group(2).strip()
    return items


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    repo = sys.argv[1]
    source, rules = load_codeowners(repo)
    catalog = load_catalog(repo)
    for raw in sys.argv[2:]:
        path = raw.strip("/")
        match = None
        for rule in rules:
            if rule[2].match(path):
                match = rule
        print(f"{path}")
        if not os.path.exists(os.path.join(repo, path)):
            print("    (warning: path does not exist in the checked-out version)")
        if not match:
            print("    owners : none")
            continue
        n, pat, _, owners = match
        print(f"    owners : {' '.join(owners)}   ({source} line {n}: {pat})")
        unit = next((c for c in catalog if path.startswith(c.get("path", "\0") + "/") or path == c.get("path")), None)
        if unit:
            extra = f", on-call {unit['oncall']}" if "oncall" in unit else ""
            print(f"    unit   : {unit['name']} ({unit.get('package', '-')}) - team {unit.get('team')}, {unit.get('slack')}{extra}")


if __name__ == "__main__":
    main()
