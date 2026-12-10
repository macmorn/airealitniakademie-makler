# Tvar souboru cisla.json

Vstup pro `scripts/kontrola.py`. Všechny sekce jsou volitelné – kontroluje se jen
to, co vyplníš. Částky jsou čísla v Kč bez formátování, plochy v m², data ve
formátu `RRRR-MM-DD`.

```json
{
  "jednotka": {
    "nazev": "Byt 2+kk + terasa",
    "plocha_vnitrni_m2": 67.23,
    "plocha_venkovni_m2": [20, 25],
    "koef_venkovni": 0.30,
    "plocha_vazena_m2": [73.23, 74.73],
    "podil_na_spolecnych": "551/364173",
    "plocha_z_podilu_m2": 5.51,
    "rozpeti": [7500000, 7800000],
    "stred": 7670000,
    "nabidka": 7790000
  },

  "vedlejsi_jednotky": [
    { "nazev": "Sklep 369/27", "rozpeti": [140000, 180000], "stred": 160000, "nabidka": 179000 },
    { "nazev": "Stání č. 26",  "rozpeti": [480000, 550000], "stred": 520000, "nabidka": 549000 }
  ],

  "soucet_stredu": 8350000,
  "balicek": { "nabidka_celku": 8490000 },

  "varianty": [
    { "nazev": "Varianta A", "obsahuje": ["Byt 2+kk + terasa"], "cena": 7790000 },
    { "nazev": "Varianta C", "obsahuje": ["Byt 2+kk + terasa", "Sklep 369/27", "Stání č. 26"], "cena": 8490000 }
  ],

  "zdroje": [
    { "nazev": "Cenová mapa", "kc_m2": 112210, "celkem": 7518038,
      "plocha_pouzita_m2": 67.23, "typ": "nabidkove" }
  ],

  "provize": {
    "sazba_pct": 4.0, "dph_pct": 21, "zaklad_cena": 7790000,
    "uvedeno_celkem": 377036, "uvedeno_pct_z_ceny": 4.84
  },

  "harmonogram": [
    { "termin": "2026-08-31", "milnik": "Příprava nabídky" },
    { "termin": "2026-09-08", "milnik": "Zahájení prodeje" }
  ]
}
```

## Poznámky k polím

- `nazev` u položek musí být **shodný** s hodnotami v `varianty[].obsahuje`, jinak
  skript ohlásí neznámou položku.
- `uvedeno_*` v `provize` a `soucet_stredu` jsou čísla **tak, jak stojí v podkladu**.
  Skript je porovnává s tím, co vychází. Když je vynecháš, jen dopočítá.
- `plocha_pouzita_m2` u zdroje je plocha, ze které daný report počítal – často se
  liší od plochy z katastru, a právě proto Kč/m² × plocha nemusí dát uvedený součet.
- `typ: "nabidkove"` připomene, že v dokumentu musí být výhrada o nabídkových cenách.
