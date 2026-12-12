"""Stáhne data FVE z Victron VRM (embed token) a uloží fve.json pro recepční obrazovku.

Proč: VRM API neposílá CORS hlavičku pro cizí weby, takže stránka na GitHub Pages
ho nemůže číst přímo. Tento skript běží v GitHub Actions a výsledek publikuje do větve `data`.
Env: VRM_SITE, VRM_EMBED_TOKEN. Výstup: cesta v argv[1] (výchozí fve.json).
"""
import json, os, sys, time, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

API = "https://vrmapi.victronenergy.com/v2"
SITE = os.environ["VRM_SITE"]
TZ = ZoneInfo("Europe/Prague")


def call(path, token=None, body=None):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json", "User-Agent": "svj-recepce"})
    if token:
        req.add_header("X-Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    if not d.get("success"):
        raise RuntimeError(f"{path}: {d}")
    return d


def kwh(token, start):
    end = int(time.time())
    d = call(f"/installations/{SITE}/stats?type=live_feed_kwh&interval=days&start={int(start.timestamp())}&end={end}", token)
    return round(d["totals"].get("total_solar_yield") or 0, 1)


def main(out):
    token = call("/auth/verifyembed", body={"idSite": int(SITE), "token": os.environ["VRM_EMBED_TOKEN"]})["token"]
    attrs = call(f"/installations/{SITE}/dashboard", token)["attributes"]
    val = lambda k: (attrs.get(k) or {}).get("rawValue")
    devices = call(f"/installations/{SITE}/system-overview", token)["records"]["devices"]
    pv_seen = max((x.get("lastConnection") or 0 for x in devices if "PV Inverter" in (x.get("productName") or "")), default=0)
    now = datetime.now(TZ)
    day = now.replace(hour=0, minute=0, second=0, microsecond=0)
    data = {
        "ts": int(time.time()),
        "pv_w": val("pv_inverter"),
        "pv_last_seen": pv_seen,
        "pv_today_kwh": kwh(token, day),
        "pv_month_kwh": kwh(token, day.replace(day=1)),
        "pv_year_kwh": kwh(token, day.replace(month=1, day=1)),
        "load_w": val("consumption"),
        "grid_w": val("grid_meter"),
        "soc": val("bs"),
        "battery_w": val("bp"),
    }
    with open(out, "w", encoding="utf-8", newline="") as f:
        json.dump(data, f, ensure_ascii=False)
    print(json.dumps(data))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "fve.json")
