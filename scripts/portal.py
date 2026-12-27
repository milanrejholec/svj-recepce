"""Stáhne z portálu SVJ firmy (i s logy) a zveřejněná oznámení pro recepční obrazovku.

Použití: portal.py STARÁ_SLOŽKA NOVÁ_SLOŽKA. Stará složka je obsah větve data z minula: když portál neodpoví, převezme se z ní poslední
dobrý stav, takže výpadek obrazovku nevyprázdní. Bez PORTAL_URL a DISPLAY_TOKEN skript nic neudělá a platí firmy.json z repozitáře.
Na veřejnou stránku jde jen název, IČO, logo a text oznámení. Klíč zůstává v GitHub secrets.
"""
import hashlib, json, os, re, shutil, sys, urllib.error, urllib.request
from pathlib import Path

LOGO = re.compile(r"^loga/([0-9a-f]{64})\.(png|jpg|jpeg|webp)$")


def stahni(url, token):
    req = urllib.request.Request(url, headers={"X-Display-Token": token, "User-Agent": "svj-recepce"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def uloz(cesta, data):
    cesta.parent.mkdir(parents=True, exist_ok=True)
    cesta.write_bytes(data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode("utf-8"))


def firmy(url, token, stare, nove):
    d = json.loads(stahni(url + "/api/display/companies", token))
    jednotky = []
    for j in d["jednotky"]:
        seznam = []
        for f in j["firmy"]:
            firma = {"nazev": str(f["nazev"])}
            if f.get("ico"):
                firma["ico"] = str(f["ico"])
            m = LOGO.match(f.get("logo") or "")
            if m:
                try:
                    cil = stare / f["logo"]  # název je otisk obsahu, stažené logo se nemění
                    data = cil.read_bytes() if cil.is_file() else stahni(f"{url}/api/display/companies/logos/{m[1]}", token)
                    if hashlib.sha256(data).hexdigest() != m[1]:
                        raise ValueError("otisk nesouhlasí")
                    uloz(nove / f["logo"], data)
                    firma["logo"] = f["logo"]
                except (OSError, ValueError) as e:
                    print(f"Logo firmy {firma['nazev']} se nestáhlo: {e}")
            seznam.append(firma)
        jednotky.append({"jednotka": str(j["jednotka"]), "firmy": seznam})
    uloz(nove / "portal-firmy.json", {"jednotky": jednotky})


def oznameni(url, token, stare, nove):
    d = json.loads(stahni(url + "/api/display/notices", token))
    uloz(nove / "portal-oznameni.json", {"oznameni": [{k: o[k] for k in ("nadpis", "text", "od", "do") if o.get(k)} for o in d["oznameni"]]})


def main(stare, nove):
    stare, nove = Path(stare), Path(nove)
    nove.mkdir(parents=True, exist_ok=True)
    url, token = os.environ.get("PORTAL_URL", "").rstrip("/"), os.environ.get("DISPLAY_TOKEN", "")
    if not url or not token:
        return print("Portál zatím není nastavený, firmy a oznámení přeskakuji.")
    if not url.startswith("https://"):
        sys.exit("PORTAL_URL musí začínat https://")
    for nazev, krok in (("portal-firmy.json", firmy), ("portal-oznameni.json", oznameni)):
        try:
            krok(url, token, stare, nove)
            print(f"{nazev}: staženo")
        except Exception as e:  # jakákoli chyba portálu = poslední dobrý stav
            if isinstance(e, urllib.error.HTTPError) and e.code == 404 and nazev == "portal-firmy.json" and not (stare / nazev).is_file():
                print("Seznam firem v portálu ještě není, platí firmy.json.")
                continue
            print(f"{nazev}: portál neodpověděl ({e}), nechávám poslední stav")
            if (stare / nazev).is_file():
                shutil.copy(stare / nazev, nove / nazev)
                if nazev == "portal-firmy.json" and (stare / "loga").is_dir():
                    shutil.copytree(stare / "loga", nove / "loga", dirs_exist_ok=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
