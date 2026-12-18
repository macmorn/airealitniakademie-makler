---
name: napsat-inzerat
description: Inzerát na české realitní portály (Sreality a další) – strukturovaná pole podle číselníků portálu a český popis do 3 000 znaků, s kontrolou povinných údajů před zveřejněním (PENB, jedna konečná cena, IČ zprostředkovatele, typ podle kolaudace, plochy s typem) a stylu (bez velkých písmen, vykřičníků, otázek a superlativů). Použij, když makléř chce „napiš inzerát“, „popis na Sreality“, „připrav nabídku na portál“, upravit nebo zkontrolovat existující inzerát. Inzerát nikdy sám nezveřejňuje.
---

# Napsat inzerát

Připravíš inzerát, který makléř vloží na portál: **pole** podle číselníků a **popis**.
Nejdřív se ptáš a čteš, pak píšeš. Fotky a jejich úpravy sem nepatří; inzerát vzniká dřív.

Než začneš, přečti [pravidla](../../references/pravidla.md) (hlavně pevná pole inzerce),
[styl](../../references/styl.md), [slovník](../../references/slovnik.md) a
[složku nemovitosti](../../references/slozka.md).

**Nejdřív urči nemovitost** podle kroku [Která nemovitost](../../references/slozka.md#která-nemovitost-stejně-ve-všech-dovednostech):
najdi ji, nech makléře vybrat ze seznamu, nebo ji založ z adresy skriptem
`../zacit/scripts/nemovitosti.py`. Na Google Disku pracuj v [pracovní kopii](../../references/slozka.md#google-disk-pracovní-kopie).
Teprve pak čti a ptej se. **Každý výstup hned ulož** podle [Uložení](../../references/slozka.md#uložení)
(`zaznamenat … --vystup inzerat`).

## 1. Brána: smlouva a IČ

Zeptej se, pokud to ze složky nevyplývá:

- Je podepsaná smlouva o realitním zprostředkování? Když ne, řekni, že inzerát na ní stojí,
  a nabídni připravit koncept, který se zveřejní až po podpisu.
- Pod jakým jménem a IČ se inzeruje? (Při franšíze obě IČ.)

## 2. Nejdřív čti, pak se ptej

Projdi `nemovitost.md`, `doklady/` (LV, kolaudace, PENB, potvrzení SVJ), `oceneni.md`
(doporučená nabídková cena), `pruzkum-trhu.json` a starší `inzerat.md`. Převezmi, co tam je,
a vypiš jedním blokem odkud.

Pak se zeptej na 4–6 věcí, které chybí. Typicky:

1. Typ podle kolaudace nebo katastru (ne podle dojmu); u domu i rekreační objekt / rodinný dům.
2. Plochy s typem a dílčí plochy zvlášť; odkud čísla jsou.
3. PENB: třída a vyhláška, nebo zda grafická část průkazu chybí (pak G), nebo výjimka a důvod.
4. Konečná cena v Kč včetně provize a DPH; u DV součet všech plateb a převod do OV.
5. Náklady na bydlení (zálohy SVJ, fond oprav), termín uvolnění; u pronájmu kauce, provize
   nájemce a datum nastěhování.
6. Co je na nemovitosti opravdu nejsilnější (jedna věc do úvodu) a co zůstává ve vybavení.

Na co se neptat: jméno vlastníka, rodná čísla, kontakty klientů.

## 3. Vyplň pole

Pole a hodnoty jsou v [poli inzerátu](references/pole.md). Hodnoty ber ze slovníku.
Údaj, který neznáš, nech prázdný; nevymýšlej ho.

## 4. Tón

Tón je volba makléře. Když `makler.md` už má oddíl **Tón**, použij ho a neptej se. Jinak se
zeptej jednou:

> Jak má popis znít? Můžete mi poslat 2–3 své starší inzeráty, ze kterých převezmu váš styl.
> Nebo zvolím tón podle toho, pro koho nemovitost je.

- **Z ukázek:** přečti je a popiš tón v 3–5 bodech (délka vět, oslovení čtenáře, čím úvod
  začíná, jak mluví o lokalitě, typická slova). Ukaž to makléři a po potvrzení zapiš do oddílu
  **Tón** v `makler.md` (a do paměti, když ji máš), ať se příště neptáš. Z ukázek nepřebírej nic,
  co porušuje [pravidla popisu](references/popis.md#pravidla) (superlativy, vykřičníky, otázky).
- **Podle publika:** urči, pro koho nemovitost je, a jednou větou to řekni:
  rodina (prostor, škola, zahrada, klid), mladý pár nebo první bydlení (dostupnost, doprava,
  náklady), investor (nájem, stav, náklady, poptávka v lokalitě), prémiový kupující
  (materiály, výhled, soukromí, služby), senior (bezbariérovost, výtah, lékař, obchod).
  Tón určuje, co jde do úvodu a jaká fakta mají přednost; nemění pravidla.
- Když makléř popis sám upraví, všimni si, co změnil, a nabídni doplnit to do oddílu **Tón**.

Cílem je, aby si čtenář uměl představit, jak se tam bydlí, a to fakty, ne přívlastky:
„ráno svítí slunce do kuchyně“, ne „úžasně prosvětlený byt“.

## 5. Napiš popis

Postup a styl popisu jsou v [psaní popisu](references/popis.md). V kostce: úvod jednou dvěma
větami (podle tónu: co je pro publikum nejdůležitější) → dispozice a vybavení → dům a technický stav včetně PENB → náklady a vlastnictví →
parkování a příslušenství → lokalita a doprava → věcné zakončení (termín uvolnění).
Popisuje, nepřesvědčuje: bez velkých písmen, vykřičníků, otázek, rozkazů, superlativů, „atd.“,
odkazů a kontaktů. Nejvýš 3 000 znaků.

## 6. Zkontroluj skriptem

Ulož pole a popis do `inzerat.json` podle [vzoru](assets/priklad.json) a spusť:

```bash
python3 <cesta ke skillu>/scripts/kontrola_inzeratu.py "<složka>/inzerat.json" --opravit
```

Chyby oprav a spusť znovu. Upozornění oprav, nebo je makléři vysvětli. Volba `--opravit`
vypíše popis s nezlomitelnými mezerami za jednopísmennými předložkami; ten použij ve výstupu.
Když vlastník trvá na vyloučení skupiny lidí (cizinci, rodiny s dětmi …), odmítni to
s odkazem na pravidla a nabídni formulaci jako vlastnost nemovitosti.

## 7. Předej koncept

Ulož do složky `inzerat.md`: tabulku polí, popis a výstup kontroly. Makléři napiš:

- stav: **koncept, nezveřejněno**,
- počet znaků popisu a výsledek kontroly,
- co je k ověření (např. typ bez kolaudace, plocha jen od vlastníka),
- portálové poznámky: Sreality nemá pole pro nadpis (sestaví ho z polí), chce aspoň 3 fotky
  s interiérem i exteriérem, půdorys od 2. pozice a štítek PENB na 3. pozici, žádný text ani
  kontakty ve fotkách; Bezrealitky nepřijímá pronájmy od makléřů,
- další kroky: marketingové materiály z inzerátu, úprava fotek, nebo kontrola po zapracování.

Nic nezveřejňuj ani neodesílej. Limity textu na iDNES, RealityMix a Bezrealitky nejsou
ověřené; když makléř inzeruje i tam, doporuč zkontrolovat délku při vkládání.

## Úprava hotového inzerátu

Když makléř pošle existující inzerát ke kontrole, převeď ho do `inzerat.json`, spusť kontrolu
a vrať seznam problémů s opraveným textem. Nic, co v podkladech není, nedoplňuj.
