#!/usr/bin/env python3
"""
trace_analyzer.py - merges every service log, keeps the lines of ONE trace id and prints a waterfall.

Usage:  python scripts/trace_analyzer.py <trace_id> [logs_dir]
"""
import re, sys
from datetime import datetime
from pathlib import Path

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    trace = sys.argv[1]
    logs = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / "logs"
    rows, current = [], None
    for f in sorted(logs.glob("*.log")):
        for line in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^(\S+Z) \[([\w-]+)\] (\w+)\s+trace_id=(\w+) span_id=(\w+) (.*)$", line)
            if m:
                current = None
                if m[4] == trace:
                    current = [datetime.fromisoformat(m[1].replace("Z", "+00:00")), m[2], m[3], m[5], m[6]]
                    rows.append(current)
            elif current is not None and line.startswith(" "):
                current[4] += "\n" + line          # stack-trace continuation lines belong to the previous entry
    if not rows:
        sys.exit(f"No entries for trace_id={trace}")
    rows.sort(key=lambda r: r[0])
    t0 = rows[0][0]
    first_error = next((r for r in rows if r[2] == "ERROR"), None)
    print(f"Trace {trace}: {len(rows)} entries, total {(rows[-1][0]-t0).total_seconds()*1000:.0f} ms\n")
    for r in rows:
        mark = "  <== FIRST ERROR" if r is first_error else ""
        head = r[4].splitlines()[0][:110]
        print(f"+{(r[0]-t0).total_seconds()*1000:8.0f} ms  {r[1]:<15} {r[2]:<5} {r[3]:<5} {head}{mark}")
    if first_error:
        print(f"\nFirst service to log an ERROR: {first_error[1]} at {first_error[0].strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3]}Z")
        frames = [l.strip() for l in first_error[4].splitlines()[1:] if "retailcorp" in l]
        if frames: print("First application frame:", frames[0])

if __name__ == "__main__":
    main()
