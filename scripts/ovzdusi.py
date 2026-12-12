"""Kvalita ovzduší u Anděla (Golemio, stanice ČHMÚ) -> ovzdusi.json. Env: GOLEMIO_KEY."""
import json, math, os, sys, time, urllib.request

ANDEL = (14.4038, 50.0700)
req = urllib.request.Request("https://api.golemio.cz/v2/airqualitystations",
                             headers={"X-Access-Token": os.environ["GOLEMIO_KEY"]})
st = json.load(urllib.request.urlopen(req, timeout=30))["features"]
st.sort(key=lambda f: math.dist(f["geometry"]["coordinates"], ANDEL))
for f in st:  # nejbližší stanice, která má hodinový index
    p = f["properties"]
    idx = (p.get("measurement") or {}).get("AQ_hourly_index")
    if idx and idx[0] in "123456":
        out = {"ts": int(time.time()), "index": idx, "stanice": p["name"], "mereno": p.get("updated_at")}
        break
else:
    sys.exit("žádná stanice s indexem")
with open(sys.argv[1] if len(sys.argv) > 1 else "ovzdusi.json", "w", encoding="utf8") as fh:
    json.dump(out, fh, ensure_ascii=False)
print(out)
