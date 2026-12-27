# Recepční obrazovka – Rezidence Anděl City

Statická stránka pro recepci SVJ Karla Engliše 3221/2 (1080×1920, na výšku).

- `firmy.json` – seznam firem (patro/jednotka)
- počasí: Open-Meteo, zprávy: RSS ČT24
- `?rezim=den` / `?rezim=noc` vynutí režim (jinak podle východu/západu slunce)
- `?layout=a|b` vynutí rozložení (jinak se střídá každou hodinu); plátno se každé 3 min posune o pár px (ochrana LCD)
- `oznameni.json` – oznámení SVJ (červený overlay 20 s/min, `od`/`do`); `?test=1` ukáže ukázkové
- MHD: `scripts/mhd.py` (Golemio PID, secret GOLEMIO_KEY) → `mhd.json` ve větvi data každých 10 min; stránka ukazuje 10 nejbližších odjezdů z Anděla (linka+směr)
- `jmeniny.json` – statický kalendář jmenin a svátků (MMDD → [jména, svátek]); `scripts/ovzdusi.py` – index kvality ovzduší ČHMÚ (nejbližší stanice) → `ovzdusi.json` ve větvi data
- `scripts/vystrahy.py` – výstrahy ČHMÚ pro Prahu (CAP) → `vystrahy.json`; overlay žlutý/oranžový/červený podle stupně, od 24 h před začátkem; `?test=vystraha` ukázka
- `scripts/voda.py` – součet spotřeby vody domu z portálu SVJ (secrets PORTAL_URL, DISPLAY_TOKEN) → `voda.json` ve větvi data; karta se ukáže, až přijdou data; `?test=voda` ukázka
- `scripts/portal.py` – firmy (i s logy) a zveřejněná oznámení z portálu SVJ → `portal-firmy.json`, `portal-oznameni.json`, `loga/` ve větvi data. Seznam z portálu má přednost před `firmy.json`; při výpadku portálu zůstává poslední stav.
