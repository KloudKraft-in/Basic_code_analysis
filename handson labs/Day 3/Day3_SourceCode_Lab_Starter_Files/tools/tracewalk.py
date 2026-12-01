#!/usr/bin/env python3
"""tracewalk.py - summarise a Java, .NET or Node.js stack trace.

Usage:
    python3 tracewalk.py <logfile> --app <package-or-namespace-prefix> [--frames]

Examples:
    python3 tracewalk.py logs/T1-guest-checkout.log --app com.retail.orders
    python3 tracewalk.py logs/E2-fraud-check.log    --app Retail.Payments
    python3 tracewalk.py logs/orders-api.log        --app /src/          (Node.js: a path fragment)

Prints the exception chain (outermost first, root cause last), the root cause,
the originating application frame (file and line) and how many frames of the
root cause belong to the application, to frameworks and to the runtime.
Read-only: it never changes the log file.
"""
import argparse
import re
import sys

RUNTIME_PREFIXES = ("java.", "javax.", "jdk.", "sun.", "com.sun.", "System.")

J_HEADER = re.compile(r'^(?:Exception in thread "[^"]*" |Caused by: |Suppressed: )?'
                      r'([A-Za-z_$][\w$]*(?:\.[\w$]+)+)(?:: (.*))?$')
J_FRAME = re.compile(r'^\s+at (?:[\w.]+/)?([\w$.<>]+)\.([\w$<>]+)\(([^)]*)\)\s*$')
J_MORE = re.compile(r'^\s+\.\.\. (\d+) more')

N_HEADER = re.compile(r'^\s*(?:Exception Info: )?(?:Unhandled exception\. )?(?:\s*---> )?([A-Za-z_][\w]*(?:\.[\w`]+)+)(?: \(\d+\))?: (.*)$')
N_FRAME = re.compile(r'^\s+at (.+?)(?: in (.+?):line (\d+))?\s*$')
N_END_INNER = "--- End of inner exception stack trace ---"


class Exc:
    def __init__(self, name, message):
        self.name, self.message = name, (message or "").strip()
        self.frames = []          # (method, file, line)
        self.omitted = 0


JS_FRAME = re.compile(r'^\s+at (?:async )?(?:(.+?) \()?((?:node:|/|[A-Za-z]:\\).+?):(\d+):(\d+)\)?\s*$')
JS_HEADER = re.compile(r'(?:^|\s)((?:[A-Z]\w*)?(?:Error|Exception))(?: \[[A-Z_]+\])?: (.*)$')


def parse_node(lines):
    traces, current = [], None
    for line in lines:
        m = JS_FRAME.match(line)
        if m and current:
            func, path, ln, _ = m.groups()
            current.frames.append((func or "<anonymous>", path, ln))
            continue
        h = JS_HEADER.search(line)
        if h and not line.startswith((" ", "\t")):
            current = Exc(h.group(1), h.group(2))
            traces.append(current)
    with_frames = [t for t in traces if t.frames]
    if with_frames:
        return [with_frames[-1]]
    return traces[-1:]          # last error line, even without a stack


def detect(lines):
    text = "\n".join(lines)
    if re.search(r'^\s+at .+:\d+:\d+\)?\s*$', text, re.M):
        return "node"
    if re.search(r'^\s+at .+ in .+:line \d+', text, re.M) or "---> " in text or N_END_INNER in text:
        return "dotnet"
    return "java"


def parse_java(lines):
    chain, current = [], None
    for line in lines:
        m = J_FRAME.match(line)
        if m and current:
            cls, meth, loc = m.groups()
            file, _, ln = loc.partition(":")
            current.frames.append((cls + "." + meth, file, ln))
            continue
        m = J_MORE.match(line)
        if m and current:
            current.omitted = int(m.group(1))
            continue
        if line.startswith((" ", "\t")):
            continue
        m = J_HEADER.match(line.strip())
        if m and ("Exception" in m.group(1) or "Error" in m.group(1) or "Throwable" in m.group(1)):
            if line.startswith("Suppressed: "):
                continue
            current = Exc(m.group(1), m.group(2))
            if not (line.startswith("Caused by: ") or line.startswith("Exception in thread")) and chain:
                chain = []        # a new, unrelated trace starts: keep only the last one
            chain.append(current)
    return chain


