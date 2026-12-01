"""Lab 3 incident logs (INC-3051) built around REAL traces generated from the retail-platform code."""
import random, sys, os, datetime as dt
OUT = sys.argv[1]; RAW = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
random.seed(3051)
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
raw_orders = open(RAW + "/orders-raw.log").read().splitlines()
node_stack = [l for l in raw_orders[3:] if "gen-oa.js" not in l]          # frames only
java_trace = open(RAW + "/inventory-nps.log").read().splitlines()[1:]       # without header

pins = ["411001", "400076", "110017", "600042", "560034", "560102", "411014", "122002", "560076", "400051"]
start = dt.datetime(2026, 3, 24, 11, 10, 0, tzinfo=IST)
reqs = []
t = start
ms = random.Random(7)
for n in range(36):
    t += dt.timedelta(seconds=random.randint(8, 40))
    t = t.replace(microsecond=ms.randint(0, 999) * 1000)
    rid = "req-%06x" % random.getrandbits(24)
    pin = random.choice(pins)
    reqs.append((t, rid, pin))
# the request the customer complained about
reqs.append((dt.datetime(2026, 3, 24, 11, 18, 42, 181000, tzinfo=IST), "req-5c1e9a", "560034"))
reqs.sort()

orders, inv, pay, edge = [], [], [], []
def z(t): return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.") + "%03dZ" % (t.microsecond // 1000)
def ist(t): return t.strftime("%Y-%m-%dT%H:%M:%S.") + "%03d+05:30" % (t.microsecond // 1000)
seq = 31000; res = 88000
fails = 0
for t, rid, pin in reqs:
    items = random.choice([1, 2, 3]) if rid != "req-5c1e9a" else 2
    total = random.choice([499, 998, 2499, 2998, 3497, 1497])
    if rid == "req-5c1e9a": total = 3497
    orders.append(f"{z(t)} INFO  [orders-api] req={rid} POST /api/orders items={items} pin={pin}")
    t_inv = t + dt.timedelta(milliseconds=random.randint(20, 60))
    exec_n = random.randint(1, 10)
    if pin.startswith("56"):
        fails += 1
        th = f"http-nio-8081-exec-{exec_n}" if rid != "req-5c1e9a" else "http-nio-8081-exec-6"
        if rid == "req-5c1e9a":
            t_inv = dt.datetime(2026, 3, 24, 11, 18, 42, 377000, tzinfo=IST)
        inv.append(f"{ist(t_inv)} ERROR 1 --- [inventory-service] [{th}] c.r.platform.web.HttpServer          : req={rid} Request processing failed: POST /v1/reservations")
        inv.extend(java_trace)
        inv.append(f"{ist(t_inv + dt.timedelta(milliseconds=3))}  INFO 1 --- [inventory-service] [{th}] c.r.platform.web.HttpServer          : req={rid} POST /v1/reservations 500 {random.randint(4,9)}ms")
        t_err = t_inv + dt.timedelta(milliseconds=random.randint(15, 30))
        orders.append(f"{z(t_err)} ERROR [orders-api] req={rid} POST /api/orders status=502 UpstreamError: inventory-service responded 500 for POST /v1/reservations (requestId={rid})")
        orders.append(f"UpstreamError: inventory-service responded 500 for POST /v1/reservations (requestId={rid})")
        orders.extend(node_stack)
        edge.append(f"{ist(t_err + dt.timedelta(milliseconds=4))} edge-gw POST /api/orders status=502 upstream=orders-api req={rid} duration_ms={int((t_err - t).total_seconds()*1000)+4} client=203.0.113.{random.randint(2,250)}")
    else:
        res += 1
        wh = {"40": "BOM-1", "41": "BOM-1", "60": "MAA-1"}.get(pin[:2], "DEL-1")
        inv.append(f"{ist(t_inv)}  INFO 1 --- [inventory-service] [http-nio-8081-exec-{exec_n}] c.r.platform.web.HttpServer          : req={rid} POST /v1/reservations 200 {random.randint(6,14)}ms reservation=RES-{wh}-{res}")
        t_pay = t_inv + dt.timedelta(milliseconds=random.randint(30, 80))
        oid = f"ORD-{seq}"; seq += 1
        pay.append(f"{z(t_pay)} info: Retail.Payments.Services.PaymentProcessor[0]")
        pay.append(f"      req={rid} authorizing {oid} amount {total}")
        t_ok = t_pay + dt.timedelta(milliseconds=random.randint(90, 160))
        orders.append(f"{z(t_ok)} INFO  [orders-api] req={rid} order {oid} created total={total}")
        edge.append(f"{ist(t_ok + dt.timedelta(milliseconds=3))} edge-gw POST /api/orders status=201 upstream=orders-api req={rid} duration_ms={int((t_ok - t).total_seconds()*1000)+3} client=203.0.113.{random.randint(2,250)}")

def sort_blocks(lines):
    # keep multi-line entries together, sort by the timestamp of their first line
    blocks, cur = [], []
    for l in lines:
        if l[:4] == "2026" and cur:
            blocks.append(cur); cur = []
        cur.append(l)
    if cur: blocks.append(cur)
    def key(b):
        s = b[0].split(" ")[0].replace("Z", "+00:00")
        return dt.datetime.fromisoformat(s)
    blocks.sort(key=key)
    return [l for b in blocks for l in b]

open(OUT + "/orders-api.log", "w").write("\n".join(sort_blocks(orders)) + "\n")
open(OUT + "/inventory-service.log", "w").write("\n".join(sort_blocks(inv)) + "\n")
open(OUT + "/payment-service.log", "w").write("\n".join(sort_blocks(pay)) + "\n")
open(OUT + "/edge-gateway.log", "w").write("\n".join(sort_blocks(edge)) + "\n")
print("requests", len(reqs), "failed", fails)
