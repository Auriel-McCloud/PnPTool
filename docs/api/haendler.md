# Shop-System: Laden am Ort, Gesicht an der Person

Kern-Baustein (22.09.2026), seit 04.10.2026 hängt der Shop am `Ort`, seit
10.10.2026 wird er auch nur noch dort angelegt. Code: `backend/app/haendler/`.

## Konzept

**Der Laden ist ein Ort** mit `istShop=true`. Name, Beschreibung, Kulisse,
Spezialisierung, Vertriebsart, Tutorial-Flag und Sortiment (`VERKAUFT`) hängen
am Ort. Anlegen: Ort öffnen → „Zu einem Laden machen“ / Laden verwalten.
Nicht über einen NPC.

**Die Person ist nur das Gesicht.** `istHaendler=true` plus `BETREIBT` zum
Ort — für Kontakt, Messenger und Verhandeln. Mehrere Gesichter pro Laden sind
normal. Ein Laden ohne Gesicht ist gültig. Kein Charakterblatt nötig.

**Tutorial-Shop:** `Ort.istTutorialShop=true`. Erscheint nur im Freebees-Schritt,
nicht in `GET /haendler`. Welcher Laden es ist, wählt die SL in den
Kampagnen-Einstellungen (⚙, Sektion „Tutorial-Shop“) — kein Haken mehr im
Laden-Fenster, kein eigener Burgermenü-Punkt (11.10.2026).

`GET .../sortiment` liefert neben Name und Preis die Steckbrief-Werte
(Seltenheit, Schaden, Rüstung, Chrom, Deck, …), damit der Tutorial-Shop sie
anzeigen kann, ohne den Gegenstand extra zu laden. Die Spielleitung kauft
dort für den Charakter in Erstellung — `kaeuferPersonId` ist dann Pflicht,
auch wenn der Charakter ein NPC ist.

Ältere Abschnitte unten, die `VERKAUFT` noch an der Person beschreiben, sind
der Stand vor dem Umzug. Die laufende API nimmt als `{haendler_id}` die
**Ort-ID**.

**Zwei bestehende Systeme werden mitgenutzt, kein neuer Code nötig:**
- **Standort** (der Laden) — dieselbe `BEFINDET_SICH_AN`-Kante wie bei Party
  (`app/party/repository.py`), diesmal von `Person` statt `Party` zu `Ort`.
- **Kontakt/Messenger** ("Kontakt austauschen") — das bestehende
  `KENNT`-System (`docs/api/kontakte.md`). Ein Händler ist für den Messenger
  einfach ein NPC wie jeder andere.

## Bild

Sowohl Händler-Portrait als auch Laden-Bild nutzen bestehende Infrastruktur,
keine neuen Upload-Routen:
- Händler: `POST /api/campaigns/{id}/personen/{node_id}/bild` (Bildergalerie,
  `Person.bilder`)
- Laden: `POST /api/campaigns/{id}/orte/{node_id}/bild` (`Ort.bilder`)

## Sortiment: explizit + automatisch, gemischt

Marks Vorgabe: *"es gibt einen Globalen Warenkorb aber Händler haben
durchaus individuelle Ware, oder sind vielleicht so speziell das sie nur
spezielle Sachen und keinen Standardwarenkorb haben."*

**Zwei Quellen, zusammengeführt in `GET .../sortiment`:**

1. **Explizit** — eine `VERKAUFT`-Kante vom Händler zu einem bestimmten
   `Gegenstand`, mit eigenem Preis:
   ```cypher
   (:Person {istHaendler:true})-[:VERKAUFT {preis: 1200}]->(:Gegenstand)
   ```
   Preis kann vom Grundpreis abweichen (Auf-/Abschlag: Schwarzmarkt teurer,
   Kontakt-Rabatt günstiger). SL trägt das gezielt über
   `POST .../sortiment` ein.

