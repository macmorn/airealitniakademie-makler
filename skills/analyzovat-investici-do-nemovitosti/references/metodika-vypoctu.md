# Metodika výpočtu (engine.py)

## Časová osa

- Měsíc 0 = nákup. Měsíce 1…H×12 = držba, v posledním měsíci prodej.
- Nájem začíná po `odstavka_mesice`. Během odstávky běží SVJ, pojištění, náklady prázdného bytu a celá splátka úvěru (úvěr čerpán najednou).
- Nájem roste jednou ročně od začátku nájmu, náklady s inflací podle roku držení, hodnota měsíčně složeně.
- Daň po kalendářních letech, placená v dubnu následujícího roku; při prodeji se nezaplacená daň uhradí z výnosu prodeje (konzervativně).

## Toky

- Inkaso = potenciální nájem × (1 − neobsazenost/12) × (1 − neplacení). Při `prazdne_mesice` místo průměru konkrétní měsíce. Neplatič ve stresu = konkrétní měsíce bez inkasa (od 2. roku nájmu).
- **NOI** = inkaso − provoz vlastníka − správa − výměna nájemníka. Bez úroků, jistiny, daně, odpisů a obnovy.
- **CF před daní** = NOI − úrok − jistina − měsíční poplatky úvěru − obnova. Vstupní rekonstrukce a vybavení nejsou v CF – jsou předfinancované v počátečním vkladu.
- **CF po dani** = CF před daní − zaplacená daň.
- **Hotovost investora**: na začátku rezerva + rozpočet rekonstrukce. Měsíční CF a skutečné výdaje na rekonstrukci jdou přes ni. Propad pod nulu = další vklad investora. Přebytek nad cílovou hotovostí (rezerva + nevyčerpaný rozpočet) = výplata investorovi. Překročení rozpočtu (stres) čerpá rezervu.
- **Prodej**: cena − prodejní náklady − zůstatek úvěru − daň z prodeje − nezaplacená daň z nájmu + zbylá hotovost.
- **Toky vlastního kapitálu**: −počáteční vklad, výplaty − vklady, čistý výnos prodeje. Z nich XIRR, NPV, celkový zisk, násobek.
- **Projekt bez úvěru (před daní)**: −(cena + transakce), −rekonstrukce v čase, NOI − obnova, prodej po nákladech.

## Ukazatele

| Ukazatel | Definice |
| --- | --- |
| Počáteční vklad | cena + transakce + poplatky úvěru + rekonstrukce + vybavení + rezerva − úvěr |
| Hrubý výnos z ceny / z nákladů | nájem × 12 / kupní cena; / (cena + transakce + rekonstrukce + vybavení) |
| Čistý provozní výnos | NOI stabilizovaného roku / celkové náklady bez financování |
| Stabilizovaný rok | 1. rok, pokud není odstávka; jinak první celý rok po ní (rok 2 apod.) |
| Cash-on-cash | CF po dani stabilizovaného roku / počáteční vklad |
| DSCR | NOI / (úrok + jistina) stabilizovaného roku; bez dluhu „bez dluhu" |
| XIRR vlastního kapitálu | měsíční IRR toků vlastního kapitálu, roční = (1 + r)^12 − 1 |
| NPV | při `diskontni_sazba` převedené na měsíční |
| Rozklad zisku | hotovostní výsledek provozu (po úrocích a dani, bez jistiny) + splacená jistina + změna hodnoty po všech nákladech (prodejní cena − prodejní náklady − daň z prodeje − cena − transakce − rekonstrukce − vybavení − poplatky úvěru). Součet = celkový zisk. |
| Rezerva pokryje | rezerva / měsíční (provoz + úrok + jistina) bez nájmu |

## Scénáře (výchozí, lze přepsat v `profil.scenare`)

| Klíč | Parametry |
| --- | --- |
| `zakladni` | `uroven: zakladni` |
| `nepriznivy` | `uroven: nizky` (nižší nájem, hodnota a růst, vyšší neobsazenost), rekonstrukce × 1,15, sazba po fixaci +1 p. b. |
| `priznivy` | `uroven: vysoky`, sazba po fixaci −0,5 p. b. |
| `bez_rustu_ceny` | základ, `rust_cen: 0` |
| `kombinovany_stres` | nájem × 0,9, 3 měsíce bez inkasa, sazba po fixaci +2 p. b., rekonstrukce × 1,2, hodnota × 0,85 |

Dostupné parametry scénáře: `nazev`, `uroven` (nizky/zakladni/vysoky), `kupni_cena`, `najem`, `najem_nasobek`, `hodnota`, `hodnota_nasobek`, `rust_najmu`, `rust_cen`, `neobsazenost`, `neplaceni`, `rekonstrukce_nasobek`, `mesice_bez_inkasa`, `sazba`, `sazba_po_fixaci`, `sazba_po_fixaci_plus`, `horizont_let`, `uver_vyse`. Nový klíč = nový scénář.

## Mezní hodnoty

Hledají se numericky (bisekcí) nad celým modelem, včetně škálování úvěru s cenou při zadaném LTV:
maximální kupní cena (všechna kritéria + kapitál), nájem pro nulové CF před/po dani, nejvyšší sazba (CF ≥ −max. doplatek), minimální prodejní cena pro návrat vkladů (XIRR = 0) a pro cílový XIRR, nejvyšší rozpočet rekonstrukce. Když řešení na rozumném intervalu neexistuje, výsledek je `null` s poznámkou.

## Verdikt

- `nedostatek dat` – chybí povinné údaje.
- `bez kritérií` – investor nezadal kritéria.
- `neodpovídá` – základní scénář nesplní některé kritérium.
- `odpovídá jen za podmínek` – základ splní, ale nepříznivý scénář ne, nebo kombinovaný stres vyžaduje víc vkladů, než je kapitál.
- `odpovídá kritériím` – jinak.

## Známá zjednodušení (uváděj je, když jsou podstatná)

- Daň počítána jen z této investice zadanou mezní sazbou; skutečnost závisí na ostatních příjmech, slevách a dalších nájmech. Ztráta se nepřevádí do jiných dílčích základů.
- Všechny platby SVJ jsou v modelu daňovým výdajem v roce úhrady (skutečné zachycení fondu oprav se může lišit).
- Úvěr čerpán celý při nákupu; postupné čerpání na rekonstrukci se nemodeluje.
- Prodej osvobozen při držbě ≥ 10 let bez dalšího testu podmínek – ověřit u konkrétního případu.
- Bez DPH, bez s.r.o., bez refinancování (fáze 2).
- XLSX přepočítává vzorci provoz, úvěr, hotovost a prodej; daně, výměna nájemníka a obnova jsou v něm hodnoty ze skriptu – po zásadní změně vstupů spusť skript znovu.