def parse_dotnet(lines):
    chain, frames_started = [], False
    block = []                # frame blocks, innermost first
    current_block = []
    for line in lines:
        if frames_started and N_HEADER.match(line.rstrip()) and "---> " not in line:
            chain, block, current_block, frames_started = [], [], [], False   # a new trace starts
        if frames_started and not line.startswith((" ", "\t")):
            continue                  # log text after a trace
        s = line.rstrip("\n")
        if N_END_INNER in s:
            block.append(current_block)
            current_block = []
            continue
        if "--- End of stack trace from previous location ---" in s:
            continue
        m = N_FRAME.match(s)
        if m and s.lstrip().startswith("at "):
            frames_started = True
            method, file, ln = m.groups()
            method = re.sub(r"\(.*\)$", "", method)
            current_block.append((method, (file or "").replace("\\", "/").split("/")[-1], ln or ""))
            continue
        m = N_HEADER.match(s)
        if m and not frames_started:
            chain.append(Exc(m.group(1), m.group(2)))
    block.append(current_block)
    # blocks are innermost -> outermost; chain is outermost -> innermost
    for exc, frames in zip(reversed(chain), block):
        exc.frames = frames
    return chain


NODE_MODE = False


def kind(method, app, path=""):
    prefixes = tuple(p.strip() for p in app.split(","))
    if NODE_MODE:
        if path.startswith("node:"):
            return "runtime"
        if "/node_modules/" in path:
            return "framework"
        return "app" if any(p in path for p in prefixes) else "framework"
    if method.startswith(prefixes):
        return "app"
    if method.startswith(RUNTIME_PREFIXES):
        return "runtime"
    return "framework"


def main():
    ap = argparse.ArgumentParser(description="Summarise a Java or .NET stack trace")
    ap.add_argument("logfile")
    ap.add_argument("--app", required=True, help="application package / namespace prefix(es), comma-separated, e.g. com.retail.orders or Retail.Payments,Program.")
    ap.add_argument("--frames", action="store_true", help="also list every frame of the root cause with its type")
    a = ap.parse_args()
    try:
        with open(a.logfile, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError as e:
        sys.exit(f"tracewalk: cannot read {a.logfile}: {e.strerror}")
    fmt = detect(lines)
    global NODE_MODE
    NODE_MODE = fmt == "node"
    chain = {"java": parse_java, "dotnet": parse_dotnet, "node": parse_node}[fmt](lines)
    if not chain:
        sys.exit("tracewalk: no stack trace found in " + a.logfile)
    print(f"File          : {a.logfile}")
    print(f"Format        : {fmt}")
    print("Exception chain (outermost -> root cause):")
    for i, e in enumerate(chain, 1):
        msg = e.message if len(e.message) <= 110 else e.message[:107] + "..."
        print(f"  [{i}] {e.name}: {msg}")
    root = chain[-1]
    print(f"Root cause    : {root.name}")
    origin = None
    for exc in reversed(chain):            # deepest exception first
        origin = next(((m, f, l) for m, f, l in exc.frames if kind(m, a.app, f) == "app"), None)
        if origin:
            break
    if origin:
        m, f, l = origin
        print(f"Originating   : {m}  ({f}:{l})")
    else:
        print("Originating   : no application frame found - check the --app prefix")
    counts = {"app": 0, "framework": 0, "runtime": 0}
    for m, f, _ in root.frames:
        counts[kind(m, a.app, f)] += 1
    extra = f" | omitted ('... N more') {root.omitted}" if root.omitted else ""
    print(f"Root-cause frames: app {counts['app']} | framework {counts['framework']} | "
          f"runtime {counts['runtime']}{extra}")
    if a.frames:
        for m, f, l in root.frames:
            loc = f"{f}:{l}" if l else (f or "-")
            print(f"    {kind(m, a.app, f):9} {m}  ({loc})")


if __name__ == "__main__":
    main()
