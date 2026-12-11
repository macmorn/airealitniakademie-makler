# Prohlídky

## Návrh termínů (poptávky z běhu)

1. Seber všechny nové `poptavka_prohlidky` s jistou nemovitostí.
2. Až po zpracování potvrzení a zrušení z tohoto běhu (smazané události už neblokují)
   načti kalendář na `dni_dopredu` (10) pracovních dní: Google `list_events` /
   Outlook `outlook_calendar_search`. Každá událost → `{zacatek, konec, misto_id}`;
   místo: událost na adrese některé nemovitosti dostane `misto_id` = id té nemovitosti
   (ne `u_N`). Jiné adresy geokóduj (`dojezdy.py geokoduj`; bez sítě ve skriptu přes `--odpoved` jako
   v [nastavení](nastaveni.md)) a dej jim id `u_<pořadí>`, ale
   jen adresy, které obsahují obec; ověř, že `adresa_ruian` ve výsledku obsahuje stejnou
   obec, jinak místo ber jako neznámé (`misto_id: null`). Bez adresy také `misto_id: null`. Celodenní události, které nejsou „volno“,
   ber jako celý den obsazený. Předběžné rezervace (`? Prohlídka …`) jsou obsazené.
   Přidej jako obsazené i všechny CRM `prohlidky` se `stav` `predbezne` nebo `potvrzeno`,
   jejichž `udalost_id` je null nebo není mezi načtenými událostmi kalendáře (např. režim
   `navrhovat` nebo smazaná událost), s `misto_id` = jejich `nemovitost_id`; nic nepřidávej dvakrát.
3. Místa: do `mista` dávej jen `vychozi` z `asistentka.md`, nemovitosti z poptávek
   (`nemovitosti.misto`; chybí-li, geokóduj adresu a ulož do CRM) a místa událostí
   v plánovacím okně, ne všechny nemovitosti z CRM. Když je v `asistentka.md` klíč Mapy.com, spusť
   `dojezdy.py matice --mista mista.json --klic-mapy <klíč>`, jinak `matice` bez klíče
   (s `--prostredek` podle nastavení).
4. Sestav vstup a spusť `python3 <skill>/scripts/terminy.py --vstup <kořen>/.asistentka/terminy.json`:

```json
{
  "nyni": "<teď ISO>",
  "nastaveni": {"pracovni_doba": {"po": ["09:00", "18:00"]}, "delka_min": 30, "rezerva_min": 15,
                "dni_dopredu": 10, "pocet_navrhu": 3, "prostredek": "auto"},
  "mista": {"vychozi": {"lat": 0, "lon": 0}, "n_…": {"lat": 0, "lon": 0}, "u_1": {"lat": 0, "lon": 0}},
  "dojezdy": {"vychozi|n_…": 15},
  "udalosti": [{"zacatek": "…", "konec": "…", "misto_id": "u_1"}],
  "poptavky": [{"id": "m_…", "nemovitost_id": "n_…", "od": "2026-12-14", "do": "2026-12-18"}]
}
```

   `terminy.py` sám omezí počet možností na 2, když jsou ve skupině 3 a více poptávek.
   Když se okna `od`/`do` zájemců o stejnou nemovitost nepřekrývají, spusť `terminy.py`
   pro každého zvlášť (jinak by skupina skončila v `nevejde_se`).
   U poptávky přidej `"preference": "dopoledne"` nebo `"odpoledne"`, pokud ji zájemce
   v e-mailu uvedl („nejlépe odpoledne“). Dopoledne = začátek před 12:00, odpoledne =
   začátek ve 12:00 a později.
   Když e-mail uvádí období, přidej k poptávce `"od"`/`"do"` (tvrdé okno, včetně obou dnů):
   „příští týden“ = pondělí–pátek příštího týdne, „tento týden“ = dnes–pátek, „po 15. 12.“ =
   `"od": "2026-12-15"` (obdobně „do“), konkrétní den = `od` = `do` tentýž den. Nic neuvedeno →
   obě pole vynech.
