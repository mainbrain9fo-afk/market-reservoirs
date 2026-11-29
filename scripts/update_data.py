#!/usr/bin/env python3
"""Refresh data.json from free public APIs. Keeps old values if a source fails."""
import json, time, urllib.request
from datetime import datetime, timezone

TICKERS = ["SPY","EFA","AGG","GLD","USO","IBIT","ETHA","UUP",
           "XLK","XLF","XLE","XLV","XLY","XLP","XLI","XLU","XLB","XLRE","XLC"]
UA = {"User-Agent": "Mozilla/5.0 (market-reservoirs refresh)"}

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def price_row(t):
    j = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?range=1y&interval=1wk")
    closes = [c for c in j["chart"]["result"][0]["indicators"]["quote"][0]["close"] if c is not None]
    if len(closes) < 15:
        raise ValueError("not enough bars")
    cur = closes[-1]
    return [round(x, 4) for x in (cur, closes[-2], closes[-5], closes[-14], closes[0], max(closes), min(closes))]

def main():
    with open("data.json") as f:
        data = json.load(f)
    prices = data.get("prices", {})
    for t in TICKERS:
        try:
            prices[t] = price_row(t)
        except Exception as e:
            print("price fail", t, e)
        time.sleep(0.4)
    data["prices"] = prices

    try:
        rows = get("https://stablecoins.llama.fi/stablecoincharts/all")
        vals = [r["totalCirculatingUSD"]["peggedUSD"] for r in rows if r.get("totalCirculatingUSD")]
        cur = vals[-1]
        data["stable"] = {"total_b": round(cur/1e9, 1), "chg7": round(cur/vals[-8]-1, 4),
                          "chg30": round(cur/vals[-31]-1, 4), "peak_b": round(max(vals[-365:])/1e9, 1)}
    except Exception as e:
        print("stable fail", e)

    try:
        g = get("https://api.coingecko.com/api/v3/global")["data"]
        total = g["total_market_cap"]["usd"]
        btc = g["market_cap_percentage"]["btc"]/100
        eth = g["market_cap_percentage"]["eth"]/100
        stable = (data.get("stable") or {}).get("total_b", 0)*1e9/total
        alts = max(0.0, 1-btc-eth-stable)
        data["crypto"] = {"total_b": round(total/1e9, 1), "btc": round(btc, 4), "eth": round(eth, 4),
                          "alts": round(alts, 4), "stable": round(stable, 4),
                          "chg24": round(g.get("market_cap_change_percentage_24h_usd", 0)/100, 4)}
    except Exception as e:
        print("crypto fail", e)

    data["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    with open("data.json", "w") as f:
        json.dump(data, f, indent=1)
    print("updated", data["updated"])

if __name__ == "__main__":
    main()