2. **Automatisch** — globale Vorlagen mit `automatischImShop=true`
   (Feld existiert an `Gegenstand` bereits seit September, siehe
   `items/schemas.py::GegenstandCreate`), gefiltert nach
   `Person.spezialisierung`.

**Spezialisierung löst das Brokkoli-Problem.** Mark: *"bei einem
Gemischtwarenladen sollte es schließlich keine Handfeuerwaffen geben...
wobei das wahrscheinlicher ist als das es bei einem Waffenladen Brokkoli
gibt."* `Person.spezialisierung: list[str]` — leer heißt Gemischtwarenladen
(zeigt alle passenden automatischen Vorlagen), gesetzt (z.B. `["Waffe"]`)
beschränkt den **automatischen** Teil auf diese Gegenstandstypen. Explizit
eingetragene Ware ist davon unabhängig immer sichtbar — ein Waffenladen kann
über die explizite Route trotzdem eine besondere Ration Feldrationen führen,
wenn der SL das so will.

Eine Vorlage, die zufällig sowohl automatisch passend als auch explizit
eingetragen ist, erscheint nur einmal — mit dem expliziten (Sonder-)Preis.

## Bestand: aus bestehenden Feldern abgeleitet, kein neues Konzept

Mark: *"wir haben bei Gegenständen schon definiert ob sie einzigartig sind
oder eine Vorlage, Vorlagen gibt es unendlich, einzigartige Gegenstände gibt
es nur ein Mal."* Genau diese Unterscheidung trägt den Bestand:

| Ware ist... | Verhalten beim Kauf |
|---|---|
| eine **Vorlage** (`istVorlage=true`) | unendlich verfügbar — jeder Kauf erzeugt eine unabhängige Kopie (`items/repository.py::assign_copy`). Bleibt danach weiter im Sortiment. Der Besitz-Reiter kopiert nur auf ausdrückliches `kopie: true`, sonst übergibt er einzigartige Vorlagen selbst. |
| ein **einzigartiges Stück** (kein Besitzer, oder einem NPC) | genau einmal kaufbar. Besitzerloses Regal-Stück bekommt den Käufer als ersten Besitzer (`assign_owner`); ein NPC-Stück wechselt den Besitzer (`transfer_owner`). Alle `VERKAUFT`-Kanten weg, zweiter Kauf `404`. Spielerbesitz lässt sich nicht ins Regal hängen. |

Kein `bestand`-Feld. Ob das Regal kopiert oder das Stück selbst hergibt,
entscheidet `istVorlage`. Das Lore-Häkchen `einzigartig` ist das nicht —
bei neuen Vorlagen steht es standardmäßig an und würde sonst jeden Laden
nach dem ersten Kauf leeren.

## Kauf-Flow

**Bestätigung passiert im Frontend** (Commlink-Popup, Marks Vorgabe für
destruktive/geldwirksame Aktionen — "bist du sicher"). Der Server prüft
Guthaben zusätzlich **serverseitig noch einmal**: ein Popup ist UX, kein
Sicherheitsmechanismus.

```
POST /api/campaigns/{campaign_id}/haendler/{haendler_id}/kaufen
{ "gegenstandId": "...", "kaeuferPersonId": "..." }  // kaeuferPersonId nur von der SL beachtet
```

- **Spieler kaufen nur für sich selbst** — `kaeuferPersonId` im Body wird
  ignoriert, der eigene Charakter aus der Sitzung gilt (dasselbe Muster wie
  beim Messenger: niemand kann sich als fremder Charakter ausgeben).
- **Die SL kann für jeden PC kaufen** — z.B. wenn ein NPC im Spiel spontan
  etwas verkauft/schenkt.
- Guthaben (`Person.kapital`) reicht nicht → `409 Conflict`:
  `"Guthaben reicht nicht — {kapital}¥ verfügbar, {preis}¥ nötig"`
