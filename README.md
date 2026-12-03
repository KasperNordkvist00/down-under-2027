# Down Under 2027

En resefilm på kartan: en vecka på Phu Quoc, sen sju veckor längs Australiens östkust – Daintree, dykvecka i Cairns, öarna, Brisbane, Byron, Sydney, Blue Mountains och Hunter Valley. Restid och ungefärligt pris för varje sträcka.

- Filmen: https://kaspernordkvist00.github.io/down-under-2027/
- Hela planen: https://kaspernordkvist00.github.io/down-under-2027/plan.html

Karta: MapLibre GL, satellitbilder © Esri, kartan © OpenFreeMap/OpenStreetMap. Foton från Wikimedia Commons (fotograf anges på varje bild). Tider och priser är ungefärliga.

## Följ oss – resebloggen

`folj.html` är sidan för familj och vänner: var vi är just nu, vägen vi har rest och inlägg med bilder från varje ställe.
Förhandsvisning med exempelbilder: `folj.html?demo&idag=2027-01-17`.

All data ligger i `journal.json` (plan, nuvarande plats och inlägg) och bilderna i `photos/`.
Nya inlägg läggs till med:

```
python3 tools/add_post.py --place "Cairns" --country Australien --ll -16.92,145.77 \
  --title "Framme!" --text "Några rader" --caps "Bildtext 1|Bildtext 2" bild1.jpg bild2.jpg
python3 tools/add_post.py --place "Noosa" --country Australien --now-only   # flytta bara "just nu"
```

Skriptet roterar och skalar ner bilderna och tar bort EXIF, så ingen exakt GPS publiceras.
