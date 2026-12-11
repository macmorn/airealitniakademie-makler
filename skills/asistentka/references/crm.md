# CRM: databáze artefaktu

CRM je artefakt na claude.ai v účtu makléře, vytvořený ze šablony `assets/crm.html`
(viz [nastavení](nastaveni.md)). Data jsou v databázi artefaktu; čteš je nástroji
`db_get`, `db_list`, `db_query` a zapisuješ `db_write` (vždy se `slug` z `asistentka.md`).

## Pravidla zápisu

1. **Před zápisem čti.** Každý zápis do existujícího dokumentu potřebuje `ifVersion` z posledního
   čtení. Když zápis odmítne kvůli verzi, dokument přečti znovu, slouč a zapiš znovu.
2. **Jeden `db_write` najednou**, nejvýš 50 operací; po velkém zápisu počkej 2 s.
3. **Nový dokument** `op: "set"` bez `ifVersion`; **úprava** `op: "merge"` jen s měněnými poli.
4. **Pole v `upraveno_maklerem` nepřepisuj.** Když je chceš změnit, napiš to do souhrnu jako návrh.
5. **`faze` nikdy neměň.** Zapisuj jen `navrh_faze`; fázi potvrzuje makléř na stránce.
   Výjimka: při zakládání nové zakázky nastav `faze` podle toho, co víš.
6. **Žádná celá znění e-mailů.** Do `komunikace` jen jednovětné `shrnuti` a odkaz.
7. **Každý záznam má `zdroj`:** `"email:<zprava_id>"`, `"makler"`, `"import"` nebo `"asistentka"`.
8. **ID dokumentů** jsou malá písmena bez diakritiky, číslice a `-`/`_`, nejvýš 100 znaků:
   - nemovitost: `n_` + název ulice a číslo (`n_vinohradska-12`); kolize → přidej `-2`,
   - klient: `k_` + e-mail, kde `@` a `.` jsou `-` (`k_jan-novak-seznam-cz`); bez e-mailu `k_` + jméno + telefon,
   - komunikace: `m_` + ID zprávy z konektoru, nepovolené znaky nahraď `_`, zkrať na 100,
   - prohlídka: `p_` + id nemovitosti bez `n_` + `_` + začátek `YYYYMMDD-HHMM` + `_` + id klienta bez `k_` (zkrať na 100),
   - úkol: `u_` + čas vzniku `YYYYMMDD-HHMMSS` + `_` + pořadí; `_m` = založil makléř na stránce
     (čas v místním čase),
   - běh: `b_` + začátek běhu `YYYYMMDD-HHMM`.

9. **Časy** (`datum`, `zacatek`, `konec`, `vytvoreno`, …) zapisuj v pražském čase s posunem
   (`+01:00` / `+02:00`), nikdy `Z`: řazení a dotazy porovnávají text.

## Kolekce

Cesty mají lichý počet segmentů pro kolekci (`ukoly`) a sudý pro dokument (`ukoly/u_…`).

### `nemovitosti/{id}`
| Pole | Typ | Popis |
|---|---|---|
| `adresa` | text | „Vinohradská 12, Praha 2“ |
| `druh` | text | `prodej` / `pronajem` |
| `typ` | text | `byt` / `dum` / `pozemek` / `komercni` / `jine` |
| `dispozice` | text | „2+kk“ (nepovinné) |
| `cena` | číslo | Kč (u pronájmu měsíčně) |
| `faze` | text | id fáze (viz níže) |
| `navrh_faze` | text/null | návrh asistentky |
| `vlastnik_id` | text/null | id klienta |
| `slozka` | text | název složky v `Nemovitosti/` |
| `inzeraty` | seznam | `[{portal, cislo, url}]` |
| `misto` | objekt/null | `{lat, lon, adresa_ruian}` z `dojezdy.py geokoduj` |
| `posledni_aktivita` | ISO čas | poslední e-mail, prohlídka nebo změna |
| `zdroj`, `upraveno_maklerem` | | viz pravidla |

Fáze: `nabor` Nábor, `smlouva` Podpis smlouvy, `priprava` Příprava, `inzerce` Inzerce a prohlídky,
`rezervace` Rezervace, `prevod` Kupní smlouva a převod, `uzavreno` Uzavřeno.

### `klienti/{id}`
`jmeno`, `email`, `telefon`, `role` (seznam z `zajemce`, `vlastnik`, `kupujici`, `najemce`),
`zajem` (krátce: „2+kk Vinohrady do 9 mil.“), `nemovitosti` (seznam id), `poznamky`, `zdroj`,
`upraveno_maklerem`, `vytvoreno`.

### `komunikace/{id}`
`klient_id`, `nemovitost_id` (nebo null), `smer` (`prichozi`/`odchozi`), `datum`, `predmet`,
`vlakno_id`, `zprava_id`, `odkaz` (https odkaz do pošty, jen když ho konektor dá),
`kategorie` (`poptavka_prohlidky`, `dotaz`, `potvrzeni`, `zruseni`, `presun`, `vlastnik`, `ostatni`),
`shrnuti` (jedna věta), `koncept` (`ceka` / `zadny`), `ceka_na_klienta` (bool), `zdroj`.
Existence dokumentu `komunikace/m_<id>` znamená, že zpráva už byla zpracována.

### `prohlidky/{id}`
`nemovitost_id`, `klient_id`, `zacatek`, `konec`, `stav` (`navrzeno`, `predbezne`, `potvrzeno`,
`probehlo`, `zruseno`), `skupina` (id poptávky, ke které patří alternativní termíny),
`udalost_id` (id v kalendáři), `platnost_do` (u předběžných), `dojezd_min`, `zpetna_vazba`, `zdroj`.

### `ukoly/{id}`
`nazev`, `termin` (`YYYY-MM-DD` nebo null), `nemovitost_id`, `klient_id`, `zdroj`,
`stav` (`otevreny`, `pripraveno`, `hotovo`), `pripraveno` (co asistentka připravila a kde),
`vytvoreno`, `upraveno_maklerem`.

### `behy/{id}`
`zacatek`, `konec`, `typ` (`ranni`, `prubezny`, `rucni`, `import`), `zpracovano` (počet zpráv),
`koncepty` (počet), `zmeny` (seznam krátkých vět), `chyby` (seznam vět).

### `souhrn/dnes`
Jeden dokument, který každý běh přepíše (`set`):
```json
{
  "vytvoreno": "2026-12-14T07:06:00+01:00",
  "posledni_beh": "b_20261214-0700",
  "pripominky": [{"nalehavost": 1, "text": "Paní Malá čeká 3 pracovní dny na odpověď (Slezská 5).", "navrh": "Koncept odpovědi je připraven.", "odkaz": "https://…"}],
  "koncepty": [{"komu": "Jan Dvořák", "predmet": "Re: Prohlídka Vinohradská 12", "nemovitost_id": "n_vinohradska-12", "odkaz": "https://…"}],
  "k_prirazeni": [{"od": "petr@…", "predmet": "Dotaz na byt", "odkaz": "https://…"}],
  "k_rozhodnuti": [{"text": "Nová zakázka? Plzeňská 210, Beroun – napište ‚založ‘.", "odkaz": "https://…"}],
  "chyby": []
}
```

### `stav/beh`
`{"posledni_beh": ISO čas, "posledni_uplny": "YYYY-MM-DD"}` – odkud příště číst poštu a zda už
dnes proběhl úplný (ranní) souhrn.
