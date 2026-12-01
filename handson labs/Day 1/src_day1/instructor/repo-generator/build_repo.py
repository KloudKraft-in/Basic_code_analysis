"""Build the retail-orders sample repository with a deterministic history, then bundle it."""
import os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import files_more  # noqa: F401  (fills F)
from files_base import F

OUT = sys.argv[1]
REPO = os.path.join(OUT, "retail-orders")
PEOPLE = {
    "rahul": ("Rahul Menon", "rahul.menon@retailco.example"),
    "asha": ("Asha Rao", "asha.rao@retailco.example"),
    "vikram": ("Vikram Shah", "vikram.shah@retailco.example"),
    "neha": ("Neha Iyer", "neha.iyer@retailco.example"),
    "meera": ("Meera Pillai", "meera.pillai@retailco.example"),
    "karan": ("Karan Mehta", "karan.mehta@retailco.example"),
}
PATH_OF = {"CODEOWNERS": ".github/CODEOWNERS"}

def path(key):
    return PATH_OF.get(key, key)

def git(*args, who=None, when=None):
    env = dict(os.environ)
    env.update({"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"})
    if who:
        n, e = PEOPLE[who]
        env.update(GIT_AUTHOR_NAME=n, GIT_AUTHOR_EMAIL=e, GIT_COMMITTER_NAME=n, GIT_COMMITTER_EMAIL=e)
    if when:
        env.update(GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
    return subprocess.run(["git", *args], cwd=REPO, env=env, check=True, capture_output=True, text=True).stdout

version = "1.0.0"

def write(keys, ver=None):
    for k in keys:
        name, tag = k.rsplit("@", 1)
        p = os.path.join(REPO, path(name))
        os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
        with open(p, "w", newline="\n") as f:
            f.write(F[k].replace("{VERSION}", ver or version))

VERSIONED = ["order-service/pom.xml", "payment-service/PaymentService.csproj", "web-frontend/package.json",
             "inventory-service/build.gradle", "deploy/docker-compose.yml"]

def bump(new):
    global version
    for rel in VERSIONED:
        p = os.path.join(REPO, rel)
        s = open(p).read()
        s = s.replace(f"<version>{version}</version>", f"<version>{new}</version>") \
             .replace(f"<Version>{version}</Version>", f"<Version>{new}</Version>") \
             .replace(f'"version": "{version}"', f'"version": "{new}"') \
             .replace(f"version = '{version}'", f"version = '{new}'") \
             .replace(f":{version}", f":{new}")
        open(p, "w", newline="\n").write(s)
    version = new

def commit(who, when, msg, keys=(), allfiles=True):
    write(keys)
    git("add", "-A")
    git("commit", "-q", "-m", msg, who=who, when=when)

def tag(name, who, when, msg):
    git("tag", "-a", name, "-m", msg, who=who, when=when)

shutil.rmtree(REPO, ignore_errors=True)
os.makedirs(REPO)
git("init", "-q", "-b", "main")

K = lambda *names: [k for k in F if any(k == n for n in names)]
os_ = "order-service/src/main/java/com/retail/orders/"
commit("rahul", "2026-01-05T10:15:00+05:30", "Initial repository layout: README, CODEOWNERS, architecture",
       ["README.md@1", "CODEOWNERS@1", "docs/architecture.md@1", ".gitignore@1"])
commit("asha", "2026-01-07T11:30:00+05:30", "order-service: Spring Boot skeleton with OrderController",
       ["order-service/pom.xml@2", os_ + "OrderServiceApplication.java@2", os_ + "controller/OrderController.java@2",
        os_ + "model/Order.java@2", os_ + "model/OrderRequest.java@2", os_ + "model/Customer.java@2",
        os_ + "model/LoyaltyTier.java@2", "order-service/src/main/resources/application.yml@2"])
commit("asha", "2026-01-09T15:05:00+05:30", "order-service: OrderService and OrderRepository with unit test",
       [os_ + "repository/OrderRepository.java@3", os_ + "service/OrderService.java@3",
        "order-service/src/test/java/com/retail/orders/service/OrderServiceTest.java@3"])
commit("vikram", "2026-01-12T12:40:00+05:30", "payment-service: ASP.NET Core API with PaymentProcessor",
       [k for k in F if k.startswith("payment-service/") and k.endswith("@4")])
commit("neha", "2026-01-14T16:20:00+05:30", "web-frontend: order client, config loader and formatting",
       [k for k in F if k.startswith("web-frontend/") and k.endswith("@5")])
commit("meera", "2026-01-16T10:00:00+05:30", "inventory-service: Gradle build and stock endpoint",
       [k for k in F if k.startswith("inventory-service/") and k.endswith("@6")])
commit("rahul", "2026-01-20T18:00:00+05:30", "Production configuration and docker-compose for release 1.0.0",
       [k for k in F if k.endswith("@7")])
tag("v1.0.0", "rahul", "2026-01-20T18:05:00+05:30", "Release 1.0.0 - first production release")
commit("asha", "2026-02-03T14:10:00+05:30", "order-service: seasonal discount (ORD-388)",
       [k for k in F if k.startswith("order-service/") and k.endswith("@8")])
commit("vikram", "2026-02-10T17:45:00+05:30", "payment-service: retry gateway calls (PAY-121)",
       [k for k in F if k.startswith("payment-service/") and k.endswith("@9")])
bump("1.1.0")
commit("rahul", "2026-02-12T19:00:00+05:30", "Bump versions to 1.1.0")
tag("v1.1.0", "rahul", "2026-02-12T19:05:00+05:30", "Release 1.1.0 - seasonal discount (ORD-388), payment retries (PAY-121)")
git("branch", "release/1.1")
commit("karan", "2026-03-02T13:25:00+05:30", "order-service: loyalty tier discount (ORD-412)",
       [k for k in F if k.startswith("order-service/") and k.endswith("@11")])
commit("neha", "2026-03-03T11:05:00+05:30", "web-frontend: show loyalty discount in order summary (ORD-412)",
       ["web-frontend/src/utils/format.js@12"])
commit("rahul", "2026-03-04T16:30:00+05:30", "prod config: new orders DB host, payment timeout 4000 ms (OPS-77)",
       ["order-service/src/main/resources/application-prod.yml@13"])
bump("1.2.0")
commit("rahul", "2026-03-05T17:00:00+05:30", "Bump versions to 1.2.0")
tag("v1.2.0", "rahul", "2026-03-05T17:05:00+05:30",
    "Release 1.2.0 - loyalty discount (ORD-412), prod DB migration (OPS-77). Deployed to production 2026-03-05 18:00 IST")

git("checkout", "-q", "-b", "feature/ORD-415-guest-checkout")
commit("asha", "2026-03-06T10:40:00+05:30", "order-service: no loyalty discount for guest customers (ORD-415)",
       [k for k in F if k.endswith("@fix")])
git("checkout", "-q", "main")
git("checkout", "-q", "-b", "config/release-1.3")
commit("rahul", "2026-03-10T15:20:00+05:30", "Config for release 1.3.0: festive discount, gateway v2 (OPS-81)",
       [k for k in F if k.endswith("@cfg")])
git("checkout", "-q", "main")

bundle = os.path.join(OUT, "retail-orders.bundle")
git("bundle", "create", bundle, "--all")
print(git("log", "--oneline", "--all", "--decorate"))
