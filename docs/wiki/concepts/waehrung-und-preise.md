---
title: Währung und Preise
created: 2026-09-18
updated: 2026-12-10
type: konzept
tags: [wirtschaft, versionsgeschichte, offen]
sources: [../../reference/Neotopia_Gegenstaende.md, ../../regeln-neotopia.md, ../../../CLAUDE.md]
status: aktuell
---

# Währung und Preise

## Definition

**Enyu (¥, Mehrzahl Enyus)** ist die Weltwährung, **1¥ = 1€** — vereinfacht reale Preise
recherchierbar zu machen. Preise für nicht gelistete Gegenstände: recherchieren
oder die Spielleitung fragen.

Vollständige Excel-Preistabellen (Rüstung, Waffen, Technik, Commlinks,
Cyberdecks, Riggerkonsolen, Drogen, SL-Ideen-Gadgets) stehen unverändert in
[[../../reference/Neotopia_Gegenstaende.md]] — diese Seite verlinkt nur, dupliziert
nicht.

## Bereiche, in denen sich Preise vom Excel entfernt haben

- **Cyberware/Bioware:** Rundungsregel ergänzt, siehe [[cyberware-bioware]]
- **Rüstung:** komplett neues Kästchen+Durchlass-System ersetzt den reinen
  Kaufpreis-Kontext, siehe [[ruestung-kaestchen-durchlass]]
- **Erfahrung/Steigern:** komplett neu erfunden, nicht im Excel, siehe
  [[erfahrung-und-steigern]]

## Offene Preisfrage

Fahrzeug/Drohnen-Preisstaffel wirkt für kleine Fahrzeuge zu teuer — siehe
[[drohnen-fahrzeuge]] für Details. **Status: offen.**

## Shop-System: Kern gebaut (22.09.2026)

`CLAUDE.md` Punkt 1: Händler-NPCs mit Sortiment (explizit eingetragene Ware
+ automatischer Bestand nach Spezialisierung gefiltert), Kauf mit
serverseitiger Guthabenprüfung. **Status: Backend fertig und end-to-end
verifiziert, Spieler-Frontend gebaut (24.09.2026).** Details: `docs/api/haendler.md`.

Bestand nutzt die bestehende `einzigartig`/`istVorlage`-Unterscheidung
(kein neues Konzept): Vorlagen unendlich kaufbar, einzigartige Stücke
verschwinden nach dem Kauf aus dem Sortiment.

