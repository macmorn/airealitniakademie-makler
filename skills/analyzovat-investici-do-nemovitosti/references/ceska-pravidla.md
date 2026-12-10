# Česká pravidla pro model (ověřeno 16. 10. 2026)

Pravidla se mění. Před každou novou analýzou zkontroluj aspoň položky označené ⟳ (webovým vyhledáváním na uvedených zdrojích). Pokud ověřit nejde, použij tento stav a v reportu uveď datum ověření.

| Oblast | Pravidlo v modelu | Zdroj |
| --- | --- | --- |
| ⟳ Investiční hypotéka | ČNB od 1. 4. 2026 doporučuje pro investiční úvěry LTV 70 % a DTI 7. Skript varuje, když LTV > 70 %. Banka může uznat nižší zástavní hodnotu – při pochybnostech zadej `zastavni_hodnota`. | [S1], [S2] |
| Dostupnost úvěru | LTV k zástavní hodnotě; DTI k celkovému dluhu a uznaným příjmům. Bez údajů o příjmech neprezentuj výsledek jako ověřenou úvěruschopnost. | [S1] |
| FO – nájem § 9 | Skutečné výdaje vs. paušál 30 % (max. 600 000 Kč). Paušál zahrnuje všechny výdaje včetně úroků a odpisů. Skript porovná obě metody (`metoda: porovnat`) a vybere tu s vyšším NPV. | [S3] |
| Více nájmů téhož vlastníka | Metoda výdajů platí pro všechny příjmy § 9 poplatníka společně – neoptimalizovat byt izolovaně. Má-li investor další nájmy, zeptej se, jakou metodu používá, a nastav ji pevně. | [S4] |
| Skutečné výdaje | Provoz, úroky, poplatky, opravy, odpisy. Jistina není výdaj. | [S3], [S4] |
| Odpisy | Byt/budova: 5. odpisová skupina, rovnoměrně 1,4 % první rok, 3,4 % další roky; pozemek se neodpisuje (`podil_pozemku`). Technické zhodnocení zvyšuje základ od následujícího roku. | ZDP §§ 30–31 |
| ⟳ Sazba FO | 15 % / 23 % podle celkových příjmů (pro rok 2026 ověřeno). Investor zadá svou mezní sazbu. | [S13] |
| Ztráta | Ztráta z nájmu se v modelu jen převádí do dalších let (max. 5) proti příjmům z nájmu; nevzniká vratka. | ZDP § 34 |
| ⟳ Prodej FO | Nemovitosti nabyté od 2021: osvobození po 10 letech (další podmínky a výjimky, např. vlastní bydlení). Skript: horizont ≥ 10 let = osvobozeno, jinak daň ze zisku po odečtení nabývací ceny, technického zhodnocení a prodejních nákladů, snížené o uplatněné odpisy. | [S5] |
| Daň z nemovitých věcí | Zadává se v kartě podle předpisu nebo odhadem; rozhoduje stav k 1. 1. | [S7] |
| Daň z nabytí | Zrušena – nepřidávat. | [S6] |
| ⟳ Katastr | Správní poplatek za návrh na vklad; online podání se slevou 20 %. | [S8], [S9] |
| Platby nájemníka | Fond oprav, správu a pojištění domu nelze účtovat nájemníkovi vedle nájemného a služeb. | [S10] |
| DPH | Fáze 1 počítá bez DPH režimu (FO neplátce). U s.r.o., plátců a výstavby je třeba samostatná větev. | [S11] |
| S.r.o. | Mimo fázi 1 (DPPO 21 %, výplata podílu zvlášť). | [S14] |
| Krátkodobé ubytování | Mimo fázi 1 – jiné daňové zařazení a povinnosti. | [S12] |

U investiční nemovitosti nepoužívej odpočet úroků pro vlastní bydlení.

## Zdroje

- [S1] ČNB – přísnější limity pro investiční hypotéky od 1. 4. 2026: https://www.cnb.cz/cs/cnb-news/tiskove-zpravy/CNB-doporucuje-prisnejsi-limity-pro-investicni-hypoteky.-Kapitalove-rezervy-se-nemeni/
- [S2] ČNB – praktické postupy implementace doporučení: https://www.cnb.cz/cs/financni-stabilita/makroobezretnostni-politika/stanoveni-horni-hranice-uverovych-ukazatelu/prakticke-postupy-pro-implementaci-zmen-v-doporuceni-cnb-k-rizeni-rizik-spojenych-s-poskytovanim-spotrebitelskych-uveru-na-bydleni/
- [S3] Finanční správa – Pronajímatel: https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/fyzicke-osoby/pronajimatel
- [S4] GFŘ – Pokyn D-59: https://financnisprava.gov.cz/assets/cs/prilohy/d-sprava-dani-a-poplatku/Pokyn_GFR-D-59.pdf
- [S5] Finanční správa – dotazy k DPFO 2025 (osvobození prodeje): https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/dotazy-a-odpovedi/dan-z-prijmu-fyzickych-osob/aktualne-k-dani-z-prijmu-fyzickych-osob-2025
- [S6] Zrušení daně z nabytí: https://financnisprava.gov.cz/cs/dane/dane/dan-z-nabyti-nemovitych-veci/informace-stanoviska-a-sdeleni/zruseni-dane-z-nabyti-nemovitych-veci
- [S7] Daň z nemovitých věcí – stav k 1. lednu: https://financnisprava.gov.cz/cs/dane/dane/dan-z-nemovitych-veci/informace-stanoviska-a-sdeleni/2026/predvyplneni-danoveho-priznani-k-dnv
- [S8] ČÚZK – správní poplatky: https://cuzk.gov.cz/Katastr-nemovitosti/Poplatky/Sazby-spravnich-poplatku.aspx
- [S9] ČÚZK – Návrh na vklad online: https://nv.cuzk.gov.cz/Web/Uvod.aspx
- [S10] MMR – platby spojené s nájmem bytu: https://mmr.gov.cz/cs/ministerstvo/bytova-politika/najemni-vztahy/platby-spojene-s-najmem-bytu
- [S11] GFŘ – DPH u nemovitých věcí od 1. 7. 2025: https://financnisprava.gov.cz/cs/dane/dane/dan-z-pridane-hodnoty/informace-stanoviska-a-sdeleni/dph-u-stavebnich-cinnosti-pri-prevodu/informace-k-uplatnovani-dph-u-nemovit-veci-od-01072025
- [S12] GFŘ – ubytování přes platformy: https://financnisprava.gov.cz/assets/cs/prilohy/f-novinky/Informace_GFR_k_danovemu_posouzeni_povinnosti_poskytovatelu_.pdf
- [S13] Finanční správa – DPFO obecně (sazby 2026): https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/zamestnanci-zamestnavatele/obecne-informace
- [S14] Finanční správa – DPPO obecně: https://financnisprava.gov.cz/cs/dane/dane/dan-z-prijmu/pravnicke-osoby/obecne-informace
