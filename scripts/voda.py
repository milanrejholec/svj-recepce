"""Stáhne součet spotřeby vody za dům z portálu SVJ a uloží voda.json pro recepční obrazovku.

Klíč zůstává v GitHub secrets, na veřejnou stránku jdou jen tři součty (žádné jednotky ani vodoměry).
Env: PORTAL_URL, DISPLAY_TOKEN. Bez nich skript nic neudělá. Výstup: cesta v argv[1].
"""
import json, os, sys, urllib.request
from datetime import datetime


def cislo(x):
    return round(float(x), 1) if isinstance(x, (int, float)) and not isinstance(x, bool) and x >= 0 else None


def main(out):
    url, token = os.environ.get("PORTAL_URL", "").rstrip("/"), os.environ.get("DISPLAY_TOKEN", "")
    if not url or not token:
        return print("Portál zatím není nastavený, vodu přeskakuji.")
    if not url.startswith("https://"):
        sys.exit("PORTAL_URL musí začínat https://")
    req = urllib.request.Request(url + "/api/display", headers={"X-Display-Token": token, "User-Agent": "svj-recepce"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    if not d.get("updatedAt"):
        return print("Portál zatím nemá žádné odečty.")
    ts = int(datetime.fromisoformat(d["updatedAt"].replace("Z", "+00:00")).timestamp())  # stáří dat, ne stažení
    data = {"ts": ts, "vcera": cislo(d.get("yesterdayM3")), "dni7": cislo(d.get("last7DaysM3")), "dni30": cislo(d.get("last30DaysM3"))}
    with open(out, "w", encoding="utf-8", newline="") as f:
        json.dump(data, f)
    print(json.dumps(data))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "voda.json")
