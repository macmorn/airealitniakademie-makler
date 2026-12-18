# Práce s konektorem VisuGenie

VisuGenie je služba, která upravuje fotky nemovitostí, dělá z nich krátké klipy, čte
a vizualizuje půdorysy, sestavuje příspěvky na sociální sítě a weby nemovitostí. Plugin
ji používá přes její konektor (MCP). Konektor má vlastní pokyny; tady jsou jen věci, které
k nim tahle dovednost přidává nebo upřesňuje.

## Je konektor připojený

Konektor je připojený, když mezi svými nástroji vidíš `check_subscription`, `list_projects`,
`get_photo_options` a `run_actions` (před názvem může být předpona serveru).

Když nejsou, řekni to makléři jednou větou a proveď ho připojením podle prostředí:

| Kde | Postup |
|---|---|
| Aplikace Claude (Pro, Max) | Nastavení → Konektory → Přidat vlastní konektor. Název `VisuGenie`, adresa níže. Pak Připojit a přihlásit se účtem VisuGenie. V konverzaci zapnout přes „+“ → Konektory |
| Aplikace Claude (Team, Enterprise) | Konektor přidává správce organizace; makléř ho pak jen připojí svým účtem |
| Claude Code | `claude mcp add --transport http visugenie <adresa>` a v konverzaci `/mcp` pro přihlášení |

Adresa konektoru: `https://dev-visugenie.three-one-four.com/mcp`
(zatím vývojová; před vydáním pluginu se změní na produkční).

Po připojení je potřeba **nová konverzace**, v té dosavadní se nástroje neobjeví. Řekni to
a skonči. Plugin vlastní kopii konektoru nenese, aby nebyl připojený dvakrát.

## Předplatné

Vždy první volání: `check_subscription`. Když `subscribed` je false, řekni, že úpravy fotek,
video, příspěvky ani web bez předplatného VisuGenie nejdou, dej odkaz `app_url` a skonči.
Kredity a zůstatek z odpovědi si zapamatuj pro souhrn na konci.

## Projekt = nemovitost

- Jedna nemovitost = jeden projekt. Hledej `list_projects` podle ulice nebo obce; při víc
  shodách nech vybrat, nikdy nehádej.
- Nový projekt `create_project` s názvem podle adresy („Vinohradská 12, Praha 2“).
  Příjmení klienta do názvu nepatří: projekt se propisuje do webu a příspěvků.
- Číslo projektu zapiš do `marketing/plan.md`, ať ho příští konverzace nehledá.
- Údaje inzerátu pošli `update_project`: adresu, dispozici, plochu **s typem**, konečnou cenu,
  prodej / pronájem. Ber je z `inzerat.json` nebo `nemovitost.md`; nic nedomýšlej.
  Když se údaj později změní, pošli ho znovu.

## Nahrání fotek

Fotky z Disku nebo z příloh posíláš do VisuGenie sám. Na Google Disk VisuGenie nesahá.

**Když umíš spouštět příkazy** (aplikace Claude se spouštěním kódu, Cowork, Claude Code):

1. Stáhni fotky z `fotky/` přes konektor Google Drive do pracovní kopie
   (`/tmp/Nemovitosti/<složka>/fotky/`), nebo použij přílohy konverzace (jsou to soubory).
2. `get_upload_address` s číslem projektu, pak ověř hostitele: `curl -sS -m 10 <ping_url>`.
3. Když ping neprojde, neopakuj ho. Řekni makléři jednou větou, že Claude musí hostitele
   povolit: Nastavení → Schopnosti → Další povolené domény → doplnit
   `upload-dev-visugenie.three-one-four.com` (Team a Enterprise: správce). Pak je potřeba
   nová konverzace. Pro tuto konverzaci nabídni okno `add_photos`.
4. Jinak pošli všechny fotky jedním příkazem
   `for f in <soubory>; do curl -sS -F "image=@$f" <upload_url>; echo; done`
   a ke každému souboru si zapiš `asset_id`. Odmítnutou fotku ohlas i s důvodem.
