# Pole inzerátu

Názvy polí v `inzerat.json`. Hodnoty číselníků jsou klíče ze
[slovníku](../../../references/slovnik.md). Pole odpovídají importní specifikaci Sreality;
ostatní portály mají podobná pole, jejich přesné specifikace nejsou veřejné.

## Vždy

| Pole | Hodnota | Kontrola |
|---|---|---|
| `druh` | `prodej`, `pronajem`, `drazba`, `podil` | chyba, když chybí |
| `typ` | byt, rodinný dům, chata … | chyba, když chybí |
| `typ_zdroj` | `kolaudace`, `katastr`, nebo `uvedl_uzivatel` | upozornění, když není doložen |
| `cena_kc` | jedna částka v Kč | chyba, když chybí |
| `cena_konecna` | `true` = včetně provize a DPH | chyba u prodeje, když není `true` |
| `cena_k_jednani`, `poznamka_k_cene` | volitelné | „info v RK“, „+ provize“ jsou chyba |
| `plocha_hlavni_typ` | `uzitna`, `celkova`, `podlahova` … | chyba, když chybí |
| `plochy` | `{"uzitna": 54.2, "balkon": 4.1, "sklep": 3}` | dílčí plochy se nesčítají |
| `penb` | `{"trida": "C", "vyhlaska": "264/2020", "kwh_m2_rok": 118}`; bez průkazu `{"trida": "G", "prukaz_dodan": false}`; výjimka `{"vyjimka": "kulturní památka"}` | chyba, když chybí |
| `zprostredkovatel` | `{"jmeno": "…", "ic": "8 číslic"}` | chyba, když chybí nebo IČ neprojde kontrolní číslicí |
| `smlouva_podepsana` | `true` / `false` | upozornění, když není `true` |
| `lokalita` | obec, část, ulice, `presnost` (`presna`, `ulice`, `cast_obce`) | přesnost volí vlastník |
| `popis` | text do 3 000 znaků | viz [popis](popis.md) |

## Byt

`dispozice` (chyba, když chybí), `vlastnictvi` (chyba, když chybí), `podlazi_np`,
`pocet_podlazi`, `vytah`, `stav_objektu`, `konstrukce`, balkon, lodžie, terasa a sklep
v `plochy`, parkování a garáž, `naklady_na_bydleni` (zálohy SVJ, fond oprav),
`rok_vystavby`, `rok_rekonstrukce`, `vybaveni` (ano / ne / částečně).

Družstevní byt: cena = součet všech plateb kupujícího, `anuita` zvlášť, `prevod_do_ov`
(upozornění, když chybí).

## Dům

Typ podle kolaudace (rodinný dům, vila, chata, chalupa …), `pocet_pokoju`, přízemní / patrový,
užitná plocha a plocha pozemku zvlášť (zastavěnou se užitnou nesrovnávat), stav, konstrukce,
sklep, garáž, parkování, sítě (voda, kanalizace, plyn, elektřina), zdroj vytápění.

## Pozemek

Druh (bydlení, zahrada, pole …), plocha pozemku, sítě, přístupová cesta. Možnosti zástavby
jen podle platných podkladů (územní plán, povolení), ne podle přání vlastníka.

## Pronájem

`datum_nastehovani` (chyba, když chybí), `kauce_kc`, nájemné bez služeb jako `cena_kc`,
zálohy na služby a energie zvlášť, `provize_najemce` (u pronájmu je pole pro provizi povolené),
vybavení. Pronájmy od makléřů Bezrealitky nepřijímá.

## Podíl

`podil` jako zlomek (např. `"1/2"`); podíl je druh nabídky, ne druh vlastnictví.

## Volitelné, ale užitečné

`termin_uvolneni`, `bezbarierovy`, `vyska_stropu`, `orientace`, `matterport_url` (jen jako
odkaz v poli portálu, nikdy v popisu), `vlastni_nemovitost_maklere` (pak doporučit uvést
v inzerátu).

## Zdroje

- Sreality, importní specifikace v3.0.0: <https://o-seznam.cz/napoveda/sreality/wp-content/uploads/sites/11/2024/10/import.pdf>
- Sreality, Pravidla inzerce: <https://o-seznam.cz/napoveda/sreality/pravidla-inzerce-sreality-cz/>
- Bezrealitky, podmínky inzerce: <https://api.bezrealitky.cz/page-file/62-smluvni-podminky-sluzby-inzerce-nove-1745494027.pdf>