- Rassen-Feature `gratisErsterKaufTyp`: der erste passende Kauf dieser Person
  kostet 0¥ (`rassenFeatureGenutzt` wird gesetzt, der nächste Kauf wieder
  zum normalen Preis). Ein konkreter Typ (z.B. Hexware) trifft nur diesen
  Typ. Der Sentinel `alle Typen` trifft jeden Gegenstand, verbraucht das
  Feature aber genauso nach dem ersten Stück — nicht einen Gratis-Kauf je Typ.
- Erfolgreich → `200` mit dem übergebenen Gegenstand und dem neuen Kapital.

**Schreibroute, die auch Spieler nutzen dürfen** — steht in der Allowlist
`tests/test_zugriffsschutz.py::OHNE_GM_ERLAUBT`, geprüft ist die
Käufer-Identität serverseitig in der Route selbst, nicht über
`require_campaign_gm`.

### Anzahl + Warenkorb (20.11.2026)

- `KaufRequest.anzahl` (1–99, Default 1): mehr als 1 Stück nur bei
  stapelbarer Ware (`istVorlage && !einzigartig`), sonst `400`. Ergebnis ist
  **EIN Stapel** im Inventar (`hatMenge=true`, `menge = anzahl ×
  Packungsgröße der Vorlage`), keine N Einzelstücke; kein automatisches
  Zusammenlegen mit vorhandenen Stapeln. `anzahl=1` verhält sich wie bisher.
  Preis = Stückpreis × anzahl; das Rassen-Feature macht davon **genau ein
  Stück** gratis. Im Tutorial-Shop bleibt es Stück für Stück (`400` bei
  anzahl > 1 — `tutorial-zurueck` erstattet pro Stück).
- Warenkorb: nur Client-Stand (localStorage pro Kampagne + Laden + Käufer,
  `haendler/warenkorb.ts`), bezahlt wird erst an der Kasse:

```
POST /api/campaigns/{campaign_id}/haendler/{haendler_id}/kaufen-warenkorb
{ "positionen": [{ "gegenstandId": "...", "anzahl": 3 }, ...], "kaeuferPersonId": "..." }
```

  Dieselben Käufer-Regeln wie `kaufen`. **Erst wird alles geprüft**, dann
  gekauft (`haendler/kauf.py::posten_pruefen` → `posten_ausfuehren`, den
  Kern teilt sich auch der Einzelkauf): Ware noch im Sortiment (`409` mit
  Warenname), keine Zeile doppelt (`400`), Anzahl-Regeln (`400`),
  Rassen-Feature einmal auf das erste passende Stück, Gesamtsumme gegen
  Kapital (`409`, auch über die Tutorial-Buchung während der Erstellung).
  Scheitert danach eine einzelne Übergabe, wird nur diese Zeile nicht
  berechnet bzw. zurückgebucht und unter `fehlgeschlagen` gemeldet.
  Antwort: `gekauft`, `fehlgeschlagen`, `gegenstaende`, `bestellungen`,
  `bezahlt`, `erstattet`, `kapitalNeu`, `tutorialAusgegeben`. Kein Warenkorb
  im Tutorial-Shop (`400`).
- Digitale Läden: eine Bestellung pro Zeile, `Bestellung.anzahl` (Default 1
  für Altbestand); `POST .../bestellungen/{id}/liefern` übergibt denselben
  Stapel.

### Nur vor Ort (10.12.2026)

Bei Läden mit Vertriebsart `PHYSISCH` antworten `POST .../kaufen`,
`.../kaufen-warenkorb`, `.../pets/kaufen` und `.../alltagswunsch` einem
Spieler mit **409** („Ihr seid gerade nicht bei „X“ — einkaufen geht hier nur
vor Ort.“), wenn seine Party nicht an diesem Laden-Ort steht (oder an einem
Event mit `VERBINDUNG` zum Laden-Ort). SL, `DIGITAL` und Tutorial-Shop sind
frei. `GET /haendler` und `GET /haendler/{id}` liefern dazu `vorOrt`
(`true`/`false`, `null` = ungebunden).

