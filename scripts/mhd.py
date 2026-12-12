"""Odjezdy MHD z Anděla (Golemio PID API) -> mhd.json. Env: GOLEMIO_KEY."""
import json, os, sys, urllib.parse, urllib.request
from datetime import datetime

ZASTAVKY = ["U1040Z101P", "U1040Z102P",  # metro B
            "U1040Z1P", "U1040Z2P", "U1040Z3P", "U1040Z4P",  # tramvaje
            "U1040Z11P", "U1040Z12P", "U1040Z14P"]  # autobusy
def stahni(zastavka):  # API vrací max. 100 odjezdů na dotaz → ptáme se po nástupištích
    q = urllib.parse.urlencode({"ids[]": zastavka, "minutesAfter": 150, "limit": 100, "mode": "departures"})
    req = urllib.request.Request("https://api.golemio.cz/v2/pid/departureboards?" + q,
                                 headers={"X-Access-Token": os.environ["GOLEMIO_KEY"]})
    return json.load(urllib.request.urlopen(req, timeout=30))["departures"]


odj = []
for d in (d for z in ZASTAVKY for d in stahni(z)):
    if d["trip"].get("is_canceled"):
        continue
    t = d["departure_timestamp"]
    odj.append({"l": d["route"]["short_name"], "typ": d["route"]["type"],  # 0 tram, 1 metro, 3 bus
                "c": d["trip"]["headsign"],
                "ts": int(datetime.fromisoformat(t["predicted"] or t["scheduled"]).timestamp())})
odj.sort(key=lambda o: o["ts"])
out = {"ts": int(datetime.now().timestamp()), "odjezdy": odj}
with open(sys.argv[1] if len(sys.argv) > 1 else "mhd.json", "w", encoding="utf8") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
print(len(odj), "odjezdů")
