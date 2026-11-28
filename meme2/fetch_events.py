"""Fetch event lists (small, < 50 MB total) into meme2/data/.

- Upbit announcements (category trade), all pages  -> data/upbit_ann.json
- Binance announcements, catalog 48 (new listings) -> data/binance_ann.json
- DefiLlama datasets emissionsIndex (free mirror)   -> data/emissionsIndex.json
- CoinGecko coins/list (id -> symbol)               -> data/cg_list.json
"""
import json, os, time, urllib.request

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(D, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 research-script"}


def get(url):
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers=UA)
            return json.loads(urllib.request.urlopen(req, timeout=60).read())
        except Exception as e:
            print("retry", url, e)
            time.sleep(3 + 5 * i)
    raise RuntimeError(url)


def upbit():
    out, p = [], 1
    while True:
        j = get(f"https://api-manager.upbit.com/api/v1/announcements?os=web&page={p}&per_page=20&category=trade")
        out += j["data"]["notices"]
        if p >= j["data"]["total_pages"]:
            break
        p += 1
        time.sleep(0.4)
    json.dump(out, open(f"{D}/upbit_ann.json", "w"))
    print("upbit", len(out))


def binance():
    out, p = [], 1
    while True:
        j = get(f"https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=48&pageNo={p}&pageSize=50")
        cs = j["data"]["catalogs"]
        arts = cs[0]["articles"] if cs else []
        if not arts:
            break
        out += arts
        p += 1
        time.sleep(0.5)
    json.dump(out, open(f"{D}/binance_ann.json", "w"))
    print("binance", len(out))


def other():
    if not os.path.exists(f"{D}/emissionsIndex.json"):
        urllib.request.urlretrieve("https://defillama-datasets.llama.fi/emissionsIndex", f"{D}/emissionsIndex.json")
    if not os.path.exists(f"{D}/cg_list.json"):
        json.dump(get("https://api.coingecko.com/api/v3/coins/list"), open(f"{D}/cg_list.json", "w"))


if __name__ == "__main__":
    upbit(); binance(); other()
