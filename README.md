# Choroš trénink

Procvičovací aplikace na soutěž Litvínovský choroš (Schola Humanitas): témata, kartičky, taháky a hra s kamarády ve stylu Kahootu.

**Otevřít:** https://eldazaba.github.io/choros/

- Trénink sám: kvíz, kartičky a taháky s obrázky ke každému tématu.
- Poznávačka s fotkami kytek, stromů, hub a zvířat. Fotky jsou z Wikimedia Commons pod svobodnými licencemi a leží ve složce `foto/`. Autoři a licence jsou ve `foto/fotky.json` a v taháku k poznávačce.
- Fotky stahuje GitHub Actions úloha `Fotky k poznávačce` (`tools/fetch_photos.py`), spustí se při změně `tools/species.json`.
- Hry na procvičení: Pexeso, Bleskovka (60 s pravda/lež), Seřaď to (roky, výšky, tvrdost, pH) a Přežití se 3 životy.
- Po prvním otevření všechno kromě hry s kamarády funguje i bez signálu.
- Hra s kamarády potřebuje internet. Hostitel založí hru a pošle PIN nebo odkaz, ostatní se připojí na úvodní stránce.
- Skóre se ukládá jen v prohlížeči daného zařízení.

Hra s kamarády posílá zprávy přes veřejné MQTT servery (EMQX a HiveMQ), proto do přezdívek nepiš nic osobního.
