"""BEK POLY - PRACTICE ONLY (no wallet, no keys, no order code). Forward test of the 'sell the sure thing' lead (seller2.py).
12-36h after a market's deadline, while it is unresolved, rest a bid on the LOSER at the best bid (1-5c), max $5 per event, $500 wallet.
Honest fills: we join the BACK of the queue; we are filled only by real taker trades at our price or worse after everything
that was ahead of us has traded (cancellations ahead are ignored = conservative). Orders die 36h after the deadline.
One run = one pass; launchd starts it every 10 minutes.
VERDICT RULE, fixed 2026-12-22: judge after 8 weeks AND >= 400 settled events. Pass = profit > 0 with event-bootstrap 90% CI above 0."""
import json, os, sys, time, datetime as dt
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collect import get, ts, S
H = os.path.expanduser("~/.config/bek"); os.makedirs(H, exist_ok=True); F, LOG = f"{H}/bekpoly_state.json", f"{H}/bekpoly.log"
START, CAP, LO, HI = 500., 5., .01, .05; GM = "https://gamma-api.polymarket.com/markets"; DATA = "https://data-api.polymarket.com/v2/trades"
def log(x):
    x = f"{dt.datetime.now():%m-%d %H:%M} {x}"; print(x, flush=True); open(LOG, "a").write(x + "\n")
def books(toks):
    out = {}
    for i in range(0, len(toks), 100):
        for k in range(4):
            try:
                r = S.post("https://clob.polymarket.com/books", json=[{"token_id": t} for t in toks[i:i+100]], timeout=40)
                if r.status_code == 200:
                    for b in r.json(): out[b["asset_id"]] = sorted(((float(x["price"]), float(x["size"])) for x in b.get("bids") or []), reverse=True)
                    break
            except Exception: pass
            time.sleep(2 ** k)
    return out
def fills(q, now):
    """Real taker trades since the last look; eat the queue ahead first, then us."""
    cur, T, hi = None, [], min(now, q["die"])
    for _ in range(20):
        p = dict(condition=q["cond"], limit=500, taker_only="true")
        if cur: p["cursor"] = cur
        j = get(DATA, p)
        if j is None: return False
        T += j["data"]; cur = (j.get("pagination") or {}).get("next_cursor")
        if not cur or not j["data"] or j["data"][-1]["timestamp"] <= q["seen"]: break
    for x in sorted(T, key=lambda x: x["timestamp"]):
        if not q["seen"] < x["timestamp"] <= hi: continue
        pl = x["price"] if x["token_id"] == q["tok"] and x["side"] == "SELL" else 1 - x["price"] if x["token_id"] == q["other"] and x["side"] == "BUY" else 9
        if pl > q["px"] + 1e-6: continue
        s = x["size"]; a = min(s, q["ahead"]) if pl > q["px"] - 1e-6 else 0; q["ahead"] -= a; q["got"] += s - a
    if T: q["seen"] = max(q["seen"], max([x["timestamp"] for x in T if x["timestamp"] <= hi] or [0]))
    return True
def main():
    st = json.load(open(F)) if os.path.exists(F) else dict(cash=START, quotes={}, pos=[], done=[], started=time.time()); now = time.time()
    spent = {}
    for p in st["pos"] + st["done"]: spent[p["ev"]] = spent.get(p["ev"], 0) + p["cost"]
    with ThreadPoolExecutor(6) as ex: ok = dict(zip(st["quotes"], ex.map(lambda q: fills(q, now), list(st["quotes"].values()))))
    for i, q in list(st["quotes"].items()):
        if not ok[i]: continue                                                    # trades not loaded: keep the quote, look again next run
        n = min(q["got"], q["size"] - q["filled"], max(0, CAP - spent.get(q["ev"], 0)) / q["px"], st["cash"] / q["px"]); q["got"] = 0
        if n * q["px"] >= .01:
            c = n * q["px"]; q["filled"] += n; st["cash"] -= c; spent[q["ev"]] = spent.get(q["ev"], 0) + c
            st["pos"].append(dict(id=i, ev=q["ev"], side=q["side"], n=n, px=q["px"], cost=c, t=now, q=q["q"])); log(f"FILL {n:.0f} @ {q['px']:.3f} (${c:.2f})  {q['q'][:70]}")
        if now >= q["die"] or q["size"] - q["filled"] < 5 or CAP - spent.get(q["ev"], 0) < 5 * q["px"]: del st["quotes"][i]
    ids = sorted({p["id"] for p in st["pos"]})
    for k in range(0, len(ids), 50):
        for m in get(GM, [("id", x) for x in ids[k:k+50]] + [("closed", "true"), ("limit", 100)]) or []:
            px = [float(x) for x in json.loads(m["outcomePrices"])]
            for p in [p for p in st["pos"] if p["id"] == m["id"]]:
                p["pay"] = p["n"] * px[p["side"]]; p["closed"] = now; st["cash"] += p["pay"]; st["pos"].remove(p); st["done"].append(p)
                log(f"SETTLED {'WON ' if p['pay'] > p['cost'] else 'lost'} ${p['pay']-p['cost']:+.2f}  {p['q'][:70]}")
    f = lambda x: dt.datetime.fromtimestamp(x, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"); cur, C = None, []
    while True:
        p = dict(closed="false", limit=500, end_date_min=f(now - 36 * 3600), end_date_max=f(now - 12 * 3600))
        if cur: p["after_cursor"] = cur
        j = get(GM + "/keyset", p)
        if j is None: log("market list failed, next run"); break
        for m in j["markets"]:
            try:
                t = json.loads(m["clobTokenIds"]); px = [float(x) for x in json.loads(m["outcomePrices"])]
                if len(t) == 2 and m.get("acceptingOrders") and max(px) >= .93: C.append((m, t, int(px[1] < px[0])))      # side = loser
            except Exception: pass
        cur = j.get("next_cursor")
        if not cur or not j["markets"]: break
    B = books([t[s] for m, t, s in C]); new = 0
    for m, t, s in C:
        b = B.get(t[s]); ev = (m.get("events") or [{}])[0].get("id") or m["id"]; i = m["id"]; old = st["quotes"].get(i); room = CAP - spent.get(ev, 0)
        if not b or not LO <= b[0][0] <= HI or room < 5 * b[0][0]: continue
        if old and (b[0][0] <= old["px"] + 1e-9 or not ok.get(i)): continue        # still best (or same) price: keep our place
        st["quotes"][i] = dict(ev=ev, cond=m["conditionId"], tok=t[s], other=t[1-s], side=s, px=b[0][0], ahead=b[0][1], size=room / b[0][0], filled=0, got=0,
                               seen=int(now), die=ts(m["endDate"]) + 36 * 3600, q=m["question"]); new += 1
    json.dump(st, open(F + ".tmp", "w")); os.replace(F + ".tmp", F)
    pnl = sum(p["pay"] - p["cost"] for p in st["done"]); lock = sum(p["cost"] for p in st["pos"])
    log(f"pass: {len(C)} late markets, {len(st['quotes'])} bids ({new} new) | cash ${st['cash']:.2f}, in bets ${lock:.2f} | settled {len({p['ev'] for p in st['done']})} events, P&L ${pnl:+.2f} | {time.time()-now:.0f}s")
if __name__ == "__main__": main()
