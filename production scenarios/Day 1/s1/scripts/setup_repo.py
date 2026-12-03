#!/usr/bin/env python3
"""
setup_repo.py - provisions the PRD-INC-101 incident repository (called by `lab start`).
Deterministic history: three tags, four authors-worth of noise, one bad hotfix.
Requires: git 2.20+
"""
import os, shutil, subprocess, sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
REPO = LAB / "repo"

def _rm(path):
    def onerr(func, p, exc):
        os.chmod(p, 0o700); func(p)
    shutil.rmtree(path, onerror=onerr)

if REPO.exists(): _rm(REPO)
REPO.mkdir(parents=True)

def git(*args, who=None, when=None):
    env = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    if who:
        env.update(GIT_AUTHOR_NAME=who[0], GIT_AUTHOR_EMAIL=who[1],
                   GIT_COMMITTER_NAME=who[0], GIT_COMMITTER_EMAIL=who[1])
    if when:
        env.update(GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
    subprocess.run(["git", *args], cwd=REPO, env=env, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def commit(msg, files, who, when, tag=None):
    for name, body in files.items():
        (REPO / name).write_text(body, encoding="utf-8", newline="\n")
        git("add", name)
    git("commit", "-q", "-m", msg, who=who, when=when)
    if tag: git("tag", tag)

DEVOPS = ("Enterprise DevOps", "devops@retailcorp.internal")
PRIYA  = ("Priya Nair", "priya.nair@retailcorp.internal")
MARCUS = ("Marcus Lee", "marcus.lee@retailcorp.internal")
ALEX   = ("Alex Mercer", "alex.mercer@retailcorp.internal")

git("init", "-q")
git("symbolic-ref", "HEAD", "refs/heads/master")
git("config", "core.autocrlf", "false")
git("config", "user.name", "Lab Student")
git("config", "user.email", "student@lab.local")
git("config", "commit.gpgsign", "false")

CALC_V1 = """class OrderCalculator:
    def calculate_invoice_total(self, subtotal: float, customer_tier: str) -> float:
        if subtotal <= 0:
            raise ValueError("Subtotal must be positive")
        discount = 0.05 if customer_tier == 'GOLD' else 0.0
        tax = 0.08 * (subtotal - (subtotal * discount))
        return round(subtotal - (subtotal * discount) + tax, 2)
"""
TEST_V1 = """import sys
from OrderCalculator import OrderCalculator

calc = OrderCalculator()
CASES = [
    ("STANDARD small order",  100.0, 'STANDARD', 108.0),
    ("GOLD discount",         200.0, 'GOLD',     205.2),
]
failed = 0
for name, subtotal, tier, expected in CASES:
    try:
        got = calc.calculate_invoice_total(subtotal, tier)
        ok = got == expected
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: expected {expected}, got {got}")
    except Exception as e:
        ok = False
        print(f"[FAIL] {name}: {type(e).__name__}: {e}")
    failed += (not ok)
sys.exit(1 if failed else 0)
"""
CALC_V2 = """class OrderCalculator:
    def calculate_invoice_total(self, subtotal: float, customer_tier: str) -> float:
        if subtotal <= 0:
            raise ValueError("Subtotal must be positive")
        discounts = {'GOLD': 0.05, 'PLATINUM': 0.10, 'STANDARD': 0.0}
        discount = discounts.get(customer_tier, 0.0)
        discounted = subtotal - (subtotal * discount)
        tax = 0.08 * discounted
        return round(discounted + tax, 2)
"""
TEST_V2 = TEST_V1.replace("""    ("GOLD discount",         200.0, 'GOLD',     205.2),
""", """    ("GOLD discount",         200.0, 'GOLD',     205.2),
    ("PLATINUM at $10k threshold", 10000.0, 'PLATINUM', 9720.0),
    ("GOLD enterprise order",     25000.0, 'GOLD',     25650.0),
""")
README = """# order-calculator
Invoice total engine used by checkout.

## Release runbook
1. Run `python test_calculator.py` - all cases must pass.
2. Tag the release (`vX.Y.Z`).
3. Deploy via the standard pipeline. Hotfixes still require a green test run.
"""
CALC_V3 = """class OrderCalculator:
    def calculate_invoice_total(self, subtotal: float, customer_tier: str) -> float:
        if subtotal <= 0:
            raise ValueError("Subtotal must be positive")
        discounts = {'GOLD': 0.05, 'PLATINUM': 0.10, 'STANDARD': 0.0}
        discount = discounts.get(customer_tier, 0.0)
        discounted = subtotal - (subtotal * discount)
        # Hotfix PRD-INC-101: emergency custom rate for Enterprise accounts >= 10,000
        if subtotal >= 10000:
            margin_factor = subtotal / (subtotal - 10000)
            discounted = discounted * margin_factor
        tax = 0.08 * discounted
        return round(discounted + tax, 2)
"""
commit("feat: initial order calculator service",
       {"OrderCalculator.py": CALC_V1, "test_calculator.py": TEST_V1}, DEVOPS, "2026-09-14T10:12:00+0000", "v1.0.0")
commit("feat(calc): support PLATINUM customer tier discount",
       {"OrderCalculator.py": CALC_V2, "test_calculator.py": TEST_V2}, PRIYA, "2026-10-20T15:40:00+0000", "v1.1.0")
commit("docs: add release runbook README", {"README.md": README}, MARCUS, "2026-11-05T09:05:00+0000")
commit("fix(calc): hotfix enterprise tiered tax offset for large orders",
       {"OrderCalculator.py": CALC_V3}, ALEX, "2026-11-12T00:11:00+0000", "v1.1.1-hotfix")
print("D1-1 incident repository provisioned at", REPO)
