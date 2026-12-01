"""Lab 5 incident pack INC-3107 - logs around REAL traces from the retail-platform code."""
import random, sys, os, datetime as dt
OUT = sys.argv[1]
os.makedirs(OUT + "/logs", exist_ok=True)
random.seed(3107)
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
UTC = dt.timezone.utc
P = "/srv/retail-platform/"
TYPE_STACK = [
    "TypeError: Cannot read properties of undefined (reading 'percent')",
    f"    at applyPromotion ({P}services/orders-api/src/services/promoService.js:31:72)",
    f"    at Object.createOrder ({P}services/orders-api/src/services/orderService.js:9:17)",
    f"    at Object.createOrder ({P}services/orders-api/src/controllers/orderController.js:9:38)",
    f"    at Layer.handle [as handle_request] ({P}node_modules/express/lib/router/layer.js:95:5)",
    f"    at next ({P}node_modules/express/lib/router/route.js:149:13)",
    f"    at Route.dispatch ({P}node_modules/express/lib/router/route.js:119:3)",
    f"    at Layer.handle [as handle_request] ({P}node_modules/express/lib/router/layer.js:95:5)",
    f"    at {P}node_modules/express/lib/router/index.js:284:15",
    f"    at Function.process_params ({P}node_modules/express/lib/router/index.js:346:12)",
    f"    at next ({P}node_modules/express/lib/router/index.js:280:10)",
]
PAY_STACK = [
    "UpstreamError: payment-service responded 504 for POST /api/payments/authorize (requestId={rid})",
    f"    at HttpClient.request ({P}libs/node-common/src/httpClient.js:27:13)",
    "    at process.processTicksAndRejections (node:internal/process/task_queues:105:5)",
    f"    at async Object.createOrder ({P}services/orders-api/src/services/orderService.js:13:3)",
    f"    at async Object.createOrder ({P}services/orders-api/src/controllers/orderController.js:9:19)",
]
def z(t): return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.") + "%03dZ" % (t.microsecond // 1000)
def ist(t): return t.strftime("%H:%M:%S")

start = dt.datetime(2026, 3, 26, 13, 30, 0, tzinfo=IST)
end = dt.datetime(2026, 3, 26, 14, 40, 0, tzinfo=IST)
cfg_change = dt.datetime(2026, 3, 26, 14, 5, 8, tzinfo=IST)
deploys = {1: dt.datetime(2026, 3, 26, 14, 2, 10, tzinfo=IST), 2: dt.datetime(2026, 3, 26, 14, 2, 40, tzinfo=IST),
           3: dt.datetime(2026, 3, 26, 14, 3, 10, tzinfo=IST)}
pods = {1: [], 2: [], 3: []}
pins = ["411001", "400076", "110017", "600042", "560034", "122002", "500081", "700091"]
for p in pods:
    s0 = dt.datetime(2026, 3, 26, 9, 0, 3 * p, tzinfo=IST)
    pods[p].append(f"{z(s0)} INFO  [orders-api] req=- orders-api 2.4.0 starting on orders-api-{p}")
    pods[p].append(f"{z(s0 + dt.timedelta(milliseconds=180))} INFO  [orders-api] req=- promotion rules loaded (3 rules)")
    d = deploys[p]
    pods[p].append(f"{z(d)} INFO  [orders-api] req=- orders-api 2.5.0 starting on orders-api-{p}")
    pods[p].append(f"{z(d + dt.timedelta(milliseconds=170))} INFO  [orders-api] req=- promotion rules loaded (3 rules)")
    pods[p].append(f"{z(cfg_change + dt.timedelta(milliseconds=120 * p))} INFO  [orders-api] req=- promotion rules reloaded (4 rules)")