Noch offen: Spam/Werbe-Mechanik (Frequenz skaliert mit I.C.E.),
Scammer-Storylines, SL-Editor für Sortiment/Rabatt, KI-Sortiment-Vorschlag-Popup,
Fahrzeug-Preisdiskussion. **Die
Rüstungsreparatur-Kosten sind seit 23.09.2026 geklärt** (eigene, vom
Shop-System unabhängige Preisformel — quadratisch/progressiv mit hartem
75%-Deckel bei Totalschaden, siehe `docs/api/ruestung.md` "Reparatur beim
Händler" und `ruestung-kaestchen-durchlass.md` Punkt 9) und brauchten das
Shop-System letztlich gar nicht.

**KI-Sortiment-Vorschlag (23.09.2026):** neues Modul
`backend/app/haendler/ki_vorschlag.py` — die KI schlägt passende Waren für
einen bestimmten Händler vor (bevorzugt bestehende Vorlagen, erfindet nur
bei echter Lücke etwas Neues), SL bestätigt jeden Vorschlag einzeln.
Backend end-to-end verifiziert, Frontend-Popup noch offen. Details:
`docs/api/haendler.md`.

**Shop-Frontend Phase 1+2 (24.09.2026):** Backend um Vertriebsart
(`PHYSISCH`/`DIGITAL`), Sonderangebote (`rabattProzent`) und Online-
Bestellungen erweitert — ein digitaler Kauf zieht das Kapital sofort ab,
übergibt die Ware aber erst, wenn die SL manuell "liefert" (kein fester
Termin, nur ein Freigabe-Knopf). Verhandeln (bisher nur bei
Rüstungsreparatur) um `SHOP_KAUF` erweitert, ohne den Mechanismus selbst
anzufassen — komplett generisch vorbereitet gewesen. Frontend erster Wurf:
eigener Burgermenü-Punkt "Shop" (SL + Spieler), Kachelraster aller Händler,
je eine "Fancy"-Seite für physische Shops (Hintergrundbild + Händlerporträt
+ Verhandeln-Knopf) und eine schlichte Seite für digitale
(kein Verhandeln), Seltenheitsrahmen als CSS-Effekt (grau/blau/silbern-
glitzernd/orange-gezackt/violett-wabernd, Marks exaktes Farbschema).
**Status: Backend end-to-end verifiziert, Frontend nur `tsc -b` geprüft,
CSS-Rarity-Effekte optisch ungegengeprüft (Browser-Tool erreicht kein
localhost).** KI-Alltagsgegenstand-Erzeugung ist gebaut (siehe unten).
Noch offen: SL-Editor fürs Sortiment, KI-Sortiment-Vorschlag-Popup. Details: `docs/api/haendler.md`, `CLAUDE.md` "Zuletzt gebaut".

**KI-Alltagsgegenstand-Erzeugung (24.09.2026):** neues Modul
`backend/app/haendler/alltagswunsch.py` — Spieler fragt einen Verkäufer im
Shop nach etwas, das nicht im Sortiment steht (z.B. Panzerklebeband), die
KI schätzt sofort Preis + Typ, geht als Popup an die SL zur Freigabe. Harter
Ausschluss von Waffen/Rüstung über zwei unabhängige Sperren (Typ-Whitelist +
KI-Selbsteinschätzung). Backend und Frontend fertig, E2E-verifiziert. Siehe
`docs/api/haendler.md`.

[ÜBERHOLT 21.11.2026: Mark hat die Spieler-Leiste „Etwas Bestimmtes gesucht?“
aus `ShopSeite.tsx` entfernt — Spieler können im Shop keinen Alltagswunsch
mehr stellen. Backend-Route, API-Client und SL-Freigabe-Popups bleiben
(offene Wünsche entscheidbar, Leiste wieder einsetzbar).]

## Geld-Weitergabe und Credstick

Credstick **gebaut (05.11.2026)**, Tresor-Modell entschieden — Details:
[[../entities/gegenstand-transfer]]. Geld-Weitergabe (Party/gleicher Ort)
und NPC→Spieler-Belohnung weiterhin nicht gebaut, notiert in
`ideen für später.txt`.

## Shop-Preis folgt dem Gegenstand (05.11.2026, nachgezogen 06.11.)

Explizite `VERKAUFT`-Ware trägt keinen eigenen Preis mehr, solange die SL
keinen Sonderpreis eingibt. `sortiment()` liest `coalesce(r.preis, g.preis)`.
Ändert sich der Grundpreis am Gegenstand, zieht der Shop nach — Tutorial-Shop
und Sortiment-Editor laden still nach, API-GETs sind `no-store`.

KI-Anlegen, Unikat-Anlegen und Alltagswunsch dürfen den KI-/Stückpreis
nicht nochmal auf die Kante kopieren: das wäre wieder ein Snapshot.
Sonderpreis nur über das Preis-Feld in „Ware wählen“.

## Laden vor Ort nur mit der Party am Ort (10.12.2026)

Mark: „aus irgendeinem Grund können die Spieler bei einem Händler permanent
einkaufen, auch wenn die nicht mehr bei ihm sind — das sollte nicht möglich
sein!“ Bis dahin reichte die Sichtbarkeit des Ladens für jeden Kauf.

Jetzt gilt für Läden mit Vertriebsart PHYSISCH: Ein Spieler kauft nur, wenn
seine Party gerade dort steht (Aufenthaltsort im Party-Menü). PCs haben keinen
eigenen Standort, deshalb zählt die Party. Ohne Party oder ohne
Aufenthaltsort: nur schauen. Gilt für Einzelkauf, Warenkorb, Tierladen und
Alltagswunsch.

- **Ausnahmen:** Die SL kauft weiter für jeden, Online-Läden gehen von
  überall, der Tutorial-Shop bleibt Teil der Charaktererstellung.
- **Annahme Neko:** Steht die Party an einer Szene (Event), zählt der Laden
  als „vor Ort“, wenn die Szene über das Beziehungen-Menü mit dem Laden-Ort
  verbunden ist. Eine Verbindung zwischen zwei Orten zählt nicht.
- **Oberfläche:** Im Laden steht dann „Ihr seid gerade nicht hier. Schauen
  geht, einkaufen nur vor Ort.“; Kasse, Verhandeln und Pets fallen weg. In
  der Übersicht steht beim richtigen Laden „Vor Ort · ihr seid hier“.

Code: `haendler/repository.py::laden_vor_ort`, `haendler/kauf.py::vor_ort`.

## Idee: Online-Bestellung an Versteck oder Ort liefern (10.12.2026, offen)

Mark: „wenn man online Einkäufe macht, könnten die Einkäufe zu dem Versteck
des Spielers geliefert werden, oder einem anderen Ort … so dass er sie von
dort holen muss.“

Was es schon gibt: Online-Läden legen eine Bestellung an, die SL liefert per
„Jetzt liefern“ — heute direkt ins Inventar. Gegenstände können an einem Ort
liegen (Ablage GELAGERT), Orte können Versteck einer Person sein
(`versteckVonPersonIds`), und „Aufheben“ prüft, ob man den Ort erreicht.

Offene Achsen:

- **Wohin:** nur ins eigene Versteck, oder auch an einen anderen Ort, den der
  Spieler kennt?
- **Wer wählt den Ort:** der Spieler beim Bestellen, oder die SL beim Liefern?
- **Abholen aus dem Versteck:** Heute erreicht man das eigene Versteck immer,
  auch von unterwegs. Soll das so bleiben, oder muss die Party dort sein?
- **Eigene abgelegte Sachen:** Heute holt man eigene Sachen von überall per
  Ablage zurück in den Rucksack, ohne den Ort zu prüfen. Ohne Änderung wäre
  „hinliefern und abholen“ wirkungslos.
- **Direkt ins Inventar:** bleibt das als Möglichkeit, oder liefert online
  immer an einen Ort?

## Siehe auch

- [[../../reference/Neotopia_Gegenstaende.md]] — alle Preistabellen im Volltext
- [[../entities/gegenstand-transfer]] — Credstick gebaut (05.11.2026), Geld-Weitergabe geplant
- [[cyberware-bioware]] — Preis→Willenskraftverlust
- [[ruestung-kaestchen-durchlass]] — Reparaturkosten geklärt (23.09.2026, Punkt 9)

## Umbenennung NuYen → Enyu (24.11.2026)

Mark: „Nuyen“ ist eine Shadowrun-Wortschöpfung und soll weg (IP, siehe
[[../entities/konten-login-und-abo]]). Zurück zum japanischen Wort, das „Yen“
eigentlich ist: *En* (円), daraus **Enyu**, Mehrzahl **Enyus**. Das Symbol ¥ bleibt.

Umgestellt sind die sichtbaren Texte (Kampagnen-Einstellung „Enyus pro Punkt“,
Bereichs-Beschreibung Fahrzeuge & Drohnen, Hinweis im Reparatur-Fenster), die
KI-Prompts für Shop-Sortiment und Alltagsgegenstand und `docs/regeln-neotopia.md`.

**Annahmen Neko:** Einzahl „Enyu“, Mehrzahl „Enyus“. Interne Kennungen
(`nuyenProXp`, `nuyen_kosten`) und Code-Kommentare bleiben vorerst. `nuyenProXp`
ist ein gespeicherter Einstellungs-Schlüssel und wird erst mit Migration beim
Aufräumen für eine Open-Source-Veröffentlichung umbenannt. Bestehende Texte in
den Kampagnendaten wurden nicht umgeschrieben. Excel-Transkript und
Entwicklungshistorie bleiben als Quellenstand.
