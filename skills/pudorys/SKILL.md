---
name: pudorys
description: Půdorys nemovitosti přes VisuGenie z čehokoli, co makléř má – fotky náčrtu na papíře, skenu, starého výkresu, PDF nebo obrázku plánu. Vyčistí ho do profesionálního výkresu, přečte místnosti a plochy, udělá snímek 2D nebo 3D s volbou, co zobrazit, a zařízený nebo 3D půdorys. Použij vždy, když makléř chce „půdorys“, „nakreslit / překreslit plán“, „plánek bytu“, „dispozici z náčrtu“, „plochy místností“, „3D půdorys“, nebo anglicky floor plan, draw / redraw a plan, floorplan from a sketch or image, room areas, 3D floor plan; i když VisuGenie nezmíní. Nekresli půdorys sám v kódu ani v artefaktu, použij tento postup.
---

# Půdorys

Z náčrtu, skenu nebo výkresu uděláš ve VisuGenie půdorys do inzerátu. Jde o samostatný vstup
do dovednosti [marketingove-materialy](../marketingove-materialy/SKILL.md): stejný konektor,
stejný projekt nemovitosti, stejná pravidla. Půdorys si nikdy nekresli sám (kódem, SVG,
artefaktem): plochy a rozměry by byly vymyšlené.

Než začneš, přečti [pravidla](../../references/pravidla.md), [styl](../../references/styl.md)
a [složku nemovitosti](../../references/slozka.md).

1. **Konektor a předplatné** podle
   [visugenie.md](../marketingove-materialy/references/visugenie.md#je-konektor-připojený):
   bez konektoru proveď makléře připojením, pak vždy `check_subscription`.
2. **Nemovitost a projekt:** urči nemovitost podle kroku
   [Která nemovitost](../../references/slozka.md#která-nemovitost-stejně-ve-všech-dovednostech)
   a najdi nebo založ její projekt ve VisuGenie
   ([projekt = nemovitost](../marketingove-materialy/references/visugenie.md#projekt--nemovitost)).
   Na Google Disku pracuj v [pracovní kopii](../../references/slozka.md#google-disk-pracovní-kopie).
3. **Vstup:** náčrt, sken nebo výkres z přílohy, z `doklady/` nebo `fotky/`. Když žádný není,
   řekni, jak náčrt připravit a vyfotit, a počkej na něj.
4. **Postup** je v [půdorysu](../marketingove-materialy/references/vystupy.md#půdorys):
   nahrát, vyčistit, přečíst místnosti, snímek s nastavením, co zobrazit, případně zařízený
   nebo 3D půdorys. Před každou placenou akcí cena a jasné ano.
5. **Plochy z půdorysu nikdy nepřepisují plochy z dokladů.** Když se liší, ukaž obě.
6. **Ulož** výsledky do `fotky/upravene/` a plochy do `marketing/pudorys.md` podle
   [Uložení](../../references/slozka.md#uložení) (`zaznamenat … --vystup marketing`).

Na konci nabídni, co dál: upravit fotky do inzerátu a další materiály
(`marketingove-materialy`), nebo inzerát s půdorysem (`napsat-inzerat`).
