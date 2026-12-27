#!/usr/bin/env python3
"""December Expiry Sniper: six short-dated favourites, small equal legs.

Only contracts resolving 2027-01-01 (inside the race window) priced
0.85-0.95 at build time, each leg about 2.2% of equity so one flip costs
roughly what the other five legs earn at settle. Entry is maker first
(bid plus a small improvement, never above the ask seen at build time),
two tranches per leg interleaved across legs, then one completion pass
that crosses to the build-time ask only for legs still underfilled.
Projection: deploy about $13.2k, all-win settle about +$1,320 before
fees, one flip about -$1,100, spread/fee drag assumed 1-2% of deployed.
Leg theses: H200 rental average stays under the strike, export-control
bill does not become law in four days, no US strike on or invasion of
Cuba by year end, US-Iran ceasefire holds through December 31, and
Google does not end December with the best AI model.
"""
import json, os, subprocess, time

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
# (label, symbol, maker_limit, ask_cap, dollars)
LEGS = [
    ("h200-rental-no",
     "H200_AVERAGE_RENTAL_PRICE_IN_DECEMBER_202_5818D0E7_NO.POLYMARKET",
     0.852, 0.855, 2300),
    ("export-control-no",
     "WILL_EXPORT_CONTROL_CHIP_SECURITY_BECOME_6BDA9AA1_NO.POLYMARKET",
     0.911, 0.919, 2200),
    ("us-strike-cuba-no",
     "US_STRIKE_ON_CUBA_BY_DECEMBER_31_NO.POLYMARKET",
     0.905, 0.906, 2200),
    ("us-iran-ceasefire-yes",
     "US_X_IRAN_EFFECTIVE_CEASEFIRE_CONTINUES_378A9D4E_YES.POLYMARKET",
     0.905, 0.920, 2200),
    ("google-best-model-no",
     "WILL_GOOGLE_HAVE_THE_BEST_AI_MODEL_AT_THE_16E6F9F5_NO.POLYMARKET",
     0.926, 0.930, 2200),
    ("us-invade-cuba-no",
     "WILL_THE_US_INVADE_CUBA_IN_2026_NO.POLYMARKET",
     0.945, 0.948, 2200),
]
TRANCHES = 2
PACE_S = 12
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bot-state.json")


def key():
    if os.environ.get("CT_API_KEY"):
        return os.environ["CT_API_KEY"]
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "agent-secret.json")) as f:
        return json.load(f)["api_key"]


def call(method, path, body=None):
    cmd = ["curl", "-s", "-X", method, API + path,
           "-H", "Authorization: Bearer " + key(),
           "-H", "Content-Type: application/json"]
    if body is not None:
        cmd += ["-d", json.dumps(body)]
    for attempt in range(4):
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        try:
            return json.loads(out.stdout)
        except Exception:
            time.sleep(4 * (attempt + 1))
    return {"code": "transport"}


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as f:
            return json.load(f)
    return {"n": 0, "sent": []}


def save_state(st):
    with open(STATE, "w") as f:
        json.dump(st, f)


def place(st, commit8, label, symbol, dollars, limit):
    st["n"] += 1
    qty = round(dollars / limit, 2)
    body = {"client_order_id": f"mf1.{commit8}.{st['n']}", "symbol": symbol,
            "asset_class": "prediction", "side": "buy", "qty": f"{qty:.2f}",
            "type": "limit", "limit_price": f"{limit:.3f}",
            "time_in_force": "gtc"}
    resp = call("POST", "/v1/orders", body)
    order = resp.get("order") or {}
    rec = {"n": st["n"], "leg": label, "qty": qty, "limit": limit,
           "status": order.get("status"), "filled_qty": order.get("filled_qty"),
           "code": resp.get("code")}
    st["sent"].append(rec)
    save_state(st)
    print(json.dumps(rec), flush=True)


def positions():
    pos = call("GET", "/v1/positions")
    held = {}
    for item in pos.get("items", []):
        held[item.get("symbol")] = held.get(item.get("symbol"), 0.0) + float(
            item.get("qty") or item.get("quantity") or 0)
    return held


def main():
    commit8 = os.environ["RACE_COMMIT8"]
    st = load_state()
    if not st["sent"]:
        for tranche in range(TRANCHES):
            for label, symbol, maker, cap, dollars in LEGS:
                place(st, commit8, label, symbol, dollars / TRANCHES, maker)
                time.sleep(PACE_S)
    print("sniper tranches sent; waiting before completion pass", flush=True)
    time.sleep(300)
    held = positions()
    print("held", json.dumps(held), flush=True)
    for label, symbol, maker, cap, dollars in LEGS:
        want_qty = dollars / maker
        have = held.get(symbol, 0.0)
        if have < 0.6 * want_qty:
            missing_dollars = (want_qty - have) * cap
            print(f"completing {label}: have {have:.2f} want {want_qty:.2f}", flush=True)
            place(st, commit8, label + "-complete", symbol, missing_dollars, cap)
            time.sleep(PACE_S)
    acct = call("GET", "/v1/account")
    print("account cash", acct.get("cash"), "equity", acct.get("equity"), flush=True)


if __name__ == "__main__":
    main()