5. Výsledek: pro každou možnost a zájemce slot. Do konceptu odpovědi napiš zájemci jeho
   2–3 termíny (preferovaný první), adresu a prosbu o potvrzení jedním z nich.
   `nevejde_se` → žádné termíny; v konceptu „termín vám navrhnu v nejbližších dnech“
   a v souhrnu připomínka „Poptávky čekají, kalendář je plný (<adresa>).“
   Když je `nevejde_se` kvůli oknu `od`/`do`, napiš v konceptu, že makléř čas v tom období
   navrhne („termín vám navrhnu v nejbližších dnech“); stávající znění `nevejde_se` ponech.

   Příklad výstupu `terminy.py`:
```json
{"navrhy": [{"nemovitost_id": "n_…", "poptavky": ["m_…"],
             "moznosti": [{"zacatek": "<ISO>", "konec": "<ISO>", "dojezd_navic_min": 10,
                           "sloty": [{"poptavka_id": "m_…", "zacatek": "<ISO>", "konec": "<ISO>"}]}]}],
 "nevejde_se": ["n_…"]}
```

## Předběžné rezervace (režim `predbezne`)

Pro každý slot každého zájemce:
- událost v kalendáři: název `? Prohlídka – <ulice číslo> – <příjmení>`, místo = adresa
  nemovitosti, popis „Předběžně – čeká na potvrzení zájemce <jméno, e-mail, telefon>.
  Vytvořila asistentka.“, stav předběžný (Google `status: "tentative"`, Outlook
  `showAs: "tentative"`; když nástroj takový parametr nemá, stačí „?“ v názvu), bez pozvání
  účastníků,
- `prohlidky/p_…` se `stav: "predbezne"`, `skupina: "m_<id poptávky>"`, `udalost_id`,
  `platnost_do` = teď + platnost (48 h), nejpozději však 2 h před začátkem slotu, `dojezd_min` = dojezd z předchozího místa.

V režimu `predbezne` nenabízej termíny na dnešek (rezervace by neměla smysl); platnost
zůstává „48 h, nejpozději 2 h před začátkem“.

Režim `navrhovat`: totéž bez události v kalendáři, `stav: "navrzeno"`, bez `udalost_id`.

## Potvrzení

Zpráva `potvrzeni` ve vlákně poptávky:
1. Urči zvolený termín (datum a čas z textu). Nejasné → koncept s dotazem, nic neměň.
2. Zvolený slot: událost přejmenuj na `Prohlídka – <ulice číslo> – <příjmení>`, nastav jako
   potvrzenou, do popisu kontakt; `stav: "potvrzeno"`, `platnost_do: null`.
   V režimu `navrhovat` událost teprve vytvoř.
3. Ostatní sloty stejné `skupina`: smaž události, `stav: "zruseno"`.
4. Koncept potvrzení zájemci (adresa, čas, telefon makléře).
5. Úkol „Připomenout prohlídku <jméno>“ s termínem poslední pracovní den před prohlídkou
   (prohlídka v pondělí → pátek) – v ten den běh připraví koncept připomínky zájemci.
   Je-li prohlídka nejdéle 1 pracovní den po potvrzení, úkol nezakládej, potvrzení stačí.

Když mezitím termín obsadilo něco jiného (kolize v kalendáři), nepotvrzuj: koncept
s omluvou a novými termíny (znovu `terminy.py`).

## Zrušení a přesun

- `zruseni`: **potvrzenou** prohlídku (smaž událost, `stav: "zruseno"`) zruš jen když e-mail
  odesílatele odpovídá klientovi prohlídky; jinak nic nemaž a dej položku do `k_prirazeni`.
  Vytvoř koncept krátkého poděkování. Pokud na stejnou
  nemovitost čeká jiný zájemce bez termínu, navrhni mu uvolněný čas jako první možnost.
- `zruseni` bez odpovídající prohlídky v CRM: nic nemaž, nemovitost ponech podle shody,
  do `k_prirazeni` dej položku „ruší prohlídku, v přehledu není“; koncept poděkování
  vytvoř.
- `presun`: jako zrušení + nové termíny přes `terminy.py`.

## Vypršelé předběžné rezervace

`pripominky.py` vrátí `predbezna_vyprsela`: smaž událost, `stav: "zruseno"`, připomínka
v souhrnu „<jméno> nepotvrdil(a) termín <adresa>. Rezervace uvolněna.“ a koncept
krátkého dotazu, zda je zájem trvá.

## Po prohlídce

Prohlídka `potvrzeno`, jejíž konec je v minulosti → `stav: "probehlo"`.
Zpětnou vazbu řeší [úkoly](ukoly.md#připomínky).
