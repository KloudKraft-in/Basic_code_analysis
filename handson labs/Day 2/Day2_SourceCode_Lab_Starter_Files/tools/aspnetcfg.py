#!/usr/bin/env python3
"""aspnetcfg.py - print the /config report of the Lab 4 ASP.NET Core application as a table.

Usage:
    python3 aspnetcfg.py [--url http://localhost:5080]

Each line shows: key = value  <- the configuration provider that supplied the value (the last provider wins).
"""
import argparse
import json
import sys
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("--url", default="http://localhost:5080")
a = ap.parse_args()
try:
    with urllib.request.urlopen(a.url + "/config", timeout=5) as r:
        entries = json.load(r)
except OSError as e:
    sys.exit(f"aspnetcfg: cannot reach {a.url}/config - is the application running? ({e})")
for e in entries:
    print(f"{e['key']:<31} = {str(e['value']):<38} <- {e['source']}")
