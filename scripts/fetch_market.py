"""Fetch delayed index quotes. Source is an unofficial Yahoo Finance endpoint: read the README first."""
import json, sys, datetime, urllib.request, urllib.parse

SYMBOLS = [("^NSEI", "Nifty 50"), ("^BSESN", "Sensex"), ("^NSEBANK", "Nifty Bank")]

def fetch(symbol):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%s?range=1d&interval=15m" % urllib.parse.quote(symbol)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as res:
        return json.load(res)

def parse(payload, name):
    meta = payload["chart"]["result"][0]["meta"]
    price, prev, when = meta["regularMarketPrice"], meta["chartPreviousClose"], meta["regularMarketTime"]
    if not (price > 0 and prev > 0 and when > 0):
        raise ValueError("bad quote")
    return {"name": name, "price": price, "prevClose": prev, "time": when}

def main(out):
    rows = []
    for symbol, name in SYMBOLS:
        try:
            rows.append(parse(fetch(symbol), name))
        except Exception as err:
            print("skip", name, err, file=sys.stderr)
    if not rows:
        sys.exit("no quotes fetched; keeping the previous file")
    stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    with open(out, "w") as f:
        json.dump({"updated": stamp, "indices": rows}, f)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "market.json")