buckets = {}
coupon_stats = {}
t = start
seq = 41000
first_err = None
sample_ids = {}
while t < end:
    t += dt.timedelta(milliseconds=random.randint(2500, 7500))
    p = random.choice([1, 2, 3])
    if deploys[p] <= t < deploys[p] + dt.timedelta(seconds=25):
        continue                                    # pod restarting
    rid = "req-%06x" % random.getrandbits(24)
    r = random.random()
    after = t >= cfg_change
    if after and r < 0.06:
        coupon = "BOGOTEE"
    elif r < 0.38:
        coupon = random.choice(["WELCOME5", "SUMMER15", "FESTIVE10", "FESTIVE10", "FESTIVE10"])
    else:
        coupon = None
    items = random.choice([1, 2, 2, 3])
    pin = random.choice(pins)
    L = pods[p]
    L.append(f"{z(t)} INFO  [orders-api] req={rid} POST /api/orders items={items} pin={pin}")
    b = t.replace(minute=t.minute - t.minute % 5, second=0, microsecond=0)
    bs = buckets.setdefault(b, [0, 0, 0])
    bs[0] += 1
    cs = coupon_stats.setdefault(b, {})
    key = coupon or "(none)"
    t2 = t + dt.timedelta(milliseconds=random.randint(3, 9))
    if coupon and coupon != "BOGOTEE" and after:
        L.append(f"{z(t2)} ERROR [orders-api] req={rid} POST /api/orders status=500 TypeError: Cannot read properties of undefined (reading 'percent')")
        L.extend(TYPE_STACK)
        bs[1] += 1
        cs[key] = cs.get(key, [0, 0]); cs[key][1] += 1
        if first_err is None:
            first_err = (t2, rid, p)
        sample_ids.setdefault("type", rid)
        continue
    if random.random() < 0.012:
        t3 = t + dt.timedelta(milliseconds=random.randint(3000, 3050))
        L.append(f"{z(t3)} ERROR [orders-api] req={rid} POST /api/orders status=502 UpstreamError: payment-service responded 504 for POST /api/payments/authorize (requestId={rid})")
        L.extend(l.replace("{rid}", rid) for l in PAY_STACK)
        bs[2] += 1
        cs[key] = cs.get(key, [0, 0]); cs[key][1] += 1
        sample_ids.setdefault("pay_before" if not after else "pay_after", rid)
        continue
    total = random.choice([499, 998, 1497, 2499, 2998, 3497])
    lat = random.randint(120, 260) + (random.randint(150, 400) if p == 2 and dt.datetime(2026, 3, 26, 13, 40, tzinfo=IST) <= t < dt.datetime(2026, 3, 26, 13, 48, tzinfo=IST) else 0)
    L.append(f"{z(t + dt.timedelta(milliseconds=lat))} INFO  [orders-api] req={rid} order ORD-{seq} created total={total}")
    seq += 1
    cs[key] = cs.get(key, [0, 0]); cs[key][0] += 1

def sort_blocks(lines):
    blocks, cur = [], []
    for l in lines:
        if l[:4] == "2026" and cur:
            blocks.append(cur); cur = []
        cur.append(l)
    if cur: blocks.append(cur)
    blocks.sort(key=lambda b: b[0][:24])
    return [l for b in blocks for l in b]

for p, L in pods.items():
    open(f"{OUT}/logs/orders-api-{p}.log", "w").write("\n".join(sort_blocks(L)) + "\n")

with open(OUT + "/metrics.txt", "w") as f:
    f.write("# orders-api - 5-minute buckets (IST), all pods. Source: monitoring dashboard export\n")
    f.write("bucket  requests  5xx_total  TypeError_500  payment_502  5xx_rate  pod2_cpu\n")
    for b in sorted(k for k in buckets if buckets[k][0] >= 10):
        req, te, pe = buckets[b]
        cpu = "92 %" if b.hour == 13 and b.minute in (40, 45) else f"{random.randint(31, 44)} %"
        f.write(f"{ist(b)[:5]}   {req:>8}  {te + pe:>9}  {te:>13}  {pe:>11}  {100 * (te + pe) / req:>7.1f}%  {cpu:>8}\n")
    f.write("\n# Orders by coupon code - 5-minute buckets (IST). Columns: ok/failed. Source: analytics export\n")
    codes = ["(none)", "WELCOME5", "SUMMER15", "FESTIVE10", "BOGOTEE"]
    f.write("bucket  " + "  ".join(f"{c:>10}" for c in codes) + "\n")
    for b in sorted(k for k in coupon_stats if buckets[k][0] >= 10):
        cs = coupon_stats[b]
        f.write(f"{ist(b)[:5]}   " + "  ".join(f"{'%d/%d' % tuple(cs.get(c, [0, 0])):>10}" for c in codes) + "\n")
print("first TypeError", first_err, "samples", sample_ids)
