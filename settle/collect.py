"""SETTLE test, PRE-REGISTERED 2026-12-22 before any result.
Idea (Oct 2026, ideas/past_deadline_bt.py, one month, prices-history): market is past its deadline, not resolved; buy the 95-99c leader.
Here: ~14 months of closed Polymarket markets (deadline 2025-10..2026-11) with REAL taker trades.
PRIMARY rule: market still open 12h after its deadline; entry = the first real taker BUY print of either token at 0.95-0.99
 between 12h and 36h after the deadline (we pay that price + the market's own taker fee); $15 a bet, print must be >= $15;
 one bet per event; hold to resolution. Ever-disputed markets are INCLUDED (we cannot know the time of the dispute).
PASS: mean ROI/bet with event-clustered 95% CI above 0 in BOTH halves (deadline before / from 2026-05-01), and a $500 wallet
 simulation (real lock-up times, max $15 a bet) positive in both halves. Everything else in agg.py is descriptive.
Usage: collect.py YYYY-MM-DD DAYS -> out_<date>.jsonl"""
import sys, json, time, requests, datetime as dt
from concurrent.futures import ThreadPoolExecutor
S = requests.Session(); UA = {"User-Agent": "research-script"}
def get(u, p):
    for k in range(7):
        try:
            r = S.get(u, params=p, timeout=60, headers=UA)
            if r.status_code == 200: return r.json()
            if r.status_code in (400, 404, 422): print("ERR", r.status_code, r.text[:150]); return None
        except Exception: pass
        time.sleep(2 ** k)
    return None
def ts(s):
    s = s.replace(" ", "T").replace("Z", "+00:00"); s = s + ":00" if s[-3] in "+-" else s
    return dt.datetime.fromisoformat(s).timestamp()
def markets(a, b):
    cur = None
    while True:
        p = dict(closed="true", limit=500, end_date_min=a, end_date_max=b)
        if cur: p["after_cursor"] = cur
        j = get("https://gamma-api.polymarket.com/markets/keyset", p)
        if j is None: raise SystemExit("gamma failed")
        yield from j["markets"]; cur = j.get("next_cursor")
        if not cur or not j["markets"]: return
def one(m):
    try:
        e, c = ts(m["endDate"]), ts(m["closedTime"]); toks = json.loads(m["clobTokenIds"]); px = [float(x) for x in json.loads(m["outcomePrices"])]
    except Exception: return None
    if len(toks) != 2 or c < e + 12 * 3600 or float(m.get("volumeNum") or m.get("volume") or 0) < 100: return None
    lo, hi = int(e + 12 * 3600), int(min(c, e + 7 * 86400)); T = []; cur = None; ok = True
    for pg in range(40):            # newest first; the API ignores start/end for one market, so filter here
        p = dict(condition=m["conditionId"], side="BUY", taker_only="true", limit=500)
        if cur: p["cursor"] = cur
        j = get("https://data-api.polymarket.com/v2/trades", p)
        if j is None: ok = False; break
        T += [(x["timestamp"], toks.index(x["token_id"]), x["price"], round(x["size"], 1)) for x in j["data"] if lo <= x["timestamp"] <= hi and x["price"] >= .8 and x["token_id"] in toks]
        cur = (j.get("pagination") or {}).get("next_cursor")
        if not cur or (j["data"] and j["data"][-1]["timestamp"] < lo): cur = None; break
    fs = m.get("feeSchedule") or {}; ev = (m.get("events") or [{}])[0].get("id") or m["id"]
    return dict(id=m["id"], q=m["question"][:90], ev=ev, end=e, closed=c, px=px, uma=m.get("umaResolutionStatuses"), fee=fs.get("rate", 0) if m.get("feesEnabled") else 0,
                vol=m.get("volumeNum"), full=bool(ok and not cur), ok=ok, T=sorted(T))
if __name__ == "__main__":
    d0 = dt.date.fromisoformat(sys.argv[1]); f = open(f"out_{d0}.jsonl", "w"); f.write(""); tot = late = tr = bad = 0
    for i in range(int(sys.argv[2])):
        a, b = d0 + dt.timedelta(i), d0 + dt.timedelta(i + 1); ms = {m["id"]: m for m in markets(f"{a}T00:00:00Z", f"{a}T23:59:59Z")}
        with ThreadPoolExecutor(6) as ex: R = [r for r in ex.map(one, ms.values()) if r]
        tot += len(ms); late += len(R); bad += sum(not r["ok"] for r in R); R = [r for r in R if r["T"]]; tr += len(R)
        for r in R: f.write(json.dumps(r) + "\n")
        f.flush(); print(a, "markets", tot, "late", late, "with trades", tr, "failed", bad, flush=True)