## Endpunkte

Basis: `/api/campaigns/{campaign_id}/haendler`

| Methode | Pfad | Wer | Zweck |
|---|---|---|---|
| GET | `` | alle mit Zugang | Alle Händler dieser Kampagne (Kachel/Kontaktliste) |
| GET | `/{id}` | alle mit Zugang | Ein Händler |
| PUT | `/{id}/standort` | nur SL | Laden-Ort setzen/lösen |
| GET | `/{id}/sortiment` | alle mit Zugang | Was dieser Händler verkauft |
| POST | `/{id}/sortiment` | nur SL | Ware explizit eintragen (optional Sonderpreis) |
| DELETE | `/{id}/sortiment/{gegenstandId}` | nur SL | Explizite Ware wieder entfernen (wirkt nicht auf automatische) |
| PUT | `/{id}/sortiment/{gegenstandId}/rabatt` | nur SL | Sonderangebot setzen (`prozent`, `hinweis`), `prozent=0` nimmt es weg |
| POST | `/{id}/kaufen` | SL + Spieler (eigener Charakter) | Kauf durchführen — bei `vertriebsart=DIGITAL` entsteht eine Bestellung statt sofortiger Übergabe |
| POST | `/{id}/kaufen-warenkorb` | SL + Spieler (eigener Charakter) | Ganzen Warenkorb bezahlen — alles-oder-nichts geprüft, dann gekauft (20.11.2026) |
| GET | `/bestellungen/offen` | nur SL | Alle offenen Online-Bestellungen der Kampagne |
| GET | `/bestellungen/eigene` | alle mit Zugang | Eigene Bestellungen (Spieler-Sicht) |
| POST | `/bestellungen/{id}/liefern` | nur SL | Lieferung freigeben — übergibt die Ware jetzt tatsächlich |

Anlegen/Bearbeiten des Händlers selbst: `POST`/`PATCH .../personen` mit
`istHaendler: true`, `vertriebsart: "PHYSISCH"|"DIGITAL"`,
`shopHintergrundUrl: str` (siehe `docs/api/personen.md`).

