#!/usr/bin/env python3
"""envsources.py - show where a Spring Boot property gets its value from.

Usage:
    python3 envsources.py orders.payment.timeout-ms [--url http://localhost:8080]

Calls GET <url>/actuator/env/<property> (Spring Boot Actuator) and prints every
property source that defines the property, highest priority first. The first
row is the value the application actually uses.
"""
import argparse
import json
import sys
import urllib.error
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("property")
ap.add_argument("--url", default="http://localhost:8080")
a = ap.parse_args()
try:
    with urllib.request.urlopen(f"{a.url}/actuator/env/{a.property}", timeout=5) as r:
        data = json.load(r)
except urllib.error.HTTPError as e:
    sys.exit(f"envsources: HTTP {e.code} - property '{a.property}' is not defined in any source" if e.code == 404
             else f"envsources: HTTP {e.code}")
except OSError as e:
    sys.exit(f"envsources: cannot reach {a.url} - is the application running? ({e})")

print(f"Property        : {a.property}")
print(f"Active profiles : {', '.join(data.get('activeProfiles', [])) or '(none - default)'}")
eff = data.get("property", {})
print(f"Effective value : {eff.get('value')}   (from {eff.get('source')})")
print("Sources that define it (highest priority first):")
rank = 0
for src in data.get("propertySources", []):
    prop = src.get("property")
    if prop is None:
        continue
    rank += 1
    marker = "<- WINS" if rank == 1 else "   (overridden)"
    origin = prop.get("origin", "")
    print(f"  {rank}. {str(prop.get('value')):<10} {marker}  {src['name']}")
    if origin:
        print(f"       origin: {origin}")