5. Adresu pro nahrání makléři nikdy neukazuj.

**ChatGPT:** přílohy konverzace předej `import_photos` s číslem projektu; VisuGenie si je
stáhne sám. Sandbox ChatGPT na internet nesmí, curl tam nepoužívej.

**Bez spouštění příkazů** (plán Free, nebo když makléř chce): `add_photos` otevře okno,
kam makléř fotky přetáhne. Požádej ho, ať napíše, až bude hotový, a pak volej
`get_photo_options` s číslem projektu. Okno ukazuje tlačítka úprav; co v něm makléř spustí,
uvidíš přes `get_results` s číslem projektu.

## Tři věci ke každé fotce

U každé fotky, o které mluvíš, řekni:

1. **Co to je:** typ a jedna věta z `description`.
2. **Verdikt** slovy VisuGenie (`verdict`). Když říká, že fotka je dobrá tak, jak je, řekni to.
3. **Co jde udělat:** nejdřív `recommended` s důvodem a cenou, pak ostatní skupiny s cenami
   (`other_edits`, `free_edit`, `clips` jako dva druhy: pohyby kamery s navrženým pohybem
   první a efekty, u půdorysu jeho akce). Dlouhou skupinu jen pojmenuj
   a nabídni vypsání.

U víc fotek to dej do jedné tabulky (pořadí, místnost, verdikt, doporučené úpravy, cena),
ať se to dá přečíst na telefonu.

## Výsledky

- `get_results` s čísly úloh z `run_actions`. Když `still_running` není nula, zavolej znovu
  za chvíli. Úprava trvá do minuty, klip minutu až dvě, půdorys několik minut.
- Než výsledek popíšeš nebo posoudíš, podívej se na něj (`look_at_image` s jeho `asset_id`).
- Výsledek stáhni z `download_url` (`curl -sS -L -o <soubor> <download_url>`) a ulož do složky
  nemovitosti (kam, říkají [fotky.md](fotky.md#uložení) a [vystupy.md](vystupy.md)). Bez
  spouštění příkazů dej odkaz pojmenovaný názvem souboru. Odkazy po několika hodinách vyprší.
- `asset_id` výsledku jde znovu do `run_actions`, `free_edit` i do klipů a příspěvků.

## Kdy co stojí kredity

| Placené (ceny vždy z odpovědi konektoru) | Zdarma |
|---|---|
| úpravy fotek, volná úprava, klipy, čtení půdorysu a jeho úpravy, text příspěvku (podle tarifu), AI text webu | nahrání a rozbor fotek, `look_at_image`, změny příspěvku a webu, vykreslení příspěvku na placeném tarifu, zveřejnění webu (zabere jedno místo pro web) |

## Rozpočet kreditů

Placené akce běží z rozpočtu schváleného na nemovitost
([postup](../SKILL.md#rozpočet-kreditů-a-souhlas)). Odhad skládej z balíčků; cenu jednotky
ber vždy z odpovědi konektoru:

| Balíček | Jak spočítat | Odkud cena |
|---|---|---|
| Úprava N fotek | N × doporučené úpravy (průměrně 1–2 na fotku) | `get_photo_options` (`recommended`, ceny akcí) |
| Vizualizace (home staging) | počet místností k zařízení × cena stagingu | `get_photo_options` |
| Půdorys | čtení půdorysu + případně zařízený nebo 3D | `get_photo_options` u náčrtu |
| Video prohlídka X s | počet záběrů (X / délka klipu, výchozí 6 s) × cena klipu; formát na výšku zvlášť; hlas za klip | `get_video_options` |
| Příspěvky | počet příspěvků × cena textu; animovaný navíc klip pozadí | `get_post_options` (`terms`) |
| Web | cena AI textu | `list_property_sites` |

Když fotky ještě nejsou nahrané, odhadni úpravy z ceníku první nahrané fotky a řekni, že
jde o odhad. Po každé dávce zapiš čerpání do `marketing/plan.md` (schváleno, utraceno, zbývá).
