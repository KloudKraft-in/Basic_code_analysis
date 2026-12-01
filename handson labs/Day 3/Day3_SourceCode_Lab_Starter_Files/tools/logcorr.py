#!/usr/bin/env python3
"""logcorr.py - follow one request id through the logs of several services.

Usage:
    python3 logcorr.py <request-id> <logfile> [<logfile> ...]

Prints every log entry that contains the request id, from all files, merged into one
timeline in UTC. Multi-line entries (stack traces) are kept with their first line;
use --no-stack to print only the first line of each entry.
"""
import argparse
import datetime as dt
import os
import re
import sys

TS = re.compile(r'^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2}))')


def entries(path):
    """Yield (timestamp, [lines]) for each log entry; continuation lines join the previous entry."""
    current = None
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.rstrip("\n")
            m = TS.match(line)
            if m:
                if current:
                    yield current
                stamp = dt.datetime.fromisoformat(m.group(1).replace("Z", "+00:00"))
                current = (stamp, [line])
            elif current:
                current[1].append(line)
    if current:
        yield current


def main():
    ap = argparse.ArgumentParser(description="Merge the log entries of one request id from several files")
    ap.add_argument("request_id")
    ap.add_argument("logfiles", nargs="+")
    ap.add_argument("--no-stack", action="store_true", help="print only the first line of each entry")
    a = ap.parse_args()
    found = []
    for path in a.logfiles:
        if not os.path.isfile(path):
            sys.exit(f"logcorr: no such file: {path}")
        for stamp, lines in entries(path):
            if any(a.request_id in l for l in lines):
                found.append((stamp, os.path.basename(path), lines))
    if not found:
        sys.exit(f"logcorr: {a.request_id} not found in {len(a.logfiles)} file(s)")
    found.sort(key=lambda e: e[0])
    files = sorted({f for _, f, _ in found})
    print(f"Request {a.request_id}: {len(found)} entries in {len(files)} file(s): {', '.join(files)}")
    missing = [os.path.basename(p) for p in a.logfiles if os.path.basename(p) not in files]
    if missing:
        print(f"Not seen in: {', '.join(missing)}")
    for stamp, src, lines in found:
        utc = stamp.astimezone(dt.timezone.utc).strftime("%H:%M:%S.%f")[:-3]
        first = lines[0]
        print(f"{utc}Z  {src:<22} {first[TS.match(first).end():].strip()}")
        if not a.no_stack:
            for extra in lines[1:]:
                print(f"{'':37}{extra}")


if __name__ == "__main__":
    main()