**Frontend (24.09.2026):** `haendler/HaendlerBearbeiten.tsx` — SL-Popup
(„Bearbeiten"-Knopf auf der Shop-Seite) für genau diese Sortiment-/
Standort-Endpunkte: Vorlage aus Dropdown hinzufügen (optionaler
Sonderpreis), explizite Ware entfernen, Rabatt setzen/entfernen, Standort
zuweisen. Automatisch gelistete Katalog-Einträge sind absichtlich nicht
entfernbar/rabattierbar (keine eigene Kante, siehe oben) — nur explizite
Ware zeigt die Knöpfe.

## Vertriebsart, Sonderangebote, Online-Bestellungen (24.09.2026)

Marks Konzept: Shop-Optik/-Mechanik hängt komplett an
`Person.vertriebsart`:

- **PHYSISCH** (Standard): "Fancy"-Optik im Frontend (Hintergrundbild,
  Händlerporträt), Verhandeln möglich (siehe unten), Ware sofort im
  Inventar des Käufers.
- **DIGITAL**: schlichte Online-Shop-Optik, **kein Verhandeln**, Kauf
  zieht das Kapital sofort ab, legt aber nur eine `Bestellung` an — die
  Ware wird erst übergeben, wenn die SL `POST .../bestellungen/{id}/liefern`
  aufruft. Kein fester Liefertermin, bewusst nur ein Knopf ("jetzt
  liefern", Marks Vorgabe: SL entscheidet spontan, wann es ankommt).

**Sonderangebote** sitzen auf der `VERKAUFT`-Kante (`rabattProzent: int`,
`rabattHinweis: str`) — nur bei explizit eingetragener Ware möglich, nicht
bei automatischen Katalog-Einträgen (die haben keine eigene Kante). Der
tatsächliche Kaufpreis wird serverseitig aus `preis` und `rabattProzent`
berechnet (`repository.py::effektiver_preis`); der Client bekommt beide
Werte, um den Grundpreis durchgestrichen neben dem Angebotspreis zu zeigen.

**Bestellung** (`Bestellung`-Knoten, nicht an `Gegenstand`/`Person`
gebunden außer über Felder) trägt Status `OFFEN`→`GELIEFERT`. Bei einer
Vorlage bleibt das Sortiment beim Bestellen unverändert (unendlich
verfügbar); bei einem Unikat verschwindet die Ware sofort aus dem
Sortiment (ist ja verkauft), nur die physische Übergabe wartet auf die
Lieferung. Eine zweite Lieferung auf dieselbe Bestellung liefert `409`.

`shopHintergrundUrl` ist ein einfaches String-Feld an `Person` — kein
eigener Upload-Endpunkt, wird wie andere Bild-URLs gesetzt.

## Verifiziert (22.09.2026)

Backend end-to-end gegen echte Neo4j-DB durchgespielt (nicht nur
Unit-Tests): Spezialisierungs-Filter (Waffe erscheint im Waffenladen,
Brokkoli nicht), Kauf einer Vorlage (Kapital korrekt abgezogen, Vorlage
bleibt im Sortiment, unabhängige Kopie landet im Inventar des Käufers), Kauf
eines Unikats zu explizitem Sonderpreis (verschwindet danach aus dem
Sortiment, zweiter Kaufversuch korrekt `404`), Standort-Zuweisung, `409` bei
zu wenig Guthaben mit der erwarteten Meldung. `pytest` komplett grün.

## Verifiziert (24.09.2026 — Vertriebsart/Rabatt/Bestellungen/Verhandeln)

Echtes E2E-Skript gegen laufendes Backend (eigener Testserver) + echte
Neo4j: Rabatt setzen/entfernen inkl. korrekter Preisberechnung, digitaler
Kauf (Kapital sofort weg, Ware NICHT im Inventar vor Lieferung, danach
schon), doppelte Lieferung korrekt mit `409` abgelehnt, Verhandeln
`SHOP_KAUF` von Angebot bis angenommenem Kauf komplett durchgespielt. Alle
Schritte grün, Testdaten danach entfernt. **Frontend** (`frontend/src/haendler/`)
nur `tsc -b` geprüft, kein Browser-Klicktest (siehe CLAUDE.md "Offen").

## Noch offen

- **Frontend** — KI-Sortiment-Vorschlag-Popup. Kauf-Flow, Bestellungen-
  Ansicht, KI-Alltagsgegenstand-Erzeugung und SL-Sortiment-Editor
  (Ware hinzufügen/entfernen, Rabatt, Standort) sind seit 24.09.2026 im
  Frontend angebunden (nur `tsc -b`, kein Browser-Klicktest).
- **Spam/Werbung** — Händler schickt Nur-Lesen-Nachrichten, Frequenz
  skaliert mit I.C.E., Popups an zufälliger Screen-Position, SL kann eine
  "Spam-Welle" auslösen, Kampagnen-Option zum Ein/Ausschalten.
- **Scammer-Storylines** — manche Spam-NPCs sind SL-Story-Hooks.
- Hängt mit dran: Rüstungs-Reparatur-Händlerpreis
  (`docs/api/ruestung.md`), Fahrzeug/Drohnen-Preisfrage
  (`docs/wiki/concepts/drohnen-fahrzeuge.md`) könnten über denselben
  Sortiments-Mechanismus laufen, sobald das Frontend steht.

## Verhandeln (Spezifikation 23.09.2026, Backend gebaut 24.09.2026)

Marks Wunsch: wenn ein Spieler beim Händler (oder bei der Rüstungsreparatur,
siehe `docs/api/ruestung.md`) Geld ausgeben soll, will er die Möglichkeit
haben zu verhandeln, statt den Preis stumm zu akzeptieren. **Gilt überall,
wo ein Spieler im Spiel Geld für etwas ausgibt** — außer Charaktererstellung
(Startausrüstung) und DIGITAL/online gekaufter Ware (kein Verhandeln, so
entschieden und gebaut 24.09.2026). Shop-Frontend und Reparatur-Frontend
sind gebaut; Browser-Klicktest offen.

**Auslöser:** ein "Verhandeln"-Knopf direkt bei jedem einzelnen Posten (pro
Gegenstand im Sortiment, bzw. pro Reparaturposten) — kein pauschaler Knopf
für den ganzen Warenkorb. Klick sendet eine Verhandlungsanfrage an die SL.

**Kein Würfelwurf.** Es existiert aktuell kein generisches Proben-System im
Tool (keine Attribut+Fertigkeit-gegen-Schwierigkeit-Mechanik). Verhandeln
läuft rein am Tisch/Rollenspiel ab — der Spieler klickt, die SL entscheidet
nach Bauchgefühl. Keine Würfel-Anbindung vorgesehen.

**SL-Popup zeigt:**
- Was der Spieler kaufen/reparieren will (Name, Menge) + aktueller Preis
- Händler-Persönlichkeit — das **bestehende `notizen`-Feld** der `Person`
  (SL-only, existiert schon, siehe `docs/api/personen.md`), einfach mit
  angezeigt. Kein neues strukturiertes Feld.
- **Neues Feld** `Person.moeglicheSidequests: str` (SL-only, nur bei
  `istHaendler=true` relevant) — freier Text, reine Gedächtnisstütze für die
  SL ("könnte contra Ware auch etwas brauchen/wollen"). Bewusst **kein**
  Quest-Datenmodell (Status/Belohnung/Verknüpfung) — das ist ein eigenes,
  größeres Thema und wird hier nur vorgemerkt, nicht gebaut.
- Rabatt-Schnellauswahl 5% / 10% / 15% + Freitextfeld für einen individuellen
  Preis
- SL bestätigt (oder lehnt ab/ignoriert → Normalpreis bleibt)

**Gültigkeit:** der gewährte Preis gilt **nur für diesen einen Kauf gerade**,
nicht dauerhaft. Kein Sonderpreis-Gedächtnis pro Spieler/Händler — beim
nächsten Besuch wieder Normalpreis, es sei denn die SL trägt separat über
die bestehende explizite `VERKAUFT {preis}`-Route einen dauerhaften
Sonderpreis ein (das ist bereits vorhanden, unabhängig von diesem Feature).

**Technischer Kanal (korrigiert 23.09.2026 — Spieler→SL-Live-Push existiert
bereits, keine neue Architektur nötig):** `docs/api/mitteilungen.md` selbst
ist zwar `POST` = "Nur SL", aber `docs/api/kontakte.md` zeigt den
Rückkanal: `POST .../kontakte/{kontakt_id}/chat` dürfen **Spieler und SL**
aufrufen; schreibt ein Spieler, erzeugt das intern automatisch eine
`NACHRICHT`-Mitteilung mit `empfaengerIds = []` (= an SL), die genauso per
WebSocket gepusht wird wie eine SL-Mitteilung. Umgekehrt kann die SL gezielt
an einen einzelnen Spieler pushen (`anAlle:false, empfaengerIds:[spielerId]`).
Verhandeln braucht also **keinen neuen Mechanismus**, sondern eine neue
Mitteilungsart nach demselben Muster wie `NACHRICHT`: statt Freitext trägt
sie strukturierte Nutzlast (Gegenstand/Posten, aktueller Preis). Spieler-Klick
auf "Verhandeln" erzeugt diese Mitteilung Richtung SL (wie beim Chat, nicht
über die "Nur SL"-Route), SL bekommt ein Popup statt Chattext, antwortet mit
Rabatt-Wahl → das erzeugt eine gezielte Mitteilung zurück an genau diesen
Spieler, die den Preis im offenen Verhandeln-Popup aktualisiert. Kein
`chatOffen`-Kontakt mit dem Händler nötig — das ist ein eigener
Mitteilungstyp, kein Wiederverwenden der Chat-UI.

**Bewusst zurückgestellt:** ein echtes Quest/Auftrag-System für
"Ware gratis/50% off gegen erledigte Sidequest" — dafür braucht es eigene
Konzepte (Status, Belohnung, Verknüpfung zum Händler), die noch nicht
spezifiziert sind. `moeglicheSidequests` oben ist nur die Notiz-Vorstufe.

**Online-Käufe / DIGITAL (gebaut 24.09.2026):** kein Verhandeln, Kauf legt
eine Bestellung an, Kapital geht sofort ab, Ware erst nach SL-Liefer-Freigabe.

## KI-Sortiment-Vorschlag (23.09.2026)

Neues Modul `backend/app/haendler/ki_vorschlag.py`, baut auf dem
KI-Gegenstandsgenerator der Ideenschmiede auf (`docs/api/ki.md`,
`GEGENSTAND_TYPEN` aus `items/schemas.py`). Schlägt passende Sortiment-Waren
für einen bestimmten Händler vor, basierend auf Name/Beschreibung/
Spezialisierung.

**Bevorzugt Wiederverwendung:** die KI bekommt eine Liste aller bereits
freigegebenen (`istEntwurf=false`) Gegenstands-Vorlagen der Kampagne, die
noch NICHT im Sortiment dieses Händlers stehen, und soll zuerst daraus
wählen (Namensabgleich über die echte ID, nicht per KI-Text — dieselbe
Regel wie bei der Auto-Verknüpfung, Tippfehler dürfen keine falsche
Zuordnung erzeugen). Nur bei einer echten Lücke erfindet sie etwas Neues.

**Zweistufig, wie `auto_verknuepfung.py`:**

| Methode | Pfad | Wer | Zweck |
|---|---|---|---|
| GET | `/{haendler_id}/ki-vorschlaege?anzahl=5` | nur SL | Vorschauliste, nichts wird gespeichert |
| POST | `/{haendler_id}/ki-vorschlaege/anwenden` | nur SL | Übernimmt EINEN bestätigten Vorschlag |

Eine neu erfundene Ware landet beim Anwenden zuerst als
Ideenschmiede-Entwurf (`istEntwurf=true`), bevor sie ins Sortiment kommt —
kein Autocommit. Bewusst pro Vorschlag einzeln anzuwenden, kein
Sammel-Übernehmen (SL prüft jede neue Ware). `GET .../ki-vorschlaege` steht
in `NUR_SPIELLEITUNG_LESBAR` (`tests/test_zugriffsschutz.py`) — Vorschläge
sind SL-Entscheidungsgrundlage, kein Spieler-Angebot.

Backend end-to-end gegen echte Neo4j-DB verifiziert (Wiederverwendung UND
Neuerfindung beide getestet, Testdaten danach entfernt). **Frontend noch
offen** — SL-Popup mit Vorschlagsliste + Einzeln-Übernehmen-Knöpfen.

## KI-Alltagsgegenstand-Erzeugung (24.09.2026)

Marks Konzept: ein Spieler fragt einen Verkäufer im Shop nach etwas, das
nicht im Sortiment steht ("Hast du Panzerklebeband?"). Die KI schätzt
Realpreis + Typ und erzeugt einen fertigen Gegenstand — **anders als
`ki_vorschlag.py` (SL fragt aktiv nach Sortiment-Ideen) ist dieser Weg
spielergetrieben und braucht sofortige SL-Freigabe, bevor irgendetwas
entsteht.** Neues Modul `backend/app/haendler/alltagswunsch.py`, nutzt
denselben KI-Client (`app/ki/gemini.py`/`mistral.py`) wie `ki_vorschlag.py`.

**Harter Ausschluss von Waffen/Rüstung — Sicherheits-/Balance-Vorgabe, kein
Stilwunsch.** Zwei unabhängige Sperren, nicht nur ein Prompt-Hinweis:
1. Die KI bekommt nur eine Whitelist erlaubter `GEGENSTAND_TYPEN`
   (Verbrauchsgegenstand, Werkzeug, Behälter, Sonstiges — nie Waffe/Rüstung)
   und MUSS einen dieser Typen zurückgeben.
2. Zusätzlich schätzt die KI selbst ein, ob die Anfrage überhaupt eine
   Waffe/Rüstung/Kampfausrüstung meint (`istVerboten: bool` im selben
   KI-Aufruf) — ein Spieler, der "eine Panzerung fürs Handy" verlangt, soll
   nicht durch eine zu enge Typ-Liste durchrutschen, nur weil die KI dann
   hilfsweise "Sonstiges" wählt. Beide Signale zusammen ergeben
   `AUTO_ABGELEHNT`, ohne dass die SL überhaupt gefragt wird.

**Ablauf:**
```
POST /{haendler_id}/alltagswunsch { "text": "Hast du Panzerklebeband?" }
```
- KI antwortet sofort mit Name/Beschreibung/Preis/Typ (oder lehnt automatisch
  ab, siehe oben) — der Spieler muss nicht warten, kann weiterspielen.
- Ist der Vorschlag zulässig (`status=OFFEN`), geht er **sofort als Popup an
  die SL** über denselben Live-Kanal wie Verhandlungen (`_typ:
  "alltagswunsch"` im Mitteilungs-Umschlag, siehe `verhandlung/routes.py`
  als Vorbild). Die SL kann Name/Beschreibung/Preis vor der Freigabe
  überschreiben, oder mit optionalem Grund ablehnen.
- Bei Annahme entsteht der Gegenstand sofort (als Vorlage,
  `istEntwurf=false` — kein Ideenschmiede-Umweg nötig, das ist ein
  einzelner Alltagsgegenstand, keine Sortiment-Strategie) und landet direkt
  im Sortiment des fragenden Händlers zum vereinbarten Preis. Der normale
  Kauf-Flow (`POST .../kaufen`) greift danach unverändert.
- Der Spieler bekommt die Entscheidung als eigenes Ergebnis-Popup, sobald
  die SL fertig ist — kein Polling, kein Chat-Text.

| Methode | Pfad | Wer | Zweck |
|---|---|---|---|
| POST | `/{haendler_id}/alltagswunsch` | Spieler (eigener Charakter) | Wunsch stellen, KI antwortet sofort |
| GET | `/alltagswuensche/offen` | nur SL | Aufhol-Liste offener Freigaben |
| GET | `/alltagswuensche/eigene` | Spieler | Eigene Wünsche, alle Status |
| POST | `/alltagswuensche/{id}/antwort` | nur SL | Annehmen (mit optionaler Überschreibung) oder ablehnen |

**Verifiziert (24.09.2026):** echtes E2E-Skript gegen laufendes Backend +
echte Neo4j + echten KI-Provider: harmloser Wunsch (Panzerklebeband) korrekt
mit Preis/Typ vorgeschlagen, SL-Freigabe erzeugt Gegenstand im Sortiment,
danach normal käuflich; eindeutige Waffenanfrage ("Pistole oder
Kampfmesser") korrekt `AUTO_ABGELEHNT`, taucht nicht in der SL-Liste auf,
kein Gegenstand entsteht. **Frontend fertig, nur `tsc -b` geprüft, kein
Browser-Klicktest** (SL-Popup `AlltagswunschFreigabePopup.tsx`,
Spieler-Eingabe direkt in `ShopSeite.tsx`, Ergebnis-Popup
`AlltagswunschErgebnisPopup.tsx`).
