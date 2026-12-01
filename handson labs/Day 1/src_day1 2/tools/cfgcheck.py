#!/usr/bin/env python3
"""cfgcheck - validate the configuration files of the retail-orders repository.

    python3 cfgcheck.py <path-to-retail-orders>

Checks every configuration file for: syntax (YAML / JSON / .properties), duplicate keys,
and the value rules the services need at runtime (types, ranges, environment-specific values).
Exit code 0 = all files pass, 1 = at least one error.
"""
import difflib, json, os, re, sys

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is missing: install it with  sudo apt install python3-yaml  (or pip install pyyaml)")

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
FILES = [
    "order-service/src/main/resources/application.yml",
    "order-service/src/main/resources/application-dev.yml",
    "order-service/src/main/resources/application-prod.yml",
    "inventory-service/src/main/resources/application.properties",
    "payment-service/appsettings.json",
    "payment-service/appsettings.Development.json",
    "payment-service/appsettings.Production.json",
    "web-frontend/config/default.json",
    "web-frontend/config/production.json",
]
DOTNET_SECTIONS = ["Logging", "AllowedHosts", "PaymentGateway", "ConnectionStrings"]
errors = 0


def report(rel, ok, msg, line=None):
    global errors
    where = f"{rel}:{line}" if line else rel
    print(f"{'PASS' if ok else 'FAIL'}  {where:62s} {msg}")
    if not ok:
        errors += 1


def line_of(text, needle):
    for i, l in enumerate(text.splitlines(), 1):
        if needle in l:
            return i
    return None


class UniqueKeyLoader(yaml.SafeLoader):
    pass


def _construct_mapping(loader, node, deep=False):
    seen = {}
    for k_node, _ in node.value:
        k = loader.construct_object(k_node, deep=deep)
        if k in seen:
            raise yaml.constructor.ConstructorError(None, None, f"duplicate key '{k}'", k_node.start_mark)
        seen[k] = True
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping)


def get(d, dotted):
    for part in dotted.split("."):
        if not isinstance(d, dict) or part not in d:
            return None
        d = d[part]
    return d


def check_yaml(rel, text):
    if "\t" in text:
        report(rel, False, "TAB character used for indentation (YAML allows spaces only)", line_of(text, "\t"))
    try:
        data = yaml.load(text, Loader=UniqueKeyLoader) or {}
    except yaml.YAMLError as e:
        mark = getattr(e, "problem_mark", None)
        report(rel, False, f"YAML syntax error: {getattr(e, 'problem', e)}", mark.line + 1 if mark else None)
        return
    report(rel, True, "YAML syntax OK")
    rules = {"server.port": int, "orders.payment.timeout-ms": int, "orders.discount.seasonal-percent": (int, float)}
    for key, typ in rules.items():
        v = get(data, key)
        if v is not None and (not isinstance(v, typ) or isinstance(v, bool)):
            report(rel, False, f"{key} = {v!r} is not a number (expected milliseconds / percent as a number)",
                   line_of(text, key.split(".")[-1] + ":"))
    pct = get(data, "orders.discount.seasonal-percent")
    if isinstance(pct, (int, float)) and not 0 <= pct <= 50:
        report(rel, False, f"orders.discount.seasonal-percent = {pct} outside 0-50", line_of(text, "seasonal-percent"))
    if rel.endswith("-prod.yml"):
        url = str(get(data, "spring.datasource.url") or "")
        if "localhost" in url:
            report(rel, False, "production datasource points to localhost", line_of(text, "url:"))


def check_properties(rel, text):
    seen = {}
    ok = True
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith(("#", "!")):
            continue
        if "=" not in line and ":" not in line:
            report(rel, False, f"line is not key=value: {line!r}", i)
            ok = False
            continue
        key, _, value = re.split(r"\s*([=:])\s*", line, maxsplit=1)
        if key in seen:
            report(rel, False, f"duplicate key '{key}' (first on line {seen[key][0]}); the LAST value wins: {value!r}", i)
            ok = False
        seen[key] = (i, value)
    if ok:
        report(rel, True, "properties syntax OK, no duplicate keys")
    v = seen.get("inventory.reorder-threshold")
    if v and not v[1].isdigit():
        report(rel, False, f"inventory.reorder-threshold = {v[1]!r} is not an integer", v[0])


def check_json(rel, text):
    dupes = []

    def hook(pairs):
        keys = [k for k, _ in pairs]
        dupes.extend(k for k in set(keys) if keys.count(k) > 1)
        return dict(pairs)
    m = re.search(r",\s*[}\]]", text)
    if m:
        report(rel, False, "JSON syntax error: trailing comma before a closing bracket (JSON does not allow it)",
               text.count("\n", 0, m.start()) + 1)
        return
    try:
        data = json.loads(text, object_pairs_hook=hook)
    except json.JSONDecodeError as e:
        report(rel, False, f"JSON syntax error: {e.msg} (column {e.colno})", e.lineno)
        return
    report(rel, True, "JSON syntax OK")
    for k in dupes:
        report(rel, False, f"duplicate key '{k}'", line_of(text, f'"{k}"'))
    if rel.startswith("payment-service/"):
        for k in data:
            if k not in DOTNET_SECTIONS:
                hint = difflib.get_close_matches(k, DOTNET_SECTIONS, n=1)
                msg = f"unknown section '{k}'" + (f" - did you mean '{hint[0]}'?" if hint else "")
                report(rel, False, msg, line_of(text, f'"{k}"'))
    if rel == "web-frontend/config/production.json":
        url = str(data.get("apiBaseUrl", ""))
        if "localhost" in url or not url.startswith("https://"):
            report(rel, False, f"production apiBaseUrl must be a public https URL, found {url!r}", line_of(text, "apiBaseUrl"))


for rel in FILES:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        report(rel, False, "file not found")
        continue
    text = open(p, encoding="utf-8").read()
    if rel.endswith(".yml"):
        check_yaml(rel, text)
    elif rel.endswith(".properties"):
        check_properties(rel, text)
    else:
        check_json(rel, text)

print(f"\n{len(FILES)} files checked, {errors} error(s)")
sys.exit(1 if errors else 0)
