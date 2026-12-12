# Recepční obrazovka – Rezidence Anděl City

Statická stránka pro recepci SVJ Karla Engliše 3221/2 (1080×1920, na výšku).

- `firmy.json` – seznam firem (patro/jednotka)
- počasí: Open-Meteo, zprávy: RSS ČT24
- `?rezim=den` / `?rezim=noc` vynutí režim (jinak podle východu/západu slunce)
- `?layout=a|b` vynutí rozložení (jinak se střídá každou hodinu); plátno se každé 3 min posune o pár px (ochrana LCD)
- `oznameni.json` – oznámení SVJ (červený overlay 20 s/min, `od`/`do`); `?test=1` ukáže ukázkové
