#!/usr/bin/env python3
"""
validate_config.py - loads application.yml + application-<profile>.yml exactly like the service does
(profile file overrides the base file key-by-key) and validates syntax + types.

Usage:  python validate_config.py [profile] [--json]      (default profile: prod)
Supports the YAML subset used by this service: nested mappings, space indentation, comments,
ints, booleans and quoted/bare strings. TAB indentation is rejected, as in real YAML.
"""
import sys, json
from pathlib import Path

CONF = Path(__file__).resolve().parent / "config"

class YamlError(Exception): pass

def parse(path):
    root = {}
    stack = [(-1, root)]
    for no, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"): continue
        indent_ws = raw[: len(raw) - len(raw.lstrip(" \t"))]
        if "\t" in indent_ws:
            raise YamlError(f"{path.name}:{no}: ScannerException: found character '\\t' that cannot start any token. "
                            f"(Do not use \\t(TAB) for indentation)")
        indent = len(indent_ws)
        if ":" not in stripped:
            raise YamlError(f"{path.name}:{no}: mapping values are not allowed here")
        key, _, val = stripped.partition(":")
        key, val = key.strip(), val.strip()
        while stack and indent <= stack[-1][0]: stack.pop()
        parent = stack[-1][1]
        if val == "":
            parent[key] = {}; stack.append((indent, parent[key]))
        else:
            parent[key] = scalar(val)
    return root

def scalar(v):
    if v.startswith('"') and v.endswith('"') and len(v) >= 2: return v[1:-1]
    if v.startswith("'") and v.endswith("'") and len(v) >= 2: return v[1:-1]
    if v.lower() in ("true", "false"): return v.lower() == "true"
    try: return int(v)
    except ValueError: return v

def merge(base, over):
    out = dict(base)
    for k, v in over.items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out

def get(d, dotted):
    for p in dotted.split("."):
        if not isinstance(d, dict) or p not in d: return None
        d = d[p]
    return d

SCHEMA = [("server.port", int), ("database.host", str), ("database.port", int),
          ("database.pool-size", int), ("spring.application.name", str)]

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    as_json = "--json" in sys.argv
    profile = args[0] if args else "prod"
    try:
        eff = merge(parse(CONF / "application.yml"), parse(CONF / f"application-{profile}.yml"))
        for key, typ in SCHEMA:
            v = get(eff, key)
            if v is None or isinstance(v, bool) or not isinstance(v, typ):
                raise YamlError(f"Configuration Type Error: '{key}' must be {typ.__name__}, got {type(v).__name__} ({v!r})")
        for key in ("server.port", "database.port"):
            if not 1 <= get(eff, key) <= 65535:
                raise YamlError(f"Configuration Range Error: '{key}' must be 1-65535, got {get(eff, key)}")
    except YamlError as e:
        print(f"[FAIL] Configuration Load Error: {e}")
        sys.exit(1)
    if as_json: print(json.dumps(eff))
    else:
        print(f"[PASS] Profile '{profile}': syntax, hierarchy and types validated.")
        print(json.dumps(eff, indent=2))
    sys.exit(0)

if __name__ == "__main__":
    main()
