"""Výstrahy ČHMÚ pro Prahu (CAP XML) -> vystrahy.json. Bez klíče."""
import json, sys, time, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

NS = {"c": "urn:oasis:names:tc:emergency:cap:1.2"}
URL = "https://vystrahy-cr.chmi.cz/data/XOCZ50_OKPR.xml"
UROVEN = {"Moderate": "zluta", "Severe": "oranzova", "Extreme": "cervena"}

root = ET.fromstring(urllib.request.urlopen(URL, timeout=60).read())
ted = datetime.now(timezone.utc)
vystrahy, videno = [], set()
for i in root.findall("c:info", NS):
    t = lambda k: (i.findtext("c:" + k, namespaces=NS) or "").strip()
    if t("language") != "cs" or t("responseType") == "None" or t("severity") not in UROVEN:
        continue
    if not any(g.findtext("c:value", namespaces=NS) == "1100"
               for a in i.findall("c:area", NS) for g in a.findall("c:geocode", NS)):
        continue
    do = t("expires")
    if do and datetime.fromisoformat(do) < ted:
        continue
    klic = (t("event"), t("onset"))
    if klic in videno:
        continue
    videno.add(klic)
    vystrahy.append({"nadpis": t("event"), "uroven": UROVEN[t("severity")], "od": t("onset"), "do": do,
                     "text": t("description").split("\n\n")[0], "rada": t("instruction").split(". ")[0].rstrip(".") + "."})
vystrahy.sort(key=lambda v: v["od"])
with open(sys.argv[1] if len(sys.argv) > 1 else "vystrahy.json", "w", encoding="utf8") as f:
    json.dump({"ts": int(time.time()), "vystrahy": vystrahy}, f, ensure_ascii=False)
print(len(vystrahy), "výstrah pro Prahu")
