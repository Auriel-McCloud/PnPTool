# PnPTool — Projektgedächtnis für Claude

Diese Datei wird von Claude Code automatisch geladen. Sie ist die Quelle der Wahrheit für den Projektstand — bei jeder größeren Änderung aktualisieren. **Bleibt bewusst schlank:** Details wandern nach `docs/api/` bzw. ins Wiki, nicht hier hinein.

## Battlemap: Kartennebel — unerkundet dunkel, erkundet gedimmt, Sicht hell (14.12.2026)

Mark: „fog of war zu fog machen“. Bei `fogOfWar` an bekommt jeder Spieler über `nebel: {sicht, erkundet}` (Hex-Schlüssel `"q,r"`) im Kampf-REST (`/kampf/karte`) und im WS-`tokens`-Rundruf seinen Kartennebel; `BattlemapPopup` legt ihn als `.bm-nebel` (zwei Pfade, weichgezeichnet, Farbe aus `--flaeche`) direkt über das Kartenbild, unter Zeichnung/Raster/Wände/Tokens. Sicht = `battlemap/sicht.py::sicht_felder` (Kegel bzw. Rundumsicht wie bei Tokens, Wände blockieren mit Saum `WAND_SAUM` = erste Feldreihe hinter einer Wand bleibt sichtbar). Erkundet liegt je Spieler-Charakter als JSON `Battlemap.erkundet` (nicht in `FIELDS`), über Kämpfe hinweg; `kampf/routes.py::_nebel` schreibt es bei jedem Kartenzug fort (Augen = eigener Charakter + eigene Drohnen/Beschwörungen, NPCs nicht). SL sieht klar und hat „Nebel zurücksetzen“ (`DELETE /battlemaps/{id}/erkundet`, mit Bestätigung). Ohne Kartenbild kein Nebel. Wiki: `docs/wiki/entities/battlemap.md`.

## Laden vor Ort: Spieler kaufen nur, solange ihre Party dort steht (10.12.2026)

Mark: „Spieler können bei einem Händler permanent einkaufen, auch wenn sie nicht mehr bei ihm sind.“ Ursache: jeder Kaufweg prüfte nur die Sichtbarkeit des Ladens (`shop_fuer_viewer_sichtbar`), nie den Standort. Jetzt `haendler/repository.py::laden_vor_ort` (Aufenthaltsort der eigenen Party = Laden-Ort, ODER Party steht an einem Event mit `VERBINDUNG` zum Laden-Ort — Annahme Neko, gleiches Signal wie `kampf_kandidaten`; Ort↔Ort-Verbindung zählt nicht) und `kauf.py::vor_ort`/`vor_ort_pruefen` (409 „… einkaufen geht hier nur vor Ort“). Aufgerufen in `kaufen`, `kaufen-warenkorb`, `pets/kaufen`, `alltagswunsch`. Frei bleiben SL (kauft für jeden), Online-Läden (`DIGITAL`) und der Tutorial-Shop. `HaendlerEintrag.vorOrt` (None = ungebunden) kommt aus `GET /haendler` und `GET /haendler/{id}`; `ShopSeite` zeigt bei `false` „Ihr seid gerade nicht hier. Schauen geht, einkaufen nur vor Ort.“ und blendet Kasse, Verhandeln und Tierladen aus, die Übersicht markiert „Vor Ort · ihr seid hier“. Live stand die Party beim Fix an einer Szene (Event) — die SL setzt den Aufenthaltsort der Party auf den Laden (oder verbindet die Szene mit dem Laden), sonst kauft dort niemand. Tests `tests/test_shop_vor_ort.py`, `test_shop_warenkorb_anzahl.py` stellt die Käuferin jetzt in den Laden. Idee Lieferung an Versteck/Ort: offen, Wiki [[waehrung-und-preise]].

## GridMonster: Menschen/Monster scrollen nicht mehr, sondern blättern (10.12.2026)

Mark: „auch im GridMonster-Tool nur in Popups scrollen“ (Leitprinzip `docs/ui-konzept.md`). `gm-menschen`/`gm-monster` stehen jetzt in der `statisch`-Liste in `App.tsx`. `GridFiguren` misst die Kachelfläche mit `useProSeite(rasterRef, GM_KACHEL)` aus und blättert den Rest (`.gm-blaettern`, Filterwechsel → Seite 1). `useProSeite` nimmt dafür optional eigene Kachelmaße, ohne Angabe bleibt die Gegenstände-Kachel. `GM_KACHEL` (190 × 66, Abstand 12) muss zu `.gm-kacheln` in `gridmonster.css` passen. Das Blatt bleibt im Fenster und darf dort scrollen. Harness mit 40 Monstern (gemocktes fetch): Handy 412×915 → 10 je Seite, 4 Seiten; Tablet 768×1024 → 33, 2 Seiten; Querformat 1280×800 → alle 40 auf einer. In allen drei Fällen `scrollHeight` = Bildschirmhöhe. Kein Test mit echter Kampagne, weil der lokale Test-Login nicht funktioniert hat.

## GridMonster-Fundstücke: echte Gegenstände als Störfaktor statt Leuchtlinien (26.11.2026)

Mark: „nicht blau — Störfaktoren im Bild, wie ein Wald, wo plötzlich ein Fernseher steht“. `GridDinge.tsx` neu: 11 Dinge (+ Kassettenrekorder, Ampel, Handheld) als flache Illustration mit Materialfarben (`--gm-ding-*` in `theme/gridmonster.css`, Klassen `f-*`/`l-*` in `gridmonster/gridmonster.css`), dunkle Kontur, eigene viewBox + `hoehe` je Ding. `GridBoden`: `.gm-fund` (Punkt auf der Ebene, preserve-3d, fährt beim Wechsel mit) enthält flachen Bodenschatten + aufrechtes `.gm-ding`; Ausblenden an den Kindern, weil opacity am preserve-3d-Element das Bild flach drückt. [ÜBERHOLT: „leuchtende Linienzeichnungen“ aus dem Eintrag darunter.]

## GridMonster: zufällige Fundstücke auf dem Gitter + Figuren-Sichtbarkeit gefixt (26.11.2026)

`gridmonster/GridDinge.tsx`: 8 eigene SVG-Linienzeichnungen (Elektronik, Mark: „wie in der Digiwelt, zufällig, nicht immer im Menü X“). `GridBoden.tsx` umgebaut: `.gm-boden` ist die gekippte Ebene mit `preserve-3d` (keine Maske dort, sonst flach), Gitter als Kind `.gm-gitter` mit Maske + Fahrt-Animation, Dinge stehen per `rotateX(-74deg)` aufrecht in Ebenen-Koordinaten (Zellmitte = `50% + spalte*64px`, Reihen 1–2). Erscheinen 30 % nach Ankunft bzw. alle 45–120 s zu 50 %, max. 2, fahren bei `gm-ding-weg` (= `gm-anfahren`) mit davon. **Fix:** `gridmonster/repository.py::anlegen` setzt jetzt `sichtbarkeit`/`sichtbarFuer`/`notizenSichtbarkeit`/`notizenSichtbarFuer`/`erstelltAm` — ohne sie lehnte `/personen` (z. B. aus „Orte“) die GridMonster-Figuren mit 6 validation errors ab; Migration `015_gridmonster_figuren_sichtbarkeit.cypher` zieht Altbestand nach.

## GridMonster: neue Ansicht kommt synchron zum 3D-Boden an (26.11.2026)

Mark: das Einparken von oben „hüpfte“ und lief nicht mit dem Boden. Jetzt `cl-ankommen`: `translateZ(-1475px)` → 0 unter `perspective: 300px` mit Fluchtpunkt auf Horizonthöhe (wie der Boden), 1,2 s easeOutQuad; Boden in zwei Animationen `gm-anfahren` (0,34 s easeInQuad, mit `cl-wegfahren`) + `gm-ausrollen` (1,2 s easeOutQuad, Strecke 24 Zellen ≈ 1475px Tiefe). Gleiche Dauer und Kurve = beide stehen im selben Moment. `REIN_MS` 1200 in `CommlinkShell.tsx`; Werte in commlink.css/gridmonster.css hängen zusammen (Kommentar dort). [ÜBERHOLT: „parkt von oben mit Nachfedern“ aus dem Eintrag darunter.]

## GridMonster: Menüwechsel fährt weg und parkt ein statt Ladebalken (26.11.2026)

`CommlinkShell` hat Prop `wechsel` (`"balken"` = NeotopiA wie bisher, `"fahrt"` = GridMonster) und `onWechselStart`. Bei `"fahrt"`: `.cl-ansicht[data-wechsel="weg"]` fährt unten raus (`WEG_MS` 340), dann Bereichswechsel und `data-wechsel="rein"` parkt von oben mit Nachfedern ein (`REIN_MS` 650), `cl-inhalt[data-fahrt]` ohne Scrollbalken. Phase bleibt nach dem Einparken auf `rein`, sonst spielt `cl-ansicht-an` beim Zurücksetzen nochmal. 3D-Boden hängt jetzt an einem Zähler aus `onWechselStart` (fährt mit dem Wegfahren an). Mark: „der Balken, der von oben durchzischt, war unser Ding für NeotopiA“.

## GridMonster: 3D-Gitterboden ins Endlose, fährt bei Menüwechsel (26.11.2026)

`gridmonster/GridBoden.tsx` (in `App.tsx` nur bei GridMonster-Optik): Gitter per `perspective`/`rotateX` bis zum Horizont mit Leuchten, `z-index: -1`, steht still und fährt per `key`-Neuaufbau bei jedem Menüwechsel 2,6 s auf den Betrachter zu (Mark: „nur ein paar Sekunden, wenn man in einen anderen Menüpunkt geht“). Flaches Gitter entfällt; Hintergrund-Ebenen sitzen jetzt am `<html>`, `<body>` durchsichtig, sonst verdeckt der Body den Boden. `prefers-reduced-motion` = keine Fahrt.

## GridMonster hat eigene Optik, Rauschen nur noch in NeotopiA (26.11.2026)

Spiel-Optik getrennt vom Theme: `App.tsx` setzt `<html data-spiel="gridmonster">` in GridMonster-Kampagnen, `theme/gridmonster.css` (`:root[data-spiel=…]`, schlägt jedes Theme) färbt auf digitale Welt um: Himmelsblau, Gitter-Hintergrund, Orange aktiv, runde Ecken und Schrift. `CommlinkShell` hat neue Props `atmosphaere` (Bildstörung/Rauschen), `themeWahl` (◐) und `marke` — GridMonster schaltet die ersten beiden ab und zeigt „GridMonster / RPGrid“. Body-Hintergrund dort mit `!important` wegen der Inline-Farbe in `index.html`. Erster Optik-Entwurf, Mark entscheidet am Tisch. Doku `docs/theming.md` „Spiel-Optik“.

## RPGrid-Startseite + GridMonster-Grundgerüst (26.11.2026)

Nach dem SL-Login kommen Spiel-Kacheln (`campaigns/SpielStart.tsx`, je `Regelsystem` eine Kachel; eine Kampagne → direkt hinein, mehrere → Kampagnen-Kacheln, keine → „Neue Kampagne“). Gewähltes Spiel in `sessionStorage` `rpgrid:spiel`, Knopf ⌂ „Spiel wechseln“ in der Kopfleiste, Kampagnen-Dropdown zeigt nur Kampagnen des Spiels, neue Kampagne bekommt das Spiel als `ruleset`. GridMonster-Kampagnen: eigene Bereiche `gm-menschen`/`gm-monster` (`gridmonster/GridFiguren.tsx`) + systemneutrale Bereiche (`SYSTEMNEUTRAL` in `App.tsx`), NeotopiA-Bereiche, Achievements und Spieler-Vorschau ausgeblendet. Backend `app/gridmonster/`: Regelsystem + `TraitDef`-Katalog (ruleset `gridmonster`, Kategorien `attribut`/`fertigkeit`/`wert`) beim Start geseedet, Figur = `Person` mit `istMonster` + `personType`, Werte per `HAS_TRAIT` (Würfelgröße 4/6/8/12/20, 0 = nicht gelernt; feste Zahlen für LP/Energie/Stufe/Level/Tamer-Level/Deckkapazität), Routen `/api/campaigns/{cid}/gridmonster/{katalog,figuren}`, nur SL, Wegwerfen = `geloescht`. Nebenbei: `useCampaign` merkte sich nach „Neue Kampagne“ die alte ID (Updater schrieb localStorage verspätet) — jetzt per Effekt. Offen: Spieler-Seite (zwei Figuren, Menschen-/Monster-Schalter mit eigenem Menü), Partnerschaft, Inventar. Wiki `entities/mehrsystem-rpgrid.md`.

## Währung heißt jetzt Enyu statt NuYen (24.11.2026)

Mark: „Nuyen“ ist Shadowrun-Begriff, soll weg. Neuer Name **Enyu** (Mehrzahl Enyus, vom japanischen *En*), Symbol ¥ bleibt. Umgestellt: `EinstellungenFenster.tsx` („Enyus pro Punkt“), `App.tsx` (Bereichs-Beschreibung Drohnen), `ReparaturFenster.tsx` (Händler-Hinweis), KI-Preis-Prompts in `haendler/alltagswunsch.py`, `haendler/ki_vorschlag.py`, `ki/routes.py`, `docs/regeln-neotopia.md`, Wiki `concepts/waehrung-und-preise.md`. Bewusst geblieben: interne Kennungen `nuyenProXp`/`nuyen_kosten` (gespeicherter Einstellungs-Schlüssel, Migration erst beim Open-Source-Aufräumen) und Kommentare.

## Spieler können den Namen ihres Charakters im Steckbrief ändern (21.11.2026)

Mark: bei übernommenen vorgefertigten Charakteren konnten Spieler den Namen nicht ändern. Das Steckbrief-Fenster im Charakterblatt (`Charakterblatt.tsx::SteckbriefFenster`) hat jetzt ein Feld „Name“ ganz oben — für jeden eigenen Charakter, nicht nur Vorlagen. Kein Backend-Umbau: `PATCH .../steckbrief` kannte `name` schon aus der Erstellung (Owner-oder-SL-Check). Leer gelassen bleibt der alte Name; die Kopfzeile zieht den neuen Namen lokal nach.

## Gelöschter Spielerzugang sperrt das Gerät nicht mehr aus (21.11.2026)

Mark löschte einen Spielerzugang, mit dem noch ein Gerät angemeldet war: `/api/auth/me` las nur das JWT und meldete weiter `PLAYER`, `SpielerAnsicht` bekam von `/api/spieler/me` 401 und renderte `null` — leerer Schirm ohne Abmeldeknopf. Jetzt prüft `/api/auth/me` bei `PLAYER` den Zugang und antwortet sonst 401 + löscht das Cookie (→ Anmeldefenster). Zusätzlich meldet `SpielerAnsicht` bei 401 von `spieler/me` selbst ab und lädt neu (nur 401, kein Netzwerkfehler).

## Shop: Leiste „Etwas Bestimmtes gesucht?“ entfernt (21.11.2026)

Mark: die KI-Alltagswunsch-Leiste unter dem Warenraster (Spieler-Ansicht, `ShopSeite.tsx`) ist raus, samt State, `wunschStellen()` und `.shop-alltagswunsch*`-CSS. Bewusst stehen gelassen: Backend-Route `POST .../haendler/{id}/alltagswunsch`, `haendlerApi.alltagswunschStellen` und die SL-Freigabe-/Ergebnis-Popups — noch offene Wünsche lassen sich so weiter entscheiden, und die Leiste wäre mit einem Block wieder einsetzbar.

## Neue Verbindungen standardmäßig für alle sichtbar (20.11.2026)

Mark: neu angelegte Verbindungen/Beziehungen waren immer „SL-geheim“ vorbelegt. `VerbindungAnlegen.tsx` und `VerbindungAnlegenGlobal.tsx` starten jetzt mit `ALLE` (Backend-`VerbindungCreate` hatte schon `ALLE`). Bestehende Kanten unverändert; KI-Verknüpfungen (`ki/auto_verknuepfung.py`) bleiben bewusst SL-geheim (Vorschläge/Entwürfe). Wiki `entities/neo4j-datenmodell.md`.

## Wege je Rasse sperren, Erstellung Rasse vor Weg (20.11.2026)

Mark: manche Rassen dürfen nur bestimmte Wege oder genau einen. `Rasse.erlaubteWege` (Liste, leer = alle, keine Migration), Häkchen „Erlaubte Wege“ in `RassenUebersicht.tsx` (letztes nicht abwählbar, alle vier → `[]`). `Charaktererstellung.tsx`: `SCHRITTE` jetzt Rasse → Weg; gesperrte Karten ausgegraut (`er-karte-gesperrt`), `useEffect` setzt den Weg auf den ersten erlaubten (deckt Rassenwechsel, Entwurf-Laden und „nur einer = automatisch“ ab). Backend `traits/erstellung.py`: `erlaubte_wege`/`weg_fuer_rasse`/`weg_fehler` (mit Weg VOR `normalisiere_weg`, Häretiker eigens sperrbar), `regelwerk()` schreibt die Liste aus, `erstelle_charakter` meldet den Fehler, KI-Erstellung (`ki/routes.py`) weicht auf den ersten erlaubten aus, `ki_konzept_text` nennt die Sperre. Gilt nur bei der Erstellung — SL ändert den Weg danach frei (Annahme). Tests `tests/test_rassen_wege.py`. Wiki `concepts/rassen.md`.

## Mentor-Platz im Kontaktverzeichnis als Mentor benannt (20.11.2026)

Mark: wer Mentor UND Kontakte hat, sah im Kontaktverzeichnis (`KontakteAnsicht`) zwei gleiche „Unbekannter Kontakt“-Plätze. Der Messenger unterschied schon (`istMentor` → „Undefinierter Mentor“), das Verzeichnis nicht. Jetzt dort „Unbekannter Mentor“ samt Mentor-Titel/-Text im Beschreiben-Fenster, Mentor-Beispiel als Platzhaltertext (auch im Messenger), SL-Nebenfiguren-Kachel/-Detail zeigen „Mentor-Platzhalter“. Reine Anzeige, kein neues Datenmodell (`istMentor` lag schon am Knoten und in der Kontakt-API). Nachtrag: `KontakteAnsicht.tsx` ist derzeit nirgends eingebunden — beim Spieler wirkt nur der Messenger, der schon vorher „Undefinierter Mentor“ zeigte; live geprüft: alle Mentoren (2× Dr. Ren Ishida) tragen `istMentor`.

## NPC-Liste: Critter/Drohnen/KI ausblenden (20.11.2026)

Mark: in der NPC-Liste sollen Critter, Drohnen/Fahrzeuge und KI-Personen ausblendbar sein — die sind alle normale `Person`-Knoten mit eigenem Flag (`istCritter`/`istDrohne`+`istFahrzeug`/`istKI`), bisher ununterscheidbar zwischen echten NPCs gemischt. Drei Checkboxen in der bestehenden `Filterleiste` (neue Query-Parameter `ohneCritter`/`ohneKI`/`ohneDrohnen` an `GET .../personen`, serverseitig gefiltert), nur in der NPC-Ansicht sichtbar (`mitSonderfigurenFilter`-Prop), nicht bei Nebenfiguren/PCs. Reversibel, kein neues Datenmodell.

## Bild-Generieren als Hintergrund-Job, Gemini-Retry bei NO_IMAGE, Rassen-Kontext (20.11.2026)

Mark: "Failed to fetch" bei Textfeldern, zuletzt beim KI-Bild-Popup. Ursache: `/ki/bild-generieren` (und das Spieler-Pendant `/spieler/mein-bild-ki`) war ein einziger lange offener Request — ein Netzwerk-Hänger während der (je nach Provider zig Sekunden dauernden) Generierung killt ihn komplett, exakt dasselbe Problem, das `/ki/massenidee` am 05.10.2026 schon per Job+Polling gelöst hat. Jetzt läuft die Bildgenerierung über denselben `massenjobs.py`-Mechanismus: `POST /bild-generieren` startet nur noch den Job (Antwort `{jobId}`), `GET /bild-generieren-status/{job_id}` liefert `{fertig, bildBase64, contentType, referenz, fehler}`. Frontend (`ki/api.ts::kiBildGenerieren`, `players/api.ts::meinBildKiGenerieren`) pollt alle 1,5s, toleriert dabei einzelne fehlgeschlagene Poll-Ticks (Netzwerk-Hänger beim Pollen selbst killt den Job nicht mehr). Aufrufer-Signaturen unverändert — keine UI-Änderung nötig.

Zusätzlich, ausgelöst durch Marks Bugreport "Gemini liefert kein Bild (Grund: No Image)" beim ersten Versuch mit Rassen-Referenzbild (Quill): `NO_IMAGE`/`IMAGE_OTHER` (Google-API-Doku: Modell-Unzuverlässigkeit, kein bewusster Inhalts-Block) lässt `_generiere_gemini` (`app/ki/bildgenerierung.py`) automatisch bis zu 2× erneut versuchen, bevor der Fehler durchschlägt. Ein expliziter Block (`IMAGE_SAFETY`, `promptFeedback.blockReason`, …) wird NICHT wiederholt, da der bei identischem Prompt deterministisch bleibt. Siehe `docs/api/ki.md`.

Root Cause des eigentlichen Quill-Bugs (Mark, live nachgestellt): der Bild-Prompt-Vorschlag kannte `Rasse.beschreibung` nirgends — die Text-KI riet beim Namen "Quill" frei "avian/feather-like" statt der echten Rote-Panda-Alien-Lore. Fix: `_person_visueller_kontext` (`app/ki/routes.py`) liefert Rassen-Beschreibung + sichtbar getragene Ausrüstung (nur `AUSGERUESTET`) in den Bild-Prompt für PC/NPC (SL- und Spieler-Weg, neues `personId`-Feld an `BildPromptInput`). Zusätzlich zieht `sammle_kontext()` (`app/ki/kontext.py`) jetzt alle freigegebenen Rassen mit Beschreibung — wirkt automatisch auf jede andere KI-Text-Generierung (NPC/Story/Ideenschmiede). Offen: Beziehungsgraph-Kontext (Verknüpfungen) pro Entität in die Text-Generierung — bräuchte Entitäts-IDs an vielen KI-Helfern, die sie noch nicht kennen. Siehe `docs/wiki/entities/rassen-referenzbilder.md`.

## Rassen-Referenzbilder für die Portrait-Generierung (20.11.2026)

Mark: bestimmte Rassen (Dug'Rah, Sephari, Quill) sollen beim KI-Portrait immer wie diese Rasse aussehen, mit Varietät aus einem Pool, und er will die Bilder sehen und aussortieren. Schalter `referenzAktiv` und Liste `referenzbilder` an der Rasse (`backend/app/rassen/referenz.py`), nicht am Namen. Galerie im Baukasten. Generierung zieht zufällig eine vorhandene Datei (Gemini als Bild, Fooocus als ImagePrompt). In den Pool nur übernommene KI-Portraits plus eigene Uploads, nicht verworfene Vorschauen und nicht der normale Datei-Upload. Leerer Pool: ohne Vorlage. Start an nur wo `referenzAktiv` noch fehlt. Fooocus-Wrapper `C:/DEV/Fooocus/pnptool_server.py` muss neu gestartet werden. Siehe `docs/wiki/entities/rassen-referenzbilder.md`.

## Handy-Tastatur schließt keine Kachel-Fenster mehr (19.11.2026)

Mark: am Handy schloss sich das KI-Bild-Fenster, sobald man in den Prompt tippte. Ursache: die Tastatur verkleinert die Seite (`interactive-widget=resizes-content`), `useProSeite` misst neu, weniger Kacheln passen auf die Seite und die Kachel des offenen Gegenstands fällt heraus — ihr Fenster samt KI-Bild-Popup hängt an der Kachel und verschwindet mit. Fix: `istTastaturSchrumpfung` in `items/kachelraster.ts` — gleiche Breite, weniger Höhe und Fokus in einem Eingabefeld → Kachelzahl bleibt stehen. Gilt für alle Kachellisten (`useProSeite` in kachelraster.ts und die eigene Kopie in `GegenstaendeUebersicht`), also auch Name/Notizen-Felder in diesen Fenstern. Drehen und normales Verkleinern messen weiter sofort.

## KI: Traktorstrahl für Funke/Keim, Pixelherz beim Antippen (19.11.2026)

Mark: das kleine KI-Pünktchen hat noch keinen Laser — „wir geben ihm einen Traktorstrahl, so blaue Partikel, die z. B. zum Kot fliegen, ihn aufheben, dann bringt er ihn zum Rand und schmeißt ihn aus dem Bildschirm raus, wo er dann verschwindet“, dazu „wenn man es antippt, steigt ein pixeliges Herz auf“. Neues Modul `frontend/src/pets/traktor.ts` (`TraktorStrahl`: Lichtkegel, wandernde Ringe, blaue Pixel-Teilchen; `zeichneHerzen`; Konstanten `TRAKTOR_ARTEN`, `TRAKTOR_BIS_STUFE = 1`, `TRAKTOR_PAUSE_MS`, `GREIFEN_MS`, `HEBEN_MS`, `TRAG_TEMPO`, `WURF_V`). `KiFigur.tsx`: Zustand `traktor` (greifen → heben → tragen → am näheren Rand werfen), Geworfenes fliegt mit Schwerkraft raus und meldet dann `wegmachen`. Die Spur folgt dabei über `gegriffen` (jetzt in `treffen.ts` exportiert, neu mit `dreh`). Nur Funke und Keim, nur Häufchen und Seiten; ab Geist bleibt der Laser. Antippen/Ziehen bricht ab, was schon hängt, fällt nach unten raus. [ÜBERHOLT 19.11.2026: fällt hinunter und bleibt liegen, wo es landet — `gegriffen` mit `los: true`, `HaeufchenAmElement` fällt bzw. segelt von dort und meldet `verschieben`; der Strahl reicht jetzt ein Stück über das Ding hinaus, Kegel breiter. Wurf mit Ausholen: Phase `ausholen` schwingt das Ding als Pendel nach hinten (`AUSHOL_WINKEL`), hält kurz, schleudert es nach vorn und lässt bei `LOSLASS_WINKEL` tangential los.] Herz bei jeder Stufe. Nur Frontend; Browser-Harness: Greifen, Tragen, Wurf, Abbruch, Herz. Siehe `docs/wiki/entities/critter-pet.md`.

## Bärbel auch am Critter wählbar (19.11.2026)

Mark überlegt, Bärbel zum Critter zu machen, fand sie aber nicht in der Pet-Auswahl am Critter. Das Backend kannte `baerbel` am Critter schon (`pets_der_kampagne`: Besitzer = `BEGLEITET`-PC), nur `PET_ARTEN` im Frontend bot sie ausschließlich am Gegenstand an. Jetzt `fuer: "beide"` in `frontend/src/pets/api.ts`, `PetArtWahl.tsx` filtert `beide` mit. Als Critter wächst sie nicht (kein Wachstum für `baerbel`), alles andere wie am Gegenstand. Siehe `docs/wiki/entities/critter-pet.md`.

## Tierladen: Pets im Shop kaufen (18.11.2026)

Mark: Spieler sollen fertig gebaute Critter in einem Laden kaufen können (Laden verkauft "Tiere und Tiernahrung"). SL baut den Critter komplett fertig (Begleiter-Verwaltung, voller Bogen) OHNE Besitzer und hängt ihn über denselben `VERKAUFT`-Kantentyp wie ein Unikat-Gegenstand an den Laden-`Ort` (`haendler/repository.py::pets_sortiment`/`pet_verkaufen`/`pet_aus_sortiment_entfernen`/`pet_regal_raeumen`). Kauf (`POST .../haendler/{id}/pets/kaufen`) erzeugt statt `BESITZT` eine `BEGLEITET`-Kante (`haendler/uebergabe.py::critter_uebergeben` → `entities_repository.critter_besitzer_setzen`), zieht Kapital ab (gleiche Tutorial-Buchung wie beim Item-Kauf). **1-Begleiter-Limit nur beim Kauf:** hat der Käufer schon irgendeinen `BEGLEITET`-Critter (SL-zugewiesen oder gekauft), 409 — die SL bleibt über die Begleiter-Verwaltung unbegrenzt. Frontend: eigener Reiter „Pets“ in `ShopSeite.tsx` (`ShopPet.tsx`), nur sichtbar wenn Pets im Angebot UND der Käufer noch keinen Begleiter hat (`entitiesApi.meineCritter`); SL-Seite in `HaendlerBearbeiten.tsx` + `PetAnbietenPopup.tsx` (Picker aus besitzerlosen Crittern, Preis setzen). Nur im normalen Shop, nicht im Tutorial-Shop. Siehe `docs/wiki/entities/critter-pet.md`.

## Gelöschte Critter verschwinden aus den Übersichten (18.11.2026)

Mark: gelöschter Critter „Ding“ blieb als Kachel stehen, ließ sich aber nicht öffnen. Ursache: Löschen setzt nur `geloescht` (Papierkorb), die schlanken Listen fragten das nicht ab. Jetzt `NOT coalesce(n.geloescht, false)` in `entities/repository.py` (`list_critter`, `eigene_critter`, `critter_von_besitzer`, `list_ki`, `list_drohnen`, `aktive_drohnen_zahl`, `freisetzbare_begleiter`), `pets/repository.py::pets_der_kampagne` (kein Pet mehr von gelöschtem Critter/KI), `kampf/repository.py` (Besitzer-Map), `achievements/repository.py::erster_critter_traeger`. Geprüft per Wegwerf-Kampagne gegen die lokale Neo4j.

## Bärbel niest Fledermäuse aus (18.11.2026)

Mark: Bärbel niest Fledermäuse aus, die „wie die Perle da bleiben“, herumflattern, sich kopfüber an HTML-Items hängen; Bärbel fängt sie mit der Tentakel wieder ein oder verkohlt sie mit dem Blitz und jagt sie. 2–5 je Niesen. Wiki: `entities/critter-pet.md` (Abschnitt Bärbel niest Fledermäuse).
- **Spur-Art `flattermaus`** (`logic.py::SPUR_ARTEN`): je Maus eine `PetHaeufchen` auf dem Tablet, auf dem sie geniest hat; bleibt bis Bärbel sie erwischt (Tentakel/Blitz → `wegmachen`) oder SL „Alles sauber machen“. Server kennt nur den Niesort.
- **Frontend** `frontend/src/pets/flattermaus.ts` (Logik: Ausstoß, Herumflattern mit Umwegen, Kopfüber-Hängen unter Flächen/Bildschirmrand, Flucht, gepackt, verkohlt → verpufft), `PetOverlay.tsx::FlattermausSpur` (Sprite = Baby-Fledermaus `fledermaus/s1`, ×0,6, violetter Schein in `pets.css .pet-flattermaus`; Antippen scheucht auf). Registry `treffen.ts::flattermaeuse` (bewusst nicht in `koerper` — andere Pets treffen sie noch nicht).
- **Bärbel** (`flug.ts`): Zustand `niesen` (Luft holen 1,1 s, Hatschi mit Rückstoß + kleiner Wolke `puffKlein`), `mausJagd` → hängende Maus per Tentakel (`monster(…, id, entkommt)`, Griff über `gegriffen`), sonst `jagen` mit `maus: true` und Blitz (`zaubern(…, {id, entkommt})`, erster Strahl folgt der Maus beim Aufladen). `MAUS_ENTKOMMT = 0.35`, `MAEUSE_MAX = 6`.
- Getestet: pytest (`test_pets.py`), Browser-Harness (Niesen, Hängen unter Knöpfen/Text/Rand, Tentakel-Fang, Blitz-Treffer + Verkohlen, Aufscheuchen + Ausweichen).

## Fledermäuse trinken Punkte (18.11.2026)

Mark: statt Blut Fertigkeits-/Attributpunkte austrinken, „wie eine Fruitbat in die Kugel beißen“, langsam wieder voll in 10–15 Minuten. Wiki: `entities/critter-pet.md` (Abschnitt Fledermäuse trinken Punkte).
- `punkte.ts`: `punktAnbeissen`/`punktTrinken`/`punktNachfuellen`/`nachbarPunkt`/`tropfen`, Klasse `pet-punkt-getrunken` mit `--pet-pegel`/`--pet-farbe` (pets.css), Nachlauf-Uhr alle 3 s. Nur Optik, kein Server. `sichtbarePunkte` lässt angetrunkene Punkte aus (Tummy).
- `fledermaus.ts`: Zustand `trinken` (schwebt seitlich, geneigt, Maul bei 52 % der Streifenhöhe), `TRINK_MAX = 6` je Besuch, `AUSTRINKEN_MS` 5–6 s je Punkt (Mark: 2 s war zu schnell), Vampir wird dafür zur Fledermaus. Abbruch über `flatternZu`/Packen/Verschlucken → Punkt läuft ab Stand nach.
- Getestet: Browser-Harness (Biss, Austrinken, Reihe entlang, Nachlaufen).

## KI-Reinigungslaser (18.11.2026)

Mark: „ein Strahl, der an einem Punkt beginnt und immer schneller wird, bis er wie ein Fächer aussieht, der allen Schmutz der anderen Pets wegbrennt“. Wiki: `entities/critter-pet.md` (Abschnitt KI-Reinigungslaser).
- **Frontend** `frontend/src/pets/laser.ts` (Schuss-Ablauf laden → Punkt → Pendeln → Fächer, Funken/Rauch, „!“, Zornader, `LASER_ARTEN` je Stufe, `PUTZ_AB = 3`, `WUT_AB = 10`), eingebaut in `KiFigur.tsx` (Zustand `laser`, Putzmodus, Wut, Verfolgen, eigene Vollbild-Leinwand `.pet-ki-laser`). Spuren tragen dafür `data-schmutz`/`data-pet` (Häufchen, Seite, Brandfleck-Familie).
- **Treffer:** Pets im Strahl über `treffe({art: "blitz"})` + `trefferWirken` (Prop `onTreffer`). Tummy-Acher kitzeln über Registry `treffen.ts::kitzelbar` (PetFigur meldet ihn an, ruft `streicheln` + `ausspucken`).
- **Backend** `motor.py`: `Pet.jagd` (Schuldige), WS-Meldung `jagd` (nur Wirt, nur KI), `_jagd_ziel` lenkt ihr nächstes Tablet zum Schuldigen, Pet-Dict bekommt `jagd`/`jagdDa`. Test `test_wuetende_ki_fliegt_zum_tablet_ihres_schuldigen`.
- Getestet: pytest (`test_pets.py`), Browser-Harness (Putzen, Wut, Jagd bis Erwischen, Losfliegen bei `jagdDa`).

## Geldzeile nennt, wofür (17.11.2026)

Mark: im Geld-Filter stand nur der Betrag. Zeile `Mira: Handel (120¥ · Klinge)`. Alte Käufe holen den Gegenstand über `handelId`. Digitale Bestellung und Reparatur schreiben den Namen ab jetzt mit. Drohnen-Umbau und Credstick stehen nicht in diesem Filter.

## Gegenstand im Protokoll nennt Person und Stück (17.11.2026)

Mark: wer welchen Gegenstand gekauft, weitergegeben, aufgenommen oder eingebaut hat. Zeile `Mira: gekauft (Comlink)`, bei Wechsel `Mira → Vaelik: weitergegeben (Comlink)`. Alte Einträge lesen die Namen von den Kanten. Neu mitgeschrieben: aufheben, zuweisen, hineinlegen, anlegen/ablegen, Implantat einsetzen/entfernen, Augment montieren/demontieren.

## Drohne und Fahrzeug im Kampflog (17.11.2026)

Mark: Beitritt soll auch für Drohnen zählen. Zeile `Name: Drohne beigetreten (Scout)`, beim Fahrzeug `Fahrzeug beigetreten`. Schreibt der Rigger-Knopf, das SL-Hinzufügen und die automatische Aufnahme beim Kampfbeginn. Rausnehmen aus der Initiative schreibt noch nichts.

## Vampir-Fledermaus als Pet (17.11.2026)

Mark: süße Fledermaus, ab Stufe 3 Vampir (Mann und Frau), „sie bleibt eine Fledermaus, kann sich aber verwandeln, wenn sie möchte“, kopfüber hängen ist wichtig, Bärbel will sie fressen. Wiki: `entities/critter-pet.md` (Abschnitt Vampir-Fledermaus).
- **Arten** `fledermaus` (Mann) und `fledermaus_w` (Frau): `logic.FLEDERMAUS_ARTEN`, Teil von `TIER_ARTEN` (Ei + `TIER_FOLGE` s1–s6, Napf, Wachstum wie Mongo). Fähigkeit `verwandeln` ab s3 (`FLEDERMAUS_FAEHIGKEITEN_AB_SCHRITT`).
- **Zutraulichkeit ans Tablet:** `pets_der_kampagne` liest `ZUTRAULICH`-Kanten je Spieler (`zutraulich` Map), `Pet.als_dict` schickt `zutraulich` = Wert des aktuellen Wirts (Streicheln aktualisiert sofort). Gilt für alle Pets, genutzt nur von der Fledermaus.
- **Sprites:** `docs/assets/critter-pet/fledermaus_exportieren.py` (Figuren aus `vampir_entwurf.py`, Animations-Parameter mit neutralem Default — Entwurfstafeln bit-gleich) → `public/pets/<art>/s1..s6/` + generiertes `frontend/src/pets/fledermausstufen.ts`. Ein Rahmen je Stufe für alle Streifen: Boden-Streifen (stehen, fressen, `v_*`) fußbündig, Hänge-Streifen (haengen, schlafen, freuen) mit Krallen in Zeile `griff`, Flug mittig. `verwandeln.png` = Rauchwolke mit Mini-Fledermäusen; Hut-Streifen (`v_*_hut`, `v_hut`) nur `fledermaus/s6`.
- **Steuerung** `frontend/src/pets/fledermaus.ts` (`FledermausBewegung`, gleiche Schnittstelle wie Flug/Lauf): fliegt, hängt unter Unterkanten von Flächen oder am oberen Rand (schläft dort bis 3 min, lässt ein Häufchen fallen), frisst am Napf, verwandelt sich ab s3 auf Boden/Fläche in den Vampir (läuft, Kusshand beim Streicheln, erwachsener Mann: Zylinder per Mini-Wolke, Hut lüften, Gehstock immer). Häufigkeit/Dauer der Verwandlung nach Zutraulichkeit (`VOLL_ZUTRAULICH = 40`, Annahme). Neue `Darstellung`-Felder: `drehpunkt`, `puffKlein`, `unsichtbar`.
- **Bärbel jagt sie** (`flug.ts`: `jagen`/`verdauen`, Registry `treffen.ts::beuteTiere`): Fledermaus flieht (Vampir puff zurück), Schnapp sitzt zu 35 %, dann 2,6 s im Buch, Rülpser (Seite fliegt raus), sie taumelt zerzaust heraus. Notausgang nach 8 s, falls Bärbel weg ist.
- Getestet: pytest (`test_pets.py`, 33), echte Neo4j-Query (Wegwerf-Kampagne), Browser-Harness (Hängen, Freuen, Verwandeln, Hut, Kusshand, Laufen, Napf, Jagd, Verschlucken, Ausspucken, Decke).

## Kampf-Log: Aktionen und Event-Filter (17.11.2026)

Mark: detailliertes Kampflog, danach filterbar nach Event aus einer Session. Treffer gab es schon (Angreifer = Initiative). Dazu Droge, Beschwören, Hot an/aus, Matrix-Navigation und -Angriff, Electronic Warfare, Booster, Freisetzen/Zurückrufen, Kampfbeginn und -ende. Event kommt von der Kampfkarte zum Zeitpunkt der Aktion (Annahme: die Karte trägt die Events). Protokoll: Session wie bisher, dazu Event-Auswahl. Bewusstlos/tot/geflohen schreibt niemand, weil es dafür keinen Knopf gibt.

## Protokoll nennt, wen es getroffen hat (17.11.2026)

Mark: „zu NPC gemacht“, aber nicht wer oder was sich geändert hat. Die Zeile holt den Namen von der Kante und zeigt die Änderung (PC → NPC, Fertigkeit alt → neu, Gegenstand und Besitzer, Treffer mit Ziel). Gilt für die alten Einträge, die Daten lagen schon da.

## Protokoll: neu oben, alt unten (17.11.2026)

Mark: alte Einträge nach unten, neue nach oben. `ORDER BY` hinter dem UNION sortierte in Neo4j nur die letzte Kategorie. Die Zeitleiste wird jetzt in Python nach `zeitpunkt` absteigend sortiert, die Liste im Frontend nochmal.

## Protokoll zeigt, was die KI gesagt hat (17.11.2026)

Mark: im Protokoll steht nur „Beratung“, nicht was beraten oder generiert wurde. Die Texte lagen schon am `KiProtokollEintrag` (`prompt`, `antwortText`), die Zeitleiste lieferte nur `anlass`. `kurz` ist jetzt eine lesbare Zeile (Frage → Antwort, beim Generieren das Ergebnis). Klick öffnet den Volltext. Neue Entwürfe loggen Name plus Beschreibung, nicht mehr nur den Namen. Alte Beratungen sind damit lesbar; alte Entwürfe, die nur den Namen gespeichert haben, zeigen den Namen plus den Wunsch.

## Æ/Automata: CPU und Arbeitsspeicher; Gegenstände am Handy (16.11.2026)

- **Maschinen-Rassen:** Mark: „bei Æ und Automata soll es nur anders heißen, das reicht, das ist nur optisch“. `traits/rassenBegriffe.ts::rassenBegriff(rasse, name)`: Geistesschärfe → CPU, Fassung → Arbeitsspeicher, erkannt am Rassennamen (`Æ`, `Automata`, ohne Groß/Klein). Nur Anzeige: Charakterblatt-Zeilen, LevelUp, Probe-Fenster (Titel, Prop `rasse` aus Blatt und Kampfkarte), Attribut-Schritt der Erstellung. Werte, Regeln, Erklärungs-Schlüssel und Texte wie „Initiative = Geistesschärfe + …“ bleiben. Wird eine der Rassen im Baukasten umbenannt, die Liste mitziehen.
- **Gegenstände am Handy:** Kopf 174px + Kategorien 356px + Bereiche-Reiter 738px ließen dem Raster 0px (gemessen auf bebop, 393×780). Unter 600px: Besitzer, Kategorie und Bereiche im Fenster „Filter“ (Knopf zeigt Anzahl aktiver Filter, „Alle Filter aus“, „N zeigen“), Suche volle Breite, „+ Neu“, 🗑. Desktop/Tablet unverändert. Nebenbei: `useProSeite` maß nie (Effekt lief, solange noch „Lade…“ stand, Raster fehlte) und blieb bei 12 — misst jetzt nach dem Laden.

## Session starten/beenden, Zu-PC umkehrbar (16.11.2026)

- **Session:** Mark: „einfach einen Session aktiv und deaktiviert Button, wo ich die Nummer eintragen kann“. `Sitzung.nummer` (int, optional) und `Sitzung.beendetAm` ('' = läuft). Aktiv = jüngste nicht beendete (`aktive_sitzung_id`), höchstens eine: Starten oder Fortsetzen beendet die laufende. Neue Route `PUT .../ereignisprotokoll/sitzungen/{id}/aktiv` (`{aktiv}`, nur SL); `SitzungResponse` hat `nummer`, `beendetAm`, `aktiv`. Protokoll-Ansicht: Statuszeile „Session N läuft“ mit Beenden/Nächste Session bzw. „Keine Session aktiv“ mit Starten (Fenster: Nummer vorbelegt mit höchster+1, Datum heute, Titel optional); beendete gewählte Sitzung lässt sich fortsetzen (umkehrbar, daher ohne Bestätigung). Beendet = Auto-Einträge bleiben ohne Sitzung. Bestandssitzungen ohne Feld zählen als laufend.
- **Zu PC umkehrbar:** Anlass Babybell (KI am Chip) — verklickt zu PC und zurück, KI-Kennzeichen weg, Pet tot. `person_zu_pc` merkt die abgelegten Rollen in `npcRollenVorPc` (Liste), `person_zu_npc` setzt sie wieder und entfernt das Feld. Bestätigungstext im NPC-Detail angepasst. Babybell live repariert (`istKI` + `kiAktiv`).
- Wegwerf-Kampagne gegen lokale Neo4j: Rollen-Rundreise, Starten/Beenden/Fortsetzen, Bestandssitzung — alles wie erwartet. `tsc -b` grün; `test_zugriffsschutz` mit denselben zwei Altfehlern wie vorher.

## Burgermenü per Ziehen sortieren (16.11.2026)

Mark: „so viele Menüpunkte, dass das mit rauf und runter sehr mühsam ist“. `shell/MenueAnpassen.tsx` (SL und Spieler teilen es): Griff ⠿ links je Zeile, Pointer-Events statt HTML5-Drag (Tablet), Capture auf der `<ol>` (React verschiebt die Zeile im DOM), Vorschau lokal, gespeichert wird einmal beim Loslassen; am Fensterrand scrollt die Liste mit. ↑/↓ bleiben für Einzelschritte. CSS `.cl-menue-griff` in `commlink.css`. Harness: 0→4, 6→1 und 2→22 (mit Auto-Scroll) korrekt gespeichert.

## Tummy-Acher frisst Punkte (16.11.2026)

Mark: „er könnte ja auch die Punkte der Fertigkeiten und Attribute der Spieler fressen … vielleicht wenn man ihn streichelt?“ — entschieden: **nur Optik**, zurück **durch Streicheln**.

- `pets/punkte.ts` (kein Server): `sichtbarePunkte()` liest gefüllte DotPool-Punkte (`data-punkt="voll"` in `traits/DotPool.tsx`), `punktGreifen` verschiebt den echten Punkt per `transform` ins Maul, `punktFressen` setzt `.pet-punkt-weg` (opacity 0 `!important`, Wert bleibt, bleibt anklickbar), `ausspucken` lässt alle per WAAPI im Bogen an ihren Platz fliegen. Bauch höchstens `PUNKTE_MAX` = 12 (Annahme), merkt sich pro Pet-id auch über Besuche hinweg; Neuladen bringt sie ohnehin zurück.
- `bewegung.ts`: `Umgebung.punkte` (nur Tummy, gesetzt in `PetOverlay`-Tick), Punkte zählen in `seitenAufEbene` nur auf der eigenen Reihe; `punkteReihe()` + Sprung dorthin (40 % je Entscheidung, ab „springen“), `zumPunkt()` frisst auch den Punkt unter sich. Streicheln (`PetOverlay.streicheln`) ruft `ausspucken`.
- Browser-Harness: Tummy s4 frisst 4 Punkte von „Stärke“, Klick spuckt sie zurück.

## Pets Mongo und Tummy-Acher, KI-Futter, Futter lässt wachsen (15.11.2026)

Mark: zwei Pets aus Dungeon Crawler Carl — Mongo (Mongoliensis, Küken → gefiederter Raptor) und der Tummy-Acher (Fleischklops mit einem Zahn), je „Ei + 6 Schritte“, wachsen über EP und Futter; dazu „Spezialfutter für das KI-Pet“. Figuren nach mehreren Entwurfsrunden abgenommen. Diese Stufe ist die Grundausstattung; die Sonderfähigkeiten (siehe Wiki) kommen danach.

- **Arten:** `mongo`, `mongo_wueste`, `mongo_bonbon`, `tummy`, `tummy_rosa`, `tummy_lila` (`logic.TIER_ARTEN`, `familie()`), wählbar am Critter. Ei wie beim Drachen (`EI_ARTEN`; `repository.art_setzen`: neues Ei auch beim Wechsel aus einer anderen Tierfamilie, Farbwechsel behält die Stufe). Stufen `s1`…`s6` (`TIER_FOLGE`), ganzzahlig `gewachsen*5 // (12*petWachstumEp)` → bei 5 alle 12 EP ein Schritt, ausgewachsen bei 60 wie der Drache (Annahme). Fähigkeiten `TIER_FAEHIGKEITEN_AB_SCHRITT`: s1 nur Boden, ab s2 klettern/springen, ab s3 Burgermenü; kein Niesen/Wolken/Perle.
- **Sprites:** Figur `docs/assets/critter-pet/dcc_entwurf.py` (Animations-Parameter, Standbild pixelgleich zum Entwurf), Export `dcc_exportieren.py <repo>` → `public/pets/<art>/{ei,schluepfen}.png` + `s1..s6/` mit denselben Animationsnamen/Takten wie der Drache, dazu generiert `frontend/src/pets/tierstufen.ts` (nicht von Hand ändern). `PetOverlay.grosseStufe()` liest Tiere aus `TIER_STUFEN` (`api.ts::tierFamilie/istTier`), Ruß-Flocken und Schleimkleckse wie beim Drachen. SL-Wachstumsauswahl `api.ts::tierStufen()`.
- **Futter:** Napf fressen jetzt alle Tiere (`logic.frisst_napf`). Gegenstand-Feld `futterFuer` (`tier`|`ki`, Auswahl „für“ neben dem Häkchen „Futter“ im Bearbeiten-Formular); `ki` legt per `fuettern` ein schwebendes `datenpaket` (Spur, `FUTTER_SPUREN`, wird von „Alles sauber machen“ verschont). `KiFigur` holt es sich vor allem anderen und saugt es ein (`SAUGEN_MS`), meldet `wegmachen` mit `petId`. Datenpaket nur für die KI, Napf nur für Tiere. Beides heilt 3 (jetzt auch KI-Personen), +5 Zutraulichkeit und lässt wachsen: `repository.futter_wachsen` verschiebt `petEpStart` um die Kampagnen-Einstellung `petFutterEp` (Standard 1, 0 = aus; Annahme: gilt für alle wachsenden Pets), danach sofort `abgleich`.
- Tests `test_pets.py::test_mongo_und_tummy_wachsen_aus_dem_ei_in_sechs_schritten`, `test_mongo_frisst_napf_datenpaket_nur_fuer_die_ki`; Browser-Harness: Mongo frisst Napf, KI saugt Datenpaket, Ei rendert.

## Treffer eintragen: Elementar nicht mehr wählbar (15.11.2026)

Mark: Elementar ergibt beim Eintragen keinen Sinn — dann ist schon klar, wie effektiv die Attacke war, also direkt Schlag/Tödlich/Schwerheilbar wählen. `RuestungsTreffer.tsx` bietet nur noch die drei echten Arten, Effektivitäts-Nachfrage entfernt. Waffen-/Ki-Tama-Schadensart "Elementar" bleibt unverändert (ersetzt Punkt 2 im Eintrag vom 30.10.2026, was die Treffer-Eingabe angeht).

## Begleiter im Kampf freisetzen, KI am Gegenstand (15.11.2026)

Mark: „Kann ein Spieler eigentlich seine Begleiter in einem Kampf freisetzen? … dieselbe Leiste wie die Beschwörungen … Freisetzen anstelle von Beschwören“ und „eine KI als Begleiter … an einen Gegenstand koppeln … aktivieren/deaktivieren-Button … nur um das Desktop-Pet“. Entschieden per Rückfrage: keine Probe, keine Runden, Zurückrufen erlaubt, für Critter, KI und Sprite/Geist; die KI bleibt eine eigene KI-Person (Blatt, wächst mit ihren EP), die SL koppelt sie am Gegenstand.

- **Freisetzen:** `entities/repository.py::freisetzbare_begleiter` (Critter/KI mit `BEGLEITET`, KI über eigenen Gegenstand mit `kiPersonId`, `Begleiter`-Knoten; Ki-Tama-Critter und Drohnen bewusst nicht). Routen `GET kampf/begleiter/freisetzbar[?personId]`, `POST kampf/begleiter/{art}/{id}/freisetzen|zurueckrufen` (`art` = `critter`|`ki`|`begleiter`; Critter/KI als `personId`, Sprite/Geist als `begleiterId`; Initiative 0, danach `melde_initiative`; Zurückrufen nimmt nur Zeilen ohne `rundenVerbleibend`). `_darf_initiative_melden` kennt jetzt `begleiterId` und KI-Besitz (`ki_besitzer`: `BEGLEITET` oder Besitzer des Gegenstands). `_darf_person_sehen`/`get_person` lassen den Besitzer seine KI lesen (Kampfkarte). Kampf-Besitzer-Map (`kampf/repository.py`) kennt KIs. Frontend: `DeineBeschwoerungen.tsx` lädt die Liste selbst, Kacheln mit „Freisetzen“/„Zurückrufen“, Critter/KI öffnen die Kampfkarte, Sprite/Geist das `BegleiterBlatt` mit Initiative-Knopf; Überschrift „Deine Beschwörungen & Begleiter“ je nach Inhalt.
- **KI am Gegenstand:** Felder `Gegenstand.kiPersonId`/`kiAktiv` (nur gelesen in `items/`, geschrieben über `PUT pets/ki-gegenstand/{item}` (SL, neu gekoppelt = an; KI ohne Pet-Art wird `ki`, Funke) und `PUT pets/ki-gegenstand/{item}/aktiv` (Besitzer oder SL)). `pets_der_kampagne` hat einen dritten UNION-Zweig: das Pet ist die KI-Person selbst (wächst mit ihren EP), fliegt nur bei `kiAktiv`, nicht weggeworfen, nicht in verschlossener Kiste. `_PET_TRAEGER`/`wachstum_setzen`/Zutraulichkeit kennen `istKI`. Frontend: `pets/KiKopplungWahl.tsx` im SL-Bearbeiten-Formular unter „Pet auf den Tablets“ (KI wählen, wach-Häkchen, Wachstum), `pets/KiSchalter.tsx` im Gegenstandfenster des Besitzers („KI aktivieren/deaktivieren“).
- Smoke gegen lokale Neo4j (Wegwerf-Kampagne) grün; `tsc -b` grün; pytest ohne neue Fehlschläge.
- Nachbesserung (Mark fand den Knopf nicht): `KiSchalter` sitzt jetzt als eigener Abschnitt „KI-Begleiter“ oben im Gegenstandfenster (wie die Credstick-Aktionen, Knopf `gg-hineinsehen`), nicht mehr in der leisen Fußzeile unter „Wo ist es?“.
- Zweite Nachbesserung (Mark): KI-Knopf jetzt im Fensterkopf links neben „Beschreibung“ (gleiche Klasse `gg-lesen-knopf`), ohne Überschrift/Statuszeile. Die Überschrift „Wo ist es?“ über den Ablage-Knöpfen ist ganz weg (`GegenstandKachel.tsx`).
- Nebenbei (Live-Check): ein Critter mit leerem Alias (`''`, nicht null) hieß in `pets_der_kampagne` und der Freisetzen-Liste „“ — `coalesce(alias, name)` greift bei `''` nicht. Jetzt `CASE WHEN coalesce(alias,'') <> ''`.

## KI-Begleiter, Feuerball, Perle im Schlafkringel (13.11.2026)

Mark: „Ich mag A Datenwolke und B Lichtkern … zwischen den 2 Gestalten wechseln … verschiedene Farben und Gestalten … ein Go für alles.“

- **KI als Pet-Art `ki`** (am Critter wählbar): keine Sprites, sondern ein Teilchenschwarm auf einer 64-px-Leinwand — `frontend/src/pets/ki.ts` (`KiWesen`: jedes Teilchen hat einen Platz in der Wolke, am Lichtkern und in der Gestalt und federt zum gültigen; `kiMasse(schritt)` überblendet die Maße; `KI_GESTALTEN` als ASCII-Masken, `PALETTEN`) und `KiFigur.tsx` (Schweben, Entscheiden, Antippen/Ziehen/Werfen, Lesen mit `.pet-ki-scan`, meldet sich bei `treffen`, Bildstörung bei Treffern). `PetOverlay` rendert für `art === "ki"` die `KiFigur` statt der `PetFigur`. Wachstum: `logic.KI_FOLGE` (13 Namen, Index = Schritt, gleiche Liste `api.ts::KI_FOLGE`), kein Ei — `repository.art_setzen` setzt `petStufe='geschluepft'` und `petEpStart` auf die aktuellen EP. `logic.stufe_passt` verhindert Drachenstufen an der KI und umgekehrt (`wachstum_setzen`). `logic.waechst` gilt jetzt für Drachen und KI, `logic.ist_drache` für alles Drachen-Eigene (Napf, Ei). `faehigkeiten('ki', …)` ist leer: was sie kann, liest das Tablet aus der Stufe.
- **Feuerball** (Fähigkeit `feuerball` ab `halbstark`, `logic.FAEHIGKEITEN_AB_SCHRITT`): `bewegung.ts::niese` macht jedes zweite Niesen zum Ball (`FEUERBALL_ANTEIL`), Meldung `{typ: feuerball, x, y, richtung}` → `feuerball.ts::schiesse` (DOM-Geschoss, Sprites `public/pets/ball_feuer|eis|blitz.png` aus `docs/assets/critter-pet/feuerball.py`). Einschlag = eine Spur `krater` bzw. `eiskrater` (neue `SPUR_ARTEN`, gezeichnet wie Brand/Raureif, nur größer). Über den Seitenrand hinaus: WS `{typ: feuerball, petId, seite}` → `motor.feuerball` schickt `{typ: feuerball, art, seite, x, y, ms}` an ein anderes Party-Tablet (`feuerball.ts::herein`) und legt dort nach `FEUERBALL_FLUG_S` den Fleck; Abklingzeit 4 s je Pet.
- **Perle im Schlafkringel:** `drachenstufen.ts` hat je Stufe `schlafMitte` (aus `stufen_exportieren.py`), `Masse.schlafMitteX/Y`; `bewegung.ts::schlafeEin` merkt sich die nahe Perle (`schlafPerle`), `Darstellung.nest` hält sie über die `gegriffen`-Map in der Mulde; `perleEntscheide` legt ihn ab und zu zur Perle schlafen (`PERLE_SCHLAF_ANTEIL`).
- Tests `test_pets.py::test_ki_waechst_ohne_ei_in_dreizehn_schritten`, `test_feuerball_fliegt_aufs_nachbar_tablet`; Browser-Harness für alle drei geprüft.

## Drachenperle: werfen, suchen, zurückbringen (13.11.2026)

Mark: Perle „nicht immer da“, „aus dem Bildschirm werfen, weil sie ein Objekt ist“, der Drache sucht sie auf den anderen Tablets, „ohne dass er weiß, auf welchem sie liegt“, und bringt sie zurück. Fähigkeit `perle` nur für `ehrwuerdig` (`logic.FAEHIGKEITEN_AB_SCHRITT`). Kein neuer Knotentyp: die Perle ist eine `PetHaeufchen`-Spur mit `art: 'perle'` (je Pet höchstens eine; `von` = Werfer, `geworfen` = kam angeflogen), `repository.perlen/perle_legen/perle_umlegen/perle_lesen/perle_weg`. WS vom Tablet: `{typ: perle, petId, x}` (herausholen/ablegen, nur wo der Drache ist), `{typ: perleWurf, id}` (aus dem eigenen Bild geworfen → `logic.perle_ziel`: zufälliges anderes Party-Tablet), `{typ: perleGefunden, petId, id}`. Pet-Dict `perle`: `spiel` | `sucht` | `gefunden` | `bringt` | `zurueck` (`Pet.perle_modus()`), nie der Ort. `motor._ziel`: mit Perle direkt zum Werfer (`bringt_zu`), suchend `logic.such_ziel` (kein Tablet doppelt, `Pet.gesucht`); `_perlen_abgleich` liest den Ort bei jedem Abgleich aus der DB (übersteht Neustart). Frontend: `PerleSpur` in `PetOverlay.tsx` (antippen = hüpft, packen und werfen, schnell über den Seitenrand = hinaus, sonst abprallen/ausrollen → `verschieben`), `bewegung.ts::perleEntscheide` (herausholen, anstupsen, einstecken, suchen mit „?“, aufheben mit „!“, tragen, ablegen; `PERLE_*`-Konstanten, sucht/trägt mit 2,4-fachem Tempo), Sprites `public/pets/perle.png|frage.png|ausruf.png` aus `docs/assets/critter-pet/perle.py`. SL-„Alles sauber machen“ räumt auch die Perle weg. Einstecken läuft über `wegmachen` (nur wo ihr Drache gerade ist, danach sofort `_perlen_abgleich`). `_perlen_abgleich` räumt auf: liegt die Perle auf einem Tablet, das aus ist, kullert sie auf ein anderes Party-Tablet weiter (`von` bleibt); gibt es den Drachen nicht mehr oder ist er (SL-Stufe) zu jung, verschwindet sie. Tests `test_pets.py::test_drachenperle_*`, Browser-Harness geprüft.

## Drachen wachsen zu chinesischen Drachen und kringeln sich zum Schlafen ein (13.11.2026)

Mark: restliche Altersstufen „immer größer, eleganter und wie chinesische Drachen“, zum Schlafen einkringeln; Entwurf abgenommen („perfekt“). `pets/logic.py::stufe()` liefert nach `baby`/`jung` jetzt `halbstark`/`jungdrache`/`gross`/`ehrwuerdig` (`STUFEN_AB_SCHRITT` 3/6/9/12 Schritte; EP je Schritt = Kampagnen-Einstellung `petWachstumEp`, Standard 5 → 15/30/45/60 EP seit dem Schlüpfen; Feld im Einstellungen-Fenster, Ändern gleicht die Pets sofort ab). Kein neues Datenfeld am Critter. Sprites: eine Figur mit Parameter-Satz je Stufe in `docs/assets/critter-pet/drache_stufen.py`, Export `stufen_exportieren.py` → `public/pets/<art>/<stufe>/` (alle Animationen, `sprite.json`) **und** `frontend/src/pets/drachenstufen.ts` (Maße, generiert — nicht von Hand ändern). Schlafen ist für alle Stufen (auch Baby, junger Drache, Bestand) der Kringel: `schlafen.png` neu, `einkringeln.png` (17 Frames) läuft davor und beim Aufwachen rückwärts; die alten Exporter holen beides über `stufen_exportieren.alt_schlaf()`. `bewegung.ts`: `schlafeEin()`/`wacheAuf()`, neuer Zustand `aufwachen`, Zzz erst im Kringel (Anker `schlafZ`). `PetOverlay.tsx`: `grosseStufe()`/`spriteOrdner()`, Atem wächst mit (`feuerSkala`), Streifen werden vorgeladen. Annahmen Neko: Schwellen 3/6/9/12, Atemgröße. Tests `test_pets.py`, Browser-Harness geprüft. **Zwischenformen (13.11., Mark: „bitte mach Zwischenformen“):** jeder der 12 Schritte hat eine eigene Form — `logic.STUFEN_FOLGE` (13 Namen, Index = Schritt: `jung`, `jung1`, `jung2`, `halbstark`, … `ehrwuerdig`), gleiche Liste in `drache_stufen.py::FOLGE`; Zwischenformen = stetige Parameter zu ⅓/⅔ überblendet (`_zwischen`), neue Merkmale erst mit der nächsten Gestalt. 12 Sprite-Ordner je Art; `PetAufSchirm.stufe` ist ein freier String. **SL-Knöpfe (13.11.):** `PUT …/pets/{critter_id}/wachstum {stufe}` (`SETZBARE_STUFEN` = `ei`, `baby`, die 13 Schritte) setzt kein neues Feld, sondern `petEpStart` so, dass die EP seit dem Schlüpfen zur Stufe passen (`logic.gewachsen_fuer`, `repository.wachstum_setzen`) — danach wächst er normal weiter, auch ein Bestandsdrache; `GET/PUT …/pets/{critter_id}` liefern dazu `waechst`/`stufe`/`gewachsen`. Bedienung: `PetArtWahl.tsx` (CritterFenster) zweite Auswahl „Wachstum“. `POST …/pets/saubermachen` (`motor.sauber`, `repository.spuren_alle_weg`) löscht alle `PetHaeufchen` der Kampagne außer Näpfen und schickt allen Tablets die neue Liste; Knopf „Alles sauber machen“ mit Bestätigung im Einstellungen-Fenster.

## Futternapf, Heilung und Zutraulichkeit (12.11.2026)

Mark: Füttern legt einen Napf hin, der liegen bleibt, bis ein Drache ihn leer frisst; heilt 3 Schlagschaden; jeder darf füttern/streicheln; Zutraulichkeit je Spieler (Streicheln +1 höchstens alle 5 Min, Füttern +5, unsichtbar). Gegenstand-Flag `istTierfutter` (Checkbox „Tierfutter“ im Bearbeiten-Formular bei Verbrauchsgegenständen). Route `POST /api/campaigns/{cid}/pets/fuettern/{item_id}` (nur Spieler, eigener Besitz, Stapel −1 bzw. Einzelstück in den Mülleimer; Ausnahmeliste `test_zugriffsschutz.py`) → `PetHaeufchen` mit `art: napf`, unten auf dem eigenen Schirm. Frontend: Knopf „Füttern“ in `GegenstandKachel`, Napf als `.pet-napf` (nicht antippbar), Drache läuft hin (`napfAmBoden`, auch Baby), frisst wie eine Seite und meldet `wegmachen` mit `petId` → `motor.wegmachen` heilt (`critter_heilen`) und erhöht Zutraulichkeit des Fütternden. Zutraulichkeit: Kante `(PC)-[:ZUTRAULICH {wert, zuletzt}]->(Critter|Gegenstand)`, `repository.zutraulichkeit_erhoehen`; WS `{typ: streicheln}`. Wirkung der Zutraulichkeit noch offen. Schwellen getauscht (Mark): Burgermenü ab 8 EP, Wolkenlauf ab 13 EP. Sprite `docs/assets/critter-pet/napf.py` → `public/pets/napf.png`.

## Drachen schlüpfen aus dem Ei und wachsen mit EP (12.11.2026)

Mark: Drache fängt als Ei an (5–10× antippen, jeder am Tisch), Baby läuft nur unten/frisst/Häufchen, ab 3 EP der heutige Drache. Daten am Critter: `petStufe` (`ei`|`geschluepft`; fehlt = Bestand, bleibt groß und kann alles), `petTipps`/`petTippsNoetig` (zufällig 5–10), `petEpStart` (EP des Critters beim Schlüpfen). `pets/repository.py::art_setzen` legt das Ei nur an, wenn ein Critter ohne Stufe zum ersten Mal einen Drachen bekommt (Farbwechsel/Abwählen behält die Stufe), `ei_tippen` zählt und schlüpft. `pets/logic.py`: `stufe()`, `faehigkeiten()` (klettern/niesen/springen ab 3 EP, Burgermenü ab 8, Wolkenlauf ab 13 — Mark 12.11.), `risse()`. Pet-Dict trägt `stufe`, `kann`, `risse`; WS `{typ: tippen}`. Ei wandert nicht (`_ziel`, Verweildauer). Frontend: `EiFigur` (wackelt, hopst beim Tippen, `schluepfen.png`), Baby-Sheets unter `public/pets/<art>/baby/` (+`hut_*` mit Eierschalen-Hütchen bis zum ersten Fressen/Schlafen), `PetBewegung.kann` sperrt Fähigkeiten, Baby schläft auch am Boden; Stufenwechsel → gleiche Stelle (`startMitte`). Sprites: `docs/assets/critter-pet/drache_jung.py` + `jung_exportieren.py`. Tests in `test_pets.py`, Browser-Harness geprüft.

## Bärbel fliegt zum Vorlesen heim (12.11.2026)

Mark: Bibelverse nur beim Besitzer. `pets/motor.py`: Lesung wird nur erzeugt, wenn der Besitzer online ist; ist Bärbel woanders, bekommt das Tablet statt `lesung` nur `heim: true` (`_als_dict`), `flug.ts::heim()` beendet den Besuch → sie fliegt bei der nächsten Entscheidung raus, `_ziel()` schickt sie direkt zum Besitzer, dort kommt die Lesung mit der Ankunft. Verweildauer-Verlängerung nur noch beim Besitzer. Test `test_baerbel_fliegt_zum_vorlesen_heim`.

## Ki-Tama-Beschwörungen nicht mehr unter Begleiter (12.11.2026)

Mark: Ki-Tama-Beschwörungen sollen Spieler nicht im Begleiter-Bereich sehen. `entities/repository.py::eigene_critter` (`GET …/critter/meine`) liefert nur noch Critter mit `BEGLEITET`-Kante zum Spieler, nicht mehr über `Gegenstand.beschworenerCritterId`. Beschwörungen bleiben im Kampf unter „Deine Beschwörungen“; Besitzer-/Sichtbarkeitsregel (`critter_besitzer`) unverändert.

## Eisdrache und Blitzdrache als Pet-Arten (12.11.2026)

Mark (Critter „Wolke Salamander“ = Babydrache, nur silberblau): zwei neue Pet-Arten `eisdrache` (blauer Körper, silberner Bauch/Mähne, spuckt Eis) und `blitzdrache` (silberner Körper, blaue Mähne, spuckt Blitze), wählbar am Critter wie der Drache. Gleiche Figur/Frames: `docs/assets/critter-pet/drachen_varianten.py` (Paletten + Atem-Sheets im `feuer.png`-Format), Export `sprites_exportieren.py <ziel> <art>` → `frontend/public/pets/<art>/`; Entwurfstafel `wolkensalamander_entwurf.py`. Frontend: `istDrache()`/`atemVon()` in `pets/api.ts`, `Masse.atem` steuert Angriffsart (`feuer`/`eis`/`blitz`) und Spur (Eis → neue Spur `frost` = Raureif am Display, wegwischen wie Ruß; Blitz → `brand`). Blitz verrußt getroffene Drachen (wie Bärbels Blitz), Eis lässt sie kurz bereift bibbern (`data-makel="eis"`), Bärbel erschrickt bei allem. Bärbel zielt/schleimt auf alle Drachen-Arten. Backend: `PET_ARTEN`, `SPUR_ARTEN` += `frost`.

## Verrußter Drache schüttelt den Ruß ab (12.11.2026)

Mark: nach Bärbels Blitz wurde er einfach wieder normal — er soll sich irgendwann schütteln, Ruß fällt zu Boden. `bewegung.ts`: `verkohlen()` (über `PetSteuerung.verkohlen`, ausgelöst in `PetOverlay` bei `hit.art === "blitz"`) setzt `russ = 1`, Schütteln frühestens nach 7–20 s bei der nächsten Entscheidung, spätestens vor dem Weiterziehen; Zustand `schuetteln` (1,9 s, Pose wackelt wie nasser Hund, Animation `klettern`), Ruß blendet aus, ~45 `Flocke`n fliegen ab, fallen per Wurfparabel zum unteren Rand, liegen 5 s, verblassen. Filter inline aus `Darstellung.russ`, 56 `.pet-russ`-Elemente. Nur Optik, nichts gespeichert.

## Drache läuft auf Wolken, Bärbel wiederholt sich nicht (12.11.2026)

Mark: am Tablet liegt das Charakterblatt oben, der Drache kam nie hin — chinesische Drachen laufen auf selbst erzeugten Wölkchen durch die Luft. `bewegung.ts`: Zustand `wolkenlauf` (Ziel = Fläche außer Sprungweite, bevorzugt obere 60 %; Boden 30 %, Fläche 22 % je Entscheidung), Fußbahn als quadratische Bézier (zu steil → seitlich ausholen), 85 px/s, Nase folgt der Steigung (±28°), alle 280 ms Wolke abwechselnd unter Vorder-/Hinterpfote, 650 ms „Rufen“ am Anfang; Ziel weg → fällt. `Darstellung.wolken`, `PetOverlay` mit 10 Wolken-Elementen. Sprite `docs/assets/critter-pet/wolke.py` → `drache/wolke.png` (14×110 ms: aufpuffen, Locke dreht, zerfasern). Bärbel: Intervall 15–45 min; `vorlesen.py` merkt sich die letzten 12 Stellen je Kampagne, gibt der KI zufälliges Leitbild/Buch plus „nicht wiederholen“-Liste, Wiederholung → anderer fester Vers (jetzt 11).

## Bärbel liest im großen Buch, ohne Kommentar (12.11.2026)

Mark: Buch soll groß werden und sich aufschlagen, der Text steht IM Buch (keine Tafel/Sprechblase), keine frechen Sprüche — nur (gern umformulierte) Bibelverse, gern Altes Testament, alte/elegante Schrift. `pets/vorlesen.py`: Schema nur noch `stelle` + `zitat` (Luther-Ton, wörtlich oder behutsam auf die Lage umformuliert, keine Namen/Technik), Fallback 6 echte Verse. Frontend `pets/BaerbelBuch.tsx` + `baerbel-buch.css`: Pixel-Bärbel fliegt zur Mitte und klappt zu, an ihrer Stelle wächst ein HTML-Buch (Farben der aktuellen Gestalt, `Darstellung.gestalt`) zugeklappt auf, Deckel schwingt in 3D auf, Vers erscheint Wort für Wort; kurzer Vers rechts mit Fraktur-Initiale, links Stelle + Zierde, langer Vers auf beide Seiten verteilt; Schrift passt sich per Binärsuche an. Antippen: zu, schrumpft auf die Pixel-Bärbel, `zuklappen()`. Schriften selbst gehostet unter `frontend/public/fonts/` (IM Fell English, UnifrakturMaguntia, OFL). Alte Tafel `.pet-lesung` und Tentakel-Peek entfernt.

## Bärbel liest vor, Pets treffen sich, Spuren im Kampf weg (11.11.2026)

Mark: Lesung etwa alle 15 Minuten, nur wenn Spieler da sind, groß und aufgeschlagen, bis zum Antippen; Bibelzitat per KI aus Ort, Anwesenden und Events am Ort. `pets/vorlesen.py` (ein Aufruf je Lesung, Fallback ein echter Vers). Uhr zählt nur Anwesenheit (`lesen_takt`, 13–17 min), nicht im Kampf, nicht ohne Leitung. Ungelesenes überlebt die Pause und hält sie auf dem Tablet (`HOECHSTE_VERWEILDAUER` schiebt sie nicht weg). Antippen oder die Tafel schickt `gelesen`.

Zusammentreffen auf demselben Bildschirm: Drache dreht sich zu Bärbel und der Feuerkegel verwandelt sie; ihr erster Blitz zielt meist auf ihn (verkohlt, CSS); Tentakel klatscht auf ihn (Schleimkleckse). `treffen.ts`.

Spuren (Häufchen, Seiten, Brand, Schleim) werden im Kampf und bei abgedrehten Pets leer geschickt, nicht gelöscht, und danach wieder eingeblendet.

## Vorschaubilder: Übersichten laden nur noch kleine Bilder (11.11.2026)

Mark: „jetzt wo ich allem Bilder gegeben habe lädt alles sehr lang“ (uploads auf bebop ~530 MB, 76 Dateien > 3 MB). Neu `backend/app/bilder/vorschau.py`: `GET /uploads/_vorschau/{128|480}/{kampagne}/{datei}` baut beim ersten Abruf ein WebP (Zahl = kürzere Bildseite) und legt es unter `uploads/_vorschau/` ab; kleine Bilder/animierte GIFs kommen als Original. Route steht in `main.py` VOR dem `/uploads`-Mount. `/uploads` selbst jetzt mit `Cache-Control: immutable` (`CachendeUploads`, Dateinamen sind UUIDs). Frontend: `shell/vorschau.ts` → `vorschau(url, "kachel"|"klein")` plus `loading="lazy"` in allen Kachel-/Listenbildern (Gegenstände, PC/NPC/Orte/Events/Fraktionen/Nebenfiguren, Begleiter/Critter, Drohnen, Shop, Lexikon, Rassen, Werkbank, Kontakte/Messenger, Galerie-Daumen, Battlemap-Token). Detailansichten, `BildGross`, Mitteilungs-Pushs und Battlemap-Hintergründe bleiben beim Original. Doku: `docs/api/bilder.md`. Tests: `backend/tests/test_bild_vorschau.py`.

## Gegenstände-Übersicht: Standard „Alle Besitzer“ + Reiter „Vorlage“ (11.11.2026)

Mark: oben stand „Nur Vorlagen“, unten aber „Am Körper“/„Mitgeführt“ vorgewählt — widersprüchlich. `items/GegenstaendeUebersicht.tsx`: `besitzerFilter` startet jetzt leer (= „Alle Besitzer“), die einmalige Bereichs-Vorauswahl ist der „Vorlage“-Reiter; existieren keine Vorlagen, fällt sie auf `standardAuswahl` (Am Körper/Mitgeführt) zurück.

## Desktop-Pets abdrehen, im Kampf automatisch weg (11.11.2026)

Mark: „Schalter, mit dem ich die Pets abdrehen kann … grundsätzlich will ich nicht, dass die Pets im Kampf rumlaufen … erst wieder aktivieren, wenn der Kampf vorbei ist“. Neue Kampagneneinstellung `petsAktiv` (Default an, `EINSTELLUNGEN_DEFAULTS`), Schalter „Desktop-Pets aktiv“ unter Einstellungen → WEITERE. `pets/repository.py::pets_pausiert` (aus ODER `:Kampf` vorhanden) → `motor.abgleich` behandelt dann alle Pets als nicht vorhanden (verschwinden sofort, kommen danach beim Besitzer wieder). Sofortiger Abgleich beim Umschalten (`einstellungen_aendern`) und bei Kampf beginnen/beenden (`kampf/routes.py::_pets_abgleichen`), sonst spätestens im 20-s-Takt. Spuren bleiben gespeichert und sind im Kampf ausgeblendet (siehe oben). Test `test_pets.py` (17 passed), gegen lokale Neo4j: Kampf → pausiert, danach frei, Schalter aus → pausiert.

## Bärbel: fliegendes Buch als Pet an einem Gegenstand (11.11.2026)

**Pets spielen mit den Spuren, Blitz variiert (11.11.):** Mark: „kann der Drache das Papier fressen, wenn er daran vorbeiläuft, oder der Tentakel den Kot ins Buch ziehen?“ und „cool, wenn der Zauber variieren würde“. `Umgebung.spuren()` liefert liegende Spuren aus dem DOM (`.pet-haeufchen[data-id]`, ohne segelnde/fallende `data-fliegt`). Drache: läuft gezielt zu Seiten auf seiner Ebene (Boden/Fläche), bleibt stehen, wenn eine vor dem Maul liegt → Zustand `fressen` (neues Sprite `drache/fressen.png`, 16×90 ms: schnuppern, Maul auf, kauen, schlucken), Seite hüpft in Frame 3–5 ins Maul, danach läuft er weiter. Bärbel: fliegt zu einem Häufchen, positioniert sich so, dass die Tentakelspitze beim Klatschen genau trifft (peilt bei Scrollen nach), Häufchen folgt der Spitze (`tentakelSpitzen` Frame 33–37) in den Spalt, kein Schleim. Gemeinsam: `Darstellung.greift` → modulweites `gegriffen` in `PetOverlay`, dem die Spur statt ihrem Element folgt; Meldung `fressen` → `wegmachen`. Blitz: Einzel-, Gabel- (2 Ziele) oder Kettenblitz (3 Sprünge à 230 ms), Ziel zu 55 % ein Wort/Kästchen, sonst beliebige Richtung (meist unten, auch waagrecht/hoch); jeder Einschlag ein Brandfleck. Node-Sim: Drache frisst, Bärbel holt Häufchen (Bahn endet im Spalt).

**Tentakelmonster und Blitz (11.11.):** Mark: „Animation, bei der ein Tentakelmonster versucht zu entkommen … hinterlässt feuchte Schmierflecken am Display wie das Feuer“ und „die Blitz-Animation, die was verbrennt“. Tentakel: zugeklappt rattert sie, Schließe springt auf, Spalt mit glühenden Augen, Tentakel tastet heraus, klatscht runter (Schleimspritzer), wird zurückgerissen, Buch knallt zu (`baerbel_effekte.py` → `tentakel_{1..3}.png`, 44 Frames à 80 ms, eigene 128×120-Leinwand inkl. Buch; `Darstellung.effekt` mit `ersetzt`, Figur dabei `opacity 0`, bleibt greifbar). Beim Klatschen meldet sie Spur `schleim` (Backend `SPUR_ARTEN`): grüner Klatscher mit Tropfnasen/Glanz, prozedural (`schleimBild`), wegwischen wie Brandfleck (`Brandfleck` mit `art`). Blitz (`zaubern`): aufklappen, leuchten (`data-leuchtet`, 900 ms), SVG-Zickzack mit Seitenast flackert 650 ms zum Einschlag (meist schräg unten, 220–520 px) samt Lichtblitz, dort Spur `brand` (Ruß vom Drachen), Rückstoß, zu. Je alle 45–130 s. Sim 8 min ohne NaN, Harness: Blitz + Flecken geprüft.

**Seiten bleiben an Wörtern hängen (11.11.):** Mark: „öfter mal an Wörtern usw. hängen bzw. liegen bleiben und erst zu Boden fallen, wenn man die Seite wechselt“. Eine frische Seite (`frisch` = nicht schon beim Verbinden vom Server mitgebracht, `PetOverlay.bekannt`) holt beim Lossegeln einmal die Flächen (`umgebung().flaechen()`, Text-/Kastenkanten) und bleibt auf jeder überquerten Kante mit `LANDE_CHANCE` 0,7 liegen: zerknittert, hängt per Anker am Element, meldet `verschieben`. Element weg (Bereichswechsel) → segelt ohne Halt zu Boden. Im Browser-Harness: 6 von 8 Seiten auf Text/Kacheln, 2 am Boden, nach Bereichswechsel alle 8 unten.

**Wabernde Verwandlungswolke (11.11.):** Mark: „intensiver oder länger, die könnte ruhig ein wenig wabern“. `verwandeln.png` jetzt 32 Frames à 70 ms (≈2,2 s, vorher 1,1 s) auf eigener 112-px-Leinwand mittig über dem Buch (`BAERBEL.verwandeln.groesse`): aufquellen, 22 wabernde Blasen kreisen mit Glanzkuppen, rosa Wirbel im Kern, funkelnde Sterne, Zerfall in aufsteigende Funken; Gestaltwechsel bei Frame 16, Zittern davor 600 ms.

Idee von Marks Frau (sprechende Bibel/Zauberbuch „Bärbel“). `petArt` jetzt auch am `Gegenstand` (SL: Item-Bearbeitung → gemeinsame `pets/PetArtWahl.tsx`, auch im `CritterFenster`; `PET_ARTEN` mit `fuer`). `pets/repository.py::pets_der_kampagne` per `UNION`: PC mit `BESITZT`, nicht `weggeworfen`, nicht (verschachtelt) in verschlossener Kiste — gegen lokale Neo4j geprüft. `art_lesen/setzen` nehmen Critter ODER Gegenstand. Frontend: `pets/flug.ts` (`FlugBewegung`, Schnittstelle `PetSteuerung`): rein/raus in beliebiger Höhe oder oben, schweben zu / flattern offen, auf-/zuklappen, auf Flächen ruhen, Verwandlung zwischen 3 Gestalten (Wolke), Blinzeln, Seiten verlieren (Spur `seite`, segelt zu Boden; `FALLENDE_SPUREN`), Freuen, Packen/Werfen mit Luftwiderstand. Sprites `docs/assets/critter-pet/baerbel_*.py` → `frontend/public/pets/baerbel/`. Node-Sim (6 min, keine NaN, max 6,5 px/Frame), `test_pets.py` 16 passed, `tsc -b` sauber. Wiki [[critter-pet]].

## Spieler sieht seine Critter bei den Begleitern (11.11.2026)

Mark: Testcharakter hat einen Critter zugeordnet, der taucht bei seinen Begleitern nicht auf. Ursache: der Begleiter-Bereich der Spieleransicht (`SpielerAnsicht.tsx`) lud nur `begleiterApi.liste` (Sprite/Geist-`Begleiter`-Knoten); Critter sind seit 20.09. `Person{istCritter}` und kamen dort nie vor (live geprüft: „Baby Drache“ hing korrekt per `BEGLEITET` am gespielten PC). Neu: `GET /api/campaigns/{cid}/critter/meine` (`entities/repository.py::eigene_critter`, beide Besitzpfade wie `critter_besitzer`: `BEGLEITET` ODER Ki-Tama mit `beschworenerCritterId`, Sichtbarkeit egal; SL → leer). Spieleransicht zeigt sie als `begleiter/CritterKachel.tsx` (Bild, Fenster mit Charakterblatt nur lesend) vor den Begleitern; Überschrift „Critter, Sprites, Geister und Verbündete“. `tsc -b` sauber, Route im OpenAPI.

## Critter-Pet: Drache läuft über die Party-Tablets (11.11.2026)

**Häufchen am Element, Ruß am Display (11.11.):** Mark: Häufchen sollen „am HTML-Element hängen und runterfallen, wenn man die Seite wechselt“; Brandflecken „am Display“. `HaeufchenAmElement` sucht beim Auftauchen per `elementsFromPoint` (3 px unter dem Aufliegepunkt, Pet-Ebene/body/#root ausgenommen) das Element darunter, merkt den Versatz und folgt ihm pro Frame (Scrollen, Layout); Element weg/`display:none` → Fall mit Schwerkraft, unten Platsch, WS `verschieben` (`repository.haeufchen_verschieben`, y=1). Nichts darunter nach 2,5 s (z. B. Neuladen in anderem Bereich) → fällt auch. Brandfleck jetzt prozedural pro id (`russBild`: Grauschleier, dunkler Kern, Krümel, Anlauffarben, Glanzstreif) mit Maske + `backdrop-filter` (Inhalt dahinter verschwommen/abgedunkelt) — sieht aus wie Ruß auf der Scheibe; 76×46 px, Position fix wie bisher. `brand.png` wird nicht mehr benutzt. Harness geprüft: Häufchen auf Text/Kachel folgen einer 60-px-Verschiebung, fallen beim Bereichswechsel und melden `verschieben`; Backend-Test dazu (14 passed).

**Burgermenü-Ausflug (11.11.):** Mark: „links nicht am Bildschirmrand, sondern am Burgermenü außen raufklettern, zu einem Menüpunkt, den aufklappen und sich draufsetzen/-legen, z. B. schlafen“. Ab Tablet-Breite (Symbolspalte sichtbar, kein Popup offen) liefert `umgebung()` `links` (= rechte Kante `.cl-menue-tafel`) und `menuePunkte()` (`.cl-bereich`). Bodengrenze links = Spaltenkante (`klemmeX`); statt linkem Bildschirmrand klettert er an der Spalte bis knapp über einen zufälligen Eintrag, setzt `data-pet-vor="true"` (gleiche Optik wie `data-vor` in `commlink.css`, aber React verwaltet es nicht → der Antipp-Zustand der Shell bleibt unberührt, es wird nichts gewechselt), hüpft mittig auf den herausragenden Teil und schläft dort (60 %, 30 s–5 min) oder sitzt; später springt er runter. `menueNachsehen()` klappt zu, sobald er weder drauf ist noch hinwill; `aufraeumen()` beim Unmount. Popup geht auf → Fläche weg → er fällt runter. Echt im Browser geprüft (Harness mit echter `CommlinkShell` + `PetOverlay`): Klettern, Herausziehen, Draufschlafen, Spieler-Tippen auf anderen Eintrag normal, Anklicken weckt → er springt runter, Eintrag klappt zu. Sim: 44 Ausflüge/2 h, auf/zu immer paarig.

**Packen, 2. Nachbesserung (11.11.):** Mark: „meistens zittert er nur und folgt meiner Maus nicht“. Zwei Ursachen: (1) wer vor Ablauf der 3 s losgezogen hat, brach das Packen ab — jetzt bricht Bewegung nichts mehr ab, die Fingerposition wird gemerkt (`fingerMerken`) und er springt beim Packen dorthin; vorzeitig gezogen und losgelassen = weder Packen noch Streicheln. (2) In Sprung, Übergang, Niesen und beim Hinauslaufen ließ er sich gar nicht greifen — jetzt überall außer im Wurf und nach gemeldetem `raus`; die Zeitbasen (`sprung/uebergang/kletterei.t0`, `niesenStart`) werden beim Abbrechen um die Haltezeit verschoben. Echt im Browser geprüft (Harness mit gemockter WS-Leitung um die echte `PetOverlay`): Maus sofort losziehen → gepackt und folgt, Wurf nach rechts → `raus`; Touch 8/8 zu Zufallszeitpunkten, auch beim Klettern, Seite scrollt nicht.

**Packen am Tablet (11.11., Nachbesserung):** Mark: „er zappelt, aber ich verschiebe meistens den ganzen Screen“ — `touch-action: none` griff am Tablet nicht verlässlich (Browser entscheidet beim Aufsetzen übers Scrollen und schickt dann `pointercancel`). Jetzt zusätzlich nicht-passive `touchstart`/`touchmove`-Listener mit `preventDefault` direkt an `.pet-figur`; Pointer-Ereignisse kommen weiter an. Wackel-Toleranz während der 3 s 14 → 40 px.

**Packen und Werfen (11.11.):** Kurz antippen = streicheln (jetzt beim Loslassen statt beim Aufsetzen). 3 s draufbleiben (`PACKEN_MS`) → er zappelt immer stärker, dann gepackt: hängt am Finger, pendelt mit, Beine strampeln. Loslassen → Wurf mit dem Schwung der letzten ~120 ms (Schwerkraft, Drehung), landet auf einer Fläche (beim Loslassen einmal erfasst) oder dem Boden; fliegt er seitlich aus dem Bild, meldet das Tablet `raus` und der Server schickt ihn zum nächsten Party-Mitglied. Finger rutscht vor Ablauf >14 px weg → nichts passiert, er macht weiter wie vorher. `.pet-figur` hat `touch-action: none` und kein Kontextmenü. Simuliert: Antippen, Packen nach 3 s, Wurf nach rechts raus, Fallenlassen auf eine Fläche, Abbrechen.

**Feuer länger, Brandfleck größer, Schlaf bis 5 min (11.11.):** `feuer.png` 16 Frames (wachsen/lodern/zerfallen), `niesen.png` 22 Frames mit offenem Maul während des Feuers; Brandfleck prozedural 32×18 statt 16×9 (`brand_bild()`), Wischen braucht ~450 px. Schlafen auf einer Fläche jetzt 30 s–5 min, Besuchsende wird dahinter geschoben; Antippen weckt ihn (Freuden-Hüpfer). Server-Notbremse `HOECHSTE_VERWEILDAUER_S` 300 → 600 s, sonst hätte der Server ihn mitten im Schlaf weitergeschickt.

**Feuerniesen + Häufchen auf Flächen (11.11.):** Er niest ab und zu Feuer (`niesen.png` 14 Frames, `feuer.png` 8 Frames am Maul-Anker `sprite.json.maul`), frühestens alle 25–55 s, nur im Stehen. Wo das Feuer hinreicht, entstehen 1–2 Brandflecken; die bleiben wie Häufchen liegen (`PetHaeufchen.art = "brand"`, Bestand ohne `art` = Häufchen, max. 12 je Art und Bildschirm, `logic.SPUR_ARTEN`) und gehen nur durch Wischen weg (Finger drauf, ~320 px reiben, wird dabei blasser; `Brandfleck` in `PetOverlay.tsx`). Häufchen gibt es jetzt auch oben auf Text/Kästchen (Position als Bildschirm-Anteil — wandert beim Scrollen nicht mit dem Wort mit). `test_pets.py` deckt die Brand-Art ab.

**Übergänge, mühsames Klettern, Laufen auf Wörtern/Linien/Kästchen (11.11.):** `bewegung.ts` neu: Orte sind Boden oder `Flaeche` (beliebige `Quelle` mit `rechteck()`). `PetOverlay.umgebung()` liefert Flächen aus Textzeilen (Range-Rechtecke, max. 400 Textknoten) und Kästen (`button, input, img, hr, h1–h4, table, .fn-fenster, .cl-roehre, .dot-reihe` (neue Klasse in `DotPool`), Punkte, `*kachel*`, `*karte*`); nur wenn per `elementsFromPoint` wirklich sichtbar oben, mit offenem Popup nur innerhalb des obersten. Er hüpft von Fläche zu Fläche (hoch bis 240 px, seitlich bis 450 px), fällt, wenn sie wegscrollt/verdeckt wird. Übergänge interpoliert: an die Wand drehen (420 ms), über die Kante hochziehen (750 ms), Absprung dreht aus der Wand aus, Landung federt ein. Klettern in Klimmzügen (22–32 px, Nachgreifen, alle 4–6 Züge Rast mit Wackeln, gelegentlich abrutschen, ab dem 3. Zug Schweißtropfen); Kletter-Sprite mit zusammengekniffenen Augen, Frames laufen nur beim Zug. Simuliert 15 min (Popup zu, Scrollen): keine NaN, größter Positionssprung 17,5 px/Frame (im Sprung), Popup-Aufstieg ~15 s.

**Klettern und Springen (11.11., Mark: „nicht nur unten am Rand, auch wo rauf klettern oder springen“):** Bewegung als Zustandsautomat in `frontend/src/pets/bewegung.ts` (`PetBewegung`, ohne React/DOM; Umgebung = Bildschirm + offene `.fn-fenster`). Er springt auf niedrige Popups (bis 240 px über Boden), klettert an der Seite höherer Popups hoch (Sprite gedreht, Füße an der Wand) und steigt oben drauf, läuft auf der Oberkante, schläft dort einmal pro Besuch (Zzz), springt wieder runter; klettert auch am Bildschirmrand hoch, hängt kurz und springt ab; kleine Hüpfer am Boden. Popup zu → er fällt runter. Raus nur über den Boden. Ebene jetzt z-index 210 (über Fenstern 200, unter Ansagen/Bestätigungen ab 500). Neue Sprites `sprung` (6), `schlafen` (24), `z.png`; `sprite.json` liefert `fussLuft`. Simuliert (10 min Spielzeit, ohne NaN/Ausreißer), am Tablet nicht selbst gesehen.

**Nachbesserung nach Marks erstem Test (11.11.):** Pet und Häufchen sind `div role="button"` statt `<button>` — die globale Button-Optik (`index.css`, `button:hover` schlägt `.pet-figur`) machte ein sichtbares Kästchen. Laufen hat 24 statt 10 Frames, kleinere Welle, und die Welle läuft jetzt vom Kopf zum Schwanz (vorher Richtung Kopf = sah aus wie rückwärts zischen und zuckte). Idle ebenso 24 Frames. **Zweite Nachbesserung (11.11.):** auch die Kopf→Schwanz-Welle wirkte am Tablet „wie ein Tornado im eigenen Fenster“. Mark: die Figur darf sich im Rahmen nicht fortbewegen, nur der Rahmen wandert. Jetzt steht die Körperform (S-Kurve) im Rahmen still, `drache_final.frame(welle=…)` trennt Körperform von Bein-/Mähnen-Phase; Laufen = 16 Frames à 70 ms, nur Beine tapsen (Fuß hebt sich), leichtes Wippen, Quaste/Schnurrhaare wehen. Mark: „jetzt schaut es wie gehen aus“ — danach auf 32 Frames à 35 ms verdoppelt (gleicher Takt, flüssiger).

Erste Ausbaustufe von Planpunkt 15, Wiki [[critter-pet]], API `docs/api/pets.md`. SL stellt im `CritterFenster` „Pet auf den Tablets“ auf „Kleiner Drache“ (`petArt` am Critter-Knoten, `PUT …/pets/{critterId}`). Ist der Critter per `BEGLEITET` an einen PC gebunden und dessen Spieler eingeloggt, läuft das Pet unten über den Bildschirm (`pets/PetOverlay.tsx`, z-index 150 unter den Fenstern). Modul `backend/app/pets/`: `motor.py` hält im Prozessspeicher, auf welchem Tablet es ist; Tablet meldet „raus“ am Rand, Server schickt es nach 3–12 s zum nächsten eingeloggten PC derselben Party (Gegenseite rein), nie zur SL; Takt 20 s gleicht DB/Party ab, 5 min ohne Meldung → weiter. Streicheln = Hüpfer + Herzen (nur lokal). Häufchen (`PetHaeufchen`-Knoten, je Bildschirm max. 12) bleiben liegen, Antippen wischt sie weg — Annahme, Mark hat die Häufchen-/Werfen-Fragen offen gelassen. Sprites prozedural: `docs/assets/critter-pet/sprites_exportieren.py` → `frontend/public/pets/drache/` (idle/lauf/freuen, Häufchen, Herz). Noch nicht: Schlafen, Essen, Feuer-Rülpser, Traurig, Popups hochklettern, Bedürfnisse. Tests `tests/test_pets.py`, `tsc -b` sauber.

## Tutorial-Shop: KI-Verkäufer-Kommentar entfernt (11.11.2026)

Mark nach ein paar Einkäufen: das Popup „⌬ Verkäufer-Kommentar“ beim Schließen des Tutorial-Shops stört nur und ist nicht lustig. `TutorialShopPopup.tsx` sammelt keine Session-Käufe mehr und ruft beim Schließen keine KI mehr auf; Popup weg. Backend-Route `POST …/tutorial/kommentar` und `haendlerApi.tutorialKommentar` bleiben ungenutzt stehen. Nur Frontend, `tsc -b` sauber.

## NPC-Inventar: Upgraden mit Auswahl und Ausbau (10.11.2026)

Mark: NPCs bekommen keine Augments. Chrom-Einsetzen am NPC lief schon (05.11.). Der Werkbank-Knopf „🔩 Upgraden“ in `PCInventar.tsx` (06.11.) nahm aber blind das erste freie Upgrade ohne Passt-Prüfung, tat ohne freies Upgrade gar nichts und konnte nicht demontieren. Jetzt öffnet er ein Fenster mit `AugmentTraegerPanel` (wie die Werkbank): montierte Upgrades antippen = demontieren/reparieren, passende freie aus dem Besitz der Person = einbauen. Backend unverändert (GM darf beides). Gilt auch im Kampfmenü-Inventar. Nur Frontend, `tsc -b` sauber.

## Kampfmenü: Inventar aus dem NPC-Kampfbogen (10.11.2026)

Mark will mitten im Kampf Drogen/Heiltränke eines NPC schlucken lassen. `Kampfkarte` hat die Prop `zeigeInventar`; im SL-Kampfmenü (`Kampfmodus.tsx`, Fenster „Kampfwerte“) steht neben „Ganzer Bogen“ jetzt „Inventar“ → Fenster mit `PCInventar` genau dieser Person (Schlucken-Knopf an Drogen war dort schon). Abgerechnet wird serverseitig beim Besitzer des Gegenstands (`item_schlucken` → `get_owner_person_id`), also immer beim richtigen NPC. Schließen lädt die Kampfkarte neu. Nur Frontend, `tsc -b` sauber.

## Nebenfigur-Fenster: Händler direkt machen (10.11.2026)

Mark fand im Übersichtsreiter keine Händler-Optionen (die gab es nur, wenn sie schon Verkäufer war). `NebenfigurDetail` hat jetzt immer einen Abschnitt „Händler“: „🏪 Als Händler an einen Laden stellen“/„Anderen Laden wählen“ (Fenster mit allen Orten, Läden markiert; setzt `istHaendler` + `haendlerApi.standortSetzen`, das macht einen Ort zum Laden), Reparatur-Schalter, „Vom Laden nehmen“ (Bestätigung, Standort null + `istHaendler=false`, Ort bleibt Laden). Aktueller Laden aus `haendlerApi.alle` + Tutorial-Shop. Nur Frontend, `tsc -b` sauber.

## Nebenfiguren als Händler (10.11.2026)

Mark: nicht jeder Händler braucht ein Charakterblatt. Verkäufer-Auswahl in `OrtLadenFenster.tsx` markiert Nebenfiguren „(Nebenfigur)“ (sie standen schon drin — Ware hängt am Ort, Kauf/Verhandeln lesen keinen Bogen). `NebenfigurDetail` zeigt bei `istHaendler` den Händler-Hinweis und den Schalter „🔧 Als Reparatur-Händler markieren“ (`bietetReparatur`). Nur Frontend, `tsc -b` sauber, kein Klicktest.

## Nebenfiguren: Platzhalter und Ideenschmiede (10.11.2026)

Leere Kontakt-/Mentor-Plätze sind schon als Platzhalter Nebenfiguren (`spawn.py` setzt `istNebenfigur`, Migration `014_blanko_kontakte_nebenfiguren.cypher` für den Altbestand) — raus aus der NPC-Liste, Kachel „Platzhalter“, `zu-npc` darauf 409. Befüllen durch den Spieler unverändert. Ideenschmiede: `typ "nebenfigur"` in `KiIdeeTyp`/`MassenIdeeTyp`; ✨ KI zeigt dafür Anzahl + „Verbinden mit“ + Beziehung und läuft über den Massen-Job. Leere Beziehung → `beziehung`-Vorschlag der KI je Figur (`nebenfigur_generieren(..., entwurf=True)` gibt `beziehungVorschlag` zurück, `_massen_anlegen` nimmt ihn vor dem Standard). „+ Neue Idee“ legt leere Nebenfigur als Entwurf an; Entwurf öffnet `NebenfigurDetail`. **Verifiziert:** `test_nebenfiguren.py` (19) grün, Migration lokal gelaufen, `tsc -b` sauber. Kein Klicktest.

## Nebenfiguren: Personen ohne Bogen, eigenes Burgermenü (10.11.2026)

Mark: Kontakte, Familie eines NPCs & Co. sollen die NPC-Liste nicht fluten, brauchen aber Rasse, Name, Alter, Beschreibung, Notiz, Bilder, Beziehungen, eine Persönlichkeit („Leitwolf“) und ein paar feste Werte.

`Person` mit `istNebenfigur=true` (kein neues Label), dazu `persoenlichkeit` und `nebenfaehigkeiten` (`[{name, wert}]`, JSON-String in Neo4j wie `bilder`). Eigener Bereich „Nebenfiguren“ (`EntityManager`-Ansicht `nebenfiguren`, `NebenfigurKacheln`/`NebenfigurDetail`); die NPC-Liste fragt `GET /personen?istNebenfigur=false`. Kein Kampf (Teilnehmer-Route 400, `kampf_kandidaten` filtert, Kampfmodus-Auswahl auch). „⇧ Zu NPC machen“ = `POST .../nebenfiguren/{id}/zu-npc`, Einbahnstraße: `_idee_anlegen(..., nebenfigur=)` baut den Bogen in-place, Rasse fix, die freien Fähigkeiten stehen im Stufe-2-Prompt. Kontakt-Plätze aus dem Hintergrund werden jetzt Nebenfiguren (`nebenfiguren/ki.py`, ein KI-Aufruf); nur Mentoren bleiben volle NPCs. Nebenbei: `EntityManager` hält `allePersonen` ungefiltert für Namen/Auswahl — vorher fehlten in der NPC-Ansicht Beziehungen zu PCs. Graph-Rechtsklick öffnet bei Nebenfiguren das eigene Detail.

**Verifiziert:** `tests/test_nebenfiguren.py` (13) grün, Kampf/Kontakte/KI-Suiten ohne neue Fehler gegenüber `main`, Anlegen/Patchen/Filtern gegen die lokale Neo4j, `npx tsc -b` sauber. **Kein Klicktest, kein echter KI-Lauf.** Doku: Wiki `entities/nebenfiguren`, `docs/api/nebenfiguren.md`.

## Battlemap: ALT-Erinnerung hält drei Runden, auch hinter Wänden (09.11.2026)

Mark: ausgegraute ALT-Tokens verschwanden, sobald man sich wegbewegte oder hinter eine Wand ging.

Ursache: `aktualisiere()` und `ansicht()` haben jede physische Erinnerung gelöscht, sobald die Linie vom aktuellen Standpunkt zur letzten Sichtung eine Wand schnitt — bei jedem Kartenzug, nicht nur bei neu gezeichneter Wand.

Jetzt: letzte echte Sichtung bleibt als ALT-Token die laufende Kampfrunde und zwei weitere (drei, wie der EW-Bonus), egal wohin man geht und egal ob eine Wand dazwischen liegt. Hinsehen setzt die Frist neu. Versteckt löscht sofort. Matrix-Ping bleibt wie entschieden: kein Wand-Verfall, kein Drei-Runden-Ablauf, bis zum nächsten Ping oder Hinsehen. Stempel `gesehenRunde` nur intern, nicht in der API.

**Verifiziert:** `tests/test_battlemap_sicht.py` und `tests/test_kampf_karte_fuer.py`, 40 grün. Kein Klicktest.

## Battlemap: Ansicht per Ziehen schwenken, großer Token füllt die drei Felder (08.11.2026)

Mark: Das Bild großer Tokens saß nicht mittig, und „Ansicht verschieben“ machte seltsame Dinge.

- **Ansicht schwenken:** Der Button „Ansicht schieben“ ist weg. Im Modus „Schieben“ schwenkt Ziehen auf der leeren Karte die eigene Ansicht, für SL und Spieler, rein lokal (`ansicht`, nichts in der DB). Erst ab 8 px Bewegung ein Schwenk, sonst bleibt es ein Antippen; nach dem Schwenk 400 ms Klicksperre (`wahlSperre`). Ursache der Seltsamkeiten: das Raster wurde nur für den ungeschwenkten Ausschnitt gezeichnet (leerer Rand beim Schwenken), die Bühne war `overflow: auto` (Scrollbalken tauchten auf, Treffer-Koordinaten ignorierten die Scrollposition). Jetzt `overflow: hidden`, `touch-action: none`, und `hexRasterRechteck(..., x0, y0)` füllt den sichtbaren Ausschnitt aus den vier Bühnenecken.
- **„Grid schieben“ bleibt nur SL:** Es schreibt `originX`/`originY` in die DB und verschiebt Bild, Raster, Wände und Tokens für ALLE, die Zeichenebene (`.bm-skizze`) bleibt dabei stehen. Der Zug folgt jetzt dem Finger 1:1 bei Zoom und 90°-Drehung (`schirmDeltaNachInnen`).
- **Großer Token:** Mitte ist der Schwerpunkt der drei Felder (`schwerpunkt()`), das Bild füllt den Umriss der drei Hex (`umriss()`, 12 Ecken, auf 0,94 eingezogen, als `clip-path: polygon(...)` an einer 4·size-Box). Der Blick-Ring (`ringFelder()`) umgibt alle drei Felder (9 Ringfelder); die Richtung 0–5 kommt aus dem Winkel Schwerpunkt→Ringfeld (`ringRichtung()`), die Pfeilspitze sitzt bei 1,8·size. Sicht und Backend bleiben am Ankerfeld.

**Verifiziert:** `npx tsc -b` sauber, Hilfsfunktionen in Node gegen alle sechs Drehungen geprüft (Umriss immer 12 Ecken, Ring 9 Felder, Einzel-Token liefert dieselbe Richtung wie vorher). Kein Klicktest am echten Tablet — bitte am Spieltisch: Schwenken per Finger/Maus, großer Token mit Blickring.

## Messenger: Chats als Popup und nach letzter Nachricht sortiert (08.11.2026)

**Popup statt Vollbild:** Beim Spieler öffnen Einzelchat und Gruppe jetzt wie bei der SL in einem `Fenster` über der Liste (`msg-huelle msg-gm-chat`), die Liste bleibt dahinter und aktualisiert sich weiter. Name und Schließen stecken in der Fensterleiste (`MessengerChat imFenster` blendet die eigene Kopfzeile aus; `GruppenChat` hat sie nicht mehr). Am Handy füllt das Fenster den Bildschirm und übernimmt die Tastatur-Höhe (`--vv-h`); der Chat darin folgt der Fensterhöhe (`.msg-gm-chat .msg-chat { height: 100% }` unter 600 px). **Am Handy nicht angesehen.** Schließen lädt Liste und Zähler sofort neu. „Zum Chat“ funktioniert unverändert (öffnet das Popup).

**Sortierung:** Einzelchats und Gruppen stehen in einer Liste, der Chat mit der neuesten Nachricht oben. Neu `letzteAktivitaet` an `KontaktResponse` und `GruppeResponse`: Zeit der letzten Nachricht, sonst Anlage des Kontakts/der Gruppe (`kontakte/repository.py::letzte_nachrichten`, Gruppen per `reduce` über die Nachrichten vor der Aggregation, damit die Teilnehmerliste nicht vervielfacht wird). Altbestand ohne Zeit steht unten. Sortiert wird im Frontend (`Messenger.tsx`), leere Plätze aus der Charaktererstellung bleiben oben. Tests: `TestSortierung` in `test_spieler_kontakte.py`, Cypher gegen die lokale Neo4j geprüft.

## „Zum Chat“ im Nachrichten-Popup (07.11.2026)

Neben OK steht bei Chat-Nachrichten (Einzelchat, Spielerchat, Gruppe) ein Knopf **Zum Chat**, für Spieler und SL. Er bestätigt die Mitteilung und öffnet direkt den Chat. Die Mitteilung kennt dafür ihren Chat: neue Felder `chatArt` (`KONTAKT`/`GRUPPE`) und `chatId` am `Mitteilung`-Knoten (`create_mitteilung(chat_art, chat_id)`, leer bei allen anderen Arten und Altbestand → kein Knopf). Bei PC↔PC zeigt `chatId` auf die Kante des **Empfängers** (`spielerkontakt_id`), nicht des Absenders. Frontend: kleiner Vermittler `kontakte/chatZiel.ts` — das Popup ruft `chatOeffnen`, die Hüllen (`SpielerAnsicht`, SL-`Dashboard`) schalten per `beiChatOeffnen` auf „Kontakte“, `Messenger` (Spieler) bzw. `KontakteGm`/`GruppenGm` (SL) übernehmen ihr Ziel per `chatZielAbonnieren`. Ist die Ansicht beim Klick noch nicht eingehängt, hält der Vermittler das Ziel 5 s. Der Einzelchat des Spielers braucht den Eintrag aus der Kontaktliste und lädt sie bis zu 3-mal nach, wenn er fehlt. Tests: Verweise in `test_spieler_kontakte.py`/`test_gruppenchat.py`, Speicherung und Empfänger-Kante einmal gegen die lokale Neo4j geprüft. **Nie im Browser angeklickt.**

## Gruppenchat, Phase 2 (07.11.2026)

Gruppen mit PCs und NPCs gemischt. **Nur die SL legt sie an** (KontakteGm → Fieldset „Gruppenchats“, `GruppenGm.tsx`: Anlegen/Mitglieder im `Fenster`, Chat-Verlauf im `Fenster`, Löschen mit `Bestaetigung`). „Schließen“ (`offen=false`) ist umkehrbar: die Gruppe verschwindet nur für die Spieler. Löschen entfernt auch den Verlauf.

Modul `backend/app/gruppenchat/` (eigenes schlankes Modul wie `mitteilungen`): `(:Gruppenchat {id,campaignId,name,offen})-[:TEILNEHMER {gelesenBis}]->(:Person)`, Gruppennachricht `(:Nachricht)-[:VON]->(:Person)` + `-[:IN]->(:Gruppenchat)` — **ohne `AN`**, deshalb tauchen Gruppennachrichten in keiner Einzelchat-Abfrage auf. Ungelesen pro Teilnehmer über `gelesenBis` (Beitritt setzt es auf „jetzt“: Historie lesbar, zählt aber nicht als ungelesen). `GET .../chat` markiert für Spieler gelesen. `KNOWN_LABELS`/`KNOWN_REL_TYPES` um `Gruppenchat`, `TEILNEHMER`, `IN` ergänzt.

**Namen pro Betrachter** (`gruppenchat/security.py`, reine Funktionen): Spieler sehen NPCs unter eigenem Alias bzw. „Unbekannter …“ (dieselbe `alias_von`-Regel wie im Einzelchat, der echte Name steht in keinem Feld der Spielerantwort), Mitspieler unter eigenem Alias/Charaktername; die SL sieht echte Namen. Portraits hängen an jeder Nachricht. Die SL schreibt als eines der NPC-Mitglieder (`alsPersonId`, Dropdown „Spricht:“, Name über jeder Blase) — ohne NPC in der Gruppe kann sie nicht schreiben, ihr eigener Name taucht nirgends auf. Spieler dürfen `alsPersonId` nicht setzen (403). Spieler sehen nur offene Gruppen, in denen sie sitzen; alles andere ist 404.

**Benachrichtigung** über Mitteilungen (`_benachrichtigen`): Text enthält nur den Gruppennamen, nie einen Absender (eine Mitteilung hat nur eine Empfängerliste für alle). Spieler schreibt → die anderen PC-Mitglieder; zusätzlich die SL (`empfaengerIds=[]`), aber nur wenn ein NPC in der Gruppe sitzt. SL schreibt → die PC-Mitglieder.

**Nebenbei behoben:** Im Einzelchat stand im Popup beim Spieler der echte NPC-Name, wenn die SL als NPC schrieb (`absender_name = npcName`). Jetzt `alias_von(roh)`. Test in `test_spieler_kontakte.py`.

Tests: `test_gruppenchat.py` (32, gemockt: Namensregeln, Rechte, Absender, Benachrichtigung, Verwaltung). Cypher und die ganze HTTP-Strecke (SL, Spieler, Fremder, geschlossen, löschen) einmal gegen die lokale Neo4j durchgespielt — dabei einen Cypher-Fehler gefunden (ORDER BY nach Aggregation). **Nie im Browser angeklickt.** Doku: `docs/api/gruppenchat.md`, Wiki `entities/kontakte-messenger`.

Offen/Ideen: Spieler können keine Gruppen anlegen oder verlassen (Mark: nur SL). Entfernte Mitglieder verlieren den Zugriff, ihre alten Nachrichten bleiben im Verlauf.

## Spieler↔Spieler-Chat, Phase 1 (07.11.2026)

Spieler können untereinander chatten. Kontakt wird wie bei NPCs erst hergestellt, aber ohne SL: ＋ Mitspieler im Messenger (`MitspielerFenster.tsx`) → `POST .../kontakte/spieler-anfrage` legt eine Verhandlung der neuen Art `SPIELER_KONTAKT` an, der andere Spieler bekommt das Zustimmungs-Popup. Bei „Annehmen“ legt `verhandlung/logic.py::_ausfuehren_spieler_kontakt` je Seite eine `KENNT`-Kante PC→PC an (`spielerkontakt_anlegen`, Chat offen, Name bekannt, eigener Alias/Notizen je Seite). Nachrichten, Liste, Ungelesen-Zähler und Chat-UI sind unverändert die des NPC-Messengers (`VON`/`AN` waren schon symmetrisch). Kampagnenschalter `messengerAktiv` gilt mit. Neu in `KONTAKT_FELDER`: `npcPersonType`. Die Anfrage erscheint im eigenen `verhandlung/KontaktanfrageFenster.tsx` (Titel „Kontaktanfrage“, Knöpfe „Kein Interesse“ / „Kontakt austauschen“, keine ¥-Optik); `VerhandlungPopup` delegiert dorthin.

**Privat:** `security.darf_kontakt_sehen` gibt Spielerkontakte nur dem Besitzer der Kante — die SL bekommt weder Liste noch Verlauf (404), schreibt nicht hinein, und die NACHRICHT-Mitteilung geht an `empfaengerIds=[Mitspieler]` statt „an SL“. Daten liegen unverschlüsselt in Neo4j (Idee für später: SL-Einsicht bei Missbrauch, nicht gebaut). Mitspieler-Beschreibung wird nie ausgeliefert; Anzeigename = eigener Alias, sonst Charaktername. `GET .../kontakte/mitspieler` listet nur PCs mit `(:Spieler)-[:SPIELT]`. Doppelte Anfragen (auch gegenläufig) → 409. Tests: `test_spieler_kontakte.py` (25, gemockt) + Cypher einmal gegen die lokale Neo4j geprüft. **Nie im Browser angeklickt**, seit 07.11. live auf bebop.

**Gruppenchat (Phase 2, gebaut 07.11.2026, siehe nächster Abschnitt).** Nur die SL legt Gruppen an, Mitglieder PCs und NPCs gemischt. Modell: `(:Gruppenchat)-[:TEILNEHMER {gelesenBis}]->(:Person)`, Gruppennachricht `-[:IN]->(:Gruppenchat)` statt `AN`. Die SL schreibt als NPC und wählt bei mehreren NPCs per Dropdown, wer spricht. Spieler sehen die anderen mit Portrait wie im Einzelchat (eigener Alias bzw. „Unbekannter …“ je Betrachter). Neue Mitglieder sehen die ganze Historie. Siehe [[docs/wiki/entities/kontakte-messenger]].

## SL-Chatverlauf als Commlink-Fenster im Messenger-Stil (07.11.2026)

Das Verlaufs-Popup in `KontakteGm.tsx` nutzte nicht vorhandene Theme-Variablen (`--hintergrund-karte`, `--akzent`, …) und war dadurch durchsichtig und schwer lesbar. Jetzt `Fenster` mit denselben `msg-*`-Klassen wie der Spieler-Messenger (`NachrichtBlase` exportiert, `absender`/`initial` überschreibbar). NPC-Nachrichten stehen rechts, PC-Nachrichten links mit PC-Namen. Eingabe als Textarea (Enter sendet), Verlauf lädt alle 3 s nach. Alter `.kontakte-gm-chat-*`-Block aus `kontakte-gm.css` entfernt, Fensterhöhe `.msg-gm-chat` in `messenger.css`.

## Messenger: Chatverlauf folgt `chatOffen` statt nur `stufe` (07.11.2026)

SL legt Kontakt von Hand an (Stufe GESEHEN, `chatOffen=true`), Spieler/SL schreiben — Nachricht wird gespeichert und das Popup kommt, aber `GET .../chat` lieferte nur ab Stufe KONTAKT_AUSGETAUSCHT einen Verlauf: „Noch keine Nachrichten“. Senden prüfte `chatOffen`, Lesen die Stufe. Jetzt eine Regel für Liste, Lesen und Senden: `kontakte/security.py::chat_ist_offen` (explizites `chatOffen` gewinnt, nur ein nie gesetztes Feld fällt auf die Stufe zurück). Tests in `test_kontakte_sicherheit.py`.

## Battlemap: kein Burgermenü-Punkt mehr für Spieler (07.11.2026)

Mark: Spieler kommen über „Karte öffnen“ im Kampfmenü in die Karte, der Menüpunkt war überflüssig. `BEREICHE_STATISCH` und der Render-Block in `SpielerAnsicht.tsx` ohne `battlemap`; gespeicherte Layouts mit der ID fallen als unbekannt weg (`sichtbareBereiche`). SL-Menü unverändert. Folge: ohne laufenden Kampf mit angehängter Karte kommt ein Spieler nicht an die Karte. `tsc` sauber, kein Klicktest.

## Kampfende klinkt Rigger UND Decker aus (07.11.2026)

`kampf/repository.py::beende` ruft `hot_loeschen` (vorher nur `matrix_hot_loeschen`): setzt bei allen Personen der Kampagne `matrixHot=false`, `matrixHotRunde=0`, `hotDrohneId=null`, `hotDrohneRunde=0`. Vorher blieb der Rigger über das Kampfende hinweg Hot und war im nächsten Kampf sofort wieder gefaltet im Slot. `beginne` löscht über `beende` ebenfalls. Gegen echtes Neo4j geprüft (Rigger, Decker, Drohne, Unbeteiligter).

## Battlemap: Grid/Bild/Tokens zurück auf rohe Pixel-Koordinaten, keine viewBox (07.11.2026)

Mark ursprünglich: „das problem im moment ist das auf jedem gerät, browser, spieler etc. an denen ich die battle map öffne, sie nicht synchron sind was grid und hintergrund bild angeht" — Browser skalierten das Hintergrundbild unterschiedlich (`preserveBackgroundImageAspectRatio="xMidYMid meet"` in ReactSketchCanvas), aber das Hex-Grid verwendete absolute Pixel-Koordinaten (`ox`/`oy`/`hexGroesse`) — auf jedem Zoom-Level/Gerät/Browser-Rendering passte es anders.

**Erster Fix (richtig):** Hintergrundbild raus aus der ReactSketchCanvas, rein ins SVG mit festen Pixel-Koordinaten wie das Grid selbst (`.bm-bild` SVG mit `<image x={ox} y={oy} width={bildBreite} height={bildHoehe} />`, PIL liest Bildgröße beim Upload in `bildBreite`/`bildHoehe`). Grid und Bild teilen sich `ox`/`oy` → synchron.

**Zwischenzeitlich kaputt:** Ein Folge-Commit hat allen drei SVGs (`.bm-bild`, `.bm-grid`, `.bm-waende`) zusätzlich eine **viewBox aus DB-Werten + `preserveAspectRatio="xMidYMid meet"`** verpasst, um sie "geräteunabhängig" zu machen. Das hat die SVG-Inhalte auf die tatsächliche Containergröße skaliert/gestaucht — aber die **Spieler-Tokens** (`.bm-token`, normale HTML-`<button>`, kein SVG) hängen weiterhin an rohen Pixel-`left`/`top`-Werten (`hexNachPixel`). Zwei verschiedene Koordinatensysteme → Hintergrund weg/verzerrt, Grid und Tokens liefen je nach Containergröße unterschiedlich weit auseinander. **Gerettet (07.11.2026):** viewBox/preserveAspectRatio aus allen drei SVGs wieder entfernt, zurück auf `width="100%" height="100%"` ohne viewBox = 1 SVG-Einheit = 1 CSS-Pixel des Containers, identisch zum Pixel-System der Tokens. `ox`/`oy`/`hexGroesse` kommen aus der DB (nicht aus der gemessenen Fenstergröße) → trotzdem geräteunabhängig synchron. Ist das Bild größer als der sichtbare Bereich, scrollt `.bm-buehne` (`overflow: auto`) — kein Downscaling mehr.

**Tablet-Hochkant-Drehung (eigenes Feature, unabhängig):** `.bm-dreh`-Wrapper um Bild/Grid/Wände/Tokens, per `gedreht`-State (Button "⟳ 90° drehen", pro Karte in localStorage gemerkt) um 90° gedreht. Pointer-Koordinaten werden in `schirmNachInnenrahmen()` zurückgerechnet, `hexListe` bekommt bei gedreht vertauschte Breite/Höhe. Unberührt von obigem Fix, da sie nur den gemeinsamen Innenrahmen rotiert, in dem alle Ebenen weiterhin dasselbe Pixel-Koordinatensystem teilen.

**Backend:** `battlemap/schemas.py` (`bildBreite`/`bildHoehe` nullable int in Create/Update/Response), `repository.py` (FIELDS, `_mit_defaults`, `erstellen`), `routes.py` (`from PIL import Image`, nach `pfad.write_bytes()` Größe auslesen und mit `bildUrl` zusammen aktualisieren), `pyproject.toml` (`pillow>=13.0` zu dependencies).

**Frontend:** `api.ts` (Felder im `Battlemap`-Interface), `BattlemapPopup.tsx` (`.bm-bild`/`.bm-grid`/`.bm-waende` SVGs ohne viewBox, `.bm-dreh`-Rotationswrapper, ReactSketchCanvas ohne `backgroundImage`/`preserveBackgroundImageAspectRatio`), `battlemap.css` (`.bm-bild { z-index: -1; pointer-events: none; }`, `.bm-dreh`).

**Verifiziert:** `npx tsc -b` sauber. **Kein Klicktest** — bitte am Spieltisch: neues Bild hochladen, Grid verschieben, Tokens setzen, auf mehreren Geräten/Browsern/Zoom-Stufen öffnen und prüfen, dass Grid, Bild und Tokens überall identisch verankert sind; danach Drehen-Button testen.

**Nachtrag (07.11.2026, nach Live-Test):** Grid und Tokens saßen korrekt, aber das Hintergrundbild war unsichtbar. Ursache war ein zweiter, unabhängiger Bug: `.bm-bild` hat `z-index: -1`, aber `.bm-buehne` (sein Elternelement, `position: relative`, undurchsichtiger Hintergrund) hatte selbst keinen `z-index` und erzeugte dadurch keinen eigenen Stacking-Context — das negative `z-index` entkam nach oben und landete hinter dem ganzen Popup-Fenster statt nur hinter Zeichnung/Grid/Tokens. Bug steckte schon seit dem allerersten viewBox-freien Commit drin, nur nie sichtbar getestet. Fix: `.bm-buehne { z-index: 0; }` ergänzt, damit der eigene Stacking-Context das negative z-index von `.bm-bild` einfängt. Auf bebop verifiziert.

**Nachtrag 2 (07.11.2026): Zoom-Regler.** Ohne viewBox rendert das Hintergrundbild in echter Pixelgröße (`bildBreite`/`bildHoehe`) — bei großen Bildern größer als die sichtbare Bühnenfläche, Mark musste scrollen. Neuer Zoom-Regler (10–200 %, Slider in der Werkzeugleiste, für SL und Spieler, pro Karte in `localStorage` gemerkt wie `gedreht`) plus Button „Ganzes Bild einpassen“ (berechnet den Zoom so, dass `bildBreite+2×|originX|` × `bildHoehe+2×|originY|` ohne Scrollen in die aktuelle Bühnenfläche passt). Technik: neuer `.bm-zoom`-Wrapper AUSSERHALB von `.bm-dreh` (`.bm-buehne` → `.bm-zoom` [`transform: scale(zoom)`, `transform-origin: 0 0`] → `.bm-dreh`), skaliert dadurch wirklich ALLE Ebenen gemeinsam (SVGs UND die reinen HTML-Tokens) — anders als die kaputte viewBox-Lösung vorhin, die nur die SVGs skaliert hatte. Pointer-Koordinaten in `schirmNachInnenrahmen()` werden vor der Rotations-Rückrechnung durch `zoom` geteilt, `hexListe` bekommt die durch `zoom` geteilte Bühnenfläche, damit das Grid beim Rauszoomen den ganzen sichtbaren Bereich füllt. Mark: Grid schieben verschiebt dabei weiterhin das Bild mit („kann ich mit leben“, bewusst nicht entkoppelt).

**Verifiziert:** `npx tsc -b` sauber. Kein Klicktest — am Spieltisch prüfen: Zoom-Slider, „Ganzes Bild einpassen“, Klick-/Tap-Ziele bei verschiedenen Zoomstufen (auch kombiniert mit 90°-Drehung).

**Nachtrag 3 (07.11.2026): Reinzoomen zeigte nur denselben Ausschnitt kleiner.** Ursache: SVGs clippen per UA-Default alles, was über ihre eigene (ungezoomte, auf `.bm-buehne`-Größe begrenzte) Box hinausragt — das passiert VOR dem `transform: scale()` auf `.bm-zoom`. Der Zoom hat also nur den bereits abgeschnittenen Ausschnitt skaliert, nie mehr vom Bild aufgedeckt. Fix: `overflow: visible` auf `.bm-bild`, `.bm-grid`, `.bm-waende` ergänzt, damit Inhalt außerhalb der Nominal-Box mitgerendert wird und der äußere Zoom-Transform ihn korrekt sichtbar macht.

**Nachtrag 4 (07.11.2026): 90°-Drehen kombiniert mit Zoom traf komplett daneben, plus Ansicht-schieben-Button für Spieler.** Per echtem Live-Klicktest (JWT-Session, `references/live-deploy.md`) gefunden: `schirmNachInnenrahmen()` teilte `box.width` fälschlich zusätzlich durch `zoom` — `box` ist `.bm-buehne` selbst, die NIE skaliert wird, `box.width` war also schon die richtige Bezugsgröße für die Rotationsformel. Ein Klick landete dadurch bei gedreht+gezoomt weit außerhalb der sichtbaren Fläche (verifiziert: Testklick setzte einen Token weit oberhalb des sichtbaren Bereichs statt an der Klickstelle). Fix: `box.width - lx` statt `box.width / zoom - lx`.

Zusätzlich neuer Button „Ansicht schieben" (für SL UND Spieler, da Grid/Bild jetzt fest synchron sind — ein Verschieben der eigenen Ansicht ändert nichts an der geteilten Karte): lokaler Pixel-Versatz `ansicht` (State, nicht persistiert, pro Sitzung), angewendet als `translate(...)` VOR `scale(zoom)` im `.bm-zoom`-Transform (wirkt dadurch in echten Bildschirmpixeln, unabhängig vom Zoomfaktor). Pointer-Koordinaten in `schirmNachInnenrahmen()` ziehen `ansicht.x`/`.y` vor der Zoom-Division ab. Button „Ansicht zurücksetzen" erscheint nur, wenn verschoben wurde. Unterscheidet sich von „Grid schieben" (nur SL, schreibt `originX`/`originY` in die DB, verschiebt die Karte für ALLE): „Ansicht schieben" ist rein lokal und schreibt nichts.

**Verifiziert (Nachtrag 4):** `npx tsc -b` sauber. Per echtem Live-Klicktest gegen bebop bestätigt (JWT-Session, `Mainframe`-Karte): Bug vor dem Fix nachgewiesen (Klick bei gedreht+50%-Zoom landete >400px daneben), nach dem Fix derselbe Klick traf den erwarteten Hex (Toleranz nur noch im Rahmen des normalen Hex-Snappings). „Ansicht schieben" per simuliertem Pointer-Drag bestätigt (Inhalt verschob sich sichtbar, „Ansicht zurücksetzen" stellte den Ausgangszustand exakt wieder her).

**Nachtrag 5 (07.11.2026): Drehen ließ das Bild "nach außen wandern", Einpassen zeigte nicht das ganze Bild, Zoom-Slider zu grob für Feinjustage am Tablet.** Ursache für die ersten beiden: weder `gedrehtUmschalten()` noch `zoomEinpassen()` setzten Scrollposition/`ansicht`-Schwenk zurück — eine vorherige Scroll-/Schwenk-Position blieb nach dem Umschalten bestehen und zeigte dann einen komplett anderen, oft leeren Ausschnitt der durch `overflow: visible` (Nachtrag 3) stark vergrößerten scrollbaren Fläche. Fix: beide Funktionen setzen jetzt zusätzlich `ansicht` auf `{x:0,y:0}` und `buehne.current.scrollLeft/scrollTop` auf `0`. Dritter Punkt: Zoom-Slider-Schrittweite 5 % ist auf einem Touchscreen schwer exakt zu treffen — zwei neue `−`/`+`-Buttons (`.bm-zoom-schritt`, 5-%-Schritte, min. 2.2em Trefferfläche) links/rechts vom Slider ergänzt.

**Verifiziert (Nachtrag 5):** `npx tsc -b` sauber. Per echtem Live-Klicktest gegen bebop bestätigt (JWT-Session, `Mainframe`-Karte): vor dem Fix `scrollWidth`/`scrollHeight` der Bühne weit über `clientWidth`/`clientHeight` hinaus (1449×2074 bei sichtbaren 708×408), nach „Ganzes Bild einpassen" exakt `scrollWidth === clientWidth` und `scrollHeight === clientHeight` (718×418 beide) — kein Scrollen mehr nötig, sowohl gedreht als auch ungedreht. `+`/`−`-Buttons bestätigt (10%→15%→20%→15% in sauberen 5-%-Schritten).

**Nachtrag 6 (07.11.2026, nach Tablet-Screenshot von Mark): „Ganzes Bild einpassen“ bei gedreht lieferte einen viel zu kleinen Zoom (Bild nur ein schmaler Streifen am Rand, 14% statt sinnvoller Größe), und die `+`/`−`-Buttons waren mit 5-%-Schritten für Feinjustage zu grob.** Ursache des ersten Bugs: `zoomEinpassen()` vertauschte bei `gedreht` die BÜHNEN-Maße (`flaeche.w`/`flaeche.h`) statt der BILD-Maße — die Bühne selbst rotiert aber nicht, nur ihr Inhalt. Nach einer 90°-Drehung landet die Bild-BREITE auf dem Bildschirm in Höhenrichtung (und umgekehrt), also müssen bei gedreht `breite`/`hoehe` des Bildes vertauscht gegen die UNVERÄNDERTEN `flaeche.w`/`flaeche.h` geprüft werden — nicht `flaeche.w`/`flaeche.h` gegen die unveränderten Bildmaße. Fix: `zielBreite = gedreht ? hoehe : breite` / `zielHoehe = gedreht ? breite : hoehe`, verglichen gegen `flaeche.w`/`flaeche.h` unverändert. Zusätzlich war der Rand-Zuschlag `+ Math.abs(ox)*2` eine beidseitige Pufferannahme aus der alten viewBox-Rechnung — tatsächlich reicht der einseitige Rand `bildBreite + ox` (die Scrollposition startet nie negativ), `+2×|ox|` hat den Zoom bei großem `originX` (z.B. 899px bei Marks „Mainframe“-Karte) unnötig klein gerechnet. Zweiter Bugfix: `+`/`−`-Schrittweite von 5 % auf 1 % reduziert (reine Feinjustage-Buttons, grobe Änderungen laufen über den Slider).

**Nachtrag 7 (07.11.2026, selber Tag, nach erstem Live-Retest): auch mit dem Nachtrag-6-Fix landete das Bild bei gedreht noch winzig in einer Ecke statt ansehnlich im Bild zu sitzen.** Ursache: `bildBreite + originX` in der Zoom-Rechnung zählt den LEEREN Abstand zwischen Koordinatennullpunkt und Bildanfang mit zur "Bildfläche" — bei `originX` ≈ 899px (fast so groß wie das Bild selbst bei der „Mainframe“-Karte) macht das den Zoom unnötig winzig, obwohl dieser leere Rand nach dem Einpassen eigentlich einfach weggeschwenkt werden sollte statt mitgezoomt zu werden. Sauberer Fix: `zoomEinpassen()` berechnet den Zoom jetzt NUR aus den echten Bildmaßen (`bildBreite`/`bildHoehe`, ohne `+ox`/`+oy`) und verschiebt zusätzlich die `ansicht` (Schwenk) so, dass die unten-rechte bzw. obere-linke Bildecke exakt an die Bühnenkante gelegt wird (Formel spiegelt die Inverse von `schirmNachInnenrahmen()`: bei gedreht `screenXMin = flaeche.w - (oy + bildHoehe)`, `screenYMin = ox`, sonst `screenXMin = ox`, `screenYMin = oy`; `ansicht = -zoom * (screenXMin, screenYMin)`).

**Verifiziert (Nachtrag 7):** `npx tsc -b` sauber. Per Live-Test gegen bebop (echte Kartendaten: `bildBreite=2752`, `bildHoehe=1536`, `originX≈899`, `originY≈42`) in einer simulierten Tablet-Hochkant-Auflösung (CDP `Emulation.setDeviceMetricsOverride`, 900×900 Browserfenster) bestätigt: Bild beginnt nach „Ganzes Bild einpassen" + gedreht exakt an der oberen linken Bühnenkante (vorher: schwebte mit riesigem leeren Rand links/oben irgendwo in der Mitte), Zoom 15% statt vorher 14%/10% in kleineren Testfenstern — Größe und Position stimmen jetzt überein. `+`/`−`-Buttons bestätigt in sauberen 1-%-Schritten (15→16→17→16%).

**Nachtrag 8 (07.11.2026): Grid füllte manchmal nicht das ganze Bild aus und korrigierte sich kurz danach selbst — am Tablet stärker. Vollbild-Popup am Tablet ließ den Canvas trotzdem klein.** Ursache 1: die Bühnengröße (`flaeche`) wurde in einem normalen `useEffect` per `ResizeObserver` gemessen — der läuft erst NACH dem ersten Bildaufbau, bis dahin rechnet der Grid mit dem Platzhalterwert `{w:800,h:420}` und springt sichtbar um, sobald die echte Größe eintrifft. Je weiter die echte Tablet-Bühnengröße vom Platzhalter abweicht, desto auffälliger der Sprung. Fix: `useEffect` → `useLayoutEffect` (misst vor dem ersten Bildaufbau, kein sichtbarer Sprung mehr). Ursache 2: `.bm-buehne` hat eine feste Höhe `height: min(70vh, 640px)`, die unabhängig davon gilt, ob das Popup gerade maximiert (`.fn-fenster-maximiert`, siehe `fenster.css`) ist — im maximierten Zustand hat `.fn-inhalt` per Flexbox zwar die volle Bildschirmhöhe, die Bühne hat sich davon aber nie mehr als 640px genommen. Fix: CSS-Regel `.fn-fenster-maximiert .bm-buehne { height: auto; max-height: none; flex: 1 1 auto; min-height: 0; }` — im maximierten Popup füllt die Bühne jetzt die volle verfügbare Fläche.


## NPC-Inventar: Werkbank-Augments montierbar, Ablageorte auf NPC-Position beschränkt (06.11.2026)

Mark, zwei wichtige Punkte für NPCs: „wenn ich einen NPC öffne und in sein inventar gehe, habe ich nicht die möglichkeit dem NPC augments zu verbauen" (gemeint: Werkbank-Upgrades wie Zielfernrohr, Ki-Tama montieren, nicht nur Chrom-Chirurgie) UND „wenn ich die Gegenstände eines NPCs öffne bekomme ich die option diese überall anzulegne, eigentlich will ich in den optionen den NPCs sie nur dort ablegen können wo der NPC ist bzw. wo er drauf zugriff hat, damit ich seine gegenstände an den ort legne kann an dem er gerade ist und die spieler sie von dort aufsammeln können wenn sie ihn besiegt haben".

**Backend** (`items/routes.py::ablageziele`): Die SL-campaignweite Liste (`alle_ablageziele_fuer_gm`) galt bisher für ALLE GM-Aufrufe — das war für Vorlagen richtig (Schatzkiste aufstellen), für NPCs aber zu weit. Jetzt verzweigt die Route: Vorlagen (kein Besitzer) bekommen weiterhin alle Orte/Behälter, Gegenstände MIT Besitzer (egal ob die SL oder der Spieler selbst das tut) nur noch die Orte/Behälter des Besitzers (`moegliche_ablageziele` statt `alle_ablageziele_fuer_gm`) — NPCs können ihre Sachen nur an ihrem Aufenthaltsort/ihren Versteck-Orten ablegen, genau wie Spieler.

**Frontend** (`PCInventar.tsx`): Neue Sektion „🔧 Mit Upgrade-Slots" zeigt Gegenstände mit `upgradeSlots > 0` (Waffe/Rüstung/Cyberdeck/Riggerkonsole). Jede Kachel bekommt einen „🔩 Upgraden"-Button, der das bestehende `AugmentFenster` öffnet (dasselbe Popup wie in der Werkbank-Übersicht: Montieren/Demontieren/Reparieren mit Probe + Material) — `vorausgewaehltesZiel` setzt den Träger direkt, kein Ziel-Chooser nötig. Das Augment wird mit Owner-Info (`personId`/`personName`/`personType: "NPC"`) erweitert, weil `AugmentFenster` ein `GegenstandMitBesitzer` erwartet. CSS für `.pci-traeger-kachel` und `.pci-upgrade-btn` in `pc-inventar.css`.

**Verifiziert:** Backend-Import grün, `npx tsc -b` sauber. **Kein Klicktest** — bitte am Spieltisch: NPC-Inventar öffnen, Gegenstand mit Upgrade-Slots (z.B. Waffe mit Slots) suchen, „🔩 Upgraden" antippen, Augment montieren/demontieren/reparieren; zweiter Test: NPC-Gegenstand „Wo es geführt wird" setzen, prüfen dass nur Orte erscheinen, wo der NPC sich aufhält oder seine Verstecke.

## Overclock ohne Pool-Deckel, auch für den Decker im Matrix-Hot (06.11.2026)

Marks Idee vom Spieltisch: Neuroweaver dürfen ihre Willenskraft auf den NeuroWeaving-Pool legen (Overclock) — warum nicht genauso ein Decker, der Hot in der Matrix ist, auf seinen Matrix-Pool? Gleicher Rückschlag. Im Gespräch kam dazu noch eine zweite Korrektur: der bestehende Pool-Deckel 12 bei Overclock ergab beim Nachdenken keinen Sinn mehr — der Rückschlag (Willenskraftwurf gegen die Erfolge, Rest als Schlagschaden) begrenzt schon von allein, bis hin zum Spieler, der sich mit einem Alles-oder-nichts-Overclock für sein Team aufopfert. Ein zusätzlicher harter Deckel nahm genau diesen Momenten die Spitze.

Umgesetzt, beides zusammen: **`NEUROWEAVING_POOL_MAX` komplett entfernt** (`magie.ts`, `OverclockFenster.tsx`, `MatrixFenster.tsx`, `Probe.tsx`, `Kampfkarte.tsx`) — Wilde Magie kannte den Deckel nie, jetzt ist auch Overclock deckellos, nur noch der Rückschlag begrenzt. **Decker-Overclock**: `Kampfkarte.tsx` pollt jetzt `matrixHot` genau wie schon `pool`/`aus` (alle 3s über `kampfApi.hotStatus`). Ist die Verbindung Hot, bekommen die vier Matrix-Fenster-Aktionen (Brute Force, Schleichen, Matrix-Navigation, Electronic Warfare) `basis`+`willenskraft` wie beim Neuroweaver — `MatrixFenster.tsx` zeigte den Overclock-Abschnitt schon immer generisch an, sobald beide Props da sind, keine Änderung dort nötig. Die zwei übrigen Cyberdeck-Fertigkeiten (Daten Verarbeiten, Kompilieren) laufen über `Probe.tsx`, die bisher explizit "kein Willenskraft-Abschnitt fürs Deck" sagte — neuer optionaler Schalter `cyberdeckOverclock` (nur aus der Kampfkarte gesetzt, im Charakterblatt immer aus) schaltet denselben Overclock-Block frei. Kalt bleibt das Deck komplett ohne Willenskraft-Mechanik, wie vorher.

**Verifiziert:** `npx tsc -b` sauber, volle Backend-Suite ohne neue Fehlschläge (55 vorbestehende, unverändert — reine Frontend-Änderung). **Kein Klicktest** — bitte am Spieltisch: Decker Hot gehen, eine Matrix-Aktion antippen, Willenskraft als Bonuswürfel sehen (Deckel weg, auch bei NeuroWeaving/Overclock prüfen), bei Erfolg den Rückschlagwurf gegen die Erfolge machen. Details: `docs/wiki/concepts/neuroweaving-decking.md`, `docs/regeln-neotopia.md`.

## Bugfix: Fog of War aus zeigte trotzdem nur die Erinnerung (06.11.2026)

Mark, direkt im Anschluss an den Matrix-Ping-Nebenfund (siehe Eintrag unten): „repariere das bitte mit“. Ursache: `kampf/routes.py::_fog_an()` las die Kampagnen-Einstellung `fogOfWar` korrekt, wurde aber nirgends aufgerufen — `_karte_fuer` filterte für Spieler IMMER über die Erinnerungs-Logik (`ansicht()`), unabhängig vom Schalterstand.

Fix: `_karte_fuer` bekommt einen `fog_an`-Parameter. Ist Fog aus, läuft die bereits vorhandene, aber ebenfalls nie aufgerufene `battlemap/sicht.py::ansicht_waende()` (360-Grad-Wahrheit, Wände blockieren falls vorhanden, kein Gedächtnis) statt `ansicht()`. Matrix-Hot-Live-Sicht hat weiterhin Vorrang vor beidem. Zweiter Bugfix unterwegs gefunden: `ansicht_waende()` gab Versteckte lautlos frei, sobald keine Wand auf der Karte lag — Versteckt ist ein eigener Schalter, unabhängig von Wänden/Fog, jetzt immer zuerst geprüft.

**Verifiziert:** 3 neue Fälle in `test_battlemap_sicht.py`, neue Datei `test_kampf_karte_fuer.py` (6 Fälle, testen `_karte_fuer` direkt). Volle Testsuite weiter ohne neue Fehlschläge (55 vorbestehende), `npx tsc -b` sauber (keine Frontend-Änderung nötig). **Kein Klicktest** — bitte am Spieltisch: Fog of War ausschalten, prüfen dass Spieler sofort echte Positionen sehen (nur Wände/Versteckte ausgenommen). Details: `docs/wiki/entities/battlemap.md`.

## Bugfix: dritte Fundstelle — ansicht() filterte Ping-Ziele beim Lesen nochmal raus (06.11.2026)

Nach den ersten beiden Fixes zeigte die Karte live trotzdem nur den Decker selbst — SSH-Dump bewies: `_sichtSpeicher` korrekt (10 Ziele, `matrixGeortet: true`), aber `ansicht()` beim LESEN hat eine dritte, von `aktualisiere()` unabhängige Wandprüfung im Geister-Zweig, die nichts von `matrixGeortet` wusste. Gefunden per echtem Klick-Test im Browser (JWT-Cookie-Login + `document.hidden`-Override gegen den `useKampf()`-Polling-Stillstand). Fix: dieselbe Ausnahme jetzt auch dort. **Lehre:** der Wand-Check existiert an drei unabhängigen Stellen (`ping()`, `aktualisiere()`, `ansicht()`) — bei ähnlichen Features alle drei prüfen, nicht nur die offensichtliche. Details: `docs/wiki/entities/battlemap.md`.

## Bugfix: sichtDa flippte nur per WS, nie per REST (Battlemap blieb für Spieler leer) (06.11.2026)

Nach dem Wand-Fix immer noch leer für Mark. Rohe WebSocket-Probe (genauer Verbindungsaufbau des Browsers) bewies: Server liefert beim Connect sofort alle Teilnehmer korrekt — Backend/Übertragung 100% ok. Rest-Bug im Frontend: `sichtDa` in `BattlemapPopup.tsx` wurde nur von der WS-"tokens"-Nachricht gesetzt, nie vom initialen REST-Fetch (der für Spieler serverseitig schon gefiltert ist). Bei leicht verzögertem WS-Connect blieb die Karte bis zum nächsten zufälligen Kartenzug leer. Fix: `setSichtDa(true)` auch im REST-Pfad. Details: `docs/wiki/entities/battlemap.md`.

## Bugfix: Matrix-Ping zeigte nur wenige Tokens, Wände blockierten ihn (06.11.2026)

Mark nach echtem Spieltisch-Test: Ping zeigte nicht-hot nichts. Live-Diagnose auf bebop (10 Teilnehmer, 3 Wände) ergab: nur 3/10 kamen durch. Zwei Stellen prüften fälschlich auf Sichtlinie — `battlemap/sicht.py::ping()` respektierte Wände wie Rundumsicht (Matrix-Ortung ist aber kein Sichtkontakt), UND selbst ohne diesen Check hätte `aktualisiere()` (läuft bei jedem Kartenzug im Kampf) die wandblockierte Position sofort wieder als „physisch unmöglich“ verworfen. Fix: Ping-Einträge tragen intern `matrixGeortet: true` (nie in der API-Antwort), `aktualisiere()` lässt diese beim Wand-Verfallscheck (Kegel-Durchlauf UND zweiter Verfalls-Durchlauf) in Ruhe; Versteckt schlägt weiterhin. Reproduziert mit der exakten Live-Szene von bebop als Test: vorher 3/10, nachher 10/10, stabil über mehrere `aktualisiere()`-Durchläufe. Details: `docs/wiki/entities/battlemap.md`.

**Verifiziert:** 2 neue/angepasste Testfälle, volle Suite ohne neue Fehlschläge (55 vorbestehende), `npx tsc -b` sauber, Fix live im bebop-Container gegengeprüft. Zusätzlich auf Marks Wunsch: Hot-Erfolgstext in `MatrixFenster.tsx` vereinfacht auf „Du siehst die Karte live, solange du hot bleibst“ (kein SL-Vergleich mehr).

## Battlemap: Matrix-Ping und Hot-Live-Sicht für den Decker (06.11.2026)

Mark: Matrix-Navigation-Erfolg soll die Kartenpositionen pingen (wie kurz hinsehen, egal in welche Richtung), bei Matrix-Hot sieht der Decker dauerhaft live wie die SL und hilft so als Operator seinem Team.

Entschieden per `clarify`: normaler Ping aktualisiert nur die eigene Erinnerung des Deckers (Party teilt nicht), einmaliger Schnappschuss (was hinter ihm liegt bleibt `veraltet`, nur mit frischerer Position), Versteckt schlägt auch den Ping. Hot-Erfolg schaltet Live-Sicht wie die SL frei (echte Namen, kein Alias-Filter), hält für den Rest des Kampfes solange Hot bleibt, rein auf dem eigenen Bildschirm — Team-Hilfe ist Ansage am Tisch, keine geteilte Sicht fürs Tool.

Neu: `battlemap/sicht.py::ping()` (reine Funktion, wie `start_speicher` aber für ein einzelnes Auge, Kegel ignoriert, Wände/Versteckt bleiben). `kampf/matrix_routes.py::navigation()` ruft das nach einem Erfolg auf und stößt sofort einen WebSocket-Rundruf an (`_tokens_senden`). Hot-Erfolg merkt sich `matrixStand.matrixLiveSicht`; `kampf/routes.py::_karte_fuer` liefert diesen Personen die volle `karten_liste()` statt der gefilterten `ansicht()`, geprüft live gegen `matrixHot`. `MatrixFenster.tsx` zeigt die passende Rückmeldung. Details: `docs/wiki/entities/battlemap.md`.

**Verifiziert:** `tests/test_battlemap_sicht.py::TestMatrixPing` (5 neue Fälle), volle Testsuite ohne neue Fehlschläge (55 vorbestehende, unverändert), `npx tsc -b` sauber. **Kein Klicktest** — bitte am Spieltisch: Decker mit Neurolink+Deck Matrix-Navigation würfeln, einmal normal (Karte aktualisiert sich), einmal Hot (Karte bleibt komplett live mit echten Namen).

**Gefundener Seiteneffekt, nicht hier behoben:** `kampf/routes.py::_fog_an()` liest die Kampagnen-Einstellung `fogOfWar`, wird aber nirgends aufgerufen — die Erinnerungs-Filterung läuft für Spieler unabhängig vom Schalterstand immer. „Fog of War aus = alle sehen die Wahrheit“ ist dadurch vermutlich noch nicht wirksam. Separat prüfen.

## Bugfix: Battlemap-Token verschob stattdessen das Bild, nicht die Kachel (06.11.2026)

Mark: beim Ziehen einer Figur auf der Battlemap bewegte sich oft nur das Portrait-Bild im Token, nicht der Token selbst. Ursache: `<img>`-Tags sind in Browsern standardmäßig nativ per HTML5-Drag ziehbar — der Pointerdown/-move auf dem Bild im `.bm-token`-Button wurde vom nativen Bild-Drag (Geisterbild folgt dem Cursor) gekapert, statt die eigentliche Pointer-Capture-Logik (`BattlemapPopup.tsx`, `onPointerDown`/`onPointerMove`/`onPointerUp`) auszulösen.

Fix: `draggable={false}` auf dem Token-`<img>`, zusätzlich `-webkit-user-drag: none; user-select: none;` auf `.bm-token img, .bm-token span` in `battlemap.css` (Safari-Fallback).

**Verifiziert:** `npx tsc -b` sauber. Kein Klicktest am Tisch — bitte beim nächsten Mal gezielt prüfen, dass ein Ziehen am Bildbereich des Tokens jetzt genauso die Kachel übers Hex-Grid bewegt wie ein Ziehen am Rand.

## Battlemap: Hot-Drohne als eigener Token auch für die SL, neue Lese-Route (06.11.2026)

Mark: SL sah beim Öffnen der Karte nur den gefalteten Rigger-Eintrag — Blickrichtung-Pfeile, die der Hot-Spieler sieht, fehlten der SL komplett, und Schieben traf den Rigger-Körper statt der Drohne. Ursache: `GET /kampf` liefert für die Initiativliste bewusst die gefaltete Ansicht (Hot-Drohne teilt den Slot des Riggers, `hot-gehen.md`); die Battlemap braucht aber beide als getrennte Tokens mit eigener Position/Blickrichtung — das lieferte bisher nur der Live-Websocket-Rundruf (`_tokens_senden`) und, nur für Nicht-SL und nur bei Fog of War an, `GET /kampf` selbst. Vor dem allerersten Websocket-Push (initiales Öffnen der Karte) sah die SL deshalb ausschließlich den gefalteten Eintrag.

Neue Route `GET /kampf/karte` (`kampf/routes.py::kampf_fuer_karte`) liefert für JEDE Rolle die aufgeteilte Liste (`karten_liste()` direkt für SL — „die SL sieht die Wahrheit“ —, `_fuer_spieler_kampf(..., karte=True)` für Spieler), `BattlemapPopup.tsx` lädt jetzt darüber statt über das generische `kampfApi.laden()`. Nebenbei `hotKoerper`/`hotGesteuert`/`nurKarte` in `TeilnehmerResponse` nachgetragen — fehlten dort komplett, jede HTTP-Antwort (nicht nur der Websocket) strippte sie bisher weg.

**Verifiziert:** `pytest -k "kampf or battlemap or hot"` (99 Tests) grün, `npm run build` sauber. **Kein Klicktest am Spieltisch** — bitte als SL die Karte mit laufendem Hot-Gehen öffnen und prüfen: Körper und Drohne erscheinen als zwei getrennte Tokens, Blickpfeil sitzt auf der Drohne, Schieben während des Rigger-Zugs bewegt die Drohne.

## Bugfix: Kampf beginnen tat nichts — ungültige Cypher-Syntax in rasseRundum (06.11.2026)

Mark: Klick auf "Kampf beginnen" passierte nichts. Ursache: `kampf/repository.py::TEILNEHMER_FELDER` (eingeführt mit der Fog-of-War-Änderung direkt darunter) nutzte eine Pattern-Comprehension mit reinem Knoten-Pattern ohne Relationship (`[(rasse:Rasse {...}) WHERE ... | ...]`) — laut Cypher-Grammatik braucht eine Pattern-Comprehension zwingend mindestens eine Relationship, ein nacktes Knoten-Pattern ist ein Syntaxfehler (`CypherSyntaxError: Invalid input 'WHERE'`). Das brach **sowohl** `GET /kampf` (Initiativliste laden) **als auch** `POST /kampf` (`beginne()` ruft intern `hole()` auf) mit 500 — der Frontend-Button feuert den Request nur ab, ohne den Fehler sichtbar zu machen (`mit()` in `Kampfmodus.tsx` hat kein Error-Handling), daher wirkte es als würde gar nichts passieren. Nebenwirkung auf bebop: mehrere Klicks legten dabei schon leere `Kampf`-Knoten an, die nie eine Antwort bekamen.

Fix: `OPTIONAL MATCH (rasse:Rasse {ruleset: 'neotopia'}) WHERE ...` vor der RETURN-Klausel statt der Pattern-Comprehension, Ergebnis über `WITH ... head(collect(rasse.rundumsicht))` aggregiert (schützt vor Zeilen-Vervielfachung bei doppelten Rassennamen).

**Verifiziert:** Cypher-Syntax per `EXPLAIN` direkt gegen die laufende bebop-Neo4j bestätigt (vorher: `SyntaxError`, nachher: sauberer Plan), `pytest -k kampf` grün (32 Tests) — die bestehenden `test_battlemap_sicht.py`-Tests hätten den Fehler nie gefangen, da sie nur die reine `sicht.py`-Formel testen, nie die Cypher-Query von `repository.hole()`. **Lehre:** pytest-grün bewies hier nicht, dass die geänderte Query überhaupt lief.

## Fog of War auf der Battlemap, optional (06.11.2026)

Schalter `fogOfWar` in den Kampagnen-Einstellungen, Standard aus. An: Spieler sehen nur den vorderen Halbkreis der eigenen Figuren (Charakter, eigene Drohnen, eigene Beschwörungen). Dahinter bleibt der letzte Stand. Versteckt schlägt den Kegel. Rundumsicht an der Rasse und an verbautem Chrom. Sichtlinien blockieren den Spielerblick auch bei ausgeschaltetem Fog. Blickrichtung nur am eigenen Zug, wie Schieben. Gesehene Tokens bleiben als Erinnerung (Markierung ALT, ohne Farbring), bis man wieder in die Richtung schaut. Spawn-Punkte sieht nur die SL. Hot: der Körper bleibt liegen und angreifbar, gesteuert wird die Drohne auf ihrer Position. Die SL sieht die Wahrheit. Siehe `docs/wiki/entities/battlemap.md`.

**Verifiziert:** `tests/test_battlemap_sicht.py`, `npx tsc -b`. **Kein Klicktest.**

## Battlemap mit Ort/Event verknüpfbar, Karte öffnen jetzt auch für Spieler (06.11.2026)

Mark: Battlemaps in den Eigenschaften mit Orten/Events verknüpfen können, und den SL-Knopf „Karte öffnen“ im Kampfmenü auch für Spieler — rechtsbündig neben „Runde N“.

Neue Listenfelder `Battlemap.ortIds`/`eventIds` (`battlemap/schemas.py`/`repository.py`, Standardmuster — FIELDS, `_mit_defaults`, `erstellen()`), rein organisatorisch (Mehrfachauswahl in `BattlemapEinstellungen.tsx`, Badges in `BattlemapAnsicht.tsx`), **kein** automatisches Anhängen beim Kampfbeginn — das bleibt die bewusste SL-Auswahl im Kampfmodus. Spieler bekommen in `SpielerAnsicht.tsx` dieselbe `BattlemapPopup` wie die SL (nur `istGm=false`, Zeichnen nur bei `spielerDuerfenZeichnen`), der Knopf erscheint nur, wenn die angehängte Karte auch wirklich für sie sichtbar ist (serverseitig schon gefiltert).

**Verifiziert:** Live-E2E-Skript gegen echte Neo4j (erstellen/aktualisieren/holen/leeren der neuen Felder, inkl. Leeren per PATCH mit `[]`), `npx tsc -b` sauber. **Kein Klicktest.**

## Battlemap: Größe-Checkbox im Reiter Übersicht (06.11.2026)

Die Rasse ist die Vorlage (`istGross` beim Anlegen). Danach entscheidet die Checkbox „Groß auf der Battlemap“ im Reiter Übersicht von PC und NPC — nicht auf der Kachel. Die Karte liest `Person.istGross`.

## Battlemap: Hex-Karten, Tokens, Live-Zeichnen (06.11.2026)

Eigenes Modul `backend/app/battlemap/`. Party-Hex blau, Gegner magenta, am Zug gold. Raster füllt die Ecken. Siehe [[battlemap]].

## Kampfkarte: große Parade von der Nahkampfwaffe, Nahkampf-Schaden inkl. Körperkraft (06.11.2026)

Mark am Tisch: Parieren 6 neben Buster Sword Parade 8 verwirrt, Pistole kann nicht parieren. Große Kachel nimmt jetzt die beste ausgerüstete Nahkampf-/Handgemenge-Waffe (`parier_pool`). Nahkampf-Schadenszeile zeigt Waffe+Körperkraft (3+3=6), Fernkampf bleibt die Waffe. `Kampfkarte.tsx`, `items/waffenbonus.py`. Siehe `docs/wiki/concepts/kampf-und-initiative.md`.

**Verifiziert:** `pytest tests/test_waffenbonus.py` 14 passed, `tsc -b` sauber. Am Tisch noch nicht geklickt.

## Augment-Wirkungsfelder zurück von Besitz nach Umbauen, "Passt an" mitgezogen (06.11.2026)

Mark: beim Gegenstand-Bearbeiten (`CharacterSheetPanel.tsx`) waren Schaden/Reduktion/Kästchen/ICE/Schadensart-ändern (der additive "Wirkung am Ziel, sobald montiert"-Block für Augments/Upgrade-Material/Ki-Tama) in den **Besitz**-Reiter gerutscht, gehören aber zum **Umbauen**-Reiter (alles, was ein Ding tut). Block komplett verschoben, direkt neben den schon dort sitzenden Initiative-Bonus/Zusatzaktionen-Feldern (gleiche Bedingung `istAugment || typ === "Upgrade-Material" || typ === "Ki-Tama"`). Das "Schaden"-Feld in diesem Block zusätzlich zu **"Schadensupgrade"** umbenannt (Mark: Verwechslungsgefahr mit dem normalen Waffen-Schaden-Feld weiter oben) — betrifft nur dieses eine Label, der normale `typ === "Waffe"`-Schadens-Eintrag bleibt "Schaden".

"Passt an" (augmentWaffentyp/augmentZielTyp-Auswahl) ist ebenfalls von Besitz nach Umbauen gewandert, direkt über den Wirkungsfeldern — Besitz behält nur noch die reine Kategorisierungs-Checkbox "Ist selbst ein Upgrade".

**Offen, noch nicht umgesetzt (Mark hat gefragt, Antwort steht aus):** `istAugment` bei neuen Gegenständen vom Typ "Upgrade-Material"/"Ki-Tama" automatisch auf `true` setzen (Anlegen + Typ-Wechsel), damit man die Checkbox nicht jedes Mal von Hand setzen muss. Aktuell überall `false` per Default, unabhängig vom Typ.

**Verifiziert:** `tsc --noEmit` sauber. Kein Klicktest — bitte am Spieltisch: ein Upgrade-Material anlegen, "Ist selbst ein Upgrade" anhaken, prüfen dass "Passt an" + Schadensupgrade/Reduktion/Kästchen/I.C.E./Schadensart-ändern jetzt alle im Umbauen-Reiter stehen (nicht mehr bei Besitz).

## Cyber-/Bio-/Hexware: manueller Preis-/Willenskraft-Zuschlag, additiv zur Automatik (05.11.2026)

Mark: die automatische Preis-/Willenskraft-Berechnung (`items/chrom.py`, Bonus × Qualitätsstufe) ist gut, aber er will sie manuell ergänzen können, wenn ein Implantat Effekte hat, die das System nicht abbildet (kein `traitBoni`/`ausruestungsfertigkeiten`-Eintrag, trotzdem soll es Willenskraft/Preis kosten). Harte Vorgabe: der manuelle Wert soll **dazuzählen, nie überschrieben werden** — auch wenn später ein Bonus geändert wird, der die Automatik neu rechnen lässt.

Neue Felder `Gegenstand.wVerlustManuell`/`preisManuell` (schemas.py/repository.py/routes.py, Standardmuster wie jedes andere Feld — RETURN_FIELDS, `_decode`-Default, CREATE-Klausel, `_create_data`). Wichtig: `wVerlust`/`preis` selbst bleiben weiterhin die gespeicherte **Gesamtsumme** (automatisch + manuell) — dadurch brauchte **keine** bestehende Auswertungsstelle (`willenskraft_verlust()`-Aggregation über alle Items einer Person, Shop/Händler-Preislogik) eine Änderung, sie lesen weiter denselben Wert wie bisher.

Die ganze Arbeit sitzt im Frontend (`CharacterSheetPanel.tsx`, Umbauen-Tab, Chrom-Abschnitt): zwei neue Zahlenfelder "+ manueller Preis-Zuschlag"/"+ manueller Willenskraft-Zuschlag" neben den Stufen-Knöpfen, plus eine Zusammenfassung "automatisch X, manuell +Y". Drei Stellen mussten konsistent denselben manuellen Anteil addieren statt überschreiben:
1. Der Stufen-Knopf-Klick (`setPreis(st.preis + preisManuell)` statt nur `st.preis`).
2. Der bestehende Bonus-Neuberechnungs-`useEffect` (reagiert auf Bonus-/Stufenänderung) — rechnet jetzt `autoWert + manuellerWert` statt nur `autoWert`.
3. Das `onChange` der manuellen Felder selbst — rechnet direkt `aktuellerWert - alterManuellerWert + neuerManuellerWert`, **nicht** nur über den Bonus-Effekt, weil der bei Bonus 0 (gar keine Stufe gewählt — genau der Fall "nicht abgebildeter Effekt") sonst nie feuert und der manuelle Zuschlag wirkungslos bliebe.

Zusätzlicher Bugfix als Nebeneffekt: `openEdit()`s Erkennung der schon gewählten Stufe (`preis % kraft === 0`) zog vorher den manuellen Preisanteil nicht ab — bei gesetztem `preisManuell` wäre die Stufe beim erneuten Öffnen fälschlich als "keine gewählt" erkannt worden.

**Verifiziert:** `npx tsc -b` sauber, `pytest tests/test_chrom.py tests/test_gegenstand_felder.py` grün (29 Tests, letzterer prüft genau, dass `_create_data` jedes Schemafeld durchreicht), breiterer Lauf (`-k "item or chrom or willenskraft or ruestung"`, 143 passed) ohne neue Regression — die 2 Fehlschläge dort sind die bekannte vorbestehende Windows-Proactor-Flakiness (`test_zugriffsschutz_drohnen_ausruestung.py`), unabhängig von dieser Änderung. **Kein Klicktest** — bitte am Spieltisch: ein Cyberware-Item ohne jeden Bonus anlegen, nur manuellen Willenskraft-Zuschlag setzen, prüfen dass es trotzdem gegen die Willenskraft einer Person zählt; danach einen Bonus-Wert ändern und prüfen, dass der manuelle Anteil erhalten bleibt statt zu verschwinden.

## Kampfbeginn: Korrektur — NPCs am Event kamen über Verbindungen-Menü, nicht über eine zweite Party (05.11.2026)

Mark nach dem ersten Klicktest: PCs der aktiven Party landeten korrekt in der Initiative, 4 einem Event zugeordnete NPCs aber nicht. Root Cause: der erste Entwurf (siehe Eintrag direkt darunter) deckte nur "NPCs sind Mitglied einer anderen Party, die am selben Ort/Event steht" ab — Marks tatsächlicher Weg war das generische Beziehungen-Menü (`VERBINDUNG`-Kante Person<->Event, beliebige Richtung, `entities/repository.py::create_verbindung`), keine zweite NPC-Party. `party/repository.py::kampf_kandidaten` sammelt jetzt eine dritte Quelle dazu: jede Person mit einer `VERBINDUNG`-Kante (egal welcher `typ`) zum aktuellen Aufenthaltsort der aktiven Party. Backend-Import + `pytest tests/test_kampf.py tests/test_kampf_sichtbarkeit.py` grün. **Noch kein zweiter Klicktest.**

## Kampfbeginn nimmt Party + Ort/Event automatisch in die Initiative auf, Suchfeld im Auswahlformular (05.11.2026)

Mark: die Auswahl im Kampfmodus-Formular war unübersichtlich, jeden PC/NPC einzeln raussuchen zu müssen nervt. Zwei Teile:

1. **Auto-Aufnahme beim "Kampf beginnen".** `POST .../kampf` nimmt jetzt automatisch alle Mitglieder der aktiven Party sowie Mitglieder jeder anderen Party auf, die am selben Aufenthaltsort (Ort/Event) steht wie die aktive Party (`party/repository.py::kampf_kandidaten`, nutzt die bestehenden `MITGLIED_VON`/`BEFINDET_SICH_AN`-Kanten, keine neue Graph-Struktur). Initiative wird wie beim manuellen Hinzufügen vorgeschlagen (`traits/bogen.py::initiative`, Geistesschärfe+Geschicklichkeit+Chrom), nicht gewürfelt — der bestehende "⚄ NPC-Initiative"-Knopf würfelt danach wie gewohnt für alle Nicht-PCs. Inaktive Drohnen/Fahrzeuge bleiben außen vor (`kampf/routes.py::_party_und_ort_automatisch_aufnehmen`, dieselbe Regel wie beim manuellen `teilnehmer_hinzu`). Keine aktive Party: nichts passiert, Kampf startet wie bisher leer.
2. **Suchfeld im Kampfmodus-Formular.** Neues Textfeld über der Auswahlliste in `Kampfmodus.tsx` filtert die Personen-/Begleiter-Optionen nach Namen UND Typ (das bestehende Label `Name (PC)`/`Name (NPC)`/`Name (Begleiter)` deckt beides ab, kein separates Typ-Filter-UI nötig).

`pytest tests/test_kampf.py tests/test_kampf_sichtbarkeit.py` grün, Backend-Import geprüft, `tsc -b` sauber. **Nie im Browser angeklickt / noch kein Klicktest am Spieltisch** — insbesondere die Formel für "wer gilt als am selben Ort" (andere Party, nicht nur die aktive) sollte Mark an einer echten NPC-Party gegenprüfen.

## Drogen/Verbrauchsgegenstände beim Anlegen standardmäßig stapelbar (05.11.2026)

Mark: soll beim Anlegen nicht jedes Mal extra umgeschaltet werden müssen. Neuer `model_validator(mode="after")` in `GegenstandCreate` (`items/schemas.py`): Typ Droge oder Verbrauchsgegenstand setzt `einzigartig=False` (= stapelbar) und `hatMenge=True`, `menge` bleibt beim Schema-Default 1. Reiner Default, kein Zwang — wird per `model_fields_set` nur gesetzt, wenn der Aufrufer die Felder nicht selbst mitschickt (z.B. eine explizit einzigartige Spezial-Droge bleibt möglich). Greift zentral für beide Anlege-Routen (mit Besitzer und Vorlage), keine Frontend-Änderung nötig. Per Python-Skript verifiziert, keine dedizierte Testdatei.

## Bugfix: Portrait-Galerie-"+" öffnete Datei-Upload statt Zeichenblock (05.11.2026)

Mark: beim Klick auf "+" in der Portrait-Galerie kam der Datei-Upload-Dialog statt eines leeren Blatts zum Zeichnen. Ursache: `port-galerie-neu` war mit `dateiRef.current?.click()` verdrahtet. Erster Fix hängte "+" an denselben `ZeichenblockPopup`-State wie den bestehenden "✎ Zeichnen"-Knopf — der zeigte aber das aktuelle Anzeigebild als Hintergrund, also keine echte leere Fläche. Zweiter Fix (Mark: "es soll ein neuer weißer zeichen canvas sein", bestehendes Bild darf nie angefasst werden): eigener `zeichnenHintergrund`-State — "+" öffnet mit `null` (leeres Blatt, neuer Galerie-Eintrag), "✎ Zeichnen" weiterhin mit `ich.personBildUrl` (Skizze auf dem aktuellen Bild weiter). Beide Wege hängen wie bisher nur per `galerie_hinzufuegen` einen neuen Eintrag an — das bestehende Bild wird nie überschrieben. `CharakterportraitAnsicht.tsx`. `tsc -b`/`vite build` sauber, auf bebop deployed. **Noch nicht am Spieltisch getestet.**

## SL bekommt Booster- und Hot-Popups für NPCs (04.11.2026)

Die Fenster hingen am eingeloggten Charakter. Die SL hat keinen, also kam bei einem NPC mit Reflex-Booster, Matrix-Hot oder Hot-Drohne nichts, obwohl sie ihn steuert. Jetzt dieselbe Frage, sobald sein Zug kommt, mit seinem Namen im Titel. Der Hot-Knopf sitzt auf seiner Kampfkarte und an seinen Drohnen-Slots. Spielercharaktere entscheiden weiter selbst. `kampf/initiative.py`, `kampf/routes.py`, `Kampfmodus.tsx`, `BoosterPopup.tsx`, `HotBleibenPopup.tsx`. **Nie im Browser angeklickt.**

## Werkbank: Drohnen-Reparatur aktualisiert die Anzeige sofort (04.11.2026)

Mark: Material war weg, die Drohne sah weiter kaputt aus, erst nach Reload stimmte der Stand — fast nochmal bestätigt. Das Fenster hielt den Gesundheits-Schnappschuss vom Öffnen, die SL-Liste hat sich beim Nachladen selbst abmontiert, die Spieler-Werkbank hat Drohnen gar nicht neu geholt. Kopfzeile springt jetzt mit der Heilung, Kachel und Material auch, ohne das Fenster zuzumachen. `ReparaturFenster.tsx`, `ReparaturUebersicht.tsx`, `WerkbankUebersichtSpieler.tsx`, `ReparaturUebersichtSpieler.tsx`. `tsc -b` sauber. **Nie im Browser angeklickt.**

## Bugfix: `reparierbare_items`-Query warf 500, löschte eigene Ausrüstung mit (05.11.2026)

Mark nach dem zweiten Klicktest: "ich sehe jetzt auch meine eigene Rüstung nicht mehr". Root Cause: `items/repository.py::reparierbare_items` (neu von heute) nutzte `RETURN_FIELDS` ohne davor das `{LIEGT_IN}`-Fragment einzuschieben — `RETURN_FIELDS` referenziert aber `ziel`/`montiert`, die erst durch `LIEGT_IN`s OPTIONAL MATCHes gebunden werden. Ohne das Fragment wirft Neo4j einen Variable-nicht-gebunden-Fehler, die Route antwortet mit 500, und weil der Frontend-Aufruf für die EIGENE Ausrüstung (anders als der für Freigabe-Gruppen) keinen eigenen `.catch()` hatte, riss das die komplette `Promise`-Kette samt "Deine Ausrüstung" mit in den globalen Fallback (leere Liste). Fix: `{LIEGT_IN}` + `WITH * WHERE` ergänzt (identisches Muster wie `ruestungsteile`, inkl. derselben `WITH *`-Begründung — ein blosses `WHERE` direkt nach der OPTIONAL-MATCH-Kette würde sich nur an das letzte MATCH binden). Zusätzlich jeder Item-Abruf im Frontend jetzt einzeln mit `.catch(() => [])` abgesichert, damit ein Fehler bei einer Person nie mehr die ganze Liste leerräumt. `tsc -b` sauber, `pytest` (969 passed, 55 vorbestehende Fehlschläge unverändert — DB-Query selbst ist in dieser Suite nicht abgedeckt, Live-Test am Spieltisch nötig).

## Party-Reparatur-Freigabe: erster Klicktest, drei Korrekturen (05.11.2026)

Mark nach dem ersten echten Durchklicken (Fixer fragt an, Ziel bestätigt):

1. **"Ich sehe nirgendwo etwas wo ich einen Spieler meiner Party sehen würde"** — der Freigaben-Abschnitt in `ReparaturUebersichtSpieler.tsx` verschwand komplett, wenn es nichts anzufragen/widerrufen gab, ohne zu erklären warum. Zeigt jetzt IMMER einen Hinweis (`inEigenerParty`-Prop aus `WerkbankUebersichtSpieler.tsx`): "in keiner Party" vs. "niemand sonst da" vs. die Listen selbst.
2. **"Kein auto reload, ich musste manuell refreshen"** — die Live-Zustellung der Verhandlung erreicht nur den EMPFÄNGER (`verhandlung/routes.py::_verteilen` adressiert ausschließlich `empfaengerPersonId`), der Fixer bekommt beim Antworten keinen Push. Statt in den gemeinsamen Verteiler einzugreifen (bedient auch Gegenstands-Weitergabe/SL-Angebote): `WerkbankUebersichtSpieler.tsx` pollt die Reparatur-/Freigabe-Daten jetzt alle 8s.
3. **"Es sind nicht mehr Möglichkeiten zum Reparieren dazugekommen"** — nach Zustimmung blieb die Gruppe der freigebenden Person unsichtbar, wenn sie gerade 0 reparierbare Items hatte (nicht unterscheidbar von "Freigabe wirkte nicht"). Neues `ReparaturGruppe.immerZeigen`-Flag: Freigabe-Gruppen (anders als die eigene) werden jetzt immer mit Kopfzeile gerendert, auch bei 0 Items ("Gerade nichts zu reparieren.") — macht sichtbar, ob die Freigabe selbst ankam.

Zusätzlich die Kachelgröße aus der vorherigen Korrektur (`.gg-raster` → `.wb-kachelraster`, 148×168px fest) war schon im Vorcommit enthalten, aber **noch nicht deployed** — bebop lief bis zu diesem Fix auf dem alten Stand, daher wirkten mehrere Korrekturen zunächst wie "nichts passiert". `tsc -b` sauber. **Noch kein zweiter Klicktest.**

## Party-Reparatur-Freigabe + Cyberware-Rüstung über Werkbank reparierbar (05.11.2026)

Mark, Idee vom Spieltisch weg entwickelt: er überlegt ein Cyberware-Implantat (Metallbrust-Panzer), das als Rüstung wirkt, aber NICHT über Rast heilt und sich nicht ablegen lässt — jemand mit Handwerk muss es reparieren. Daraus zwei Features, gemeinsam besprochen und gebaut:

1. **Cyberware als reparierbare Rüstung.** Verbaute Cyber-/Bio-/Hexware mit Kästchen-Werten zählte seit 04.11.2026 schon zum Rüstungspool (`items/repository.py::ruestungsteile`, `WIRKT`), aber nur `istNatuerlich`-Teile hatten einen Heilweg (Rast). Ein NICHT-natürliches Chrom-Item mit Kästchen fiel bisher komplett durchs Raster — `_ruestung_fuer_reparatur` akzeptierte nur `typ == "Rüstung"`. Jetzt akzeptiert sie `items_repository.REPARIERBARE_TYPEN = ("Rüstung",) + CHROM_TYPEN` (Ki-Tama bewusst ausgenommen — eigene Level-basierte Augment-Reparatur).

2. **Party-Reparatur-Freigabe.** Ein Spieler (Fixer) kann ein Party-Mitglied um Erlaubnis fragen, dessen reparierbare Sachen zu behandeln "wie seine eigenen" — Zustimmungs-Popup über das bestehende Verhandlungssystem (neue Art `REPARATUR_FREIGABE`, gleiches Muster wie `GEGENSTAND_WEITERGABE`). Bei Annahme entsteht eine dauerhafte Kante `(:Person Fixer)-[:DARF_REPARIEREN]->(:Person Ziel)`. Mark: "der Fixer soll sein eigenes Material mitbringen dürfen" — Skill-Probe UND Reparaturmaterial kommen bei Dritt-Reparatur vom FIXER, nicht vom Besitzer (`items/routes.py::_wer_repariert`). Freigabe **verfällt automatisch** bei jeder Party-Änderung einer der beiden Seiten (Mark: "ja ich hätte gerne das sie automatisch verfällt!") — `party/repository.py::mitglied_hinzufuegen`/`mitglied_entfernen`/`loeschen` löschen die Kante mit. Zielperson kann jederzeit selbst widerrufen (`DELETE .../party/reparatur-freigaben/{fixerId}`), keine SL-Übersicht nötig (Mark: "nein, das ist nicht nötig").

Neue Endpunkte: `POST .../verhandlungen/reparatur-freigabe-anfragen`, `GET .../party/reparatur-freigaben/mir|erteilt`, `DELETE .../party/reparatur-freigaben/{fixerId}`, `GET .../gegenstaende/reparierbar/{personId}`. Frontend: `WerkbankUebersichtSpieler.tsx`/`ReparaturUebersichtSpieler.tsx` zeigen jetzt eine Gruppe pro Person mit erteiltem Zugriff plus Anfragen-/Widerrufen-Leiste. `pytest` (969 passed, 55 vorbestehende Fehlschläge unverändert), `tsc -b`/`vite build` sauber. **Kein Klicktest am Spieltisch.**

## Spieler-Inventar: Kategorie-Filter wie im SL-Menü (04.11.2026)

Mark: "die Möglichkeit geben Sachen zu filtern, ich glaube das wäre hilfreich". Erste Fassung war ein Freitext-Suchfeld — Mark lehnte es klar ab ("das geht garnicht! ... diese schreckliche übergroße Suche"), er wollte die Kategorie-Kacheln wie in der SL-Gegenstandsübersicht (`GegenstaendeUebersicht.tsx`: Waffe, Rüstung, usw.), "nichts neu Erfundenes". Zweite Fassung nutzt exakt dieselbe `KategorienAuswahl`-Komponente wieder (keine eigene Nachbildung) über "Am Körper" — filtert `getragen` UND das gerade offene Fach über `inventarKategorie`/`passtKategorie`. `Fachfenster.tsx`s neuer `gesamtAnzahl`-Prop (für "keine Treffer" vs. "wirklich leer") bleibt bestehen, funktioniert mit jedem Prädikat gleich. `tsc -b` + `vite build` sauber, live als Wachmann geklickt.

## Bugfix: verbaute natürliche Cyberware zählte trotzdem nicht zur Rüstung (04.11.2026)

Mark nach dem Live-Test mit Wachmann: Komposit Knochen/Unterarm Prothese waren korrekt verbaut, zählten aber nicht zur Rüstung. Root Cause: derselbe Defizit-Deckel-Bug, der am 26.10.2026 schon für Drohnen gefixt wurde (`kampf/ruestung.py::anwende_natuerliche_ruestung`) — nur eben nicht für den Dug'Rah-/Cyberware-Pfad ohne `aussenhuelle`. Ein frisch angelegtes `istNatuerlich`-Teil mit `ruestungKaestchenAktuell=0` blieb dort für immer bei 0 Kästchen festgeklemmt (`min(0, irgendwas)` ist immer 0), egal wie hoch die Widerstandsfähigkeit der Person war — `reihenfolge()` filtert 0-Kästchen-Teile ohnehin aus dem Pool. Fix: die Defizit-Formel (altes Max minus Aktuell bleibt absolut erhalten, kein Defizit = sofort voll auf dem neuen Max) gilt jetzt für JEDES `istNatuerlich`-Teil, nicht mehr nur für Drohnen mit `aussenhuelle`. Drei Tests mussten auf die neue, einheitliche Formel angepasst werden (zwei in `test_ruestung.py`, einer in `test_rast.py`) — alle beschrieben vorher bewusst das alte, jetzt obsolete Deckel-Verhalten. Volle Suite: 969 passed, 55 vorbestehende (unveränderte) Fehlschläge.

## Natürliche Rüstung: permanent ausgerüstet, nie mehr "abgelegt" (04.11.2026)

Direkte Nachbesserung zum Rüstungs-Bug oben, Mark: "sie wirkt einfach nicht mehr, wenn ihre Kästchen 0 sind ist perfekt" — natürliche Rüstung (`istNatuerlich`, Rasse-Flag UND die heutige Cyberware-Erweiterung) bekommt beim Zerstören KEINEN `ablage`-Wechsel mehr (`traits/routes.py::ruestungstreffer` prüft jetzt `istNatuerlich` und überspringt `set_ablage` für diese Teile). Ob sie wirkt, entscheidet rein `ruestungKaestchenAktuell > 0` — Haut/Chitin/ein fest verbautes Implantat "fällt" nicht ab, nur weil es beschädigt ist. Nebeneffekt behoben: die alte Variante rief `set_ablage` ungeprüft auch für VERBAUTE natürliche Cyberware auf, obwohl `chirurgie.kann_ablegen` genau das sonst überall verbietet ("auch nicht die SL").

Zusätzlich, Mark: "man zieht ja andere Rüstung über die natürliche" — `kampf/ruestung.py::reihenfolge()` sortiert natürliche Teile jetzt IMMER zuletzt in die Verbrauchsreihenfolge, unabhängig von ihrer Reduktion. Erst wenn jede angelegte/verbaute normale Schicht aufgebraucht ist, übernimmt die natürliche.

GM-Popup (`PCInventar.tsx`) bekommt dadurch einen eigenen "🧬 Körperteil"-Abschnitt für natürliche Rüstung/Ki-Tama (nicht für noch unverbaute natürliche Cyberware — die ist vor der Chirurgie weiterhin ein ganz normaler loser Gegenstand), getrennt von der normalen "Ausgerüstet"-Sektion. `pytest tests/test_ruestung.py tests/test_rast.py` grün (ein Test musste auf die neue Reihenfolge-Regel angepasst werden), `tsc -b` sauber. **Nie im Browser angeklickt.**

## Bugfix: unverbaute "natürliche" Cyberware komplett unsichtbar für den Spieler (04.11.2026)

Mark zu Wachmann: "ich kann als wachmann in mitgeführt nichts sehen" — und zu Recht bezweifelt, dass es nur 10 Gegenstände sind (es sind 11). Root Cause: `SpielerAnsicht.tsx::istVersteckteAusruestung` blendete JEDEN `istNatuerlich`-Gegenstand kategorisch aus dem Spieler-Inventar aus (Begründung ursprünglich: Dug'Rah-artige Rassen-Rüstung ist immer Körperteil, braucht keinen Inventar-Platz). Seit der heutigen Erweiterung des Flags auf Cyberware/Bioware/Hexware gilt das nicht mehr pauschal: dort markiert `istNatuerlich` nur die Kästchen-Mechanik, das Stück ist aber erst nach der Chirurgie (`verbaut=true`) tatsächlich Körperteil. Ein frisch gekauftes, noch unverbautes Stück (hier: Komposit Knochen, Unterarm Prothese) fiel dadurch aus ZWEI Anzeigen gleichzeitig: Körperkarte zeigt nur Verbautes, Inventar blendete es wegen `istNatuerlich` zusätzlich aus — nirgends mehr sichtbar, obwohl Backend/API es korrekt als Wachmanns Besitz mit korrekter Sichtbarkeit lieferte (per Live-API-Call gegen bebop verifiziert). Fix: für Chrom-Typen entscheidet jetzt `verbaut` statt `istNatuerlich` über das Ausblenden — unverbaut bleibt es ein ganz normaler, sichtbarer Mitgeführt-Gegenstand. Rüstung/Ki-Tama unverändert (dort bleibt `istNatuerlich` allein der Grund). `tsc -b` sauber. GM-Ansicht (`PCInventar.tsx`) war nie betroffen, filtert bewusst nicht.

## Bugfix: SL-Personen-Popup beschriftete "Mitgeführt" weiterhin als "Rucksack" (04.11.2026)

Mark zu Wachmann: "er besitzt keinen Rucksack, er hat einen Drop-Leg Bag Behälter, und da ist nichts drinnen" — die beiden Cyberware-Stücke (Komposit Knochen, Unterarm Prothese) waren live korrekt im neutralen "kein bestimmter Behälter"-Topf (`ablage=RUCKSACK`, Symbol ▣), NICHT im Drop-Leg Bag. Die Umbenennung auf "Mitgeführt" (31.10.2026, siehe `gegenstaende.md`) war schon in `items/api.ts::ABLAGEN` und `items/aufbewahrung.ts::ermittleBereiche` angekommen, aber `entities/PCInventar.tsx` (das GM-Personen-Popup, Reiter "Gegenstände" am PC) führt seit jeher eine EIGENE, nie mitgezogene `ablageNamen`-Map mit dem alten `RUCKSACK: "Rucksack"` — genau die aus `gegenstaende.md` bekannte Vierte-Stelle-Falle. Fix: `RUCKSACK: "Mitgeführt"` in `PCInventar.tsx`. Kein Datenproblem, reine Beschriftung — die Items lagen schon immer richtig. `tsc -b` sauber.

## Bugfix: nicht ausgerüstete Rüstung wirkte trotzdem voll (04.11.2026)

Mark meldet: neuer Charakter mit 3 mitgeführten (nicht ausgerüsteten) Rüstungen, trotzdem zeigt das Blatt volle Rüstungswirkung. Root Cause live auf bebop bestätigt (`items/repository.py::ruestungsteile`): die Query hatte `{LIEGT_IN}` (zwei `OPTIONAL MATCH`) direkt gefolgt von einem eigenständig gedachten `WHERE`-Block — in Cypher bindet ein `WHERE` unmittelbar nach einer `OPTIONAL MATCH`-Kette aber an GENAU DIESE Optional-Match (filtert nur deren Variablen auf `NULL`), nicht an die ganze Zeile. Eine fehlschlagende Bedingung schloss die Zeile dadurch nie aus — die Funktion lieferte schlicht JEDEN von der Person besessenen Gegenstand zurück, unabhängig von Typ/Ablage/weggeworfen. Da `reihenfolge()`/`uebersicht()` danach nur noch auf `ruestungKaestchenAktuell > 0` filtern, fielen zufällig nur echte Rüstungsteile übrig — und wirkten dadurch IMMER, ganz ohne Ausrüsten. Fix: `WITH * WHERE ...` statt nacktem `WHERE` erzwingt eine neue Projektion, an die das Filter korrekt als globale Zeilenbedingung bindet. Live-Reproduktion vor UND nach dem Fix per echtem Repository-Call gegen den gemeldeten Charakter (`Wachmann`, bebop) verifiziert: vorher 11 Treffer (alles im Rucksack), nachher 0 (korrekt, nichts ausgerüstet). `pytest tests/test_ruestung.py` weiterhin grün (reine Pure-Function-Tests, decken den Cypher-Bug nicht ab). Einziger Vorkommensort dieses `{LIEGT_IN}`-dann-`WHERE`-Musters im ganzen Repository (per Grep geprüft) — keine Schwesterstelle betroffen.

## Natürliche Rüstungswerte auch bei Cyberware/Bioware/Hexware/Ki-Tama (04.11.2026)

Mark direkt im Anschluss ans Spezialisierungs-Feature: "was es bei Cyber/Bio/Hex/Ki-Tama noch nicht gibt ist natürliche Rüstungswerte hinzufügen." Das bestehende `istNatuerlich`-Flag (bisher nur bei typ Rüstung, z.B. Dug'Rahs Chitinpanzer — heilt über Rast statt Material-Reparatur, Kästchen-Max wird live durch die Widerstandsfähigkeit der tragenden Person ersetzt) gilt jetzt für alle `RUESTUNGSTRAEGER_TYPEN` (`Rüstung`, `Cyberware`, `Bioware`, `Hexware`, `Ki-Tama`). `items/repository.py::ruestungsteile`/`natuerliche_ruestungsteile` filtern nicht mehr hart auf `typ = 'Rüstung'`, sondern auf diese Typenliste — "wirksam" bedeutet je Typ weiterhin etwas anderes: Rüstung über `ablage = 'AUSGERUESTET'`, Chrom über `verbaut` (beides in `WIRKT`), Ki-Tama (immer ein Augment) über montiert+ausgerüsteten Träger (dieselbe Unterscheidung wie in `kitama_fertigkeiten_liste`). Für Chrom-Typen zusätzlich `verbaut = true` als Voraussetzung fürs Heilen über Rast — ein noch nicht implantiertes Stück im Rucksack ist kein Körperteil. Material-Reparatur (`items/routes.py`) bleibt bewusst bei nur `typ == "Rüstung"`, das betrifft `istNatuerlich`-Teile ohnehin nicht. Frontend: `CharacterSheetPanel.tsx` zeigt den Kästchen+Reduktion+„Natürliche Rüstung"-Block jetzt auch bei Cyberware/Bioware/Hexware/Ki-Tama. `pytest` ohne Regression (`test_ruestung.py` komplett grün, 969 passed gesamt, 55 vorbestehende Fehlschläge identisch zu `git stash` auf `main` verglichen), `tsc -b` sauber. **Nie im Browser angeklickt.**

## Tutorial-Shop: ein Gesamt-Kommentar statt einem pro Kauf (04.11.2026)

Der KI-Verkäufer-Kommentar im Tutorial-Shop lief bisher NACH JEDEM Kauf als eigener KI-Aufruf — der Kaufen-Knopf blieb bis zur Antwort gesperrt (`kaeuft`), reine Wartezeit für Flavor-Text, Marks Wunsch war das Gegenteil. Jetzt sammelt `TutorialShopPopup.tsx` die Käufe der laufenden Session nur noch lokal (`sessionKaeufe`, kein KI-Call), der Kaufen-Knopf wird direkt nach der Kauf-Antwort wieder frei. Erst beim Schließen des Shops (`schliessen()`) geht — falls in der Session etwas gekauft wurde — EIN KI-Aufruf über den gesamten Einkauf raus; das Ergebnis erscheint als eigenes `Fenster`-Popup im Freebees-Schritt (Kennung `tutorial-shop-kommentar`), nicht mehr inline im Shop-Kopf. Backend: `POST .../haendler/{id}/tutorial-kommentar` nimmt jetzt `{gegenstaende: [{gegenstandName, gegenstandTyp}]}` (Liste statt Einzelposition), System-Prompt verlangt explizit einen Kommentar über den GESAMTEN Einkauf. `tsc -b` sauber, Backend-Import geprüft. **Nie im Browser angeklickt.**

## Spezialisierungen an Ausrüstungs-Skills (04.11.2026)

Cyberware/Bioware/Hexware/Ki-Tama (eigentlich jeder Gegenstandstyp, das Feld ist generisch) können jetzt feste Spezialisierungstexte mitgeben — sowohl für NEUE, selbst verliehene Skills (`ausruestungsfertigkeiten`) als auch für BESTEHENDE Attribute/Fertigkeiten, die das Stück per `traitBoni` nur verstärkt (Mark direkt im Anschluss: "es muss aber auch zu Bonus, denn bei Bonus verstärke ich schon existierende Skills"). Bewusst **kein** eigenes Slot-System wie bei normalen Fertigkeiten (Schwelle 4/6, Spieler benennt selbst) — die SL trägt die Texte beim Anlegen/Bearbeiten direkt ein, unveränderlich für den Spieler, beliebig viele je Skill. Wirkung: genau wie eine normale Fertigkeits-Spezialisierung ein wählbarer +1-Würfel-Chip in der Probe, nur ohne Benennen/Kaufen. Ein Feld für beide Fälle: `ausruestungsSpezialisierungen: dict[str, list[str]]` (Name aus `traitBoni` ODER `ausruestungsfertigkeiten` -> Texte). Aggregation unterschiedlich je nach Mechanik: `ausruestungsfertigkeiten_liste` liefert sie vom bonusstärksten Item (gleiche "höchster Bonus gewinnt"-Regel wie beim Bonus selbst); die neue `ausruestungs_trait_spezialisierungen` vereinigt sie über ALLE ausgerüsteten Items (traitBoni ist additiv, mehrere Implantate auf denselben Skill sollen sich auch in ihren Spezialisierungen addieren). Frontend: `CharacterSheetPanel.tsx` (gemeinsamer `SpezialisierungsEditor`, an jeder traitBoni- UND ausruestungsfertigkeiten-Zeile), `Probe.tsx` sucht nur noch nach dem NAMEN des gerade kombinierten Skills (`aktiverSkillName`) statt nach einer synthetischen Trait-Kennung — funktioniert dadurch gleichermaßen für echte TraitDefs und für Ausrüstungs-Skills ohne eigenen TraitDef. `pytest` ohne Regression (969 passed, 55 vorbestehende Fehlschläge unverändert), `tsc -b` sauber. **Nie im Browser angeklickt.**

## Gegenstände-Übersicht: Reiter für Vorlagen und Herrenlose (02.11.2026)

Eigener Reiter „◆ Vorlage“ neben Am Körper/Mitgeführt (nicht im Besitzer-Dropdown versteckt); solange er nicht aktiv ist, bleiben Vorlagen überall ausgeblendet — sonst tauchten sie wegen ihres Default-Ablagewerts RUCKSACK unter „Mitgeführt“ mit auf. Zusätzlich neue Besitzer-Dropdown-Option „Herrenlos (kein Besitzer, keine Vorlage)“ für Gegenstände, deren Besitzer gelöscht wurde, ohne dass die Invariante istVorlage<=>kein Besitzer nachgezogen wurde — reine Aufräum-Ansicht für die SL. `GegenstaendeUebersicht.tsx`, `items/api.ts` (`HERRENLOS_SENTINEL`). **Nie im Browser angeklickt.**

## Fertigkeiten-Erstellung: alle Punkte auf einmal zurück (01.11.2026)

Im Fertigkeiten-Fenster sitzt ein × links neben den Punkten, sobald welche vergeben sind. Ein Tipp nimmt den ganzen Slot zurück. Feste Rassenpunkte bleiben. `Charaktererstellung.tsx`. **Nie im Browser angeklickt.**

## Matrix-Schlagschaden an Drohnen (01.11.2026)

Decker und Neuroweaver können eine Drohne schalten oder den Überschuss als Schlagschaden buchen, ohne Rüstung, nicht beides. Fahrzeug bleibt beim Schalten. Sitzt jemand Hot in der Drohne, nimmt der die Hälfte; bei 0 Gesundheit Dumpshock. Automata ist kein eigener Typ. `matrix.py`, `matrix_routes.py`, `MatrixFenster.tsx`. **Nie im Browser angeklickt.**

## Decker-Hot bleibt bis zur Bleiben-Frage (01.11.2026)

Der Hot-Knopf schaltet nur ein. Aus per Klick ist 409. Beim nächsten eigenen Zug zuerst „Hot bleiben?“. Nein setzt `matrixHot` aus, die Zusatzaktion aus dem Deck kommt dann nicht. Ja merkt die Runde und danach kommt die Booster-Frage. Kampfende löscht Matrix-Hot. `matrixHotRunde` auf der Person. `hot.py`, `HotBleibenPopup.tsx`, `BoosterPopup.tsx`. **Nie im Browser angeklickt.**

## Hot im eigenen Zug fragt nach (01.11.2026)

War der Decker schon dran und tippte erst dann Hot, kam die Frage nach der Zusatzaktion nicht. Sie hing am Drankommen, und da zählte das Deck noch nicht. Der Hot-Klick schickt `pnptool-matrix-hot-an`, `BoosterPopup` holt den Stand neu und öffnet dasselbe Fenster, solange er dran ist und noch eine Aktion frei ist. `HotBleibenPopup.tsx`, `BoosterPopup.tsx`. **Nie im Browser angeklickt.**

## Upgrade-Material: Booster im Umbauen, ein Ziel-Menü (01.11.2026)

Initiative-Bonus und Zusatzaktionen stehen bei Upgrade-Material und Ki-Tama im Umbauen, dieselbe Auswahl wie beim Chrom. Im Besitz ein Dropdown „Passt an“ statt Waffenart plus Zieltyp. `CharacterSheetPanel.tsx`, `items/api.ts`. **Nie im Browser angeklickt.**

## Overclock in der Kampfkarte (01.11.2026)

Beim Neuroweaver im Cyberkampf steht Overclock neben den anderen Funktionen, gleiche Kachel, Würfel dazu. Antippen zeigt den Pool und legt Willenskraft als Bonuswürfel drauf, Deckel 12. Dieselben Regler sitzen in den Matrix-Fenstern. `OverclockFenster.tsx`, `MatrixFenster.tsx`, `Kampfkarte.tsx`. **Nie im Browser angeklickt.**

## Neuroweaver-Hack: Willenskraft als ICE, Überschuss als Schlagschaden (01.11.2026)

Im Kampf ist das ICE eines Neuroweavers seine restliche Willenskraft, nicht Fassung plus Geistesschärfe. Der Pool füllt sich nur bis zum unverbrauchten Stand, Electronic Warfare kommt obendrauf. Ihn schaltet man nicht: Erfolge über dem ICE werden Schlagschaden, ohne Deckel 3, ohne Rüstung. Ein Decker im Matrix-Hot wählt schalten (Deckel 3) oder denselben Überschuss als Schlagschaden. `matrix.py`, `MatrixFenster.tsx`, Kampfkarte zeigt den Pool. **Nie im Browser angeklickt.**

## Gehacktes Deck zieht von allein nach (01.11.2026)

Kampfkarte und Charakterblatt fragen alle drei Sekunden, ob das Deck aus ist. Auf der Karte steht „aus“, auf dem Blatt verschwindet die Zeile. Beides kommt wieder, sobald die Sperre fällt — ohne Neuladen. `Kampfkarte.tsx`, `Charakterblatt.tsx`. **Nie im Browser angeklickt.**

## Decker-Hot neben Cyberdeck (01.11.2026)

Der Knopf hing neben der Runde. In der eigenen Kampfkarte sitzt er jetzt neben der Überschrift Cyberdeck, sobald Cyberkampf an ist. Drohnen- und SL-Karten nicht. `Kampfkarte.tsx`, `SpielerAnsicht.tsx`. **Nie im Browser angeklickt.**

## Kampfkarte: Neuroweaver schaltet wie der Decker (01.11.2026)

Dieselben Knöpfe Kampf / Cyberkampf, sobald `weg` Neuroweaver ist — auch ohne Cyberdeck. Die Überschrift „Würfeln“ ist seit 05.11.2026 weg, die Knöpfe bleiben. Cyberkampf zeigt die NeuroWeaving-Pools (Willenskraft-Klick und Matrix-Fenster wie vorher), Kampf die Nahkampf-Würfel und Waffen. Der alte Block unter den Waffen ist weg. Hat er zusätzlich ein Deck, stehen beide Gruppen untereinander. `Kampfkarte.tsx`. **Nie im Browser angeklickt.**

## Matrix-Navigation-Fenster schmaler (01.11.2026)

Nur Matrix-Navigation: Fenster 440px statt 680px. Erfolg türkis, Fehlschlag magenta, beide groß. Andere Matrix-Aktionen bleiben breit. `Fenster` hat `schmal`. **Nie im Browser angeklickt.**

## Undefinierter Mentor in der Chatliste (01.11.2026)

Mentor-Punkte legen einen Platz „Undefinierter Mentor“ in ◍ Kontakte. Erster Klick beschreibt, die KI legt den NPC an und gibt 20 EP je Punkt auf vorhandene Werte aus. Kein kampagnenweiter Wiederverwender mehr. `spawn.py`, `mentor_ep.py`, `Messenger.tsx`. **Nie im Browser angeklickt.**

## Undefinierter Kontakt in der Chatliste (01.11.2026)

Spieler sehen leere Kontakte-Plätze unter ◍ Kontakte, gleiche Liste wie die Chats, Label „Undefinierter Kontakt“. Erster Klick öffnet die Beschreibung, `POST .../kontakte/{id}/generieren` legt den KI-Charakter an, der Chat geht auf, der Spieler sieht den Namen. `frontend/src/kontakte/Messenger.tsx`. **Nie im Browser angeklickt.**

## Vorgefertigte Signifikanz (01.11.2026)

SL setzt am Häkchen „Vorgefertigter Charakter“ die Stufe `vorgefertigtSignifikanz`:
Normal (kein Leuchten), hervorheben (Magenta-Puls, etwa halb so breit wie Gold), Wichtig (breiteres
Gold-Puls). Auswahl und SL-Kacheln sortieren wichtig, dann hervorheben, dann
den Rest. Feld an `Person`, Bestand ohne Feld gilt als normal. **Nie im Browser
angeklickt.**

## Vorgefertigte Auswahl zeigt Häretiker (01.11.2026)

In der Spieler-Auswahl steht bei einem Häretiker „Häretiker“, nicht „Magier“.
Karte und Steckbrief. `weg` bleibt `MAGIER`, die Liste liefert `magieFlavor`.
`SpielerEinstieg.tsx`, `GET /api/spieler/vorgefertigte`. **Nie im Browser
angeklickt.**

## Ki-Tama-Beschwörung einmal pro Kampf (01.11.2026)

Jedes Ki-Tama nur einmal pro Kampf, auch Stufe 1. Fehlwurf verbraucht den Ruf
nicht, Patzer schon. Die Item-ID hängt am Kampf, nicht am Critter. Ist der Ruf
weg und der Critter nicht mehr in der Initiative, verschwindet die Kachel —
kein „Diesen Kampf schon gerufen“. Solange er drin ist, bleiben Runden und
Kampfkarte. **Nie im Browser angeklickt.**

## Parade-Bonus an Waffen (31.10.2026)

`paradeBonus` auf Waffe und Chrom-als-Waffe. Extra-Würfel nur beim Parieren
mit genau dieser Waffe. Angriff und die globale P-Zahl bleiben ohne den Bonus.
Schild: Schaden 0, Parade-Bonus gesetzt. Mindeststärke nicht gebaut.

## Spieler setzen Drohnen- und Gegenstandsbilder, Zeichnen überall (31.10.2026)

Spieler dürfen das Bild der eigenen Drohne/des eigenen Fahrzeugs setzen und
leeren (`POST`/`DELETE .../personen/{id}/bild`, nur der Rigger) und dasselbe
an der eigenen Ausrüstung inklusive Drohnen-Besitz (`.../gegenstaende/{id}/bild`).
Fremde Personen bleiben 404. Neben Hochladen und KI-Bild gibt es überall
✎ Zeichnen (Skizze) und ◈ Zeichentisch (Klecks). **Nie im Browser angeklickt.**

## Drohnen-Umbau: Namen ausgeschrieben, Blatt nur mit Punkten (31.10.2026)

Im Umbau standen Attributnamen auf „Stär…“ / „Ges…“. Name jetzt in der eigenen
Zeile, Punkte darunter (`levelup.css`, gilt auch für Level-Up und das
Weitere-Fertigkeiten-Fenster). Katalogname bleibt Geschick, nicht
Geschicklichkeit. Charakterblatt einer Drohne/eines Fahrzeugs zeigt unter
Fertigkeiten nur Zeilen mit Punkten (Hot und Ausrüstungsbonus zählen mit).
`Charakterblatt.tsx`. **Nie im Browser angeklickt.**

## Probenfenster zeigt Kurztext und Detail (31.10.2026)

Klick auf Sphäre/Gott oder Fertigkeit öffnet weiter das Probenfenster
(Größenleiter bzw. Würfel und Attribute). Darin steht jetzt der
Tooltip-Kurztext, darunter ein Detail-Knopf für die Langfassung — das
Fragezeichen bleibt, ist aber nicht mehr der einzige Weg.
`frontend/src/traits/Probe.tsx`. Häretiker sehen den Gott-Text. Zusatzfertigkeiten
nehmen Kurz- und Detailtext aus dem Katalog, nicht aus den Trait-Erklärungen.
**Nie im Browser angeklickt.** `tsc -b` grün.

## Montierte Upgrades/Ki-Tamas für die SL sichtbar, beschworener Critter zeigt echten Namen (31.10.2026)

Zwei Mark-Bugreports direkt im Anschluss an Verschlossene-Kisten/Hineinlegen:

**1) "Als SL kann ich Ki-Tamas/Waffen-Upgrades nicht mehr sehen, wenn sie
verbaut sind."** Der 29./30.10.2026-Fix (montierte Augments verschwinden aus
der normalen Ablage-Gruppierung, weil sie an ihrem Trägergegenstand hängen)
hatte sie in `PCInventar.tsx` (GM-Personen-Popup) und
`GegenstaendeUebersicht.tsx`/`aufbewahrung.ts` (campagnenweite Übersicht)
komplett aus jeder Liste entfernt — nur noch als reiner Namens-Text auf der
Trägerwaffe sichtbar, nie mehr selbst anklickbar. Jetzt: `PCInventar.tsx`
bekommt eine eigene Sektion "🔩 Montierte Upgrades" (analog zur bestehenden
"Verbaut"-Sektion für Chrom); `aufbewahrung.ts::ermittleBereiche` nimmt einen
neuen optionalen dritten Parameter `mitMontiert` (Default `false`, damit die
Spieler-Ansicht ihr bisheriges Verhalten unverändert behält) und baut damit
einen eigenen "Montiert"-Reiter, den nur `GegenstaendeUebersicht.tsx` aktiv
anfordert; `filtereNachBereichen` zeigt montierte Stücke nur, wenn dieser
Reiter angewählt ist. Zusätzlich bekommt die Kachel selbst (`GegenstandKachel.tsx`
UND `GegenstandRow` in `CharacterSheetPanel.tsx`) ein neues Fähnchen "🔩 an
{Trägername}", wenn `item.montiertAnId` gesetzt ist — das Stück bleibt
vollständig ansehbar, zeigt aber auf einen Blick, dass es gerade verbaut ist.

**2) Frisch beschworener Ki-Tama-Critter zeigte "Unbekannte Person" statt
seines Namens in der Initiativliste.** `kampf/repository.py::hole()` baut für
die Spieler-Sichtbarkeits-Alias-Logik (`kampf/sichtbarkeit.py::fuer_spieler`,
"Unbekannter Ork" für fremde NPCs) eine `drohnen_besitzer`-Map, die bisher nur
Drohnen/Fahrzeuge über die `BEGLEITET`-Kante erfasste. Ein per Ki-Tama
beschworener Critter ist zwar auch `personType: NPC`, hängt aber NIE über
`BEGLEITET` an seinem Besitzer (nur über das Ki-Tama-Item mit
`beschworenerCritterId`, siehe `entities/repository.py::critter_besitzer`,
dort schon am 30.10.2026 für den Berechtigungs-Check gefixt) — für die
Namens-Anzeige fehlte dieselbe Korrektur. Die Query erfasst jetzt zusätzlich
`istCritter`-Personen UND den Ki-Tama-Besitz-Pfad (`OPTIONAL MATCH
(p2)-[:BESITZT]->(:Gegenstand {beschworenerCritterId: d.id})`), genau wie
schon bei `critter_besitzer()`. Betrifft nur die Spieler-/Vorschau-Sicht
(`viewer.role != "GM"`) — die SL sah den echten Namen schon vorher direkt.

**Verifiziert:** `npx tsc -b` sauber, Backend-Tests grün (44 gezielte +
volle Suite 920 passed / 55 failed — identische Fehlerliste vor und nach der
Änderung, alle vorbestehend und umgebungsbedingt, siehe
`test_zugriffsschutz_drohnen_ausruestung.py`/`test_flora_fauna.py`, keine
davon durch diese Änderung verursacht). **Kein Browser-Klicktest** — bitte am
Spieltisch gegenprüfen, dass die "Montiert"-Sektion/der Reiter korrekt
auftaucht und der Critter-Name jetzt stimmt.

## Bugfix: "Gegenstand erstellen" tat nichts (31.10.2026)

Mark-Bugreport: Weapon direkt für einen NPC anlegen (campaignweite
Gegenstände-Übersicht, `GegenstaendeUebersicht.tsx`) — Klick auf "Gegenstand
erstellen" tat buchstäblich nichts, kein Fehler, kein Popup-Schließen.
Ursache: `addItem` brach bei fehlendem Namen/Typ/Besitzer mit einem reinen
`return;` ab, ganz ohne Rückmeldung — HTML5 `required` allein reicht hier
nicht zuverlässig (Select/Input sitzen in einem portal-basierten `Fenster`,
die native Validierungs-Sprechblase kann darin unsichtbar/verdeckt bleiben).
Jetzt setzt jeder Abbruchpfad eine sichtbare rote Fehlermeldung im Formular
(„Bitte zuerst einen Typ wählen." / „...Besitzer wählen..." / „...Namen
eingeben."), die beim Schließen/Öffnen des Popups zurückgesetzt wird.

Zur Einordnung (kein Code nötig, schon vorhandenes Verhalten): ein Gegenstand,
der direkt mit Besitzer (z.B. einem NPC) angelegt wird, ist bereits per
Schema-Default `einzigartig=true`, `istVorlage` wird serverseitig immer auf
`false` erzwungen sobald ein Besitzer übergeben wird, und `hatMenge=false`
heißt automatisch "nicht stapelbar" — die drei von Mark gewünschten
Eigenschaften brauchen beim direkten Anlegen für einen NPC keine weitere
Aktion.

**Verifiziert:** `npx tsc -b` sauber. **Kein Browser-Klicktest** — das
Browser-Tool kann `localhost` nicht erreichen (Netzwerksperre, siehe
„Messenger-Mobil-Fixes" weiter unten), nur Code-Review. Bitte am Dev-Server
gegenprüfen, ob die Fehlermeldung bei leerem Namen/fehlendem Besitzer jetzt
erscheint.

## Verschlossene Kisten (30.10.2026)

Behälter kann ein Schloss haben, genau eine Art: `passwort` (Rätseltext sichtbar, Lösung ist das Passwort, Vergleich ohne Großschreibung), `schluessel` (ein bestimmter Gegenstand, den der Spieler besitzen und erreichen muss) oder `spiel` (5 Tasten, SL setzt die Länge, Zufallsfolge, Fehler von vorn, kein Limit). Auf bleibt auf, bis die SL wieder zusperrt. Nur die SL setzt das Schloss (am Behälter in den Optionen, vor dem Rausgeben). Inhalt mit `LIEGT_IN` in eine noch zue Kiste sieht der Spieler nicht — auch nicht per Einzelabruf. Lösung und Schlüssel-ID gehen nie an Spieler. Beim Weitergeben wandert der Inhalt mit. `POST .../oeffnen` und `POST .../schloss/spiel`.

## Hineinlegen jetzt vom Behälter aus, Umbenennung der Einzigartig-Häkchen (31.10.2026)

Zweiter Anlauf zum Behälter-Feature von weiter oben: Mark wollte den
Workflow umgekehrt — nicht am Gegenstand ein Ziel suchen, sondern **am
Behälter nach einem Gegenstand suchen** und ihn hineinlegen ("ich gehe auf
den Behälter, und dann kann ich nach einem Gegenstand suchen den ich dann
hineinlege"). Neuer Endpunkt `POST .../{behaelterId}/hineinlegen`
(`HineinlegenRequest{gegenstandId}`, GM-only) + `repository.lege_in_behaelter`:
erkennt automatisch Vorlage vs. Einzelstück, genau wie beim Zuweisen an eine
Person (`assign_copy`/`assign_owner`), nur mit einem Behälter statt einer
Person als Ziel:
- **Vorlage** → unabhängige Kopie OHNE Besitzer (liegt lose in der Kiste,
  bis jemand sie herausnimmt), Vorlage selbst bleibt stehen. Sichtbarkeit
  übernimmt die des Behälters, nicht die der Vorlage.
- **Echtes Einzelstück** → direkt umgelegt (`set_ablage`), kein Kopieren.
  Dieselben Chirurgie-Guards wie bei `.../ablage` (verbautes Chrom/natürliche
  Rüstung lassen sich nicht hineinlegen).

Frontend: neues `BehaelterHineinlegenPopup.tsx` — lädt `itemsApi.listAlle`
(dieselbe campaignweite Liste wie die Übersicht), Suchfeld filtert
clientseitig nach Name/Typ/Besitzer, kein eigener Such-Endpunkt. Button
"📥 Gegenstand hineinlegen…" sitzt im Bearbeiten-Fenster eines Behälters,
direkt unter dem Schloss-Formular (`istGm && istBehaelter`).

Zusätzlich auf Marks Wunsch die drei "Einzigartig"-Häkchen im
Optionen-Bereich umbenannt (reine Label, keine Feld-Umbenennung):
"Einzigartige Kopie wird erstellt" → "Vorlage - Kopie wird erstellt",
"Einzigartig - keine Vorlage" unverändert, das eigenständige Lore-Häkchen
`einzigartig` → "Nicht Stapelbar" (beschreibt treffender, was es bewirkt:
blockiert Zusammenlegen/Mengenverfolgung).

**Verifiziert:** `npx tsc -b` sauber, volle Backend-Suite ohne neue
Regression (54 vorbestehende Windows-Proactor-Fehlschläge, identisch zur
vorigen Messung). **Noch nicht am Spieltisch getestet.**

## SL kann jetzt campaignweit in Behälter legen (31.10.2026)

Mark nach dem ersten Schloss-Test: "ich hab als SL keine Möglichkeit etwas in
einen Behälter zu legen". Ursache: `GET .../ablageziele` (Ziel-Auswahl im
Bearbeiten-Fenster, "Wo es geführt wird" → "Gelagert") listete nur Behälter
desselben Besitzers wie der umzulegende Gegenstand
(`moegliche_ablageziele`) — bei zwei besitzerlosen Vorlagen (Beute + frisch
angelegte Schatzkiste) traf das nie zu, die Kiste tauchte im Auswahlfeld nie
auf. Der eigentliche Umlege-Endpunkt (`POST .../ablage`) hatte diese
Einschränkung für die SL nie (kein Besitz-Check bei `viewer.role == "GM"`) —
nur die Zielliste im Frontend war zu eng.

Fix: neue `alle_ablageziele_fuer_gm` (`items/repository.py`) liefert für die
SL **alle** Behälter der ganzen Kampagne (plus Besitzername zur
Unterscheidung gleichnamiger Rucksäcke), nicht nur die des Gegenstand-
Besitzers. `GET .../ablageziele` verzweigt darauf bei `viewer.role == "GM"`,
Spieler bleiben auf die eigenen Ziele beschränkt. Kein neuer Button nötig —
die bestehende "Gelagert"-Auswahl im Bearbeiten-Fenster reicht jetzt einfach
weiter.

Zusätzlich, zweiter Teil der Anfrage ("sehen was darin ist, direkt in der
Übersicht"): jede Behälter-Kachel in `GegenstaendeUebersicht.tsx` zeigt jetzt
eine Marke mit der Anzahl der enthaltenen Gegenstände (`📦 3`) bzw.
`🔒 verschlossen` bei zuer Kiste — ohne erst den Bereichs-Reiter dafür
anklicken zu müssen. Zählbasis ist dieselbe gefilterte Liste wie die
Reiter-Zahl, damit beide nie widersprechen.

**Verifiziert:** `npx tsc -b` sauber, volle Backend-Suite ohne neue
Regression (54 vorbestehende Windows-Proactor-Fehlschläge unverändert, kein
Treffer unter "ablage"). **Noch nicht am Spieltisch getestet.**

## Spieler sieht jetzt alle eigenen Behälter beim Umlegen (31.10.2026)

Dritter Anlauf zum Behälter-Thema: Mark hat einen Charakter mit **mehreren**
getragenen Behältern, aber am Gegenstand selbst ("Wo ist es?") gab es nur
einen einzigen, hartcodierten "Rucksack"-Knopf — benannt nach dem ERSTEN
gefundenen getragenen Behälter (`items.find(i => i.typ === "Behälter" && ...)`
in mehreren Komponenten). Der zweite Behälter war als Ziel schlicht nicht
wählbar.

Fix ausschließlich im Frontend — Backend konnte das schon immer:
`GET .../ablageziele` liefert Spielern bereits alle eigenen Behälter+Orte
(`moegliche_ablageziele`), und `POST .../ablage` erlaubt Spielern explizit
das Setzen von `zielId` (dieselbe Route, die auch `BehaelterHineinlegenPopup`
nutzt). Nur `GegenstandKachel.tsx` hat das nie genutzt. Jetzt holt sie
`ablageziele` live beim Öffnen (wie `CharacterSheetPanel.tsx` es für die SL
schon tut) und zeigt pro Behälter/Ort einen eigenen Knopf — Klick setzt
`GELAGERT` + die passende `zielId`, exakt derselbe Mechanismus wie beim
Hineinlegen vom Behälter aus. Die alten `behaelterName`/`behaelterId`-Props
(ein einzelner geratener Behälter) sind komplett raus, inkl. aller
Aufrufstellen (`Fachfenster.tsx`, `SpielerAnsicht.tsx`, `PCInventar.tsx`,
`DrohnenAusruestung.tsx` — letztere bekommt dabei auch gleich `campaignId`
mit, damit Rigger/GM an Drohnen-Ausrüstung dieselbe Auswahl haben).
`onUmlegen` trägt jetzt überall `(ablage, zielId?)` statt nur `(ablage)`.

**Verifiziert:** `npx tsc -b` und `npm run build` sauber. **Noch nicht am
Spieltisch getestet.**

## Versteck-Orte statt jedem Ort als Lagerziel (31.10.2026)

Direkte Folge des Features von weiter oben: Mark sah als Spieler beim
Umlegen plötzlich **jeden** Ort der Kampagne als Ziel, nicht nur sinnvolle
eigene — Ursache war, dass `moegliche_ablageziele` schon immer JEDEN Ort
zurückgab (nie campaignweit eingeschränkt gewesen, anders als die
Behälter-Hälfte der Funktion). Mark: "wir bräuchten an einem Ort die
Möglichkeit es zum Versteck einer bestimmten Person zu machen, und dann
kann sie dort natürlich Dinge lagern, aber nur dort".

Neues Feld `Ort.versteckVonPersonIds: list[str]` (generisches Entitäts-
Feld-Muster, `ORT_FIELDS` + `_BOGEN_DEFAULTS["versteckVonPersonIds"] = []`
fürs Bestandsdaten-Netz, Stolperstein 9). Liste statt Einzel-Besitzer —
Mark wollte explizit, dass auch ein gemeinsames Party-Safehouse mehreren
PCs gehören kann. GM setzt es im Ort-Bearbeiten-Fenster (`OrtDetail.tsx`,
Mehrfachauswahl unterhalb der Sichtbarkeits-Felder, derselbe
`pcOptions`-Multiselect wie bei `VisibilitySelector`).

`moegliche_ablageziele` (Spieler-Pfad) filtert Orte jetzt auf
`person_id IN coalesce(o.versteckVonPersonIds, [])` statt alle
zurückzugeben. `alle_ablageziele_fuer_gm` bleibt bewusst unverändert — die
SL soll weiterhin campaignweit jeden Ort als Ziel sehen (siehe Eintrag
„SL kann jetzt campaignweit in Behälter legen" oben).

Fahrzeug/Drohne als Ablageziel bewusst NICHT mitgebaut: Mark hat sich für
den bestehenden Mechanismus entschieden (Übergeben/Besitzerwechsel in
`DrohnenAusruestung.tsx`, bereits fertig) statt eines neuen
"nur verstaut, bleibt eigener Besitz"-Wegs.

**Verifiziert:** `npx tsc -b`/`npm run build` sauber, Live-Test gegen
lokale Neo4j (Ort mit/ohne `versteckVonPersonIds` angelegt, nur der eigene
Versteck-Ort kam bei `moegliche_ablageziele` zurück). **Noch nicht am
Spieltisch getestet.** Vorbestehend und NICHT dieses Feature betreffend:
`test_bogenfeld_defaults.py` meldet fehlende `_BOGEN_DEFAULTS`-Einträge für
`istDrohne`/`istFahrzeug` (PERSON_FIELDS, unabhängig von diesem Umbau).

## Aktueller Aufenthaltsort zählt auch als Ablageziel (31.10.2026)

Direkte Nachbesserung zum Versteck-Feature: Mark war mit seiner Party an
einem Ort, sein Spieler stand dort, konnte aber nichts ablegen — der Ort
war schlicht kein markiertes Versteck. Mark wollte explizit NICHT, dass
das zur Versteck-Pflicht wird: körperliche Anwesenheit soll von sich aus
reichen.

`moegliche_ablageziele` bekommt eine dritte UNION-Zeile:
`(:Person)-[:MITGLIED_VON]->(:Party)-[:BEFINDET_SICH_AN]->(o:Ort)` — der
Ort, an dem die eigene Party gerade `BEFINDET_SICH_AN` ist, zählt
zusätzlich zum Versteck. Nur Ort als Ziel-Typ, ein `Event` als
Aufenthaltsort ergibt kein Lagerziel. `MITGLIED_VON` ist höchstens eine
Kante pro Person (siehe party/repository.py), das UNION dedupliziert
ohnehin, falls Versteck und Aufenthaltsort zufällig derselbe Ort sind.

Dabei gleich zwei Symbol-Verwechslungen aus dem Mehr-Behälter-Feature
behoben (Mark: "Mitgeführt" und "Weitergeben" beide gelb und ähnlich,
außerdem "vorher das kleine Rucksack-Symbol, das hat mir besser gefallen
als das Kastl im Kastl"): `GegenstandKachel.tsx` tauscht "Mitgeführt"
(keine feste Zuordnung) von ✋ auf ▣, die echten Behälter in der
Ziel-Liste von ▣ auf 🎒 zurück.

**Verifiziert:** `npx tsc -b`/`npm run build` sauber, Live-Test gegen
lokale Neo4j (Party mit Aufenthaltsort angelegt, nur dieser Ort kam bei
`moegliche_ablageziele` zurück, fremder Ort weiterhin gefiltert). **Noch
nicht am Spieltisch getestet.**

## Fremde Sachen am gemeinsamen Ort aufheben (31.10.2026)

Letzte Lücke in der Ablage-Ort-Kette: Rigger legt einen Gegenstand am
aktuellen Aufenthaltsort ab, IT-Sicherheitsmann steht an derselben Stelle —
sieht das Ding aber nicht, kann es nicht nehmen. Ursache: die normale
Inventaransicht (`SpielerAnsicht.tsx::meineRohAlle`) zeigt bewusst nur den
eigenen Besitz — "fremde Verstecke gehen einen nichts an" galt bisher
zurecht für alles, aber ein gemeinsamer Ort ist kein fremdes Versteck.

**Neues Fach außerhalb von `bereiche`/`ermittleBereiche`:** ein Knopf mit
dem Namen des aktuellen Aufenthaltsorts (📍, eigener State `meinePartyOrt`,
aus der ohnehin laufenden Party-Abfrage im `useNachladen`-Zyklus) zeigt ALLE
dort liegenden Sachen aus der schon geladenen campaignweiten `sachen`-Liste
(`itemsApi.listAlle`, serverseitig sichtbarkeitsgefiltert) — nicht nur
eigene. Neue Komponente `OrtFachFenster.tsx`: eigene Sachen bekommen die
volle `GegenstandKachel` (Umlegen/Weitergeben/Zusammenlegen), fremde nur
eine schreibgeschützte Kachel plus "📥 Aufheben"-Knopf (gleiche Position wie
`.gg-zurueckgeben` bei der Drohnen-Ausrüstung).

**Neue Route `POST .../{item_id}/aufheben`** (zweite Spieler-Schreibroute
neben `.../ablage`, diesmal an FREMDEM Besitz — deshalb keine
Besitzprüfung, sondern `repository.aufheben` prüft die Ort-Erreichbarkeit
über genau dasselbe `moegliche_ablageziele` wie beim Ablegen: wer es dort
hinlegen dürfte, darf es auch aufheben). Macht `transfer_owner` +
`set_ablage(..., "RUCKSACK", None)` — Besitzwechsel plus zurück auf
"mitgeführt". Kein Verhandeln/Annehmen wie beim Weitergeben nötig, es liegt
einfach da.

**Verifiziert:** `npx tsc -b`/`npm run build` sauber, Live-Test gegen
lokale Neo4j (Riggers Gegenstand am Ort abgelegt, IT-Sicherheitsmann hebt
auf → Besitz wechselt, Ablage zurück auf RUCKSACK; nicht erreichbarer Ort
korrekt mit `OrtNichtErreichbar` abgelehnt). `test_zugriffsschutz.py`:
neue Route korrekt in `OHNE_GM_ERLAUBT`, keine neuen Fehlschläge (die
übrigen sind dieselben vorbestehenden, nicht mit diesem Umbau
zusammenhängenden — lexikon/charakter-neu/kampf-hot/beschwoeren/
erstellung-kommentar). **Noch nicht am Spieltisch getestet.**

## "Mitgeführt" vs. echter Rucksack: Reiter in der Übersicht vertauscht (31.10.2026)

Vierte Nachbesserung zum Mehr-Behälter-Feature, Mark-Bugreport per Screenshot:
in der SL-Übersicht (`GegenstaendeUebersicht.tsx`) UND im Spieler-Inventar
(`SpielerAnsicht.tsx`) — beide nutzen `items/aufbewahrung.ts::ermittleBereiche`
— standen zwei Reiter, die beide "Rucksack" hießen, mit vertauschten Symbolen:
der neutrale "mitgeführt, in keinem bestimmten Behälter"-Bereich hieß nach dem
getragenen Rucksack UND trug dessen 🎒, während das echte Fach des Rucksacks
(Inhalt, der per `ablageZielId` tatsächlich darin liegt) das neutrale ▣ zeigte
— genau umgekehrt zu der Symbolik, die `GegenstandKachel.tsx::grundAblagen`
seit dem Eintrag "Aktueller Aufenthaltsort zählt auch als Ablageziel" oben
bereits richtig macht (▣ = kein bestimmter Behälter, 🎒 = ein bestimmter).

Ursache: `ermittleBereiche` stammt noch aus der Zeit vor dem
Mehr-Behälter-Feature (einzelner hartcodierter Rucksack) und benannte den
"MITGEFUEHRT"-Bereich nach dem ersten getragenen Behälter samt dessen
Symbol — bei mehreren getragenen Behältern ohnehin unsinnig, und seit es pro
Behälter ein eigenes Fach gibt (`ablageZielId`), eine Namenskollision mit
genau diesem Fach. Fix: `MITGEFUEHRT` heißt jetzt immer neutral "Mitgeführt"
mit ▣, deckungsgleich mit `grundAblagen`. `symbolFuer` (für die Lagerort-
Fächer) bleibt bewusst bei ▣ für Behälter — das deckt sich mit dem
Typ-Katalog (`typKatalog.ts`, Behälter = ▣) und dem "Hineinsehen"-Knopf der
eigenen Kachel; das gleiche Symbol wie bei "Mitgeführt" ist unproblematisch,
weil die Namen jetzt nicht mehr kollidieren.

**Verifiziert:** `npx tsc --noEmit -p tsconfig.json` sauber. **Noch nicht am
Spieltisch getestet.**

## Hineinsehen beim ersten getragenen Behälter zeigte falschen Inhalt (31.10.2026)

Direkte Folge des Fixes oben, Mark gleich beim ersten Live-Test gefunden:
"wenn ich auf den ersten ausgerüsteten Behälter klicke und auf Hineinsehen,
bekomme ich den Inhalt von Mitgeführt, aber nur beim ersten, beim zweiten
passt's". Ursache war eine zweite Baustelle derselben alten
Ein-Behälter-Annahme, diesmal in `SpielerAnsicht.tsx::fachIdFuer`: die
Funktion suchte sich per `sachen.find(...)` explizit den ERSTEN getragenen
Behälter/Fahrzeug heraus und bog dessen "Hineinsehen" hart auf das
MITGEFUEHRT-Fach um (Rest-Annahme aus der Zeit, als "Mitgeführt" noch nach
dem Behälter benannt war). Jeder weitere Behälter lief korrekt über sein
eigenes `ablageZielId`-Fach — daher traf es nur den ersten.

`ermittleBereiche` erzeugte für getragene, unversperrte Behälter bisher aber
auch gar kein eigenes Fach (Begründung war exakt dieselbe überholte
Annahme) — ohne das hätte „Hineinsehen“ beim ersten Behälter nach Entfernen
der Sonderregel einfach gar nichts mehr angezeigt. Fix in zwei Teilen:
`aufbewahrung.ts` gibt jetzt JEDEM Behälter ein eigenes Fach, getragen oder
nicht, leer oder voll (wie Fahrzeuge/Kisten es schon immer bekommen);
`SpielerAnsicht.tsx::fachIdFuer` ist komplett raus, `inhaltVon` sucht nur
noch direkt über `item.id` im Fach.

**Verifiziert:** `npx tsc --noEmit -p tsconfig.json` sauber. **Noch nicht am
Spieltisch getestet.**

## Als nächstes geplant (Phase 3 — Frontend)

- **Ki-Tama-Attacken + Beschwörung: Gate auf "an ausgerüsteter Waffe montiert"**
  (30.10.2026, Mark nach dem ersten echten Klicktest am Spieltisch). Bug:
  Ki-Tama ist ein Waffen-Upgrade (`typ "Ki-Tama"` erzwingt `istAugment=true`)
  und wird normal als Augment an einer Waffe montiert — sein eigenes
  `ablage`-Feld bleibt dabei unverändert (meist `RUCKSACK`, siehe
  `items/aufbewahrung.ts`). Die erste Fassung der Attacken-Anzeige
  (`Kampfkarte.tsx`) prüfte aber `ausgeruestet` (Ki-Tama selbst müsste "Am
  Körper" liegen) — zeigte dadurch NIE eine Attacke für ein normal montiertes
  Ki-Tama. Mark, wörtlich: "Ki-Tamas dürfen nur dann funktionieren wenn sie
  mit einer Waffe verbunden sind, und wenn die Waffe ausgerüstet ist" — neue
  Regel für BEIDE Ki-Tama-Mechaniken (Attacke UND Beschwörung). Fix:
  `Kampfkarte.tsx::attacken` geht jetzt über `montiertAnId` auf eine der
  bereits berechneten ausgerüsteten Waffen, nicht mehr über das eigene
  `ablage`-Feld des Ki-Tama. `SpielerAnsicht.tsx::eigeneKiTamas` (Beschwören-
  Knopf) prüft dieselbe Bedingung clientseitig, UND `kampf/routes.py::
  item_beschwoeren` serverseitig (409 "Ki-Tama muss an einer ausgerüsteten
  Waffe montiert sein, um zu wirken" — der Endpunkt ist direkt erreichbar,
  Frontend-Ausblenden reicht nicht). **Verifiziert:** gegen echte bebop-Daten
  reproduziert (Marks "Blitz"/"Beschwörung: Erddrache" am "X-Corp VoltShock-3
  Schock-Stab" montiert, Schock-Stab ausgerüstet — `get_gegenstand` lieferte
  vor dem Fix korrekt alle Felder, nur die Kampfkarte-Logik sah falsch hin),
  volle Backend-Suite ohne Regression (55 vorbestehende Fehlschläge
  unverändert), `npx tsc -b` sauber, auf bebop deployed. **Bereit für den
  nächsten Klicktest.**

- **Beschwörungs-Ki-Tama: Kampftest-Nachbesserungen — Bogen-Sichtbarkeit,
  Probe ohne Zahleneingabe, Treffer-Knopf neben Initiative** (30.10.2026,
  Marks erster echter Klicktest). Drei Funde:
  1. **Bugfix:** `traits/routes.py::_darf_person_sehen` kannte das
     `istCritter`-Band nicht (nur `istDrohne`/`istFahrzeug` via
     `drohne_rigger`) — das "Beschworener Critter"-Fenster hing nach dem
     Beschwören ewig bei "Lade Kampfwerte…", derselbe Bug wie der
     Drohnen-Fix vom 26.10.2026, nur beim `critter_besitzer`-Band übersehen.
     Jetzt zusätzlich erlaubt: der Beschwörer über `critter_besitzer`
     (Tests in `test_zugriffsschutz_drohnen_bogen.py` erweitert).
  2. **`DeineBeschwoerungen.tsx`:** Probe-Popup verlangte bisher eine manuell
     eingetippte Erfolgszahl — Mark: "eigentlich gibts keinen Grund die
     Nummer hier einzugeben, hier muss man nur Beschwören oder Fehlschlag
     anklicken können". Jetzt zeigt das Popup die benötigten Erfolge groß
     (`.bo-poolzahl`, wie beim Reflex-Booster-Zweitwurf) sowie Intelligenz
     des Beschwörers (neuer eigener Bogen-Ladevorgang, `eigenePersonId`-Prop)
     und Beschwörungswert des Ki-Tama als reine Zahlen zum Würfeln; zwei
     Knöpfe "Beschwören"/"Fehlschlag" statt Zahlenfeld — "Beschwören" schickt
     serverseitig weiterhin die (jetzt intern errechnete) Erfolgszahl, kein
     API-Vertragsbruch.
  3. **`Kampfkarte.tsx`:** "⚡ Treffer eintragen" stand bisher unten bei
     Rüstung/Waffen, Mark wollte ihn direkt neben der Initiative-Zahl im
     Kopfbereich — im Gefecht ist das der erste Blick.

- **Ki-Tama-Attacken + neue Schadensart "Elementar"** (30.10.2026, Mark:
  "manche [Ki-Tama-Fertigkeiten] sind Attacken für den Kampf... für Attacken-
  Fertigkeiten hätte ich gerne dass sie wie Waffen im Kampfmodus angezeigt
  werden"). Zwei unabhängige Erweiterungen der bestehenden
  `ausruestungsfertigkeiten` (siehe Ki-Tama-Eintrag oben):
  1. **Neues Häkchen "Attacke"** pro Ausrüstungsfertigkeit-Zeile
     (`Gegenstand.attackenFertigkeiten: dict[str, bool]`, unabhängig vom
     Häkchen "Ki-Tama" — eine Fertigkeit kann beides, nur eins oder keins von
     beidem sein), plus `attackenSchadensart: dict[str, SchadenArt]` je
     markierter Zeile. **Bewusst KEIN eigener Schadenswert** — Mark: "der
     Schaden sind die Erfolge die übrig bleiben", exakt wie bei Waffen die
     Nettoerfolge des Wurfs, nie ein fixer Bonus. Als Attacke markierte
     Fertigkeiten erscheinen in `Kampfkarte.tsx` in DERSELBEN Liste wie die
     Waffen, mit eigener Formel: Würfelpool = **Intelligenz + Fertigkeitswert,
     ausdrücklich ohne jeden weiteren Bonus** (Mark auf Nachfrage: "genau
     Intelligenz + Fertigkeitswert, keine weiteren Boni" — kein
     Ausrüstungsbonus, keine Geschicklichkeit/Rüstungsabzug wie bei Waffen).
  2. **Neue Schadensart "Elementar"** (`items/schemas.py::SchadenArt` von drei
     auf vier Werte erweitert, dieselbe Erweiterung in `items/api.ts`).
     Löst sich NICHT selbst auf — `kampf/ruestung.py` kennt weiterhin nur die
     drei physischen Arten (schlag/schwer/aggraviert). Stattdessen fragt
     [ÜBERHOLT 15.11.2026: Elementar ist in der Treffer-Eingabe nicht mehr wählbar]
     `RuestungsTreffer.tsx` beim Eintragen eines Treffers mit Art "Elementar"
     zusätzlich nach der **Effektivität gegen das Ziel** (Mark: "meist
     Tödlicher Schaden, außer er ist sehr effektiv, dann Schwerheilbar, oder
     nicht effektiv dann Schlagschaden") — sehr effektiv → Schwerheilbar,
     effektiv → Tödlich, nicht effektiv → Schlag; erst die aufgelöste Art geht
     an den Server. Bewusst **keine automatische Typen-Tabelle**
     (Feuer/Eis/...) — die Spielleitung entscheidet die Effektivität am
     Tisch, kein Daten-Overhead für Elementar-Resistenzen pro Kreatur.
     Schadensart-Dropdown (Waffen UND Ki-Tama-Attacken) hat jetzt die vierte
     Option "Elementar". Backend: `schemas.py` (SchadenArt-Literal,
     `attackenFertigkeiten`/`attackenSchadensart` durch alle drei
     Gegenstand-Schemas), `waffenbonus.py` (`_ART_ALIAS` um "elementar"
     ergänzt), `repository.py` (RETURN_FIELDS/_decode/create/update, gleiches
     Muster wie `kiTamaFertigkeiten`), `routes.py::_create_data` (sonst gehen
     die Felder beim Anlegen verloren, siehe `test_gegenstand_felder.py`).
     Frontend: `items/api.ts` (Typen + `SCHADEN_ART_LABEL`/
     `schadenArtFuerWaffe`/`schadenArtLabel` um "elementar" erweitert),
     `CharacterSheetPanel.tsx` (Checkbox "Attacke" + Schadensart-Select pro
     Ausrüstungsfertigkeit-Zeile, Elementar-Option im Waffen-Schadensartfeld),
     `Kampfkarte.tsx` (Attacken-Liste, eigene Pool-Formel), `RuestungsTreffer.tsx`
     (vierter Schadensart-Knopf + Effektivitäts-Unterauswahl). **Verifiziert:**
     volle Backend-Suite ohne Regression (55 vorbestehende Windows-Proactor-
     Fehlschläge unverändert, Diff gegen `git stash` auf `main` verglichen),
     `npx tsc -b` sauber. **Kein Klicktest** — bitte am Spieltisch: eine
     Ausrüstungsfertigkeit an einem Ki-Tama-Item als "Attacke" markieren,
     Schadensart setzen, ausrüsten und prüfen dass sie in der Kampfkarte
     neben den Waffen mit "INT <Pool>" auftaucht; bei "Treffer eintragen"
     einmal "Elementar" + jede der drei Effektivitäts-Stufen durchklicken und
     prüfen, dass Rüstung/Gesundheit wie bei der jeweils entsprechenden
     "echten" Schadensart rechnen.

- **Kampfkarte: Initiative-Klick für den eigenen Charakter, Kampf/Cyberkampf-
  Umschalter, fixierte Vitalwerte** (30.10.2026, Mark testet gerade den
  Decker). Initiative-Zahl in `Kampfkarte.tsx` war bisher nur bei
  Drohnen-Steckbriefen antippbar (`onInitiativeKlick`) — `SpielerAnsicht.tsx`
  sucht jetzt die eigene Teilnehmer-Zeile (`kampf.teilnehmer.find(personId
  === ich.personId)`) und reicht sie genauso durch, öffnet dasselbe
  `InitiativeSetzen`-Popup, das für Drohnen/Beschwörungen schon lief.
  Zweitens: ein Decker musste in "Deine Werte" an Gesundheit/Rüstung/
  Willenskraft vorbeischieben, um an die Cyberdeck-Werte zu kommen — jetzt
  zeigt die Überschrift "Würfeln" bei vorhandenem `deckBoni` zwei
  Umschalt-Knöpfe ("Kampf"/"Cyberkampf", State `kampfModus`), die zwischen
  Nahkampf-Würfeln+Waffenliste und den Cyberdeck-Pools hin- und herschalten
  — nur einer der beiden Blöcke ist je sichtbar. Drittens: `.kk-zustand`
  (Gesundheit/Rüstung/Willenskraft) ist in der eigenen Ansicht jetzt
  `position: sticky` innerhalb von `.ka-eigene` (CSS-Regel gezielt auf
  `.ka-eigene .kk-zustand`, NICHT global in `kampfkarte.css` — die
  Drohnen-Steckbriefe öffnen in einem Fenster-Popup mit anderem Hintergrund,
  dort hätte eine globale Regel einen Farbbruch gezeigt). **Verifiziert:**
  `npx tsc --noEmit` sauber. **Noch nicht am Spieltisch getestet** — Mark
  entscheidet nach dem Praxistest, ob Optik/Platzierung so passt.

- **Ki-Tama-Kachel: eigenes Bild statt Emoji, Verbrauchsgegenstand-Umbruch**
  (30.10.2026, Mark testete erstmals und fand: Ki-Tama fehlte ihm in der
  Typ-Auswahl beim Anlegen — Ursache war simpler als gedacht: **nichts war
  auf bebop deployed**, siehe Eintrag unten). `typKatalog.ts::TypEintrag`
  um optionale `symbolBild`/`label` erweitert: Ki-Tama zeigt jetzt Marks
  eigenes lila Kristallkugel-Bild (`assets/ki-tama.png`) statt 🔮 in der
  Kachel-Auswahl (`TypKachelAuswahl.tsx`), "Verbrauchsgegenstand" bricht
  dank weichem Trennzeichen (`\u00AD`) zweizeilig um, OHNE dass der
  gespeicherte `typ`-Wert selbst verändert wird (reine Anzeigesache).
  `symbolFuerTyp()` bleibt für andere Stellen (Shop-Listen etc.) unverändert
  beim Emoji-Fallback.

- **Deployment-Lücke gefunden: PnPTool läuft auf bebop, nicht lokal getestet**
  (30.10.2026). Alle Änderungen der letzten drei Sessions (Ki-Tama-Rename,
  Beschwörungs-Feature komplett) waren nur lokal committed, nie auf bebop
  deployed — deshalb sah Mark beim Testen weder die neue Kategorie noch
  irgendwas sonst Neues. Ablauf (siehe Wiki `deployment-debian-upgrade.md`):
  `git push`, dann `ssh root@bebop` (PuTTY-Key `C:\Users\Mark\Privat
  KEYSCM.ppk`), `cd /opt/pnptool/app && git pull`, `cd /opt/pnptool &&
  docker compose up -d --build backend frontend`. **Merke:** nach JEDER
  PnPTool-Session mit Mark fragen/direkt deployen, nicht stillschweigend nur
  lokal committen — sonst taucht am Spieltisch nichts Neues auf.

- **Beschwörungs-Ki-Tama: Probe-Gate + Kampf-Beitritt + Initiative-Wiederverwendung**
  (30.10.2026, zweite Runde direkt im Anschluss, siehe docs/wiki/concepts/
  augments-ausruestung.md). Mark korrigierte zwei Details, bevor das
  Frontend entstand: Probe braucht **mindestens 1 Erfolg** (nie gratis), und
  "das Fenster und die Funktion zum Eingeben haben wir ja schon bei den
  Zusatzaktionen und den Drohnen" — Initiative wird NICHT in der Probe
  mitgeschickt, sondern der Critter joint den Kampf mit `initiative=0`
  (exakt wie eine Drohne, `kampf/routes.py::drohne_dem_kampf_beitreten`-
  Muster inkl. Auto-Nummerierung) und die eigentliche Initiative läuft über
  die SCHON BESTEHENDE `melde_initiative`-Route, erweitert um
  `entities/repository.py::critter_besitzer` (Pendant zu `drohne_rigger`).
  Route umgezogen: `POST .../kampf/gegenstaende/{item_id}/beschwoeren`
  (vorher unter `items/`, jetzt bei `kampf/`, wo auch `drohne_beitreten`
  lebt). **Frontend:** `kampf/DeineBeschwoerungen.tsx` (neu, Spiegelbild von
  `DeineDrohnenImKampf.tsx`) in `SpielerAnsicht.tsx`, Probe-Popup zeigt
  benötigte Erfolge vorab, öffnet bei Erfolg dieselbe Kampfkarte+
  InitiativeSetzen-Kombi wie bei Drohnen. `Initiativliste.tsx` zeigt
  `rundenVerbleibend` als 🔮-Badge. **Verifiziert:** volle Backend-Suite ohne
  Regression (55 vorbestehende Fehlschläge unverändert), `npx tsc -b`
  sauber. **Bewusst NICHT gebaut:** SL-Seite im Umbauen-Formular, um einen
  Critter überhaupt als `beschworenerCritterId` zu verknüpfen — ohne das
  lässt sich die Kette noch nicht von vorne bis hinten durchklicken.

- **Beschwörungs-Ki-Tama: Critter-Auswahlfeld im Umbauen-Formular — Kette
  komplett** (30.10.2026, dritte Runde, Mark: "dann machen wir dieses
  Critter auswahlfeld noch, dann kann ich das testen"). Neues SL-Feld im
  Umbauen-Formular (`CharacterSheetPanel.tsx`), nur bei `typ === "Ki-Tama"`:
  Dropdown mit allen Crittern der Kampagne (`entitiesApi.listCritter`,
  derselbe Endpunkt wie die Begleiter-Übersicht, erst beim Öffnen geholt)
  setzt `beschworenerCritterId`, plus Schwierigkeitsgrad-Dropdown (+0/+1/+2)
  für `beschwoerungsSchwierigkeit`. Komplette Kette jetzt durchklickbar:
  Ki-Tama anlegen → Critter verknüpfen → Beschwörungsfertigkeit markieren →
  im Kampf beschwören → Initiative setzen → Runden ticken runter.
  **Verifiziert:** volle Backend-Suite ohne Regression, `npx tsc -b`
  sauber. **Bereit für den Klicktest am Spieltisch.**

- **Beschwörungs-Ki-Tama: Backend-Fundament für beschwörbare Critter**
  (30.10.2026, Marks FF7-Idee vom Vortag, siehe docs/wiki/concepts/
  augments-ausruestung.md Abschnitt "Beschwörungs-Materia"). Fünf
  Datenmodell-Fragen vorab geklärt: Critter fest gebunden (persistentes
  Pet, wiederverwendet `critter_besitzer_setzen`), Beschwörungswert = höchste
  als Ki-Tama markierte Fertigkeitsstufe (kein eigenes Feld), neuer einfacher
  Runden-Zähler (nicht Hot-Ampel/Zusatzaktionen-Muster), eigene
  Initiative-Zeile statt Hot-Drohne-Slot-Sharing, automatisches Mitrasten.
  Mark, wörtlich zur Reihenfolge: "wir müssen bevor man die initiative
  eingibt noch die probe im kampf menü einbauen" — die Probe ist ein Gate.
  **Neu:** `Gegenstand.beschworenerCritterId`/`beschwoerungsSchwierigkeit`
  (schemas/repository/routes), `items/beschwoerung.py` (reine Formel:
  `beschwoerungsstufe`, `benoetigte_erfolge`), `KampfTeilnehmer.
  rundenVerbleibend` + `kampf/repository.py::tick_beschwoerungen` (tickt bei
  jedem `weiter()`-Rundenwechsel runter, entfernt bei 0), neue Spieler-Route
  `POST .../gegenstaende/{item_id}/beschwoeren` (Probe-Gate + fügt Critter
  in den laufenden Kampf ein), `entities/repository.py::
  critter_von_besitzer` + `traits/routes.py::_mit_gebundenen_crittern`
  (automatisches Mitrasten in beiden Rast-Routen). **Verifiziert:**
  `test_beschwoerung.py` (8 Tests), volle Backend-Suite ohne Regression (55
  vorbestehende Fehlschläge unverändert), `npx tsc -b` sauber. **Bewusst
  NICHT gebaut:** die komplette Frontend-Seite (kein Beschwören-Popup im
  Kampf-Menü, keine Critter-Verknüpfung im Umbauen-Formular, keine
  rundenVerbleibend-Anzeige im Tracker) — reines Backend-Fundament, als
  nächstes dran.

- **Materia umbenannt zu "Ki-Tama" + eigene Item-Kategorie** (30.10.2026,
  Mark: "wir nennen es Ki-Tama, tama aus dem Japanischen für Perle, und Ki
  wegen den KI-Kristallen"). Komplettes Rename des 29.10.2026-Features
  unten: `materiaFertigkeiten`→`kiTamaFertigkeiten` (schemas.py,
  repository.py, items/api.ts, CharacterSheetPanel.tsx — Checkbox-Label
  jetzt "Ki-Tama"), `MATERIA_PRAEFIX`→`KITAMA_PRAEFIX` ("materia::"→
  "kitama::"), `materia_schluessel`/`materia_entschluesseln`→
  `kitama_schluessel`/`kitama_entschluesseln` (erfahrung.py),
  `materia_fertigkeiten_liste`/`steigere_materia_fertigkeit`→
  `kitama_fertigkeiten_liste`/`steigere_kitama_fertigkeit` (items/
  repository.py), `_materia_preise`→`_kitama_preise` (traits/routes.py).
  `tests/test_materia.py`→`tests/test_kitama.py`. **Zusätzlich neue eigene
  Item-Kategorie "Ki-Tama"** (`items/typKatalog.ts`, Symbol 🔮) — Mark:
  "dann erschaffen wir das als neue Item Kathegorie die gleich funktioniert
  wie Upgrade-Material, dann macht es auch total sinn das man das auf
  Waffe und Rüstung anbringen kann". Folgt exakt derselben Regel wie Typ
  "Upgrade-Material": `items/routes.py::_create_data`/`update_item`
  erzwingt `istAugment=true` für `typ in ("Upgrade-Material", "Ki-Tama")`
  — dadurch automatisch montierbar auf Waffe/Rüstung/Cyberdeck/
  Riggerkonsole (`items/augments.py::AUGMENT_TRAEGER_TYPEN`), keine
  Sonderlogik nötig. Ein Ki-Tama-Item trägt wie gehabt
  `ausruestungsfertigkeiten`+`kiTamaFertigkeiten` für die Leveling-Mechanik
  UND kann zusätzlich als Augment montiert werden — beide Mechaniken sind
  unabhängig voneinander nutzbar. **Verifiziert:** `test_kitama.py` (7
  Tests, umbenannt von test_materia.py) + volle Backend-Suite ohne
  Regression (55 vorbestehende Fehlschläge unverändert, Diff gegen
  `git stash` auf `main` verglichen), `npx tsc -b` sauber. **Kein
  Klicktest** — bitte am Spieltisch: ein Item mit Typ "Ki-Tama" anlegen,
  prüfen dass es in der Werkbank als Upgrade erscheint und auf eine Waffe
  oder Rüstung montierbar ist, UND dass das alte Materia-Leveling (Häkchen
  "Ki-Tama" auf einer Ausrüstungsfertigkeit, im EP-Sheet hochleveln) nach
  der Umbenennung weiterhin funktioniert.

- **Materia-Fertigkeiten: Upgrade-Material-Skills mit eigener EP steigerbar,
  Stufe wandert bei Besitzerwechsel mit** (29.10.2026, Marks FF7/Crisis-Core-
  Idee: "wir könnten bei gewissen Skills die Möglichkeit ergänzen sie zu
  leveln... das Besondere wäre, dass die XP dann auf den Gegenstand
  übertragen werden"). Eine `ausruestungsfertigkeiten`-Fertigkeit (NEUE
  Fertigkeit NUR durch einen Gegenstand, z.B. "Blitz" an einem Zauberstab)
  kann die SL jetzt zusätzlich als **Materia** markieren (neues Feld
  `Gegenstand.materiaFertigkeiten: dict[str, bool]`, Checkbox pro Zeile im
  Umbauen-Formular) — Mark bewusst gegen "automatisch alle steigerbar":
  "eigenes Häkchen pro Fertigkeit", nicht jeder flache Item-Bonus soll EP
  anziehen. Markierte Fertigkeiten erscheinen dann **im normalen EP-Sheet
  neben den Skills** (Mark: "am besten einfach im XP-Steigerungssheet mit
  angezeigt… ich habe vor dass das grundsätzlich nur Skills sind") und
  kosten exakt wie eine normale Fertigkeit (Kategorie "Fertigkeit", Deckel
  6) — dieselbe Kostenkurve wie Sphären, siehe traits/erfahrung.py.
  **Kernidee:** die Stufe steht NICHT auf der Person, sondern bleibt im
  `ausruestungsfertigkeiten`-Dict des GEGENSTANDS selbst — ein Item-Knoten,
  der ohnehin schon beim Besitzerwechsel (Loot vom Endboss, Weitergeben)
  unverändert mitwandert. Kein Sondercode für "Loot behält Stufe" nötig, das
  passiert von selbst.
  Technisch ein synthetischer `traitDefId` (`"materia::<gegenstandId>::<name>"`,
  `traits/erfahrung.py::materia_schluessel`/`materia_entschluesseln`), den
  `POST .../personen/{id}/steigern` erkennt und auf
  `items/repository.py::steigere_materia_fertigkeit` statt auf die normale
  Katalog-Steigerung umleitet — das bestehende generische Steigern-Popup
  (`frontend/src/traits/LevelUp.tsx`) brauchte dadurch **keine einzige
  Code-Änderung**, Materia taucht einfach als weiterer Fertigkeiten-Eintrag
  auf. Nur steigerbar, solange der Gegenstand **ausgerüstet/verbaut** ist
  (`items/repository.py::WIRKT`, dieselbe Regel wie überall sonst) UND die
  aktuelle Person ihn besitzt (`:BESITZT`-Match) — self-service wie jede
  andere Fertigkeit, kein SL-Klick nötig. Backend: `items/schemas.py`
  (`materiaFertigkeiten`-Feld durch alle drei Gegenstand-Schemas und
  `repository.py` RETURN_FIELDS/_decode/create/update gezogen),
  `items/repository.py::materia_fertigkeiten_liste`/
  `steigere_materia_fertigkeit` (neu), `traits/routes.py::_materia_preise`
  (neu, hängt sich in `get_steigerungspreise` ein) + Materia-Zweig in
  `steigere_wert`. Frontend: Checkbox "Materia" pro Ausrüstungsfertigkeit-
  Zeile in `CharacterSheetPanel.tsx`, `items/api.ts` um `materiaFertigkeiten`
  ergänzt. **Bewusst NICHT gebaut:** das Crisis-Core-Konzept "Materia
  kombinieren" (Mark hat das selbst als mögliche Folge-Idee genannt, aber
  noch nicht entschieden). **Verifiziert:** 7 neue Tests
  (`test_materia.py`, reine Funktionen: Schlüssel-Rundreise, Name mit "::",
  Kostenkurve), volle Backend-Suite ohne Regression (55 vorbestehende,
  unrelated Windows-Proactor-Fehlschläge unverändert), `npx tsc -b` sauber.
  **Kein Klicktest** — bitte am Spieltisch: ein Upgrade-Material mit
  Ausrüstungsfertigkeit "Blitz" + Häkchen "Materia" anlegen, ausrüsten, im
  EP-Sheet prüfen dass "Blitz (<Itemname>)" bei den Fertigkeiten auftaucht
  und wie ein Skill kostet, hochleveln, dann den Gegenstand an eine andere
  Person übergeben und prüfen dass die Stufe dort erhalten bleibt.

- **Upgrade-Material erweitert: Waffenschaden/-art, Rüstungs-Absorption/
  Kästchen, Initiative/Zusatzaktionen als Augment-Effekt** (29.10.2026,
  zweite Nachbesserung direkt nach der Werkbank-Augments-Einführung oben,
  Mark: "ich würde gerne bei z.B. Decks oder Rigger Konsolen 'Hot'
  Funktionen hinzufügen können... Reflexbooster-Fähigkeit"). Ein Augment
  (`istAugment=true`) ist selbst ein `Gegenstand` mit vollem Schema — bisher
  wurde beim Montieren aber nur sein `traitBoni`-Feld ausgewertet. Jetzt
  zählen zusätzlich die schon vorhandenen Felder `schaden`,
  `ruestungReduktionBasis`, `ruestungKaestchenMax`, `initiativeBonus` additiv
  als Bonus aufs Ziel, `zusatzaktionen` kombiniert mit Sentinel-Vorrang
  (-1 "jede Runde" schlägt jede Zahl, `augments.py::kombiniere_
  zusatzaktionen`). `schadenArt` ist die Ausnahme — kein Bonus, sondern ein
  OVERRIDE (`wende_augment_boni_an`), abgesichert durch eine neue 409-Prüfung
  beim Montieren: ein zweites Schadensart-Augment am selben Ziel wird
  abgelehnt (Mark hat das explizit so entschieden, keine
  Letzter-gewinnt-Regel). Neues Feld `augmentZielTyp` (leer = alle
  AUGMENT_TRAEGER_TYPEN wie bisher, gesetzt = nur genau dieser
  Gegenstandstyp, z.B. ein Reflexbooster-Upgrade nur an Cyberdeck/
  Riggerkonsole) — unabhängig von `augmentWaffentyp`, das nur innerhalb von
  Waffen nach Kampffertigkeit filtert. Backend: `items/repository.py::
  augment_boni_fuer_ziel(e)` (neue Aggregations-Query über `MONTIERT_AN`),
  eingehängt in `initiative_modifikator` (zählt jetzt Augments auf JEDEM
  ausgerüsteten/verbauten Träger mit, nicht Hot-gated), `ausgeruestete_decks`
  (Zusatzaktionen inkl. Augment-Bonus — genau der Pfad, den
  `kampf/hot.py::booster_kandidaten`/`staerkstes` für die Hot-Ampel beim
  Decker nutzt) und `ruestungsteile` (Absorption/Kästchen-Bonus vor der
  natürliche-Rüstung-Anwendung). Reine Anzeige-/Kampfwerte, NIE
  zurückgeschrieben — deshalb nicht in `_decode` gebacken (hätte sonst
  Vorlagen-Kopien mit dem Bonus eingefroren), sondern als neuer
  `items/routes.py::_mit_augment_boni`-Schritt in den drei GET-Endpunkten
  (`list_items`, `list_all_items`, `get_item`) auf Waffe/Rüstung/Cyberdeck/
  Riggerkonsole-Items angewendet. Frontend: neues Zieltyp-Dropdown plus ein
  eigener "Wirkung am Ziel"-Block (Schaden/Reduktion/Kästchen/Initiative-
  Bonus/Zusatzaktionen/Schadensart) im "Ist selbst ein Upgrade"-Bereich des
  Umbauen-Formulars (`CharacterSheetPanel.tsx`), `AugmentTraegerPanel.tsx`
  filtert passende freie Upgrades jetzt zusätzlich nach Zieltyp.
  **Bewusst NICHT gebaut:** ein Verbraucher für Riggerkonsole-
  Zusatzaktionen — die Hot-Booster-Ampel (`kampf/hot.py`) kennt bisher nur
  Cyberdeck + verbautes Chrom, Riggerkonsole hat keine analoge
  Aktionsökonomie-Mechanik; ein Augment mit `augmentZielTyp=Riggerkonsole`
  und `zusatzaktionen` speichert zwar einen Wert, der aber aktuell nirgends
  gelesen wird — bitte mit Mark klären, ob/wie Rigger das nutzen sollen,
  bevor das vorschnell nachgebaut wird. **Verifiziert:** 24 neue Tests
  (`test_augments.py`, reine Funktionen), volle Backend-Suite ohne
  Regression (55 vorbestehende, unrelated Windows-Proactor-Fehlschläge
  unverändert, siehe Stolperstein 8), `npx tsc -b` sauber, **echter E2E-
  Test gegen laufende Neo4j** (Wegwerf-Skript, nicht committed: Deck +
  Reflexbooster-Augment angelegt, montiert, `augment_boni_fuer_ziel`/
  `initiative_modifikator`/`ausgeruestete_decks` lieferten die erwarteten
  Werte vor UND nach Montage, danach aufgeräumt). **Kein Browser-
  Klicktest** — bitte am Spieltisch: ein Upgrade-Material mit
  Initiative-Bonus 6 + Zusatzaktionen "jede Runde" anlegen, Zieltyp
  "Cyberdeck" setzen, an ein Deck montieren und im Kampf gegenprüfen, dass
  der Decker beim Hot-Gehen den Booster-Vorteil bekommt; dasselbe für eine
  Waffe mit Schadensart-Override und eine Rüstung mit Kästchen-Bonus.

- **Bugfix: montiertes Augment (z.B. Zielfernrohr) blieb trotzdem im
  Rucksack sichtbar** (29.10.2026, Marks Spieltisch-Bugreport direkt nach
  der Werkbank-Augments-Einführung oben). Ursache: Montieren setzt nur die
  `MONTIERT_AN`-Kante, das alte `ablage`-Feld des Augments (meist RUCKSACK)
  bleibt dabei unverändert stehen — die Ablage-Gruppierung
  (`items/aufbewahrung.ts::ermittleBereiche`/`filtereNachBereichen`, genutzt
  von SL-Übersicht UND Spieler-Inventar, sowie separat
  `entities/PCInventar.tsx`) kannte `montiertAnId` bisher gar nicht und
  zeigte das Augment deshalb weiterhin einzeln im Rucksack an, zusätzlich zu
  seiner Erwähnung als "montiertes Upgrade" auf der Trägerwaffe. Fix: alle
  drei Stellen filtern Gegenstände mit gesetztem `montiertAnId` jetzt
  konsequent aus der normalen Ablage-Anzeige heraus. **Noch unverändert
  bestehend (kein Bug, sondern bewusst offener Punkt von oben):** der
  Augment-Bonus selbst (`traitBoni`, z.B. +1 Schusswaffen) fließt nirgends
  in echte Würfelpools ein — das war beim Bau der Werkbank-Augments explizit
  als "noch nicht gebaut" vermerkt und betrifft nicht nur Augments, sondern
  `traitBoni` systemweit. **Verifiziert:** `npx tsc -b` sauber. Kein
  Backend betroffen, keine neuen Tests nötig (reine Frontend-Filterlogik).

- **Werkbank-Augments: Montieren/Demontieren/Reparieren für Waffe/Rüstung/
  Cyberdeck/Riggerkonsole/Drohne/Fahrzeug** (29.10.2026, zweiter Baustein
  nach der Reparatur, siehe [[concepts/augments-ausruestung]] im Wiki für
  die volle Herleitung). Neues `upgradeSlots`-Feld (0–6) an Gegenstand
  (`AUGMENT_TRAEGER_TYPEN`) und Person (Drohne/Fahrzeug). Augment-
  Gegenstände (`istAugment=true`) montieren über eine neue
  `:MONTIERT_AN`-Kante (Ziel: Gegenstand ODER Person) an ein Ziel mit
  freiem Slot; Bonus im wiederverwendeten `traitBoni`-Feld — **kein**
  neues Bonus-Feld. Montieren/Demontieren: Maker- oder Handwerk-Probe
  (frei wählbar), benötigte Erfolge = Level+1 (Level = Summe der
  `traitBoni`). Patzer beschädigt das Augment (`defekt=true`); Reparatur
  wiederverwendet 1:1 die Reparatur-Formeln aus `kampf/ruestung.py`, nur
  mit Level statt Materialmenge/fehlenden Kästchen als Eingabe. Backend:
  `items/augments.py` (neu, reine Formeln), `items/repository.py`/
  `routes.py` um sechs neue `/augment/...`-Routen erweitert,
  `entities/schemas.py`/`repository.py` um `upgradeSlots` ergänzt.
  Frontend: Burgermenü "Reparatur" zu **"Werkbank"** umbenannt (Bereich-Id
  `"reparatur"` bewusst unverändert, damit kein gespeichertes Menü-Layout
  verwaist), `werkbank/WerkbankUebersicht.tsx` (neu, zwei Reiter) ersetzt
  `reparatur/ReparaturUebersicht.tsx` als Einstieg, neue
  `werkbank/AugmentUebersicht.tsx`/`AugmentFenster.tsx`. **Verifiziert:**
  10 neue Tests (`test_augments.py`), volle Suite unverändert bei 55
  vorbestehenden Fehlschlägen (887 passed), `npx tsc -b` sauber, **kein
  Klicktest**. Bewusst noch nicht gebaut: UI zum Setzen von
  `upgradeSlots` an einer Drohne selbst (nur per API), `traitBoni`-Wirkung
  auf echte Würfelpools fehlt systemweit (nicht nur bei Augments).

- **Rigger kann eigene Gegenstände an die Drohne übergeben/zurücknehmen**
  (26.10.2026, direkt im Anschluss, Mark: "es müsste die Möglichkeit geben,
  etwas aus dem Inventar des Riggers auszurüsten bzw. zu übergeben" — der
  Ausrüstungs-Reiter zeigte vorher nur, was die Drohne schon besitzt, es gab
  aber keinen Weg, ihr überhaupt etwas zu geben). `items/routes.py::
  besitzer_wechseln` erlaubt jetzt auch Nicht-GM, streng auf den eigenen
  Kreis begrenzt (neue `_eigener_kreis`-Prüfung, gemeinsam mit
  `ablage_aendern` genutzt): Quelle UND Ziel müssen der Spieler selbst oder
  seine eigene gebundene Drohne/sein eigenes Fahrzeug sein. Natürliche
  Rüstung bleibt explizit ausgenommen (409, Teil des Körpers). Frontend:
  neues `UebergebenPopup.tsx`, `DrohnenAusruestung.tsx` lädt zusätzlich das
  eigene Inventar des Riggers und zeigt "Aus eigenem Besitz übergeben" +
  einen "← zu dir"-Knopf je Drohnen-Item. **Verifiziert:** 5 neue Tests in
  `test_zugriffsschutz_drohnen_ausruestung.py` (grün in Isolation — der
  Datei-weite Vollauf zeigt gelegentlich vorbestehende, nicht
  zusammenhängende Windows-Neo4j-Proactor-Flakiness bei sehr vielen
  sequentiellen Async-DB-Tests im selben Prozess, unabhängig von dieser
  Änderung), `npx tsc -b` sauber.

- **Vier weitere Bugfixes nach Marks zweitem Spieltisch-Test** (26.10.2026,
  direkt im Anschluss an die obigen beiden Einträge):
  - **Rüstungszeile blieb leer trotz gekaufter Widerstandsfähigkeit/
    Außenhülle:** `anwende_natuerliche_ruestung` hat `ruestungKaestchenAktuell`
    bisher nur GEDECKELT (`min(...)`), nie angehoben — ein frisches
    Außenhülle-Item startet bei 0/0 und wäre dort für immer hängengeblieben,
    weil Drohnen nicht rasten können (ihr einziger bisheriger Reparaturweg).
    Fix: nur wenn `aussenhuelle` gesetzt ist (= Drohnen-/Fahrzeug-Pfad) zählt
    jetzt das **Defizit** (altes Max minus Aktuell) statt des absoluten
    Werts — ein unbeschädigtes Item ist nach jeder Steigerung sofort wieder
    voll auf dem neuen Max, echter Kampfschaden bleibt dagegen anteilig
    erhalten. Dug'Rah & Co. (kein `aussenhuelle`) bleiben beim alten,
    getesteten Deckel-Verhalten unangetastet.
  - **I.C.E. wurde trotz gekaufter Punkte als "offline" angezeigt:**
    `bogen_uebersicht`s `offline`-Flag prüfte unabhängig von `ist_drohne` nur
    `commlink_cyberwall <= 0` — eine Drohne hat aber nie ein Commlink (ihr
    I.C.E. ist ein eigenes, direkt gekauftes Attribut, kein abgeleiteter
    Cyberwall-Wert). Fix: `offline` ist für Drohnen/Fahrzeuge jetzt immer
    `False`.
  - **Willenskraft wurde angezeigt, obwohl Drohnen keine haben:**
    `Charakterblatt.tsx` zeigte die Willenskraft-Leiste bisher unbedingt
    (anders als die Rüstungszeile, die schon eine Sichtbarkeits-Bedingung
    hatte). Fix: neue `istDrohneOderFahrzeug`-Prüfung blendet den ganzen
    Abschnitt für Drohnen/Fahrzeuge aus.
  - **Nebenfund beim Debuggen — `bogen.person` kannte `istDrohne`/
    `istFahrzeug` gar nicht:** `get_bogen` baute das `person`-Teilobjekt der
    Antwort bisher nur mit `id`/`name`/`personType`/`istKI`, obwohl
    `Charakterblatt.tsx` genau auf `bogen.person.istDrohne`/`istFahrzeug`
    prüft, um die richtige Attributspalten-Kategorie zu wählen
    (`ATTRIBUT_KATEGORIEN_DROHNE`). Ohne die beiden Felder wäre JEDE Drohne
    auf die menschliche Kategorie-Auswahl zurückgefallen, deren Kategorien im
    (serverseitig schon gefilterten) Drohnen-Katalog gar nicht vorkommen —
    die ganze Attributsektion wäre leer geblieben. Jetzt ergänzt.
  - **Waffen/Gegenstände ausrüsten fehlte für den Rigger** (Mark: "ich habe
    auch nicht die Möglichkeit Waffen auszurüsten"): `items/routes.py::
    ablage_aendern` prüfte bei Nicht-GM bisher nur `viewer.person_id ==
    Besitzer` — der Rigger IST aber nicht Besitzer der Drohnen-Gegenstände
    (das ist die Drohne selbst). Jetzt zusätzlich erlaubt: der gebundene
    Rigger für Gegenstände seiner eigenen Drohne/seines eigenen Fahrzeugs
    (dieselbe `drohne_rigger`-Prüfung wie bei `_darf_person_sehen`).
    `DrohnenFenster.tsx`: Reiter "Ausrüstung" ist jetzt auch für Spieler
    sichtbar, nicht mehr `istGm`-exklusiv. **Wichtig für Mark:** die normale
    Sichtbarkeitsprüfung bleibt unverändert — neu angelegte Gegenstände sind
    für einen NPC-Besitzer wie eine Drohne standardmäßig SL-geheim
    (`sichtbarkeit: GM`), der Rigger sieht sie erst, wenn die SL das Item
    explizit freigibt (genau wie bei jedem anderen Gegenstand).
  **Verifiziert:** 13 neue Tests (`test_ruestung.py`, `test_bogen.py`,
  `test_zugriffsschutz_drohnen_ausruestung.py` neu), `npx tsc -b` sauber,
  volle Backend-Suite ohne Regression (54 vorbestehende, unrelated
  Fehlschläge unverändert). **Noch offen:** Marks Bestandsdrohne "Absar 1.7"
  auf bebop braucht keinen manuellen DB-Fix (Kästchen/Reduktion sind live
  berechnet, nicht gespeichert) — nur Backend-Redeploy, dann sollte die
  Rüstungszeile beim nächsten Laden erscheinen.

- **Bugfix: Charakterblatt-Reiter einer Drohne/eines Fahrzeugs blieb für den
  Rigger ewig bei "Lade Charakterblatt…" stehen** (26.10.2026, Mark-Bugreport,
  direkt in Hermes behoben): `traits/routes.py` prüfte auf allen vier vom
  Charakterblatt genutzten Routen (`GET .../bogen`, `PATCH .../zustand`,
  `PATCH .../steckbrief`, `POST .../ruestung/treffer`) nur
  `person_id == viewer.person_id` — eine Drohne/ein Fahrzeug ist aber ein
  EIGENER `Person`-Knoten, nie identisch mit dem des Riggers, also lieferte
  der Server dem Spieler dort immer 404. `shell/nachladen.ts::useNachladen`
  schluckt Fetch-Fehler lautlos fürs nächste 5s-Poll-Intervall (kein
  `fehler`-State), weshalb `Charakterblatt.tsx` endlos bei "Lade
  Charakterblatt…" hängenblieb statt eine Fehlermeldung zu zeigen. Fix: neue
  `traits/routes.py::_darf_person_sehen(campaign_id, person_id, person, viewer)`
  — GM immer, eigener Charakter immer, sonst nur wenn die Zielperson
  `istDrohne`/`istFahrzeug` ist UND `entities/repository.py::drohne_rigger`
  den Viewer als gebundenen Rigger bestätigt (BEGLEITET-Kante). Bewusst NICHT
  generisch für jede BEGLEITET-Kante geöffnet — Critter/Sprite/KI nutzen
  dieselbe Kante mit anderer Besitz-Semantik und blieben unverändert GM-only.
  **Verifiziert:** neuer `tests/test_zugriffsschutz_drohnen_bogen.py` (7
  Fälle, GM/eigener Charakter/gebundener Rigger/fremder Spieler/unverbundene
  Drohne), volle Backend-Suite ohne Regression (54 vorbestehende, unrelated
  Fehlschläge identisch mit/ohne diese Änderung, per `git stash` gegengeprüft
  — vermutlich fehlende lokale Neo4j-Verbindung in dieser Session, nicht
  Gegenstand dieses Fixes).

- **Drohnen/Fahrzeuge: 3 Lebenspunkte-Basiswert + Außenhülle-Rüstung nach
  dem Natürliche-Rüstung-Prinzip** (26.10.2026, direkt im Anschluss an den
  obigen Bugfix, Mark per `clarify` abgestimmt): neu angelegte Drohnen/
  Fahrzeuge (`entities/routes.py::create_person` →
  `_drohnen_startausstattung`) bekommen jetzt automatisch (1)
  `gesundheitGrundwert = 3` statt des globalen `GESUNDHEIT_GRUNDWERT` (6,
  für Menschen/Critter gedacht) — nur wenn kein expliziter Override
  mitgegeben wurde — und (2) ein automatisch erzeugtes, `istNatuerlich=true`-
  Item "Außenhülle", genau wie Dug'Rahs Chitinpanzer (ablage AUSGERUESTET,
  keine Parallelimplementierung, läuft im bestehenden Rüstungspool/der
  bestehenden Reparatur mit). `kampf/ruestung.py::anwende_natuerliche_ruestung`
  bekam dafür einen neuen optionalen Parameter `aussenhuelle`: überschreibt
  zusätzlich zum Kästchen-Max (= Widerstandsfähigkeit-Rating, wie bisher)
  auch `ruestungReduktionBasis` live aus der Außenhülle-Rating — nur wenn
  gesetzt, Dug'Rah & Co. bleiben mit festem Item-Reduktionswert unberührt.
  Gewinkt in `traits/routes.py` an beiden Aufrufstellen (`get_bogen`,
  `ruestungstreffer`) nur für `istDrohne`/`istFahrzeug`-Personen durch.
  **Migration für Bestandsdrohnen:** `scripts/migrate_drohnen_startausstattung.py`
  (idempotent, überspringt wer schon ein `istNatuerlich`-Item hat), lokal UND
  auf bebop gegen die Live-DB gelaufen — Marks Testdrohne "Spinne-3" NACH
  Rücksprache rückwirkend nachgerüstet (Mark: "rückwirkend auch für
  bestehende Drohnen/Fahrzeuge").
  **Bewusst NICHT Teil davon** (Mark: "das bauen wir danach"): ein eigenes
  Reparatur-statt-Rasten-Heilsystem für die Lebenspunkte selbst (Drohnen
  rasten nicht, sie werden repariert — mit Minderwertig-Material-Verbrauch,
  eigenständiges Folge-Feature, noch nicht gebaut).
  **Verifiziert:** 7 neue Tests (`test_drohnen_startausstattung.py`,
  `test_ruestung.py::TestNatuerlicheRuestung` erweitert), volle Suite ohne
  Regression (54 vorbestehende, unrelated Fehlschläge unverändert), echter
  Migrationslauf gegen lokale UND bebop-Live-DB verifiziert
  (idempotent-Check: zweiter Lauf überspringt alles korrekt).

- **Drohnen/Fahrzeuge Phase 3.5 — zweiter Klicktest-Rutsch Marks** (26.10.2026,
  direkt im Anschluss an die drei Bugfixes unten, ebenfalls direkt in Hermes):
  - **Tab umbenannt:** "Nuyen ausgeben" → "Drohne Umbauen" (`DrohnenFenster.tsx`).
  - **Kauf-Flow auf Sammeln+Bestätigen umgestellt** (`DrohnenSteigern.tsx`,
    jetzt wie `LevelUp.tsx`): erst mehrere Werte vormerken, "Speichern"
    schickt sie sequentiell, "Zurücksetzen" verwirft. Der alte
    Sofort-Kauf-Kommentar (Race-Condition-Sorge bei geteiltem
    Rigger-Kapital) bleibt ein Rand-Risiko bei zwei gleichzeitig offenen
    Umbau-Fenstern — Server validiert Preis/Kapital bei jedem einzelnen
    POST ohnehin neu.
  - **Fertigkeiten-Liste kuratiert:** Schusswaffen/Nahkampf/Wahrnehmung/
    Sportlichkeit (Anzeige NUR an der Drohne als "Ausweichen", Katalogname
    bleibt Sportlichkeit) plus "Fliegen" (Zusatzfertigkeit) stehen oben,
    der Rest hinter einem "weitere Fertigkeiten"-Umschalter. **Riggen
    komplett aus der Drohnen-Liste entfernt** (serverseitig UND clientseitig
    — `traits/drohnen.py::DROHNE_GESPERRTE_FERTIGKEITEN`): eine Drohne riggt
    sich nicht selbst. Das ist ein bewusster Einzelfall-Ausschluss, die
    frühere "volle Liste, kein Filter"-Entscheidung vom 25.10. gilt für
    alle anderen Fertigkeiten unverändert weiter.
  - **Zusatzfertigkeiten jetzt an der Drohne kaufbar** (`drohne_steigerungspreise`/
    `drohne_steigern`, Id-Präfix `zf:`): gleiche Nuyen-Formel wie
    Fertigkeiten. "Fliegen" trägt Mark wie geplant selbst in die
    SL-Tabelle "Zusatzfertigkeiten" ein, dann erscheint es automatisch.
  - **Neuer Reiter "Ausrüstung"** (`DrohnenAusruestung.tsx`, **nur SL**):
    Waffen/Rüstung ausrüsten/ablegen — Drohne ist ja ein ganz normaler
    `Person`-Knoten, läuft 1:1 über `GegenstandKachel`/`setAblage`. Neue
    Gegenstände legt die SL weiterhin über die normale
    Gegenstände-Verwaltung an (Besitzer auf die Drohne setzen). **Bewusst
    nicht für Spieler freigegeben:** `items/routes.py::ablage_aendern`
    prüft bei Nicht-GM `viewer.person_id == Besitzer`, und das ist die
    Drohne, nicht der Rigger — ein Spieler-Self-Service bräuchte erst eine
    eigene Freigabe über `_drohne_und_rigger_oder_404` (Muster wie
    `aktivSetzen`/`riggerSetzen`), noch nicht gebaut.
  - **Material statt Nuyen — MINIMAL-SCOPE (Mark, 26.10.2026, explizit
    auf Zahlung begrenzt, keine Shop-Integration):** neuer Gegenstands-Flag
    `istMaschinenteil`/`maschinenteilQualitaet` (minderwertig/normal/
    hochwertig, Pattern wie `istReparaturmaterial`). `traits/drohnen.py::
    maschinenteil_reicht` — hochwertig deckt Attribute+Fertigkeiten,
    normal nur Fertigkeiten/Zusatzfertigkeiten, minderwertig bleibt für
    die (noch ungebaute) Reparatur reserviert. Neue Route `GET
    .../drohnen/{id}/maschinenteile` listet Maschinenteile DES RIGGERS;
    `POST .../drohnen/{id}/steigern` nimmt optional `materialGegenstandId`
    und verbraucht 1 Stück statt ¥ abzuziehen. **Shop/Händler-Verkauf von
    Maschinenteilen, das größere Reparatur-Feature aus
    `docs/wiki/concepts/drohnen-fahrzeuge.md` (Burgermenü "Reparatur",
    Hardware-Probe) bleiben bewusst draußen** — Mark wollte das explizit
    zurückgestellt. Checkbox+Qualitätsstufe fürs Flag sitzen im normalen
    Gegenstands-Bearbeiten-Popup (`CharacterSheetPanel.tsx`, neben
    Reparaturmaterial) — die SL legt Maschinenteile vorerst so manuell an,
    kein Shop-Sortiment/Händlerverkauf.
  - **Verifiziert:** `npx tsc -b` sauber. `pytest tests/test_drohnen_kosten.py
    tests/test_gegenstand_felder.py tests/test_ruestung.py
    tests/test_zugriffsschutz.py` (70 passed, dieselben 2 vorbestehenden
    unrelated Fehlschläge wie in Phase 3 oben, per `git stash` gegengeprüft).
    `test_gegenstand_felder.py::test_create_data_reicht_jedes_schemafeld_durch`
    fing die neuen Maschinenteil-Felder korrekt als fehlend in
    `items/routes.py::_create_data` ab, bevor sie nachgetragen wurden —
    genau wofür der Test da ist. **Noch nicht am Spieltisch getestet**,
    kein Browser-Klicktest (nur `tsc`/`pytest`, wie bei Phase 3).

- **Drohnen/Fahrzeuge Phase 3.7 — Riggerkonsole-Slots als echte Kästchen**
  (26.10.2026, direkt in Hermes): Mark wollte keine Text-Badge ("1/2
  Slots") mehr, sondern eine Reihe echter leerer Kästchen oben im Menü, so
  viele wie die Riggerkonsole erlaubt — aktive Drohnen "wandern" optisch
  von der Liste darunter in diese Boxen und glühen blau (`var(--ja)`).
  `DrohnenUebersicht.tsx`: Drohnen werden jetzt nach `riggerId` gruppiert,
  eine `.gg-slotreihe` pro Rigger mit genau `riggerSlotsMax` Boxen
  (`.gg-slotboxen`/`.gg-slotbox-leer` in `gegenstaende.css`) — belegte
  Boxen sind normale `.gg-kachel`-Kacheln mit blauem Glühen, freie Boxen
  gestrichelt mit "frei". **Bereits korrekt (verifiziert, nicht neu
  gebaut):** nur die BESTE ausgerüstete Riggerkonsole zählt
  (`items/repository.py::riggerkonsole_max_drohnen` nimmt `max()`, keine
  Summe) — "10 billige Konsolen stapeln" geht nicht. **Bewusst nicht
  gebaut, Optik am 28.10. präzisiert:** die Hot-Drohne selbst ist magenta pulsierend umrandet (`--p-magenta`), im Kampf und unter Drohnen & Fahrzeuge — nicht nur die linke Slot-Box. Hot ist ein eigener Knopf (Kampf für Decker und Rigger, zusätzlich im Drohnen-Menü nur für den Rigger). Decker zieht Ampel und zweiten Initiative-Wurf mit, aber erst nach dem Knopf. Spec: `docs/wiki/concepts/drohnen-fahrzeuge.md`.

- **Drohnen/Fahrzeuge Phase 3.6 — Marks zweites Feedback** (26.10.2026,
  direkt im Anschluss an 3.5, ebenfalls direkt in Hermes):
  - **"weitere Fertigkeiten" ist jetzt ein echtes Popup** (`DrohnenWeitereFertigkeitenPopup.tsx`,
    Fenster-Komponente), kein Inline-Accordion mehr — Mark: "so wie wir es
    immer machen". Mehrfachauswahl-Kacheln wie `VorlagenAuswahlPopup.tsx`
    (Klick togglet, Popup bleibt offen, "N übernehmen" schließt). Die
    übernommenen Einträge wandern danach rein lokal (kein Server-Write) in
    die normale Fertigkeiten-Anzeige und sind dort ganz normal kaufbar; im
    Popup erneut abwählbar.
  - **Material-Zahlart ist jetzt eine Button-Reihe statt `<select>`**
    (`.lu-zahlart-knopf` in `levelup.css`) — Projektkonvention "nie ein
    nacktes select".
  - **Bug gefunden+behoben:** `drohne_maschinenteile`/`drohne_steigern`
    akzeptierten nur Maschinenteile im Besitz des RIGGERS. Ein GM, der ein
    Maschinenteil über den neuen "Ausrüstung"-Reiter intuitiv der DROHNE
    selbst zuweist (naheliegend, da der Reiter genau dafür da ist), bekam
    dadurch nie eine Zahlart-Option zu sehen — mit curl-E2E-Test gegen
    bebop reproduziert, bevor der Fix geschrieben wurde. Jetzt werden
    Maschinenteile von BEIDEN Besitzern (Rigger UND Drohne/Fahrzeug)
    zusammengeführt. Neuer Hinweistext in `DrohnenSteigern.tsx`, wenn noch
    keins existiert, erklärt direkt, wo das Flag gesetzt wird.
  - **Verifiziert:** `npm run build` sauber, Backend-Tests grün. Zusätzlich
    echter E2E-Test gegen die laufende bebop-Instanz (Wegwerf-Kampagne,
    `docker exec -i pnptool-backend python3 -` mit `app.entities.routes`
    direkt aufgerufen statt über HTTP): Rigger-Besitz funktionierte schon
    vorher, Drohnen-Besitz schlug mit dem alten Code nachweislich fehl
    (409 "gehört nicht dem Rigger") — nach dem Fix beide Pfade grün.

- **Drohnen/Fahrzeuge Phase 3 — drei Bugs aus Marks erstem echten Klicktest
  behoben** (26.10.2026, direkt in Hermes, nicht an Claude Code CLI delegiert):
  - **Riggerkonsole-Slots waren nirgends sichtbar:** `riggerkonsole_max_drohnen()`
    und `aktive_drohnen_zahl()` gab es seit Phase 2 nur backendseitig als
    Deckel-Prüfung fürs Aktivieren, nie als Anzeige. `GET .../drohnen`
    (`entities/routes.py::list_drohnen`) berechnet die Slots jetzt einmal pro
    Rigger und hängt `riggerSlotsBelegt`/`riggerSlotsMax` an jeden Eintrag —
    sichtbar als Badge auf den Kacheln (`DrohnenUebersicht.tsx`) und als Zeile
    im Detail-Fenster (`DrohnenFenster.tsx`, auch eine Warnung, wenn der
    Rigger gar keine Konsole ausgerüstet hat).
  - **Echter Root-Cause für „ich seh die Drohne nicht, auch nicht nach F5\":**
    `DrohnenAnlegenFenster` legt jede Drohne/jedes Fahrzeug mit
    `sichtbarkeit: "GM"` an (wie bei Critter/KI, siehe
    `BegleiterVerwaltung.tsx` — derselbe Default dort). Die Rigger-Zuweisung
    ändert das nie automatisch, und `DrohnenFenster.tsx` hatte schlicht
    **keinen** Sichtbarkeits-Regler — anders als NPCs/Events/Orte, die alle
    `entities/VisibilitySelector.tsx` nutzen. Ein gebundener Rigger blieb
    dadurch für immer unsichtbar, kein Nachlade-/Cache-Problem. Jetzt hat
    `DrohnenFenster.tsx` (SL-Ansicht) einen eigenen Abschnitt „Sichtbarkeit"
    mit genau diesem Regler plus Hinweistext. **Nicht automatisch
    mitgesetzt** beim Binden eines Riggers — bewusst, wie überall sonst im
    Tool entscheidet die SL das explizit.
    **Noch offen (nicht angefasst, gleicher Bug vermutet):** Critter- und
    KI-Fenster (`begleiter/CritterFenster.tsx`, `KiFenster.tsx`) haben
    denselben fehlenden Regler — nur auf Nachfrage fixen, nicht von selbst,
    Mark hat nur die Drohnen gemeldet.
  - **SL-Preis fürs Drohnen-Steigern war nicht einstellbar:** `nuyenProXp`
    existierte seit Phase 2 nur als Kampagnen-Setting im Backend
    (`campaigns/repository.py::EINSTELLUNGEN_DEFAULTS`, Default 200¥), aber
    nirgends im `EinstellungenFenster.tsx` als Feld. Neue Rubrik „Drohnen &
    Fahrzeuge" dort mit einem Zahlenfeld, typisiert in
    `campaigns/einstellungen.ts`.
  - **Verifiziert:** `npx tsc --noEmit` sauber, `pytest
    tests/test_drohnen.py tests/test_drohnen_regeln.py
    tests/test_drohnen_kosten.py tests/test_zugriffsschutz.py` (21 passed,
    die 2 übrigen Fehlschläge vorbestehend und unrelated, per `git stash`
    gegengeprüft), echter E2E-Test gegen laufende Neo4j in der Testkampagne
    (Wegwerf-Rigger+Drohne+Riggerkonsole: Slots 0/2 vor und 1/2 nach
    Aktivieren korrekt, Rigger sieht seine eigene aktive Drohne bei
    `sichtbarkeit=GM` NICHT — bestätigt den gemeldeten Bug — und sieht sie
    inklusive korrekter Slots, sobald auf `SPEZIFISCH`+eigene ID gesetzt wird
    — Skript nicht committed, danach aufgeräumt). **Noch nicht am Spieltisch
    getestet.**

- **Drohnen/Fahrzeuge Phase 2.5 — Nuyen-Kauf-Endpoint** (25.10.2026, direkt im
  Anschluss, `docs/wiki/concepts/drohnen-fahrzeuge.md`):
  - Mark entschied die offene Frage aus Phase 2: "Der Rigger zahlt es aus
    seinem Kapitel, die Drohne hat keins!" — kein eigenes `kapital`-Feld am
    Drohnen-Knoten.
  - Neue Routen `GET`/`POST .../drohnen/{id}/steigern` (`entities/routes.py`):
    Preisliste in Nuyen bzw. Punktkauf, zieht ausschließlich von
    `kapitalBasis` des gebundenen Rigger-Person-Knotens ab (`traits/drohnen.py::
    kann_bezahlen`, reine, benannte Regel analog zu `kann_aktivieren`).
    Spieler dürfen nur die eigene Drohne/das eigene Fahrzeug anfassen
    (`_drohne_und_rigger_oder_404`, 404 statt 403), in
    `test_zugriffsschutz.py::OHNE_GM_ERLAUBT` eingetragen.
  - **Fund beim E2E-Test:** Die acht Drohnen-TraitDefs aus Phase 1
    (`traits/seed.py`) waren im lokalen Dev-Neo4j NICHT im Katalog, obwohl
    der Code seit Phase 1 committed war — `seed_traits()` läuft nur beim
    FastAPI-Lifespan-Start (`app/main.py`), ein nicht neu gestarteter
    `uvicorn --reload`-Prozess zieht neue Seed-Einträge nicht automatisch
    nach. Durch einen expliziten `seed_traits()`-Aufruf im E2E-Test gefixt
    (MERGE ist idempotent, dauerhaft in der DB). **Lehre: nach dem
    Hinzufügen neuer TraitDefs den Backend-Prozess einmal neu starten** (lokal
    reicht ein manueller Neustart, auf bebop erledigt das jeder
    `docker compose up -d --build backend` ohnehin).
  - **Verifiziert:** `pytest tests/test_drohnen_regeln.py tests/test_drohnen_kosten.py`
    grün (15/15), `test_zugriffsschutz.py` keine neuen Fehlschläge, echter
    E2E-Test gegen Neo4j (Wegwerf-Kampagne: Rigger mit 1000¥ kauft einen
    Drohnen-Attributpunkt für 1000¥ → Rigger-Kapital 0, Drohnen-Wert +1,
    Drohne selbst weiterhin ohne eigenes Kapital — danach aufgeräumt).
    **Nicht deployed, nicht im Browser angeklickt** (kein Frontend dafür).

- **Drohnen/Fahrzeuge Phase 2 — Riggerkonsole-Slots, Nuyen-Formel, Kampf-Filter**
  (25.10.2026, direkt im Anschluss an Phase 1, siehe
  `docs/wiki/concepts/drohnen-fahrzeuge.md`):
  - `nuyenProXp`-Kampagneneinstellung (Default 200¥, `campaigns/repository.py`),
    `erfahrung.nuyen_kosten()` = XP-Preis × Umrechnungsfaktor.
  - Riggerkonsole-Aktiv-Slots jetzt durchgesetzt: `items/repository.py::
    riggerkonsole_max_drohnen()` liest `maxDrohnen` der ausgerüsteten Konsole,
    `entities/repository.py::aktive_drohnen_zahl()` zählt, `traits/drohnen.py::
    kann_aktivieren()` ist die reine Deckel-Regel. Neue Routen
    `POST .../drohnen/{id}/rigger` (SL bindet Rigger↔Drohne, analog Critter-
    Besitzer) und `POST .../drohnen/{id}/aktiv` (Rigger selbst ODER SL,
    geprüft über die BEGLEITET-Kante — Spieler-Selbstbedienung, in
    `test_zugriffsschutz.py::OHNE_GM_ERLAUBT` eingetragen). Deaktivieren ist
    immer erlaubt, Aktivieren nur bis zum Deckel. Neue `GET .../drohnen`
    Liste fürs künftige Burgermenü.
  - **Kampf:** `POST .../kampf/teilnehmer` lehnt eine inaktive Drohne/ein
    inaktives Fahrzeug jetzt mit 400 ab (`riggerAktiv=false`) — Mark: "Inaktive
    Drohne taucht im Kampf nicht auf".
  - **Verifiziert:** 52 neue/bestehende Tests grün
    (`test_bogen.py`, `test_drohnen.py`, `test_drohnen_kosten.py`), **echter
    E2E-Test gegen laufende Neo4j** (Wegwerf-Kampagne: Rigger+Drohne+
    Riggerkonsole angelegt, Rigger binden/lösen, Deckel bei 1 aktiver Drohne
    korrekt erreicht, danach aufgeräumt — Skript nicht committed, nur zur
    Verifikation). Volle Suite ohne Regression (800 statt 783 bestanden
    gegenüber dem unveränderten Stand, dieselben vorbestehenden
    Windows-Flakes). `test_zugriffsschutz.py`-Whitelist korrekt um die neue
    Route ergänzt (vier andere, unrelated fehlende Einträge in derselben
    Liste sind vorbestehende Alt-Lücken, nicht von mir verursacht — separates
    Ticket, siehe Testausgabe).
- **Offene Entscheidung, BEVOR der echte Nuyen-Kauf-Endpoint gebaut wird:**
  wessen Geld bezahlt einen Drohnen-/Fahrzeug-Attributpunkt — das Kapital des
  Riggers (`Person.kapital` des Besitzers über die BEGLEITET-Kante), oder
  bekommt die Drohne/das Fahrzeug ein eigenes `kapital`-Feld? Beides ist
  technisch möglich, aber unterschiedlich viel Umbau — bitte kurz
  entscheiden, dann wird der Kauf-Endpoint (inkl. `VerhandlungPopup`-
  Integration) angeschlossen.
- **Erledigt (Phase 3, Frontend) — Burgermenü „Fahrzeuge & Drohnen“** (25.–26.10.2026):
  `frontend/src/drohnen/` (DrohnenUebersicht, DrohnenFenster, DrohnenSteigern,
  api.ts) — Kachelliste mit „Aktiv verbunden“ oben abgesetzt, Anlegen-Popup,
  Rigger-Zuweisung/Aktivieren/Steigern je im Detail-Fenster. In `App.tsx`
  (SL) und `players/SpielerAnsicht.tsx` (Spieler) als eigener Bereich
  verdrahtet, `tsc --noEmit` grün. **Noch nicht im Browser angeklickt.**

- **Erledigt (26.10.2026) — Drohnen/Initiative im Kampfmenü** (Mark):
  - **Self-Service-Beitritt:** `POST .../kampf/drohnen/{id}/beitreten`
    (`kampf/routes.py`) — der Rigger nimmt seine eigene aktive Drohne/sein
    Fahrzeug selbst in den laufenden Kampf auf (Besitz-Check über
    `drohne_rigger`, 404 statt 403, wie bei `_drohne_und_rigger_oder_404`),
    statt die SL zu bitten. Startet mit Initiative 0, `kampfart="FERNKAMPF"`.
    In `test_zugriffsschutz.py::OHNE_GM_ERLAUBT` eingetragen.
  - **Automatische Nummerierung bei Namensgleichheit:** zwei gleichnamige
    Drohnen desselben Riggers werden beim zweiten Beitritt zu
    „Name 1“/„Name 2“ (`_mit_nummer_falls_doppelt`) — der erste,
    bisher unnummerierte Eintrag wird dabei nachträglich umbenannt.
  - **Initiative per Klick in der Liste ändern** (`Initiativliste.tsx` →
    `InitiativeSetzen.tsx`, leeres Eingabefeld statt vorbelegter "0", wie
    beim Booster-Zweitwurf/`InitiativeMelden.tsx`): ergänzt die bestehende
    Vollbild-Warnung, ersetzt sie nicht. Spieler dürfen nur die eigene
    Zeile und eigene aktive Drohnen/Fahrzeuge ändern
    (`_darf_initiative_melden` in `kampf/routes.py`, über `drohne_rigger`
    geprüft), die SL jede Zeile. Gleicher Endpunkt (`.../initiative`) für
    beide, kein neuer.
  - **Drohnen-Steckbrief im Kampfmenü** (`kampf/DeineDrohnenImKampf.tsx`):
    Karten mit Name + Gesundheit für die eigenen aktiven Drohnen/Fahrzeuge,
    antippen öffnet `Kampfkarte` mit neuer Kompakt-Kopfzeile
    (`kompaktStart`-Prop: Gesundheit/TN/TS/A/P/I in Kurzform, antippen
    klappt die bestehende ausgeschriebene Ansicht auf/zu).
  - **Verifiziert:** `pytest` (807 passed, 53 vorbestehende Flakes
    identisch mit dem unveränderten Stand — per `git stash` gegengeprüft),
    `tsc --noEmit` grün, echter E2E-Test gegen laufende Neo4j (Wegwerf-
    Kampagne: fremder Spieler abgelehnt, Beitritt, Nummerierung „Spinne
    1“/„Spinne 2“, Idempotenz bei erneutem Beitritt, Initiative für eigene
    Drohne gesetzt, Initiative-Melden für Fremde abgelehnt — danach
    aufgeräumt, Skript nicht committed). **Noch nicht im Browser
    angeklickt/am Spieltisch getestet.**
  - **Noch offen:** Reparatur-Burgermenü + `bietetReparatur`-Händlerflag +
    Verbrauchsgegenstand „Maschinenteil“, Zusatzfertigkeit „Fliegen“ (Mark
    trägt sie selbst in die SL-Tabelle ein). Nicht einfach lostbauen, bitte
    erst mit Mark Reihenfolge klären. **29.10.2026: Reparatur-Design mit
    Mark fertig ausgearbeitet und direkt im Anschluss gebaut** (Material-
    Qualitätsstufen mit fester Kästchen-Wirkung, Erfolgsformel
    Materialmenge−1/Minimum 1, Pool je Zieltyp verschieden
    Rüstung=Handwerk/Drohne=Maker/Fahrzeug=beides, neues Burgermenü
    „Reparatur", Händler-Weg bleibt Nuyen-Verhandlung + neue
    `bietetReparatur`-Sperre, nur für Rüstung gebaut) — siehe
    `docs/wiki/concepts/drohnen-fahrzeuge.md` „Reparatur" für Details und
    offene Punkte (Drohnen/Fahrzeug-Händlerweg fehlt noch). `pytest`/
    `tsc -b` grün, noch nicht am Spieltisch getestet.

- **Bugfix (26.10.2026) — Drohnen-Steckbrief hatte den Einklapp-Knopf auch
  beim eigenen Charakter** (Mark, erster echter Klicktest am Spieltisch):
  die Kompakt-Kopfzeile aus Phase 3 (`Kampfkarte.tsx`, `kompaktStart`-Prop)
  war unbedingt gerendert, nicht nur wenn `kompaktStart` gesetzt ist — damit
  hatten auch Spieler über ihrer eigenen großen Kampfkarte eine kleine
  Kurzform-Zeile mit Einklapp-Pfeil. **Klares NOGO:** Spieler sehen ihre
  eigenen Werte immer groß/ausgeschrieben, kein Einklappen, keine
  Webseiten-Optik (Commlink-Grundsatz). Fix: Knopf + Kompakt-Zustand nur
  noch gerendert wenn `kompaktStart` (also nur in den Drohnen-Popups).
  Zusätzlich ergänzt: Im Drohnen-Steckbrief-Popup selbst (`DeineDrohnenImKampf.tsx`)
  gab es noch keinen Weg, die Initiative der Drohne zu setzen — nur über die
  Zeile in der Initiativliste außerhalb des Popups. Jetzt öffnet ein Knopf
  „Initiative setzen (aktueller Wert)“ im Popup direkt `InitiativeSetzen.tsx`
  (gleicher `kampfApi.meldeInitiative`-Endpunkt wie die Liste). `tsc --noEmit`
  grün, noch nicht im Browser angeklickt.

## Backlog: Mark denkt noch nach (nicht einfach lostbauen)

- **Feedback erste Spielrunde** (21.11.2026, Mark per Telegram — Details
  noch offen, „über den Rest will ich morgen nachdenken“):
  - Bugs bei den **Decker-Zusatzaktionen** (welche genau: noch nachfragen).
  - **Deck-Menü zu unübersichtlich** — Neustrukturierung nötig.
  - Spieler taten sich schwer, **ihre Tokens auf der Battle-Map zu ziehen**
    (vermutlich Touch/Handy — noch klären).
  - **Verhandeln überarbeiten**: das Vorschlags-Prinzip funktioniert am
    Tisch nicht. Neues Konzept erst mit Mark besprechen.
  **Nicht von selbst anfangen** — Mark meldet sich mit Details.

- **Kampfmodus, zweite Notiz** (21.11.2026, Mark per Telegram, nur notieren):
  - **Schadenstyp sichtbar machen** — bei Waffen und Attacken muss im
    Kampfmodus erkennbar sein, um welchen Schadenstyp es sich handelt.
  - **Bewegung pro Runde begrenzen** — wie weit sich ein Spieler in einer
    Runde bewegen darf.
  - **Wände** — Logik, damit man nicht durch Wände geht, sondern darum
    herum muss.
  - **Bewegen vereinfachen** — das Ziehen der Tokens war schon im
    Runden-Feedback zu schwer; hier nochmal explizit.
  Konzept und Maße erst mit Mark klären. **Nicht von selbst anfangen.**

- **Offene Popups sollen den Mobil-Reload überstehen** (01.10.2026): Nach
  dem Bereich-Fix (siehe unten) landet man zwar im richtigen Bereich, aber
  ein offenes Popup (Detail-Fenster, Inventar-Fach, Beratung, ...) ist nach
  dem erzwungenen Reload trotzdem wieder zu — mobile Browser/PWAs werfen
  Tabs im Hintergrund aus dem Speicher (OS-Verhalten, nicht verhinderbar).
  Technisch lösbar, aber NICHT mit einem einzigen generischen Mechanismus
  wie beim Bereich: jedes Popup ist State + oft eine ID (z.B. "NPC-Detail
  für Person X", ein ganzer Fach-Stapel im Inventar) — jedes bräuchte
  eigene Wiederherstellungs-Logik nach dem Neuladen der Daten.
  Mark will erst am Spieltisch beobachten, **welche Popups seine Spieler**
  tatsächlich oft offen haben, wenn das Handy gesperrt wird (Vermutung:
  Inventar-Fach oder Charakter-Detail, nicht Einstellungen/Verhandlung),
  bevor gezielt für die 1-2 wichtigsten gebaut wird — lohnt sich nicht für
  alle ~15 Popups im Tool. **Nicht von selbst anfangen, erst wenn Mark
  sagt, welche Popups es betreffen soll.**

- **Sphären auf 6 Punkte erweitert** (23.10.2026, mit Mark in Chat
  durchgesprochen + umgesetzt): acht der neun Sphären fertig — Korrespondenz,
  Kräfte, Leben, Materie, Ursprung, Zeit, Gedanken, Entropie. Jede bekam eine
  neue Zwischenstufe (nicht immer an derselben Position, siehe `backend/app/
  traits/seed.py` `TRAIT_LANGBESCHREIBUNGEN`/`HAERETIKER_LANGBESCHREIBUNGEN`
  für den genauen Wortlaut), „vollständig beherrschen" ist jetzt Stufe 6 statt
  5. `NEOTOPIA_TRAITS` (`defaultMax` 5→6 für alle 9 Sphären),
  `docs/reference/Master/*.md` (9 Dateien), `docs/wiki/concepts/
  magie-hexkraft.md` und die Kommentare in `erstellung.py` sind aktualisiert.
  Charakterblatt/Charaktererstellung brauchten dafür KEINE Code-Änderung —
  beide lesen `defaultMax` dynamisch aus dem Katalog (`Charakterblatt.tsx::
  grenzeVon`, `Charaktererstellung.tsx` Zeile ~1502). `test_erstellung.py`
  angepasst (erwartete 5 → 6), volle Suite grün bis auf die bekannte
  Windows-Neo4j-Flakiness (siehe Stolperstein 8, betrifft u.a. wieder
  `test_spezialisierungen.py` — isoliert alle grün, keine Regression).
  Geister wurde inhaltlich auf **Schattenwelten** umgestellt (Totenreich,
  Götterreich — „Astralebene"/„Todesgürtel" gibt es in NeotopiA nicht mehr).
  09.11.2026: die Sphäre selbst heißt jetzt **Schattenwelten** (nicht nur der
  Ort in den Texten). Häretiker-Gott bleibt Izanami. Migration:
  `seed.py::_migriere_geister_zu_schattenwelten`.
  31.10.2026 nachgezogen: `docs/regeln-neotopia.md` und die Wiki-Seiten
  zu Attributen bzw. Excel-vs-aktuell sagten noch „Sphären bleiben bei 5“.
  Die Stufentexte selbst (Magier und Götter) lagen seit 23.10. schon in
  den Tooltips.

- **Sphären-Spezialisierung gebaut** (23.10.2026, direkt im Anschluss an die
  6-Punkte-Erweiterung, Mark: „bau das, automatisch auf 2/4/6, für 4 EP
  kaufbar"): eigene Schwellen statt der Fertigkeiten-Schwellen 4/6 — DREI
  Auto-Grant-Slots bei 2/4/6. `spezialisierungen/repository.py` bekam
  `SPHAERE_KATEGORIEN`/`SPHAERE_SCHWELLEN`/`ALLE_SPEZIALISIERUNGS_
  KATEGORIEN`/`schwellen_fuer()`; `automatische_slot_anzahl()` nimmt jetzt
  ein Schwellen-Tupel als Parameter statt es fest zu verdrahten. Der
  Auto-Grant-Hook in `traits/repository.py`, die Kauf-Route (4 EP, gleicher
  Preis wie bei Fertigkeiten) und die Vorschläge-Route in `traits/routes.py`
  kennen jetzt alle `Sphäre` als gültige Kategorie — min. Kauf-Rating ist
  die jeweils erste Schwelle (2 bei Sphären, 4 sonst). Kein Würfelpool-Chip
  (Sphären werden nie gewürfelt) — der Slot ist reiner Freitext, bewusst wie
  bei Fertigkeiten. `TRAIT_VORSCHLAEGE` um Chip-Vorschläge für alle 9
  Sphären ergänzt (aus den „Empfohlene Spezialitäten" der Master-Docs).
  Frontend: Schwelle 2 bei Sphären (der Badge neben den Punkten ist danach
  ins Klick-Fenster gewandert, siehe nächsten Punkt). Die Slot-Liste rechnet die
  Mindest-Rating-Schwelle kategorieabhängig; der Fenster-Titel zeigt bei Häretiker-
  Charakteren den Götternamen (`magieBegriff`) statt des internen
  Magier-Namens. `ZusatzfertigkeitenVerwaltung.tsx`-Tab „Spezialisierungs-
  Vorschläge" verwaltet jetzt auch Sphären. Zwei Tests, die die alte
  Ausschluss-Regel geprüft hatten, umgedreht (`test_sphaere_bekommt_
  slots_bei_zwei_vier_sechs`, `test_set_trait_vorschlaege_route_erlaubt_
  sphaere`), plus neue Tests für `schwellen_fuer`/die Sphären-Schwellen.
  **Verifiziert:** `tsc -b` sauber, Backend-Tests isoliert grün (derselbe
  bekannte Windows-Multi-Test-Flake wie überall sonst), auf bebop deployed.
  Mark hat direkt im Anschluss selbst die UI überarbeitet (siehe nächsten
  Punkt) — Spieltisch-Test steht noch aus.

- **Spezialisierung ins Klick-Fenster** (23.10.2026, Mark: der Badge rechts
  neben den Punkten ist hässlich): kein `.cb-spezialisierung-badge` mehr.
  Ab der Schwelle (Fertigkeit/NeuroWeaving 4, Sphäre 2, oder schon
  vorhandene Slots) leuchtet der Fertigkeitsname neon
  (`cb-kann-spezialisierung`, dieselbe Farbe wie der alte Badge /
  Fertigkeit-Ton). Slots benennen und für 4 EP kaufen sitzt in dem Fenster,
  das beim Antippen aufgeht (Attributwahl, NeuroWeaving, Sphäreninfo) —
  `SpezialisierungVerwaltung` in `SpezialisierungPopup.tsx`, eingehängt aus
  `Probe.tsx`. Der Würfelpool-Chip (+1) bleibt im zweiten Probenfenster.
  Im Bearbeiten-Modus öffnet der Name dasselbe Fenster, die Punkte bleiben
  anklickbar. **Nie am Spieltisch getestet.**

- **SL kann Spezialisierungs-Slots entfernen** (24.10.2026): Senken des
  Ratings löscht Slots weiter nicht. Im Menü Zusatzfertigkeiten, Tab
  „Vergebene Slots“, und im Klick-Fenster der Fertigkeit (nur SL, Knopf
  Entfernen, mit Rückfrage). Leere automatische Slots unter der Schwelle
  auch gesammelt. Gekaufte Slots erstatten 4 EP. Ein neuer automatischer
  Slot kommt erst, wenn die Schwelle erneut überschritten wird.

- **Zweiter SL-Tisch / Kampagnen teilen** (02.10.2026, nur notiert):
  Richtung 1 — eigener SL, eigene Welt, nicht Marks NeotopiA. Datenmodell
  kann das schon (`GMUser -[:OWNS]-> Campaign`). Offen, nicht bauen:
  Kampagnen **nicht für alle sichtbar** (Liste/Sichtbarkeit); Kampagne in
  Status **unbespielt** ablegen, damit ein anderer SL sie spielen kann
  (Vorlage/Übernahme, Datenmodell offen). Echter Multi-User-Knackpunkt
  ist **Spotify**: Wiedergabe hängt an einem Konto und kommt sonst immer
  auf Marks Gerät. Rest der Isolation (Kampagne, Uploads, Sichtbarkeit)
  ist App-Filter, reicht für einen vertrauten zweiten Tisch. **Nicht
  von selbst anfangen.**

## Offen: Was Mark selbst testen muss

Neueste zuerst. Einmal am Spieltisch/Dev-Server gegengeprüft → hier streichen.

- **Bugfix: Spieler-Weitergabe (Verhandlung) ließ Gegenstand für beide
  Seiten verschwinden** (29.10.2026, Mark hat am Spieltisch ein Comlink von
  Rigger an IT-Sicherheitsmann übergeben, angenommen — danach bei keinem der
  beiden sichtbar). Ursache: `verhandlung/logic.py::_ausfuehren_gegenstand_
  weitergabe` hat `transfer_owner` aufgerufen, aber anders als
  `items/routes.py::besitzer_wechseln` (SL-Instant-Transfer) NIE die
  `sichtbarkeit`/`sichtbarFuer`-Achse mitgezogen. War sie exklusiv auf den
  Absender zugeschnitten (`SPEZIFISCH`, `sichtbarFuer=[alterBesitzer]`,
  Standardfall), blieb sie das nach der Übergabe — der neue Besitzer sah es
  nicht (nicht in `sichtbarFuer`), der alte auch nicht mehr (besitzt es ja
  nicht mehr). Fix: derselbe Reset wie bei `besitzer_wechseln`, jetzt auch
  im Verhandlungs-Pfad. Betroffenes Live-Stück (Hermes Ikon,
  IT-Sicherheitsmann) direkt per Cypher auf `sichtbarkeit=ALLE` korrigiert,
  Fix deployed (bebop `pnptool-backend` neu gebaut). **Kein Browser-
  Klicktest**, nur Unit-Tests (`test_ereignisprotokoll_hooks.py`) grün.

- **Materialstapel bei Menge 0 automatisch wegwerfen** (29.10.2026, Mark:
  aufgebrauchte Maschinenteile/Reparaturmaterial blieben als leerer Eintrag
  mit "leer"-Marke liegen — "die meisten sollten dann verschwinden weil sie
  weg sind"). Zentral in `items/repository.py::update_gegenstand`: sinkt
  `menge` eines Stücks mit `hatMenge=true` auf 0 oder darunter, wird es
  automatisch weggeworfen (`repository.wegwerfen`, `weggeworfenVon =
  "System (aufgebraucht)"`) statt nur die Menge zu setzen — reversibel wie
  jedes Wegwerfen (landet im SL-Mülleimer). Greift überall, wo `menge`
  geändert wird: automatischer Verbrauch bei Maker-/Reparatur-Proben
  (`entities/routes.py`, `items/routes.py`) UND manuelles Bearbeiten im
  Umbauen-Formular (Marks ausdrückliche Vorgabe — keine Sonderbehandlung je
  nach Auslöser). Bewusst **kein neues Feld** für Ausnahmen — Mark hatte auf
  Nachfrage kein Beispiel für ein Material, das bei 0 sichtbar bleiben soll.
  **Kein Browser-Klicktest**, nur die Backend-Logik gebaut.

- **Gegenstände zusammenlegen** (26.10.2026, Mark: 3 einzelne
  Maschinenteile sollen ein Objekt mit Anzahl 3 werden statt drei
  Einzelstücken). Neuer GM-Knopf „⧉ Zusammenlegen…“ direkt neben „Menge
  verfolgen“ im Umbauen-Formular (`CharacterSheetPanel.tsx::GegenstandRow`,
  nur sichtbar mit Besitzer). Öffnet
  `ZusammenlegenPopup.tsx`: lädt über `GET .../stapelkandidaten` andere
  Stücke derselben Person, die mechanisch exakt gleich sind
  (`items/repository.py::stapel_gleich` — alles außer einer Ausnahmeliste
  aus Instanz-Feldern wie Beschreibung/Notizen/Ablage/Bild muss
  übereinstimmen), Mehrfachauswahl nach dem `VorlagenAuswahlPopup`-Muster,
  **standardmäßig alle Kandidaten ausgewählt** (Nachtrag 26.10.2026, Mark).
  `POST .../zusammenlegen` (`repository.zusammenlegen`) summiert die Mengen
  ins Ziel (hatMenge=true) und wirft die Quellen weg (Mülleimer, nicht
  gelöscht — reversibel). Lehnt einzigartige Stücke und unterschiedliche
  Besitzer mit 409 ab. **Design-Doku:**
  `docs/wiki/entities/gegenstand-stapel.md`. **SL UND Spieler** (Mark,
  gleich im Anschluss: "das müssen unbedingt auch die Spieler können") —
  Spieler dürfen nur am eigenen Besitz zusammenlegen, Server prüft das
  selbst (kein `require_campaign_gm`, manuelle 404-Prüfung wie bei
  Wegwerfen/Ablage, beide Routen in `OHNE_GM_ERLAUBT`). Spieler-Knopf sitzt
  in der Fußzeile von `GegenstandKachel.tsx` (wo auch Weitergeben/Wegwerfen
  stehen), gewired in `SpielerAnsicht.tsx` an drei Stellen (Am Körper,
  Fahrzeuge, Fachfenster). **Verifiziert:** 9 neue Backend-Tests grün
  (`test_items_zusammenlegen.py`, inkl. Gleichheits-Check pur und
  Integrationstests gegen die Dev-Neo4j, Ownership-Check namentlich in
  `test_zugriffsschutz.py`), `tsc -b` sauber. **Kein
  Browser-Klicktest** — Mark wollte erst nur das generelle Feature, die 3
  konkreten Maschinenteile seiner laufenden Kampagne bewusst nicht live
  angefasst; das steht am Spieltisch noch aus.
  **Nachtrag (26.10.2026, erster Klicktest):**
  - *Knopf war unsichtbar:* `einzigartig` ist Pydantic-Default `true` für
    JEDEN neuen Gegenstand, die ursprüngliche `!einzigartig`-Sichtbarkeits-
    Gate verschwand dadurch praktisch überall. Sichtbarkeit nicht mehr ans
    Feld gekoppelt, das Popup erklärt den Einzigartig-Fall stattdessen klar.
  - *Kein Weg, das Häkchen rauszunehmen:* die beiden vorhandenen
    Vorlagen-Art-Checkboxen ("Einzigartige Kopie wird erstellt" /
    "Einzigartig - keine Vorlage") sind an `istVorlage` gekoppelt und
    konnten `einzigartig` nie auf `false` setzen (eine davon erzwingt es
    sogar explizit auf `true`). Neuer, eigenständiger Checkbox direkt vor
    „Menge verfolgen“, unabhängig von den beiden Vorlagen-Optionen.

- **Drohnen/Fahrzeuge — Maker-Probe beim Material-Umbau + gruppierte
  Materialauswahl** (26.10.2026, Mark nach dem ersten Material-Klicktest):
  der Material-Pfad aus Phase 3.5 kaufte Punkte bisher instant, jetzt
  verlangt er eine selbstberichtete Maker-Probe (Paralysewurf-Muster: der
  Spieler würfelt physisch, das Tool nimmt nur Pool und Ergebnis entgegen).
  Benötigte Erfolge = aktueller Zielwert + 1
  (`traits/drohnen.py::benoetigte_erfolge_maker_probe`). Neuer
  `GET .../drohnen/{id}/maker-probe-pool` liefert Maker (Hardware)-Wert DES
  RIGGERS + alle seine Attribute zur freien Partnerwahl (kein fester
  Pflicht-Partner). `POST .../drohnen/{id}/steigern` verlangt beim
  Material-Pfad jetzt `probenErgebnis: "ja"|"nein"|"patzer"` (400 ohne):
  "ja" verbraucht Material UND erhöht den Wert, "patzer" verbraucht NUR
  Material, "nein" lässt beides unangetastet. Neues
  `frontend/src/drohnen/MakerProbePopup.tsx`; Materialzahlungen laufen
  deshalb nicht mehr über den ¥-Sammel-Warenkorb, sondern lösen bei Klick
  sofort die Probe aus. Zusätzlich zeigt die Zahlart-Auswahl pro
  Qualitätsstufe jetzt einen Knopf mit Gesamtmenge statt einen pro
  Einzelgegenstand (`materialGruppenFuer`). **Design-Doku:**
  `docs/wiki/concepts/drohnen-fahrzeuge.md`
  (Abschnitt "Maker-Probe beim Material-Umbau"). **Verifiziert:**
  `tsc -b`+`npm run build` sauber, neue Pure-Function-Tests grün
  (`test_drohnen_regeln.py::TestBenoetigteErfolgeMakerProbe`), voller
  Backend-Testlauf ohne neue Regression (54 vorbestehende Fails identisch
  vor/nach dem Patch, Test-Isolations-Altlast, nichts mit Drohnen). **Kein
  Browser-Klicktest.**
  **Nachtrag (26.10.2026, Mark nach dem Klicktest):**
  - *Zusatzfertigkeiten ungefiltert:* Mark sah Mimikry (nur Vael) als Option
    an der Drohne. Neues Feld `fuerDrohnenFreigegeben` (Default false) —
    nur explizit freigegebene Einträge erscheinen jetzt im Umbau, GM-Haken
    im Zusatzfertigkeiten-Editor. **Achtung:** "Fliegen" und jede andere
    schon genutzte Drohnen-Zusatzfertigkeit verschwindet dadurch aus der
    Liste, bis Mark sie dort einmal manuell anhakt.
  - *Attribut-Partner im Maker-Probe-Popup waren die der DROHNE, nicht des
    Riggers:* `category.startswith("Attribut")` erwischte auch die
    Drohnen-eigenen Attributkategorien. Fix: feste Liste
    `erstellung.ATTRIBUT_KATEGORIEN` + `AttributMatrix`.

- **Cyberdeck-Fertigkeiten als eigene Blattsektion** (24.10.2026, Mark am
  Spieltisch: Deck ausgerüstet, aber keine Skills im Charakterblatt
  aufgetaucht). Ursache: die sechs Decking-Skills (Brute Force, Schleichen,
  Daten Verarbeiten, Kompilieren, Electronic Warfare, Matrix-Navigation)
  waren fest an die NeuroWeaving-Kategorie gekoppelt und wurden nur Leuten
  mit Weg `NEUROWEAVER` ausgeliefert (`bogen.py::BEREICHE_JE_WEG`) — ein
  normaler Decker sah sie nie, der Cyberdeck-Bonus (`deckBoni`) hing
  unsichtbar in der Luft und tauchte nur als Zusatzknopf im Würfel-Popup
  auf, wenn man zufällig ein Attribut anklickte. Neu: eigene Sektion
  „Cyberdeck" im Charakterblatt (`Charakterblatt.tsx`, direkt unter
  NeuroWeaving), zeigt jede Aktion mit `bogen.deckBoni`-Wert, erscheint nur
  wenn ein Cyberdeck ausgerüstet ist. **Ausdrücklich NICHT mit dem
  NeuroWeaving-Grundwert kombiniert** (Marks Korrektur) — Klick auf eine
  Aktion koppelt den Pool stattdessen fix mit der normalen Fertigkeit
  „Matrix" (`Probe.tsx::CYBERDECK_PARTNER_FERTIGKEIT`, eigener schlanker
  Render-Zweig ohne Willenskraft/Overclock-Abschnitt, der ist
  NeuroWeaving-exklusiv). Kein eigener Lernfortschritt: der Wert kommt rein
  vom Gerät, verschwindet von selbst beim Ablegen. **Verifiziert:** `tsc -b`
  sauber, keine Backend-Änderung nötig (`deckBoni` kam schon vorher vom
  Server). Spieltisch-Test steht aus: Sektion mit echtem Cyberdeck
  ausrüsten, Pool-Rechnung (Deck-Wert + Matrix) gegentesten.

- **Attribut-Gruppen auf gleichen Nenner gebracht** (24.10.2026, Marks Idee:
  ein Quill mit Körperkraft 5, Widerstandsfähigkeit 5 aber durch Erfahrung
  schon Geschicklichkeit 7 sah unregelmäßig aus — zwei kurze Punktereihen
  neben einer langen). Jede Attributspalte (Körperlich/Gesellschaftlich/
  Geistig, bei KI Matrix) zeigt jetzt für alle Werte gleich viele Kreise:
  das Gruppenmaximum ist dynamisch der höchste `grenzeVon`-Wert der Gruppe
  (`Charakterblatt.tsx::reihe`, neue Variable `gruppenMax`, nur wenn
  `kategorie.startsWith("Attribut")` — Fertigkeiten &Co. unangetastet).
  Werte unter dem Gruppenmax bekommen rechts zusätzliche Kreise als
  durchgestrichenes „×“ statt echter Punkte — gehören dem Wert selbst
  NICHT, nie anklickbar, nur zur Ausrichtung (`DotPool.tsx`: neuer Zustand
  `istPotential` = `n > max`, optisch blasser/gestrichelter als das
  bestehende „gesperrt“, Tooltip erklärt „mit Augments eventuell nutzbar“ —
  ein Cyberware-Implantat könnte das eigene `max` später ja doch anheben).
  Gilt im Anzeige- UND Bearbeiten-Modus. **Verifiziert:** `tsc -b` sauber.
  Spieltisch-Test steht aus: Optik der ×-Kreise (Größe/Farbe/Tooltip) im
  echten Blatt anschauen, vor allem mit größeren Lücken (z.B. Troll-Rasse).

- **Charakterbeschreibung im Steckbrief sichtbar + editierbar** (24.10.2026,
  Marks Wunsch: er pflegt die Beschreibung der PCs schon länger als SL, der
  Spieler sollte sie aber lesen und selbst weiterschreiben können). Kein
  neuer Menüpunkt/Button — das bestehende „✎ Steckbrief"-Popup im
  Charakterblatt (Konzept/Ambition/Verlangen/Ziel/Alias) hat jetzt zusätzlich
  die Beschreibung als Rich-Text-Feld, vorbefüllt mit dem, was die SL dort
  schon geschrieben hat. Backend: `description` ist jetzt Teil von
  `traits/routes.py::SteckbriefUpdate` und `bogen.py::bogen_uebersicht` —
  derselbe Owner-oder-GM-Check wie beim Rest des Steckbriefs (404 bei fremden
  Personen), kein eigener Endpunkt. Dasselbe Feld, das die SL in der
  Welt-Übersicht (`entities/Person.description`) pflegt — eine Quelle, zwei
  Editierstellen. Der 🔒-„SL-geheim"-Knopf ist in diesem einen Editor bewusst
  komplett ausgeblendet (`versteckenErlaubt={false}`), nicht nur für Spieler:
  Mark hat entschieden, dass alles, was vor dem Spieler geheim bleiben soll,
  stattdessen in die **Notizen** gehört (unverändert GM-only, komplett
  separates Feld) — die Beschreibung ist ab jetzt grundsätzlich voll sichtbar.
  **Verifiziert:** `tsc --noEmit` sauber, Backend-Modul importiert fehlerfrei.
  Spieltisch-Test steht aus: als Spieler „✎ Steckbrief" öffnen, den
  bestehenden SL-Text sehen, ändern, speichern, und gegenprüfen, dass die SL
  dieselbe Änderung in der Welt-Übersicht sieht.

- **Kampagnen-EP einbuchen & NPC-Catch-up** (24.10.2026, Marks Wunsch: der
  globale `kampagnenEP`-Zähler wirkt automatisch auf JEDE Person inkl. NPCs
  (`bogen.py::bogen_uebersicht`), wuchs aber unbegrenzt). Zwei neue,
  unabhängige SL-Aktionen:
  1. **EP einbuchen & zurücksetzen** (Button neben der Kampagnen-EP-Anzeige
     im PC-Menü, `POST .../einstellungen/ep-einbuchen-reset`): bucht die
     aktuellen Kampagnen-EP dauerhaft auf jeden PC (`Person.erfahrung`) und
     setzt den Zähler auf 0 — "friert" einen Spielabschnitt ein. Nur PCs,
     NPCs bleiben aussen vor (siehe Punkt 2). Bestätigungsdialog, irreversibel.
  2. **NPC-Catch-up** (⚡-Button im NPC-Menü, `POST .../personen/{npcId}/
     catchup`, `app/traits/catchup.py`): SL wählt einen Referenz-PC + einen
     Prozentsatz (100 % = gleichauf, >100 % = Boss, <100 % = bewusst
     schwächer). Server berechnet EP-Budget (`erfahrungGesamt` des PCs ×
     Prozent, abzüglich `kampagnenEP`, um Doppelzählung zu vermeiden — der
     NPC kriegt es ja ohnehin automatisch) und Geld-Budget (Kapital + Wert
     aller Gegenstände des PCs × Prozent). Beides wird **ohne Rückfrage**
     verbraucht (Mark: "direkt ohne Rückfrage"): die KI verteilt die EP auf
     Werte (`app/traits/ki_catchup.py`, Gegenstück zu `ki_einkauf.py`) und
     kauft im Tutorial-Shop ein (`ki_einkauf.einkaufen`, dafür um
     `gekauftIds` erweitert) — jedes gekaufte Stück wird automatisch
     ausgerüstet bzw. bei Cyber-/Bio-/Hexware eingebaut (`setze_verbaut`),
     nicht nur mitgeführt. **Verifiziert:** Backend-Unit-Tests für die reine
     Budget-/Zielwert-Rechnung (`test_catchup.py`, 12 Fälle), volle Test-Suite
     kollidiert nicht (dieselben zwei vorbestehenden `test_zugriffsschutz`-
     Fehlschläge wie immer, unabhängig), `tsc -b` sauber. Spieltisch-Test
     steht aus: Catch-up an einer echten Kampagne mit Tutorial-Shop
     durchklicken, prüfen ob die KI-Werteverteilung/der Einkauf sinnvoll
     wirkt und ob die automatische Ausrüstung/Verbauung so passt.

- **Graph-Filter + Kantentypen-Normalisierung** (24.10.2026, Marks Wunsch:
  "irgendwann kennen meine Spieler alle NPCs untereinander — ich würde gerne
  die Kante 'kennt' ausblenden können"): neuer ⚙-Filter-Knopf oben rechts in
  der Beziehungsgraphen-Ansicht. Zwei Checkbox-Gruppen — Objekttypen (PCs/
  NSCs getrennt, Orte, Events, Fraktionen, Gegenstände, Partys) und
  Kantentypen (aus den tatsächlich geladenen Daten, mit Trefferzahl) —, ein
  "Alle anzeigen"-Reset. Rein clientseitig (Cytoscape-`display`-Style, keine
  Serverfahrt), Auswahl pro Kampagne in `localStorage` gemerkt
  (`GraphFilterPanel.tsx`/`CampaignGraphView.tsx::wendeFilterAn`). Zusätzlich
  **"✨ Kantentypen normalisieren"**: lässt die KI alle verwendeten
  Beziehungstyp-Strings vergleichen und vorschlagen, welche sinngemäß
  dasselbe meinen (z.B. "kennt"/"kennt sich") — jede Gruppe wird einzeln im
  Popup bestätigt (`KantentypenNormalisierenPopup.tsx`), erst dann benennt
  eine Cypher-Query (`app/ki/verbindungs_normalisierung.py`) alle
  betroffenen Kanten um. Neue Routen unter `/api/campaigns/{id}/ki/
  verbindungstypen/normalisierung/{vorschlaege,anwenden}`. Backend-Graph-
  query liefert jetzt zusätzlich `personType` je Person-Knoten. **Verifiziert:**
  `tsc --noEmit` sauber, Backend-Python-Syntax/Imports ok, volle Test-Suite
  (788 Tests) kollidiert nicht, die zwei vorbestehenden `test_zugriffsschutz`-
  Fehlschläge sind unabhängig von dieser Änderung (bereits vorher rot).
  Spieltisch-Test steht noch aus: Filter durchklicken, Normalisierung an
  einer Kampagne mit mehreren "kennt"-Varianten ausprobieren.

- **Chrom einsetzen** (23.10.2026): Einbau knallte mit `get_node() missing campaign_id`.
  Jetzt wieder möglich. Im Gegenstandfenster heißt der Bonus **Stufe**, nicht
  Schaden — echter Klingenschaden bleibt Schaden, nur wenn das Stück auch
  Waffe ist. Gilt für Cyber-, Bio- und Hexware. Hart neu laden, einsetzen.

- **Ambition/Verlangen: Auswählen ist wieder da** (23.10.2026): der Knopf
  war weg, weil `vorlagen.local.json` nicht im Backend-Image liegt (gitignored).
  Auf bebop gemountet unter `/opt/pnptool/data/vorlagen.local.json` →
  `/app/data/vorlagen.local.json`. Knopf heißt wieder „Auswählen“. Hart neu
  laden, Schritt 7.

- **Tutorial-Shop: Liste höher, Rückgabe** (23.10.2026): Warenfelder links
  werden nicht mehr gestaucht, Text darf umbrechen. Neben jedem Kauf ein
  Zurück — fragt nach, Geld kommt wieder. Hart neu laden.

- **Tutorial-Shop: Käufe sichtbar, Ausgabe sperrt die Regler** (23.10.2026):
  unter dem Steckbrief stehen die gekauften Stücke und die Summe.
  Eigenkapital/Kredit können das schon Ausgegebene nicht unterschreiten.
  Hart neu laden, im Shop die Liste prüfen, den Eigenkapital-Regler
  runterdrehen — er muss stehen bleiben, sobald das Geld schon weg ist.

- **Tutorial-Shop: nur die Warenliste scrollt** (23.10.2026): Reiter und
  der Werteblock rechts bleiben stehen, nur die linke Liste läuft. Hart neu
  laden, eine lange Liste durchscrollen — der Block rechts und die
  Kategorie-Reiter dürfen nicht mitwandern.

- **Tutorial-Shop zeigt Ware auch als Spieler** (23.10.2026): „SL-geheim“ an
  Beschreibung oder Notizen versteckt im Code den ganzen Ort — der
  Freebees-Shop lief deshalb auf 404 und zeigte „nichts“, obwohl Ware drin
  ist. Der Tutorial-Shop ignoriert das jetzt (Waren + Kauf). Die globale
  Regel (Beschreibung-Schalter = Ort existiert für Spieler nicht) ist nicht
  umgebaut. Einstellungen: ein Dropdown, ein Laden. Bitte als Spieler den
  Shop im Freebees-Schritt öffnen und eine Ware kaufen. Hart neu laden.

- **Partys im Beziehungen-Menü sichtbar** (23.10.2026, Marks Frage: "ich
  möchte im Beziehungen-System sehen können, wo meine Spieler gerade sind"):
  Mitgliedschaft (`Person-[:MITGLIED_VON]->Party`) und Aufenthaltsort
  (`Party-[:BEFINDET_SICH_AN]->Ort/Event`) waren bisher reine Party-System-
  Kanten, unsichtbar für das generische Beziehungen-Menü. `list_verbindungen`
  liefert sie jetzt per `UNION ALL` zusätzlich mit, als schreibgeschützte
  Zeilen (`abgeleitet: true`) — "Mitglied von"/"Befindet sich an" tauchen
  jetzt automatisch in der globalen Verbindungen-Liste und im PC/Party-
  Detail-Beziehungstab auf, Bearbeiten/Lösen ist dort ausgeblendet (zeigt
  "via Party-Verwaltung" statt Knöpfen — ändern bleibt der Party-Verwaltung
  vorbehalten). `Party` ist dafür neu ein `EntityKind` (Icon 👥), Namenstabelle
  in `EntityManager.tsx` lädt jetzt zusätzlich `partyApi.liste()`.
  **Nachgezogen (Mark hat live getestet, Partys fehlten noch):** der
  eigentliche Blick war der **Beziehungsgraph** (Canvas), nicht die Text-
  liste — Backend-Logs auf bebop zeigten nur `/graph`-Aufrufe, nie
  `/verbindungen`. `graph/repository.py::get_all_nodes` schloss `Party`
  bisher aus, `get_all_edges` kannte nur echte `VERBINDUNG`-Kanten. Jetzt
  erscheint Party als eigener Knoten (Form `tag`, Farbe `--kind-party` =
  Indigo wie `--bereich-party`/`--bereich-verbindungen`) mit den
  Mitgliedschafts-/Aufenthaltsort-Kanten (gleiches `UNION ALL`-Muster).
  Rechtsklick auf einen Party-Knoten öffnet bewusst noch kein Detail-Fenster
  (`GraphOeffnen.tsx` wirft eine freundliche Fehlermeldung Richtung
  Party-Verwaltung) — Sehen war der Wunsch, Bearbeiten-aus-dem-Graph wäre
  ein eigenes Vorhaben.
  **Dateien:** `backend/app/entities/{repository.py, schemas.py}`,
  `backend/app/graph/repository.py`,
  `frontend/src/entities/{api.ts, EntityManager.tsx, BeziehungsListe.tsx,
  VerbindungenListe.tsx, EinflussVerwaltung.tsx, EntitaetsAuswahl.tsx,
  VerbindungAnlegen.tsx, VerbindungBearbeiten.tsx}`,
  `frontend/src/wiki/VerweisWaehler.tsx` (nur Typ-Entflechtung, Party bleibt
  kein Wiki-Verweisziel), `frontend/src/graph/GraphOeffnen.tsx` (Party-Case
  wirft bewusst, Öffnen aus dem Graph nicht gebaut),
  `frontend/src/graph/CampaignGraphView.tsx`, `frontend/src/theme/tokens.css`
  (`--kind-party`).
  **Verifiziert:** `tsc -b` sauber, Backend-Tests grün (bekannter Windows-
  Multi-Test-Flake bei einzelnen Dateien, reproduziert auch unverändert auf
  `main`), Cypher-Query direkt auf bebop gegen echte Daten geprüft (Party
  "Alpha Squad" mit 2 Mitgliedern + Aufenthaltsort erscheint in der
  Knoten-/Kantenzählung). **Live auf bebop, Mark testet gerade erneut.**

- **Steckbrief vor der Übernahme eines vorgefertigten Charakters** (23.10.2026):
  Klick auf die Karte öffnet ein Fenster (Bild, drei Spalten Attribute und
  Fähigkeiten wie auf dem Blatt, volles Konzept plus Ambition/Verlangen/Ziel
  wenn gefüllt) — erst „Charakter wählen“ öffnet die Bestätigung „Charakter
  dauerhaft übernehmen“. Die lange `description` bleibt draussen. **Nie im
  Browser angeklickt.** Bitte hart neu laden und einen vorgefertigten PC
  antippen, nicht übernehmen, wenn du ihn behalten willst.

- **Nachgezogen von Chibi Neko (bebop): Fertigkeiten-Spezialisierung +
  Tutorial-Shop lesbar** (23.10.2026, Docs-Lag beim Catch-up geschlossen —
  beide Features liefen auf `origin/main`/einem Feature-Branch ohne eigenen
  CLAUDE.md-Eintrag): auf bebop live seit heute (`d808658`).
  - **Fertigkeiten-Spezialisierung** (Auto-Grant bei Fertigkeitsrating 4/6,
    käuflicher Extra-Slot für 4 EP, Zweiphasen-Namensrecht Spieler/SL,
    Würfelpool-Chip in `Probe.tsx`, plus Folge-Feature: GM-Oberfläche im
    Zusatzfertigkeiten-Menü, Tab „Spezialisierungs-Vorschläge" zum Pflegen
    der Vorschlagstexte statt nur per Seed-Datei). Neu:
    `backend/app/spezialisierungen/`, `frontend/src/traits/
    SpezialisierungPopup.tsx`, `frontend/src/spezialisierungen/api.ts`.
    **Verifiziert laut Chibi:** eigene Tests grün, `tsc -b`/`vite build`
    sauber, Browser-verifiziert (disposable GM-Account). **Hier erneut
    gegengeprüft:** volle Backend-Suite auf Windows zeigt 10 Fehlschläge in
    `test_spezialisierungen.py`, aber JEDER einzeln isoliert ausgeführt grün
    — Windows-`ProactorEventLoop` + Neo4j-Async-Treiber werfen bei vielen
    Tests im selben Lauf `AttributeError: 'NoneType' object has no
    attribute 'send'` (reine Windows-Testlauf-Umgebung, keine Code-
    Regression, siehe Stolperstein 8 in `docs/ENTWICKLUNGSHISTORIE.md` für
    dasselbe Muster bei `test_shop_am_ort.py`). **Nie am Spieltisch
    getestet.**
  - **Tutorial-Shop: Steckbrief lesbar, NPC-Kauf ohne Fehler** (lag auf
    unverschmolzenem Branch `feature/tutorial-shop-lesbar`, jetzt gemerged):
    Shop zeigt Liste plus Werteblock statt nur Name/Preis in einem
    zusammenfallenden Raster, Kaufen erst nach dem Lesen. SL-Kauf ohne
    `kaeuferPersonId` (vorher vom Server abgelehnt) funktioniert jetzt auch
    für NPCs. **Nie am Spieltisch getestet.**
  Mark bitte bei Gelegenheit: einer Fertigkeit auf Rating 4/6 einen
  Spezialisierungs-Slot geben und benennen, im Zusatzfertigkeiten-Menü einen
  Spezialisierungs-Vorschlag pflegen; im Tutorial-Shop lesen+kaufen,
  insbesondere einen Kauf für einen NPC auslösen.

- **Aktive Party jetzt auch von Ort/Event aus verknüpfbar** (23.10.2026,
  Marks Wunsch: „ich muss immer in die Aktive Party gehen und diese dort
  mit einem Ort oder Event verknüpfen, das ist umständlich"): bisher ging
  das Setzen des Aufenthaltsorts nur andersrum, über
  `PartyVerwaltung.tsx::ZielAuswahl`. `OrtDetail`/`EventDetail` laden jetzt
  beim Öffnen per `partyApi.liste()` die aktive Party und zeigen in der
  Übersicht einen Button „👥 Aktive Party „Name" hierher holen" (ausgeblendet,
  wenn keine Party aktiv ist; deaktiviert mit „✓ ... ist hier", wenn die
  aktive Party schon hier ist). Klick öffnet ein `Bestaetigung`-Popup, Ja
  ruft denselben `partyApi.aufenthaltsortSetzen()`-Endpoint wie die
  Party-Verwaltung auf (inkl. Spotify-Musikhinweis, falls die Party aktiv
  eine Playlist auslöst). Kein neuer Backend-Endpoint nötig.
  **Dateien:** `frontend/src/entities/{OrtDetail.tsx, EventDetail.tsx}`.
  **Verifiziert:** nur `tsc -b` sauber, **nie im Browser angeklickt**. Bitte
  am Spieltisch: bei einem Ort und einem Event den Button mit und ohne
  aktive Party, mit bereits verknüpfter Party und beim Playlist-Wechsel
  prüfen.

- **Event-ohne-eigene-Playlist übernimmt Playlist des verbundenen Orts**
  (23.10.2026, Marks Frage: „wenn das Event keine Playlist hat, der Ort aber
  schon... wird dann die Playlist abgespielt?"): vorher nein — die aktive
  Party an einem Event ohne eigene Playlist spielte gar nichts ab, selbst
  wenn ein per Beziehung verknüpfter Ort eine Playlist hatte.
  `app/spotify/dienst.py::playlist_fuer_ziel_abspielen` prüft jetzt bei
  einem Event ohne `spotifyPlaylistUri` zusätzlich die per `VERBINDUNG`-
  Kante (richtungsegal) verknüpften Orte (neue
  `app/entities/repository.py::get_verbundener_ort_mit_playlist`) und nimmt
  die erste gefundene Playlist. Hinweistext macht die Umleitung kenntlich
  (`... (Playlist von Ort „Name")`). Bei mehreren verknüpften Orten mit
  Playlist keine Priorisierung — Randfall, wird nicht vorab geklärt.
  **Dateien:** `backend/app/entities/repository.py`,
  `backend/app/spotify/dienst.py`, `docs/api/spotify.md`,
  `docs/api/party.md`. **Verifiziert:** neue Tests
  (`test_spotify_playlist_fallback.py`, 5 Fälle) grün, volle Suite auf
  Regressionen gegengeprüft (22 vorbestehende, unabhängige Fehlschläge
  bestätigt per git-stash-Vergleich — keine davon durch diese Änderung).
  **Nie am Spieltisch getestet:** Event ohne Playlist anlegen, mit einem
  Ort verknüpfen, der eine Playlist hat, Party dorthin setzen/aktivieren —
  die Playlist des Orts muss anspringen und der Hinweistext soll den Ort
  nennen.

- **Hintergründe-Baukasten jetzt mit der Erstellung synchron** (13.10.2026,
  Marks Bugreport: „die Hintergründe, die ich im Menü Hintergründe pflege
  oder entferne, sind nicht synchron mit den Hintergründen in der
  Charaktererstellung"): die beiden liefen komplett getrennt. Die
  Erstellung (`traits/erstellung.py::regelwerk/pruefe`, auch die KI-
  Charaktererstellung in `ki/routes.py`) nutzte eine fest verdrahtete
  Zehner-Liste (`HINTERGRUENDE`) — ein im Baukasten (`HintergruendeVerwaltung.
  tsx`) neu angelegter Hintergrund tauchte in der Erstellung nie auf, ein
  gelöschter verschwand nie. **Fix:** neue `hintergruende/repository.py::
  pool_fuer_erstellung(campaign_id, einstellungen)` baut den echten Pool
  dieser Kampagne (narrativer Katalog + aktive Mentor-/Kontakte-Mechanik,
  Schulden zählt nicht mit) — `regelwerk()`/`pruefe()` bekommen ihn jetzt von
  `GET .../erstellung/regeln`, dem Einreichen-Endpoint UND der KI-
  Charaktererstellung durchgereicht (optionaler Parameter, ohne Angabe
  fällt alles auf die alte Liste zurück — nur der KI-Kommentar-Pfad nutzt
  das noch, braucht die Hintergründe aber gar nicht). Zweites, subtileres
  Problem dabei gefunden und mitgefixt: Punkte aus der Erstellung landen
  über `set_ratings_bulk` auf einem `HAS_TRAIT`, das **per Name gegen einen
  ruleset-weiten `TraitDef` matcht** — ein frisch im Baukasten angelegter
  oder umbenannter Hintergrund ohne passenden TraitDef hätte seine Punkte
  beim Einreichen stillschweigend verloren. `hintergruende/repository.py::
  anlegen/aendern` legen den TraitDef jetzt automatisch mit an (MERGE,
  `_stelle_trait_def_sicher`). Löschen im Baukasten entfernt nur den
  Katalogeintrag, nie den TraitDef — bereits vergebene Punkte auf
  Charakteren bleiben erhalten (Bestaetigung-Text in
  `HintergruendeVerwaltung.tsx` entsprechend korrigiert, vorher stand dort
  fälschlich „Einträge auf Charakteren... gehen mit weg").
  **Dateien:** `backend/app/hintergruende/repository.py`,
  `backend/app/traits/erstellung.py`, `backend/app/traits/routes.py`,
  `backend/app/ki/routes.py`, `frontend/src/hintergruende/
  HintergruendeVerwaltung.tsx`.
  **Verifiziert:** neue Backend-Tests (`test_hintergruende.py`, inkl. TraitDef-
  Autoprovisionierung) + `test_erstellung.py`/`test_ki_idee_typen.py` grün,
  volle Suite auf Regressionen gegengeprüft (git stash A/B) — keine neuen
  Fehlschläge. **Nie im Browser angeklickt.** Bitte am Spieltisch: in der
  Hintergründe-Verwaltung einen neuen Eintrag anlegen, einen anderen
  löschen, dann einen Charakter neu/weiter erstellen — der Hintergrund-
  Schritt muss den neuen Eintrag zeigen und den gelöschten nicht mehr, und
  vergebene Punkte müssen nach dem Einreichen im Charakterblatt auftauchen.

- **Beziehungen bei Ort und Event jetzt direkt anlegbar** (13.10.2026, Mark:
  „ich kann nur sehen welche Verknüpfungen existieren, aber keine erstellen
  … warum gibt es kein Beziehungsmenü in den Events?"): `OrtDetail`/
  `EventDetail` nutzten bislang nur die reine `BeziehungsListe` (ansehen/
  bearbeiten/lösen), während PCs/NPCs/Fraktionen über `BeziehungsTab`
  zusätzlich „+ Neue Verbindung" direkt im Popup hatten — Mark musste für
  Orte/Events immer in den separaten Verbindungen-Bereich wechseln. Beide
  nutzen jetzt `BeziehungsTab` wie die anderen Entitäten, inklusive
  Richtungswahl (gab es in `VerbindungAnlegen.tsx` schon, war über den Ort-/
  Event-Tab nur nicht erreichbar) und eigenen Typ-Schnellvorschlägen
  (`ORT_TYP_VORSCHLAEGE`, `EVENT_TYP_VORSCHLAEGE`). Gewächs bleibt bewusst
  ohne Beziehungs-Tab — nimmt laut bestehendem Code-Kommentar nicht an
  `VERBINDUNG` teil.
  **Dateien:** `frontend/src/entities/{OrtDetail.tsx, EventDetail.tsx}`.
  **Verifiziert:** nur `tsc -b` sauber, **nie im Browser angeklickt**. Bitte
  am Spieltisch: bei einem Ort und bei einem Event den Beziehungen-/
  Beteiligte-Tab öffnen, „+ Neue Verbindung" nutzen und beide
  Richtungs-Buttons (`X → Ziel` / `Ziel → X`) ausprobieren.

- **Autosave-Reopen-Bug behoben** (13.10.2026, Mark: „Test 123 geschrieben,
  Popup zu, wieder auf, Text weg — nach Hard-Reload stand er aber da"):
  Der 30.09.-Fix hatte das Tab-Reset-Problem gelöst, indem die stille
  Autosave (Beschreibung/Notizen) bewusst `onGeaendert`/`refreshAll` NICHT
  mehr aufruft (siehe `shell/autosave.ts`). Nebenwirkung: die Eltern-Liste in
  `EntityManager` (NPC/PC/Ort/Event/Fraktion) bekam den neuen Text nie
  mitgeteilt. Backend hatte korrekt gespeichert, aber Schließen+Wiederöffnen
  zeigte wieder den alten Stand aus der ungeänderten Liste — nur ein harter
  Reload (frischer Fetch) zeigte den echten Stand. **Fix:** neue optionale
  Prop `onLokalAktualisiert` an `NPCDetail`/`PCDetail`/`OrtDetail`/
  `EventDetail`/`FraktionDetail`/`GewaechsDetail` — die Autosave-Callbacks
  patchen das gespeicherte Feld direkt in die gehaltene Liste (kein Reload,
  kein Remount-Risiko, nur `setPersonen/setOrte/...((liste) => liste.map(...))`
  in `EntityManager.tsx`/`FloraFaunaListe.tsx`/`FloraFaunaUebersicht.tsx`).
  `tsc --noEmit` sauber, **nie im Browser angeklickt**. Bitte am Spieltisch:
  in einem Beschreibungsfeld tippen, >2 Sek. warten, Popup schließen, wieder
  öffnen — Text muss sofort da sein, ganz ohne Reload.

- **Willenskraft-Kostenformel (Chrom) erweitert + Doppel-Bug behoben**
  (12.10.2026, siehe `traits/CharacterSheetPanel.tsx` Zeilen ~275-295, Commits
  `c68df9c`/`2f631d5`/`6aa388e`, alle drei live auf bebop): Ausgangspunkt war
  Marks Quill-Talon-Klingen „Kri'tah" — Steckbrief zeigte 16/32 WK statt der
  erwarteten 4/8. **Root Cause:** ein `useEffect` multiplizierte den vom
  Server bereits bonus-skalierten `wVerlustGenau` ein zweites Mal mit dem
  Bonus (quadratisch statt linear). Nur ein echter Live-Fall gefunden +
  korrigiert (`Unterarm Knochengyroskop`, Vorlage, wVerlust 4→2 per
  Cypher auf bebop); die Klingen selbst waren in der DB bereits korrekt,
  nur die offene Bearbeiten-Vorschau zeigte den Bug unsaved an.
  **Danach erweitert:** `Gesamt-Bonus` zählt jetzt zusätzlich
  `Initiative-Bonus` (1:1) und `Zusatzaktionen` (Bonus-Aktionen pro Kampf) mit.
  Bei Zusatzaktionen `-1` ("jede Runde") wird NICHT der rohe Sentinel addiert
  (würde den Bonus senken), sondern `AMPEL_MAX_FUER_KOSTEN = 3` — dieselbe
  Zahl wie `kampf/booster.py::AMPEL_MAX` (Runden bis zum Überhitzungs-
  Willenskraftwurf). Die Konstante ist in beiden Dateien dupliziert, kein
  gemeinsamer Import — ändert sich `AMPEL_MAX` in `booster.py`, bitte in
  `CharacterSheetPanel.tsx` nachziehen. **Betrifft nur neu/aktiv
  bearbeitete Chrom-Items** (Effekt feuert erst, wenn im Umbauen-Tab eine
  Stufe angeklickt wird) — die 3 bestehenden Reflex-Booster-Vorlagen mit
  fest aus dem Regelwerk importierten Werten sind unangetastet. **Noch nicht
  am Spieltisch getestet:** bitte ein Cyberware-Item mit Initiative-Bonus
  und/oder Zusatzaktionen anlegen/bearbeiten und die resultierende
  Willenskraft-Stufenliste gegenprüfen.

- **Ideenschmiede ✨-Gegenstand: Qualitätsstufe/Preis/WK-Verlust bei Cyberware/
  Bioware/Hexware automatisch** (12.10.2026, siehe `ki/routes.py::
  _chrom_felder_aus_ki`, `items/chrom.py::stufe_fuer_name`/`CHROM_TYPEN`):
  Mark-Wunsch — bisher musste man nach dem KI-Anlegen eines Chrom-Gegenstands
  immer noch manuell die Qualitätsstufe (Hinterhof..Maßanfertigung) anklicken,
  bevor Preis/WK-Verlust/Kraft stimmten. Jetzt wählt die KI `qualitaetsstufe`
  passend zur Beschreibung selbst (Prompt-Beispiele je Stufe), optional
  `koerperzone` und `istWaffe`+`schaden`/`schadenArt` (eingebaute Waffe wie
  Cyberklinge/Kraftarm) — Preis/WK-Verlust/Kraft errechnen sich serverseitig
  aus Gesamtbonus (traitBoni + neueFertigkeiten + Waffenschaden) und
  Qualitätsstufe, exakt dieselbe Formel wie beim manuellen Anlegen. Das
  Bearbeiten-Fenster markiert die so gewählte Stufe jetzt auch beim Öffnen
  (vorher immer unmarkiert, selbst wenn längst ein Preis dranhing). Nur
  `pytest`/Import geprüft, **nie gegen einen echten KI-Call getestet**: bitte
  in der Ideenschmiede „✨ Gegenstand“ einen Cyberware-Wunsch mit erkennbarer
  Qualität eingeben (z.B. "billiges Hinterhof-Chrom" vs. "teuerste
  Konzern-Maßanfertigung") und prüfen, dass Stufe/Preis/WK-Verlust stimmen
  und im Bearbeiten-Fenster markiert sind.

- **Bugfix: Zerstörte natürliche Rüstung heilte nach Rast nicht mehr**
  (12.10.2026, siehe `items/repository.py::natuerliche_ruestungsteile`,
  `traits/routes.py::personen_rasten`/`personen_vollstaendige_heilung`):
  Mark hatte recht — zerstörte Rüstung wird bei 0 Kästchen automatisch ins
  Mitgeführte gelegt (`ablage = RUCKSACK`, siehe `ruestungstreffer`), aber
  `ruestungsteile()` für die Rast-Heilung filtert nur `AUSGERUESTET`. Ein
  zerstörtes Stück fiel damit aus jeder weiteren Abfrage heraus und konnte
  nie mehr heilen, egal wie oft gerastet wurde. Fix: neue Abfrage
  `natuerliche_ruestungsteile` holt `istNatuerlich`-Teile unabhängig von der
  Ablage; nach einer heilenden Rast bzw. der Vollheilung wird ein Stück, das
  dadurch wieder über 0 Kästchen steht, automatisch erneut ausgerüstet
  (`set_ablage(..., "AUSGERUESTET", ...)`). **Bewusst nur für
  `istNatuerlich`** — normale Rüstung bleibt im Mitgeführten liegen und
  braucht weiter den regulären Reparaturweg (Hardware-Probe/Händler). Noch
  nicht am Spieltisch gegengeprüft: eine natürliche Rüstung zerstören lassen,
  rasten, prüfen dass sie wieder im Charakterblatt als ausgerüstet auftaucht.

- **Bugfix: Natürliche Rüstung (Dug'Rah) fehlte im Charakterblatt** (12.10.2026,
  siehe `kampf/ruestung.py::anwende_natuerliche_ruestung`/`traits/routes.py`):
  bestätigter Live-Root-Cause auf bebop (per cypher-shell geprüft):
  `ruestungKaestchenAktuell` kam bei der automatischen `gratisGegenstandId`-
  Zuweisung als Vorlagen-Platzhalter `0` mit und wurde nie auf die
  Widerstandsfähigkeit hochgezogen — `anwende_natuerliche_ruestung` klemmt
  das Kästchen-Max zwar live auf den aktuellen Attributwert, hebt aber nie
  ein zu niedriges Aktuell an. `reihenfolge()` filtert 0-Kästchen-Teile aus
  dem Pool, das Blatt zeigte die ganze Zeile deshalb gar nicht
  (`bogen.ruestung.kaestchenMax > 0`-Check). Zusätzlich defensiv gefixt:
  `ablage` wird bei der Zuweisung jetzt immer explizit auf `AUSGERUESTET`
  gesetzt (war bei Dug'Rah zufällig schon korrekt, muss es aber nicht sein —
  `assign_copy` übernimmt sonst den Vorlagen-Wert unverändert, Schema-Default
  ist `RUCKSACK`). Betroffenes Bestandsitem (Dug'Rah Arena Kämpfer) direkt in
  der Live-DB auf `ruestungKaestchenAktuell=5` korrigiert, Fix committed +
  auf bebop deployed (`10dea3c`). Mark muss nur noch kurz im Browser
  gegenprüfen, dass die Rüstungszeile jetzt am Charakterblatt erscheint.

- **KI-Charakter geht im Tutorial-Shop einkaufen, Mentor/Kontakte-Pipeline**
  (11.10.2026, siehe „Zuletzt gebaut" unten): kompletter neuer Flow, nie im
  Browser angeklickt und nie gegen einen echten KI-Call getestet. Bitte: (1)
  in einem Tutorial-Shop ein paar Waren eintragen, dann in der Ideenschmiede
  „✨ Charakter" auslösen und prüfen, dass der neue NPC tatsächlich Sachen im
  Inventar hat und sein Kapital gesunken ist; (2) einen PC mit Mentor-
  Hintergrundpunkten erstellen und prüfen, dass ein voll ausgearbeiteter
  Mentor-NPC mit Kontakt-Eintrag entsteht; (3) einen PC mit Kontakte-
  Hintergrundpunkten erstellen, prüfen dass leere „Unbekannter Kontakt"-
  Plätze auftauchen, einen antippen, einen Wunsch eingeben und prüfen dass
  daraus ein echter Kontakt mit offenem Chat wird.

- **Mechanik-Hintergründe im SL-Baukasten sichtbar + abschaltbar** (12.10.2026,
  siehe „Zuletzt gebaut" unten): Backend-Tests grün (neue Fälle für die
  Einstellungen-Gates), `tsc -b` sauber. **Nie im Browser angeklickt.** Bitte
  in der Hintergründe-Verwaltung prüfen: oben erscheint ein Block „Mechanik-
  Hintergründe" mit Mentor/Kontakte/Schulden und je einer Checkbox; eine
  ausschalten, dann in der Charaktererstellung eines Spielers prüfen, dass
  der Eintrag aus dem Hintergrund-Pool verschwindet (Schulden: der
  Kredit-Freebee-Regler verschwindet komplett) und wieder auftaucht, sobald
  man es zurückschaltet.

- **Waffenschaden aus der Beratung** (10.10.2026): Sechs Entwürfe auf bebop
  haben jetzt einen Schaden (Kachel und Kampf lesen `kraft`, nicht die
  WoD-Würfel in den Notizen). Nächste KI-Waffe setzt das Feld selbst.
  Bitte die Stufen in der Schmiede gegenlesen — Monofilament und Vibroklinge 4,
  Nadelpistole und Schockstab 2, Plasma-Katana 5, Plasma-Brecher 7.

- **Commlink-/Cyberdeck-Anzeige + Reflex-Booster neu** (10.10.2026):
  `tsc -b` sauber (lokal + im Docker-Build auf bebop verifiziert), Backend-
  Import geprüft. **Nie im Browser angeklickt.** Commlink zeigt jetzt I.C.E.
  (Cyberwall), Cyberdeck alle 6 NeuroWeaving-Bonuswerte (B/S/D/K/Electronic
  Warfare/Matrix-Navigation) — in Übersicht UND Bearbeiten-Bereich des
  Gegenstand-Formulars (SL-Edit UND Spieler-Kachel) sowie im kompakten
  Kachel-Steckbrief (`items/steckbrief.ts`, parallel von Chibi gebaut).
  3 Reflex-Booster-Stufen (Günstig/Militärisch/Illegaler Prototyp) als
  Entwürfe importiert — beim ersten Tabellen-Import übersehen, standen im
  Excel unter einem eigenen Abschnitt. Initiative-Bonus und Zusatzaktionen
  waren danach zwar am Gegenstand gesetzt, aber im Formular weder sichtbar
  noch editierbar (Mark: "wir haben so viel Aufwand betrieben sie mechanisch
  einzubauen, wir sollten auch anzeigen was sie können") — jetzt eigenes
  Eingabefeld im Chrom-Bereich plus Steckbrief-Zeile in beiden Ansichten.
  Bitte einen Reflex-Booster aus der Ideenschmiede freigeben, am Charakter
  als Cyberware einsetzen, im Formular Initiative/Zusatzaktionen gegenprüfen
  und im Kampfmodus die tatsächliche Verschiebung testen (Mechanik selbst
  ist alt, nur Items + Anzeige fehlten).

- **KI-Shop-Anlegen: Fallback + Preis-Richtwerte neu** (10.10.2026):
  `pytest`/Backend-Import grün, live auf bebop gegen die echte Mistral-API
  verifiziert (Gemini war zum Testzeitpunkt 503 überlastet, Mistral übernahm
  automatisch, Preis traf den Richtwert). **Nie über den echten Browser-Klick
  getestet**, nur direkt per Python gegen die Repository-Funktion. Bitte im
  Tutorial-Shop (oder einem anderen Laden) „Mit KI anlegen“ klicken und
  prüfen, dass tatsächlich etwas passiert (auch wenn Gemini gerade überlastet
  sein sollte) und der Preis zur Kategorie passt.

- **Achievements neu gebaut** (siehe „Zuletzt gebaut" 10.10.2026): Backend
  + Frontend komplett, eigene Tests grün, `tsc -b` sauber, Backend startet
  fehlerfrei gegen Neo4j. **Nie im Browser angeklickt.** Mark testet bewusst
  zuerst auf Andromeda (Test-Kampagne), nicht auf bebop — Achievements sind
  komplett pro `campaignId` gescoped, ein "First Kill" auf Andromeda hat
  keinerlei Berührung mit der echten Kampagne. Falls doch mal versehentlich
  auf bebop ausgelöst: Verleihungen folgen dem Papierkorb-Prinzip (kein
  Hard-Delete) — Löschen über die SL-Verwaltung macht das Achievement sofort
  wieder frei vergebbar, kein Backend-Eingriff nötig. Bitte am Spieltisch:
  🏆-Symbol in der Werkzeugleiste (SL + Spieler), ein manuelles Achievement
  anlegen und vergeben, ein AUTO-Achievement (z. B. CHARAKTER_ERSTELLT)
  anlegen und prüfen ob der Vorschlag erscheint, EP-/Hintergrund-Belohnung
  gegenprüfen.

- **Lebenspunkte-Grundwert pro Critter neu** (siehe „Zuletzt gebaut“
  10.10.2026): `pytest tests/test_bogen.py` (5 neue Fälle) grün, volle
  Backend-Suite nur die 8 vorbestehenden (unabhängigen) Fehlschläge,
  `tsc -b` sauber. **Nie im Browser angeklickt.** Bitte im Critter-Fenster
  einer Ratte den neuen Zahleneingabe „Lebenspunkte-Grundwert“ auf 1 setzen
  und im Charakterblatt prüfen, ob die Gesundheit auf 2 sinkt (1 Grundwert +
  1 Widerstandsfähigkeit), danach das Feld wieder leeren und prüfen, ob sie
  zum Standard (6 + Widerstandsfähigkeit) zurückspringt.

- **Vorgefertigte Charaktere + PC↔NPC-Umwandlung neu** (siehe „Zuletzt
  gebaut" 09.10.2026): `pytest` (511/511 der von dieser Änderung berührten
  Tests grün, echter E2E-Test gegen laufende Neo4j für Filter + beide
  Umwandlungsrichtungen + Migration), `tsc -b` sauber. **Nie im Browser
  angeklickt.** Bitte am Spieltisch: im PC-Detail-Popup eines vorgebauten
  Charakters die neue Checkbox „Vorgefertigter Charakter" setzen, prüfen ob
  er danach (und nur dann) im Ersteinstiegs-Fenster eines neuen
  Spieler-Accounts auftaucht; „⇄ Zu NPC machen" an einem PC und „⇄ Zu PC
  machen" an einem NPC ausprobieren, dabei gegenprüfen ob Inventar/
  Charakterbogen/Beziehungen wirklich erhalten bleiben.

- **Beziehungstyp-Konsistenz + „Beziehungen aus Beschreibungen"-Knopf neu**
  (siehe „Zuletzt gebaut" 03.10.2026): nie im Browser angeklickt, nur
  `pytest`/`tsc -b` geprüft. Bitte am Spieltisch: im Verbindungen-Bereich
  den neuen Knopf „✨ Beziehungen aus Beschreibungen" neben „+ Neue
  Verbindung" klicken, prüfen ob aus Beschreibung/Notizen bestehender
  NPCs/Orte/Fraktionen sinnvolle neue Verbindungen vorgeschlagen werden und
  ob vorgeschlagene Beziehungstypen zu bereits verwendeten passen (z.B.
  „kennt" statt einer neuen Formulierung, wenn „kennt" schon existiert).


- **Lesegröße-Zoom neu** (siehe „Zuletzt gebaut" 03.10.2026 — Zoom in
  Beschreibungs-/Notizenboxen): nie im Browser angeklickt, nur `tsc -b`.
  Bitte eine Beschreibung öffnen, A+/A− in der Werkzeugleiste (Editor) bzw.
  über dem Text (Leseansicht) antippen — Schrift sollte in 5 Stufen
  (100–175%) wachsen/schrumpfen, Einstellung nach Reload erhalten bleiben
  und beim zweiten gleichzeitig offenen Popup mitziehen.
- **KI-Entwürfe mit Notizen neu** (siehe „Zuletzt gebaut" 03.10.2026 —
  KI-Entwürfe befüllen jetzt auch die Notizen): nie im Browser angeklickt,
  nur pytest. Bitte eine Beratung führen, ruhig Details reinwerfen, dann
  „Entwurf anlegen" klicken und im angelegten Entwurf das Notizen-Feld
  prüfen — sollte jetzt die Details aus dem Gespräch enthalten, während die
  Beschreibung weiterhin knapp bleibt. Gilt auch für den ✨-KI-Knopf direkt.
- **Sticky-Werkzeugleiste neu** (siehe „Zuletzt gebaut" 01.10.2026 —
  Editor-Werkzeugleiste bleibt beim Scrollen sichtbar): nie im Browser
  angeklickt. Bitte bei einer langen Beschreibung/Notiz prüfen, dass
  „🔒 SL-geheim" & Co. beim Scrollen oben kleben bleiben statt mit
  hochzuscrollen.

- **KI-Provider-Umschalter neu** (siehe „Zuletzt gebaut" 01.10.2026 —
  Kampagnen-Textprovider + Beratungs-Override): Tests (`test_ki_beratung.py`,
  `test_ki_idee_typen.py`, voller Backend-Suite) und `tsc -b`/`vite build`
  grün, aber nie im Browser angeklickt. Bitte Einstellungen-Popup → Abschnitt
  „KI" öffnen, Mistral wählen, eine Ideenschmiede-Generierung auslösen und
  prüfen ob sie merklich anders klingt; danach im Beratungs-Popup den
  kleinen Dropdown neben „+ Neu" testen (sollte die Kampagnen-Einstellung
  für eine Nachricht übersteuern können, ohne sie zu verändern).
- **Verbindungen-Bereich neu** (siehe „Zuletzt gebaut" 01.10.2026 —
  durchsuchbare Auswahl + Suchleiste): nie im Browser angeklickt, nur
  `tsc -b`/`vite build` geprüft. Bitte am Spieltisch den Verbindungen-Punkt
  öffnen und das neue „+ Neue Verbindung"-Popup samt beiden Suchfeldern
  sowie die Suchleiste über der Liste ausprobieren.

Diese Punkte wurden von Agenten gebaut, aber mangels laufendem Frontend-Dev-Server
bzw. GPU-Hardware nur eingeschränkt oder gar nicht verifiziert. Bitte am
Spieltisch/Dev-Server gegenprüfen, danach hier aus der Liste streichen:

- **Zusatzfertigkeiten** (28.09.2026, Abend-Stand — Button + Punktzeilen,
  live auf bebop als `2bf1adc`; siehe „Zuletzt gebaut“ und
  `docs/wiki/entities/zusatzfertigkeiten.md`): bitte hart neu laden, dann
  im Kampagnen-Menü Einträge anlegen (mit UND ohne KI). Charaktererstellung
  → Fertigkeiten-Popup: oben der Button **Zusatzfertigkeiten** öffnet die
  Katalogwahl; gewählte Skills erscheinen als normale Kreise im Raster
  (Paket-Slots, wie Diebeshandwerk). Freebees: nur die Gewählten, +1 aus
  dem Hauptpool. Charakterblatt: Eintrag auch bei rating 0. LevelUp:
  bisheriger "+ Zusatzfertigkeit"-Popup mit EP, unverändert.

- **Autosave für Beschreibung/Notizen** (27.09. + Fix 30.09., Folge-Fix
  13.10. siehe oben): Tab-Reset-Bug ist im Code raus, UND der dadurch
  entstandene Reopen-Cache-Bug (alter Text nach Schließen+Öffnen) ist seit
  13.10. ebenfalls behoben. Bitte am Spieltisch: in Beschreibung tippen,
  ~2 Sek. Pause — Fenster und Tab müssen bleiben, Text nach Reload noch da,
  UND Text muss auch nach Popup zu/auf (ohne Reload) sofort stimmen.
  Ort-Popup und Gegenstand-Fenster.
- **Gegenstands-Weitergabe innerhalb der Party** (`WeitergebenPopup.tsx`,
  `VerhandlungPopup.tsx` für `GEGENSTAND_WEITERGABE`, siehe „Zuletzt gebaut“
  unten und `docs/wiki/entities/gegenstand-transfer.md`): Backend-Import und
  `tsc -b` sauber, Zugriffsschutz-Whitelist ergänzt. **Nie im Browser
  angeklickt** — bitte als Spieler einen Gegenstand an ein Party-Mitglied
  anbieten und prüfen, ob das Annehmen/Ablehnen-Popup beim Empfänger kommt
  und der Besitz danach stimmt.

- **Shop-System komplett** (`frontend/src/haendler/`, siehe „Zuletzt gebaut“
  unten und `docs/api/haendler.md`): Übersicht, physisch/digital getrennte
  Shop-Seite, Seltenheitsrahmen, Verhandeln-Integration, Bestellungen,
  KI-Alltagsgegenstand-Erzeugung (Spieler fragt Verkäufer, KI schlägt Preis
  vor, SL-Popup entscheidet) und der SL-Sortiment-Editor (Ware
  hinzufügen/entfernen, Rabatt, Standort — `HaendlerBearbeiten.tsx`).
  Backend komplett per echtem E2E-Test gegen laufendes Backend + Neo4j +
  echten KI-Provider verifiziert (harmloser Wunsch UND Waffen-Ausschluss
  beide grün). **Frontend nie im Browser angeklickt**, nur `tsc -b`
  geprüft (`vite build` läuft, aber Optik/Bedienung ungetestet) —
  Seltenheitsrahmen-Effekte (Glitzern/Zacken/Wabern) sind reine
  Code-Vermutung, bitte am Spieltisch gegenprüfen.
- **Kampagnen-Export/Import** (`EinstellungenFenster.tsx`, Sektion
  „KAMPAGNE“, siehe „Zuletzt gebaut“ unten): Export-Knopf, Import-Upload.
  Backend-Logik komplett per echtem E2E-Testlauf gegen laufendes Backend +
  Neo4j verifiziert (Export → Import → alle Prüfungen bestanden). Nur die
  Frontend-Bedienung selbst ist ungetestet — nie im Browser angeklickt,
  nur `tsc -b` geprüft. Bitte einmal am Dev-Server exportieren und
  importieren, v.a. ob der Downloaddateiname stimmt und nach Import
  automatisch zur neuen Kampagne gewechselt wird.
- **Messenger-Mobil-Fixes** (`Messenger.tsx`/`messenger.css`, siehe „Zuletzt
  gebaut" unten): Hart-Scroll ans Ende, Tastatur-Sichtbarkeit via Visual
  Viewport API, dynamische Sprechblasen-Form — nur `tsc -b` geprüft, das
  Browser-Tool kann `localhost` nicht erreichen (Netzwerksperre), deshalb
  **kein DevTools-Mobil-Emulationstest möglich**, nur Code-Review. Bitte am
  echten Handy testen, v.a. ob der Composer bei geöffneter Tastatur wirklich
  sichtbar bleibt (`visualViewport`-Verhalten variiert je nach
  Android/iOS-Browser).
- **Wiki-Mobil-Drawer** (`WikiAnsicht.tsx`/`wiki.css`, siehe „Zuletzt gebaut"
  unten): Seitenbaum/Inhaltsverzeichnis als Slide-in mit Backdrop und
  Schließen-Knopf, Kachel-Raster der Ideenschmiede + Verweis-Auswähler mit
  größeren Touch-Zielen. Ebenfalls nur `tsc -b` geprüft, kein Browser-Test
  möglich (siehe oben).
- **KI-Bildgenerierung** (`KiBildPopup.tsx`): nie im Browser angeklickt, nur
  `tsc -b` geprüft. Popup öffnet sich an Person/Event/Ort/Fraktion/Gegenstand
  sowie am eigenen Spieler-Portrait. Cloud-Pfad (Gemini) UND lokaler Pfad
  (Fooocus) wurden je einmal echt getestet (siehe „Zuletzt gebaut") — die
  Optik/Bedienung im Popup selbst aber nicht.
- **Fooocus-Wrapper** (`C:\DEV\Fooocus\pnptool_server.py`): liegt außerhalb
  des Repos, kein Autostart. Muss manuell gestartet werden
  (`cd C:\DEV\Fooocus && .venv\Scripts\python.exe pnptool_server.py`), sonst
  schlägt der „lokal"-Provider im Popup fehl. Cloud-Provider funktioniert
  immer, auch ohne das.
- **Wiki-Import** (`WikiImportPopup.tsx`, Knopf „⇪✨" neben „+ Neue Seite" in
  der Wiki-Ansicht): nie im Browser angeklickt, nur `tsc -b` geprüft und ein
  Backend-only-E2E-Test (5 verschachtelte Entwürfe, Auto-Verknüpfung lief).
  Optik/Bedienung im Popup selbst ungetestet.
  - **PDF-Import ungetestet** — nur `.docx` real durchgespielt. PDFs liefern
    keine Formatvorlagen, die automatische Kapitel-Gliederung könnte deutlich
    schwächer ausfallen als bei Word-Dateien.
  - **60.000-Zeichen-Obergrenze** pro Dokument ist eine Schätzung, kein
    empirisch ermittelter Wert — bei Bedarf nachjustieren, falls größere
    Dokumente gebraucht werden oder die Grenze zu früh/spät greift.
- **SL-Beratungschat** (`BeratungPopup.tsx`, Knopf ⌬ Beratung in der
  Ideenschmiede): nie im Browser angeklickt, nur `tsc -b` + pytest +
  OpenAPI. Bitte ein Gespräch führen, prüfen dass ✨ KI unangetastet bleibt,
  und einmal „Entwurf anlegen“ — Kachel muss als Entwurf landen, nächster
  Chat darf sie nicht als Kanon kennen. Backend-Neustart nötig (Migration
  `007_ki_beratung.cypher`).
- **🔍-Prüfen-Knopf im RichTextEditor** (Personen/Orte/Events/Fraktionen/
  Gegenstände/Begleiter): nie im Browser angeklickt, nur `tsc -b` und
  Backend-Import geprüft. Siehe „Zuletzt gebaut" unten.
- **Auto-Verknüpfung: Sweep + Freitext-UI** (`app/ki/auto_verknuepfung.py` +
  neue Frontend-Popups, siehe „Zuletzt gebaut" unten): Backend per echtem
  E2E-Test gegen laufendes Backend + Neo4j verifiziert. Frontend (Sweep-
  Knopf in den Kampagnen-Einstellungen, ⧉✨-Knopf im `RichTextEditor`/
  Ideenschmiede) nie im Browser angeklickt, nur `tsc -b` und
  `vite build` geprüft.
- **Rüstungs-Reparatur-UI** (`RuestungReparatur.tsx` im Bearbeiten-Fenster
  einer Rüstung, `VerhandlungPopup.tsx` beim Spieler): nie im Browser
  angeklickt, nur `tsc -b` geprüft. Die Backend-Logik dahinter (Würfe,
  Materialverbrauch, Preisformel, Deckel, Annehmen/Ablehnen) wurde per
  echtem End-to-End-Skript gegen laufendes Backend + Neo4j durchgespielt
  und ist verifiziert — offen ist nur die Optik/Bedienung der beiden neuen
  Popups selbst (Layout, ob der Commlink-Stil passt, ob das Verhandlungs-
  Popup beim Spieler zuverlässig aufpoppt). Siehe „Zuletzt gebaut“ unten.
- **Häretiker-Flavor-Option** (Charaktererstellung, Charakterblatt,
  Kampfkarte, Probenrechner, Level-Up), siehe „Zuletzt gebaut“ unten und
  CLAUDE.md Punkt 14: Backend + Frontend komplett per echtem
  Backend-only-E2E-Test gegen laufendes Backend + Neo4j verifiziert
  (Häretiker-Weg-Karte, Katalog-Identität, Tooltip-Texte). Optik/Bedienung
  im Browser nie angeklickt, nur `tsc -b` geprüft — bitte einmal bei der
  Charaktererstellung „Häretiker“ statt „Magier“ wählen und prüfen, ob die
  Sphären-Namen (Chronos, Ehecatl, …) und „Glauben“/„Blasphemie“ überall
  im UI stimmig auftauchen (Charakterblatt, Kampfkarte, Probenrechner,
  Level-Up, Willenskraft-Rückfrage).

## Vor jedem Task: Wiki befragen

**`docs/wiki/index.md` zuerst lesen**, bevor Regeln oder Architektur-Entscheidungen neu ausgedacht werden — v.a. bei Regelfragen, weil sich NeotopiA laufend weiterentwickelt und das Excel oft nicht mehr der aktuelle Stand ist (siehe `docs/wiki/comparisons/regelwerk-excel-vs-aktuell.md`). Das Wiki hält bereits entschiedene Fragen, offene Baustellen und die Versionsgeschichte fest — Ziel ist, dieselbe Entscheidung nicht zweimal zu treffen (oder zu widersprechen). **Nach jeder inhaltlichen Änderung die passende Wiki-Seite nachziehen**, nicht nur CLAUDE.md.

## Was ist PnPTool

WebApp für Mark's Pen-and-Paper-Rollenspielrunden, Homebrew-System **"NeotopiA"** (WoD-artige Attribute, Shadowrun-Cyberware/Rigging, Mage-Sphären, Cyberpunk-Setting). Referenz: `docs/reference/Neotopia.xlsx`.

**Zwei Nutzerrollen:**
- **Spielleiter (GM)** — plant Kampagnen als Beziehungsgraph, sendet Live-Popups
- **Spieler** — interaktive Charakterbögen, Messenger, empfängt Popups

**Wichtige Dokumentation:**
- `docs/wiki/index.md` — **Projekt-Wiki**: Regeln inkl. Versionsgeschichte, Architektur, offene Fragen (siehe oben — zuerst hier nachschlagen)
- `docs/ui-konzept.md` — Leitbild fürs UI ("Commlink")
- `docs/theming.md` — Alle Farben als Tokens in `frontend/src/theme/`
- `docs/api/` — **Ausführliche API-Dokumentation** (Endpoints, Schemas, Logik)
- `~/.claude/plans/gut-pnp-steht-f-r-temporal-waterfall.md` — Architektur & Roadmap

## Tech-Stack (entschieden)

- **Backend**: FastAPI, neo4j async driver, JWT in httpOnly-Cookie, bcrypt direkt
- **Datenbank**: Neo4j 5 in Docker
- **Frontend**: React 19 + TypeScript + Vite, Cytoscape.js direkt (kein Wrapper)
- **Deployment**: Lokal Windows-Dev (`npm run dev`); produktiv auf bebop unter `pnptool.aurielmc.cloud` (seit 25.09.2026), Frontend-Image nginx + `vite build` (seit 03.10.2026)

## Projektstruktur

```
C:\DEV\PnPTool\
├── CLAUDE.md                 ← diese Datei
├── docs/
│   ├── api/                  ← API-Dokumentation (NEU 07.09.2026)
│   │   ├── README.md         — Übersicht, Konventionen
│   │   ├── mitteilungen.md   — Popups, WebSocket, Ausblenden
│   │   ├── kontakte.md       — Messenger, Stufen, Alias
│   │   ├── kampf.md          — Runden, Initiative
│   │   ├── ruestung.md       — Kästchen + Schadensreduktion (NEU 10.09.2026, Reduktion statt Durchlass 18.09.2026)
│   │   ├── rassen.md         — Baukasten, Balance, Freigabe (NEU 11.09.2026)
│   │   ├── party.md          — Gruppen, Mitgliedschaft, aktive Party (NEU 18.09.2026)
│   │   ├── spotify.md        — Playlist an Ort/Event, Musik folgt aktiver Party (NEU 19.09.2026)
│   │   ├── personen.md       — PCs/NPCs, Attribute, Cyberware
│   │   ├── wiki.md           — Seiten, Freigaben
│   │   ├── entitaeten.md     — Orte, Gegenstände, Fraktionen
│   │   ├── kampagnen.md      — Themes
│   │   └── auth.md           — Login, JWT
│   ├── ui-konzept.md
│   ├── theming.md
│   └── phase-5-messenger.md
├── backend/
│   ├── .venv/
│   ├── app/
│   │   ├── main.py
│   │   ├── auth/, campaigns/, entities/, graph/
│   │   ├── mitteilungen/     — Popups, WebSocket, Ausblenden
│   │   ├── kontakte/         — Messenger
│   │   ├── kampf/            — Rundenkampf
│   │   ├── wiki/             — Weltenbau
│   │   ├── party/            — Gruppen, Mitgliedschaft, aktive Party
│   │   ├── spotify/          — Musik: OAuth, Playlist-Suche, Wiedergabe
│   │   └── items/, traits/   — Gegenstände, Charakterwerte
│   └── scripts/create_gm.py
└── frontend/
    └── src/
        ├── theme/            — ALLE Farben hier, nirgends sonst!
        ├── mitteilungen/     — Popups, Blitz-Symbol
        ├── kontakte/         — Messenger (Persona-5-Stil)
        ├── kampf/            — Kampfmodus
        └── ...
```

## Wie man lokal startet

```powershell
# 1. Neo4j (läuft meist schon)
docker compose up -d neo4j

# 2. Backend (OHNE --reload, siehe Stolpersteine)
cd C:\DEV\PnPTool\backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001

# 3. Frontend
cd C:\DEV\PnPTool\frontend
npm run dev
```

**Test-Login:** `sl` / `test-passwort-123`
**Testkampagne:** `71dc452c-6c45-4a18-aec5-24815d161053`

## Stand der Umsetzung (10.09.2026)

| Phase | Status | Beschreibung |
|-------|--------|--------------|
| 1 | ✅ | Grundgerüst, Docker, Auth |
| 2 | ✅ | CRUD, Cytoscape-Graph |
| 3 | ✅ | Charakterblatt (Attribute, Kästchen/Box-Tracks) |
| 4 | ✅ | Spieler-Zugang, Sichtbarkeit |
| 5 | ✅ | **Mitteilungen + Messenger fertig** |
| Wiki | ✅ | Seitenbaum, Freigaben, TipTap-Editor |
| Themes | ✅ | Zwei Themes, Token-basiert |
| Rüstung | ✅ | Kästchen + Schadensreduktion + Reparatur (Selbst/Händler), siehe `docs/api/ruestung.md` |
| Party | ✅ | Gruppen, Mitgliedschaft, aktive Party, siehe `docs/api/party.md` |
| Spotify | ✅ | Playlist an Ort/Event, Musik folgt aktiver Party, siehe `docs/api/spotify.md` |
| Whiteboard | ✅ | Mehrere live mitzeichenbare Boards pro Kampagne, siehe `backend/app/zeichnungen/` |
| Rätsel | ✅ | Leicht (acht Räume) oder Mittel (zwei Ebenen), freie SL-Markierung (aus/blau/rot) pro Feld, Namen fix (nicht mehr änderbar), siehe `docs/api/raetsel.md` |

**Zuletzt gebaut (12.11.2026 — Nahkampf-Reichweite im Steckbrief):**
- **Was:** Nahkampf- und Handgemenge-Waffen haben Reichweite 1 kurz, 2 mittel, 3 lang. Standard ist kurz und wird nicht angezeigt. Mittel und lang stehen im Steckbrief als `mittel (2)` und `lang (3)`. Die SL setzt das im Umbauen.
- **Wo:** `backend/app/items/schemas.py`, `backend/app/items/waffenbonus.py`, `frontend/src/items/steckbrief.ts`, `frontend/src/traits/CharacterSheetPanel.tsx`.
- **Verifiziert:** `pytest tests/test_gegenstand_felder.py`, `npx tsc -b`.

**Zuletzt gebaut (12.11.2026 — Spieler lesen Beschreibung und Steckbrief im Inventar):**
- **Was:** Im Spieler-Inventar fehlte ein Knopf, um Beschreibung und Werte eines Gegenstands zu lesen. Der Knopf „Beschreibung“ sitzt im geöffneten Gegenstand rechts neben Name und Wert, nicht auf der Kachel. Das Fenster ist nur lesen: Steckbrief und Beschreibung. Unter dem Bild steht der Text nicht. SL-Notizen bleiben unsichtbar.
- **Wo:** `frontend/src/items/GegenstandKachel.tsx`, `frontend/src/items/GegenstandLesen.tsx`, `frontend/src/shell/Fenster.tsx`, `frontend/src/items/gegenstaende.css`.
- **Verifiziert:** `npx tsc -b` grün.

**Zuletzt gebaut (12.11.2026 — Störeffekt wieder wie ein alter Fernseher):**
- **Was:** Der zufällige Ameisenkrieg war seit dem Zufalls-SVG weg (Filter-Verweis doppelt kodiert, Rechteck schwarz) und die Intensität 0,5–0,95 hat die Schicht zusätzlich gedimmt. `overlay` auf dem dunklen Commlink schluckt Rauschen. Jetzt sichtbarer Schnee (`hard-light`, Intensität 1,00–1,08), Bild darunter bleibt lesbar, harte Helligkeitssprünge. Taktung 5–10 Minuten und `prefers-reduced-motion` unverändert.
- **Wo:** `frontend/src/shell/CommlinkShell.tsx` (`zufallsRauschen`, `Stoerung`), `frontend/src/shell/commlink.css` (`.cl-stoerung`, `.cl-stoerung-bild`).
- **Verifiziert:** Data-URI-Pixelprobe (alt: schwarz, neu: echtes Rauschen). Standbild auf dunklem Commlink: bei Deckkraft 0,52 und 0,72 sind Flecken da und Text lesbar. `npx tsc -b` grün.

**Zuletzt gebaut (09.11.2026 — Sphären Raum, Chronurgie, Schicksal):**
- **Was:** Magier-Namen Korrespondenz→Raum, Zeit→Chronurgie, Entropie→Schicksal. Häretiker sehen weiter Shu, Chronos, Kali. Gedanken bleibt. Stufentexte behalten Zeit, Raum und den Eid als Sache, nicht als Sphärennamen. Der Chip „Schicksal“ heißt Ordnung. Bestehende Punkte hängen beim Start per Seed-Migration um.
- **Wo:** `backend/app/traits/seed.py`, `backend/app/traits/berater.py`, `frontend/src/traits/magieBegriffe.ts`, `frontend/src/traits/magie.ts`, `frontend/src/traits/berater.ts`, `docs/regeln-neotopia.md`. Das Charakterblatt liest den Namen aus dem Katalog, kein eigener Text.
- **Verifiziert:** Katalog-Test und `tsc -b`. Migration läuft beim Backend-Start, nicht in einem isolierten Pytest.

**Zuletzt gebaut (09.11.2026 — Sphäre Geister heißt Schattenwelten):**
- **Was:** Magier-Name der Sphäre von Geister auf Schattenwelten. Häretiker sehen weiter Izanami. Stufentexte über Geister als Wesen bleiben. Bestehende Punkte, Spezialisierungs-Slots und Tooltips hängen beim Start per Seed-Migration um (dieselbe TraitDef-Kennungs-Falle wie Arete→Hexkraft).
- **Wo:** `backend/app/traits/seed.py`, `backend/app/traits/berater.py`, `frontend/src/traits/magieBegriffe.ts`, `frontend/src/traits/magie.ts`, `frontend/src/traits/berater.ts`, `docs/regeln-neotopia.md`.
- **Verifiziert:** Katalog-Import listet Schattenwelten statt Geister, Häretiker-Label bleibt Izanami. `npx tsc -b` grün. Migration läuft beim Backend-Start, nicht in einem isolierten Pytest.

**Zuletzt gebaut (07.11.2026 — Aeon-Markierung + Filter nach Vorlage/Aeon):**
- **Was:** Zweite, unabhängige Critter-Markierung neben Vorlage (`Person.istAeon`) — reines Flag, keine eigene Mechanik oder Kopier-Funktion. Checkbox "Als Aeon markieren" im Critter-Fenster, violette "Aeon"-Badge auf der Kachel (Begleiter- UND Flora&Fauna-Übersicht, analog zur neonfarbenen Vorlage-Badge). Beide Übersichten haben jetzt zusätzlich ein Filter-Dropdown: Alle / Nur Vorlagen / Nur Aeons / Ohne Vorlagen/Aeons.
- **Wo:** `entities/schemas.py` (`istAeon` an PersonCreate/Update/Response), `entities/repository.py` (`PERSON_FIELDS`, `_BOGEN_DEFAULTS`, `list_critter`/`critter_besitzer_setzen`-Queries), `entities/routes.py` (`_CRITTER_NICHT_KOPIEREN` — Aeon-Status wird bei "Kopie erstellen" NICHT übernommen), `begleiter/CritterFenster.tsx` (Checkbox), `begleiter/BegleiterVerwaltung.tsx`/`entities/FloraFaunaUebersicht.tsx` (Badge + Filter-Select).
- **Verifiziert:** `tsc --noEmit` grün. `pytest tests/test_flora_fauna.py` zeigt dieselben 3 vorbestehenden Windows-Proactor-Fehlschläge wie vor der Änderung (unbeteiligter Testbereich).

**Zuletzt gebaut (07.11.2026 — Vorlage-Badge auch im Flora & Fauna-Menü):**
- **Was:** Die Vorlage-Markierung aus dem Begleiter-Menü (neonfarbene "Vorlage"-Marke auf der Kachel) fehlte im globalen Flora & Fauna-Katalog — dort war einem Critter nicht anzusehen, ob er eine Vorlage ist.
- **Wo:** `entities/FloraFaunaUebersicht.tsx` (`KachelEintrag.istVorlage` ergänzt, Marke neben Besitzer-Tag).
- **Verifiziert:** `tsc --noEmit` grün.

**Zuletzt gebaut (06.11.2026 — Critter als Vorlage, Kopieren mit Bild/Bogen/Gegenständen):**
- **Was:** Mark: "ich möchte bei Tieren nicht, dass alle davon einzigartig sind" — ein Critter lässt sich jetzt als Vorlage markieren (`Person.istVorlage`). "Kopie erstellen" (nur GM, nur für Vorlagen) erzeugt einen unabhängigen neuen Critter: Name/Bild/Charakterbogen (Attribute, Fertigkeiten inkl. Maxima) werden identisch übernommen, dazu unabhängige KOPIEN aller Gegenstände der Vorlage (Mark stellt Critter-Fähigkeiten/Loot teils über Gegenstände dar). Die Kopie ist selbst keine Vorlage mehr, startet unverbunden, unbeschadet (Schaden/Willenskraftverbrauch auf 0) und mit Standard-Sichtbarkeit ALLE statt der Vorlagen-Sichtbarkeit.
- **Wo:** `entities/schemas.py` (`istVorlage` an PersonCreate/Update/Response), `entities/repository.py` (`PERSON_FIELDS`, `_BOGEN_DEFAULTS`, `list_critter`/`critter_besitzer_setzen`-Queries), `entities/routes.py` (`POST /critter/{id}/kopieren`), `begleiter/CritterFenster.tsx` (Checkbox + Knopf), `begleiter/BegleiterVerwaltung.tsx` (Vorlage-Badge), `entities/FloraFaunaListe.tsx`/`FloraFaunaUebersicht.tsx` (onKopiert-Wiring). Siehe `docs/wiki/concepts/attribute-und-fertigkeiten.md`.
- **Verifiziert:** E2E-Smoke-Test gegen echte Neo4j-DB (Vorlage anlegen, Bogen+Gegenstand setzen, kopieren, alle Felder/Bogen/Gegenstand auf der Kopie geprüft, Original unverändert, Kopieren einer Nicht-Vorlage lehnt mit 400 ab). `tsc -b` grün. `pytest tests/test_flora_fauna.py` zeigt 3 vorbestehende Fehlschläge (Windows-Proactor-Flakiness, per `git stash` bestätigt unverändert zum Stand vor dieser Änderung).

**Zuletzt gebaut (06.11.2026 — Shop-Preis zieht nach, wenn der Gegenstand sich ändert):**
- **Was:** Nach dem Live-Follow vom 05.11. zeigte der Tutorial-Shop trotzdem den alten Preis. Drei Löcher: (1) KI-/Unikat-/Alltagswunsch-Anlegen schrieb denselben Betrag nochmal als `r.preis` auf die Kante — `sortiment()` bevorzugt den Snapshot. (2) Der Browser durfte GET `/sortiment` cachen, der 5s-Poll sah denselben JSON. (3) Der Sortiment-Editor lud nur beim Öffnen, nicht still nach. Jetzt schreiben diese Anlege-Pfade keinen Kantenpreis mehr (Sonderpreis nur noch, wenn die SL beim „Ware wählen“ wirklich einen eingibt), Fetch ist `no-store`, der Editor pollt wie der Tutorial-Shop.
- **Wo:** `haendler/uebergabe.py`, `ki_vorschlag.py`, `alltagswunsch.py`, `routes.py` (Tutorial-Rückgabe), `ki/routes.py`, `frontend/src/api/client.ts`, `nginx.conf`, `HaendlerBearbeiten.tsx`, `tests/test_shop_preis_live.py`.
- **Verifiziert:** `pytest tests/test_shop_preis_live.py tests/test_shop_unikat.py tests/test_massenidee.py::test_gegenstaende_landen_im_sortiment_eines_haendlers` grün. `tsc -b` grün.

**Zuletzt gebaut (06.11.2026 — Shop-Bild-Großansicht zeigt das ganze Bild):**
- **Was:** Klick aufs Warenbild öffnet ein Popup, das hochformatige Bilder oben/unten abschnitt. Ursache: Klasse `.bg-bild` gehörte schon den Begleitern (`object-fit: cover`, 220px). Großansicht heißt jetzt `.bild-gross`, skaliert mit `contain` in die Schale. Normaler Shop hat denselben Klick im Kauf-Fenster.
- **Wo:** `frontend/src/shell/BildGross.tsx`, `bildGross.css`, `haendler/ShopWare.tsx`, `shop.css`.
- **Verifiziert:** `tsc -b`. Am Tisch noch nicht geklickt.

**Zuletzt gebaut (06.11.2026 — Credstick: Vermögen sichtbar, Felder nicht mehr vertauscht):**
- **Was:** Drei Mark-Meldungen in einer Session behoben. (1) Übersicht-Bild lag rechts statt links — die Credstick-Buttons standen als eigenes Grid-Element VOR dem Bild-Bereich, rutschten dadurch in die schmale Grid-Spalte und schoben das Bild in die breite. (2) Spieler sehen jetzt ihr eigenes Vermögen im Aufladen-/Abheben-Popup, nicht nur den Credstick-Stand. (3) Eingabefeld (Betrag) und Anzeige (Kontostand) waren optisch vertauscht designed: die Anzeige trug den Eingabefeld-Look (Rahmen+Kasten), das echte Eingabefeld nutzte nicht existente CSS-Tokens (`--card`/`--border`/`--foreground`) und war dadurch faktisch unsichtbar/randlos.
- **Wo:** `frontend/src/traits/CharacterSheetPanel.tsx` (Grid-Reihenfolge), `frontend/src/items/CredstickPopup.tsx` + `wegwerfen.css` (neue Klassen `.cs-stand`/`.cs-betrag`), `backend/app/items/routes.py`+`repository.py` (neuer GET-Endpoint `/credstick/vermoegen`), `frontend/src/items/api.ts`.
- **Verifiziert:** `tsc --noEmit`, Backend-Import sauber. Am Tisch noch nicht geklickt.

**Zuletzt gebaut (05.11.2026 — Credstick laden im Objekt, SL und Spieler):**
- **Was:** Aufladen, Abheben und (SL) Geld erzeugen sitzen oben im Credstick-Objekt und oben im Spieler-Fenster, nicht mehr nur versteckt in der Inventar-Kachel. Der Betrag steht auf der Kachel.
- **Wo:** `frontend/src/items/CredstickPopup.tsx`, `GegenstandKachel.tsx`, `traits/CharacterSheetPanel.tsx`. Siehe `docs/wiki/entities/gegenstand-transfer.md`.
- **Verifiziert:** `tsc -b`. Am Tisch noch nicht geklickt.

**Zuletzt gebaut (05.11.2026 — I.C.E.-Upgrade an der Riggerkonsole):**
- **Was:** Ein montiertes I.C.E.-Upgrade an der Riggerkonsole hebt das I.C.E. der Person, dieselbe Summe wie beim Cyberdeck. Ohne Commlink bleibt sie offline.
- **Wo:** `items/repository.py::commlink_cyberwall`. Siehe `docs/wiki/concepts/augments-ausruestung.md`.
- **Verifiziert:** Query-Änderung, `tsc -b`. Am Tisch noch nicht geklickt.

**Zuletzt gebaut (05.11.2026 — Upgrade hebt I.C.E., Waffe nicht hackbar):**
- **Was:** Upgrade-Material hat ein I.C.E.-Feld (`cyberwall`). Montiert addiert es auf Commlink, Cyberdeck-Bonus oder das I.C.E.-Attribut von Drohne/Fahrzeug. Commlink ist Upgrade-Träger (Slots, „Passt an“). Waffen haben eine vierte Option „Nicht hackbar“: sie und ihre Upgrades fehlen in der Hack-Liste.
- **Wo:** `items/augments.py`, `items/repository.py`, `traits/bogen.py`, `kampf/matrix.py`, `CharacterSheetPanel.tsx`. Siehe `docs/wiki/concepts/augments-ausruestung.md` und `docs/wiki/concepts/neuroweaving-decking.md`.
- **Verifiziert:** `pytest tests/test_matrix.py tests/test_augments.py tests/test_bogen.py tests/test_gegenstand_felder.py` 75 passed. `tsc -b`. Am Tisch noch nicht geklickt.

**Zuletzt gebaut (05.11.2026 — Shop-Preis folgt live der Vorlage):**
- **Was:** Eine explizit ins Sortiment aufgenommene Ware fror beim Hinzufügen den damaligen Vorlagen-Preis auf der `VERKAUFT`-Kante ein — änderte sich später der Grundpreis der Vorlage, blieb der Shop beim alten Wert (nur Rausschmeißen+Neu-Hinzufügen kopierte neu). Jetzt wird beim Hinzufügen ohne expliziten Sonderpreis gar kein `preis` mehr auf die Kante geschrieben, `sortiment()` liest dann live `coalesce(r.preis, g.preis)`. Ein tatsächlich übergebener Preis friert weiter bewusst einen Sonderpreis ein (Mark nutzt das aktuell nicht). Bestehende Shop-Einträge (prod + dev) per Migration einmalig von ihrem eingefrorenen `r.preis` befreit.
- **Wo:** `backend/app/haendler/repository.py` (`verkauft_hinzufuegen`, `_EXPLIZIT_FELDER`), `routes.py` (`sortiment_hinzufuegen` gibt `body.preis` jetzt ungefiltert durch), `schemas.py` (Doku-Kommentar), `frontend/src/haendler/VorlagenAuswahlPopup.tsx` (Platzhaltertext).
- **Verifiziert:** `tsc --noEmit`. `pytest tests/test_shop_am_ort.py tests/test_shop_unikat.py tests/test_massenidee.py` — 3 vorbestehende Fails sind Windows-asyncio-Proactor-Flakiness beim Teardown, identisch reproduzierbar auch ohne diese Änderung (vor/nach-Vergleich per `git stash`), kein Regressions-Fund. Migration live gegen `pnptool-neo4j` gefahren: vorher 1 von 92 Kanten mit abweichendem `r.preis` (Drop-Leg Bag 1800¥ eingefroren vs. 800¥ Vorlage), danach alle Kanten ohne `r.preis`, lesen live.

**Zuletzt gebaut (05.11.2026 — Initiative per Klick eintragen):**
- **Was:** Die Initiative-Zahl ist wieder antippbar. Der eigene Charakter, die eigene Drohne und die Beschwörung tragen dort die Erfolge ein. Steht Charakter oder Drohne noch nicht in der Liste, kommen sie mit diesem Wert dazu. Die SL klickt dieselbe Zahl im Bogen.
- **Wo:** `Kampfkarte.tsx`, `SpielerAnsicht.tsx`, `DeineDrohnenImKampf.tsx`, `DeineBeschwoerungen.tsx`, `Kampfmodus.tsx`, `kampf/routes.py` `POST /ich`. Siehe `docs/wiki/concepts/kampf-und-initiative.md`.
- **Verifiziert:** `tsc -b`, `pytest tests/test_initiative.py`. Am Tisch noch nicht geklickt.

**Zuletzt gebaut (05.11.2026 — Kampfmenü ohne drei Zeilen):**
- **Was:** Ansage von hinten, die Überschrift Schutz und Schaden und die Überschrift Würfeln sind raus. Pools, Waffen und der Umschalter Kampf/Cyberkampf bleiben. Die Seite soll ohne Scrollen auskommen.
- **Wo:** `Kampfmodus.tsx`, `SpielerAnsicht.tsx`, `Kampfkarte.tsx`, `kampf.css`. Siehe `docs/wiki/concepts/kampf-und-initiative.md`.
- **Verifiziert:** `tsc -b`. Am Tisch noch nicht geklickt.

**Zuletzt gebaut (05.11.2026 — Nebenwirkungs-Schaden ist Schlag, tödlich, schwerheilbar):**
- **Was:** Der Schaden unter der Linie ist normaler Schaden. Tödlich schreibt auf die tödliche Spur und heilt über die Rast, nicht über eine eigene 2-Rasten-Uhr. Schlag und schwerheilbar waren das schon.
- **Wo:** `backend/app/items/drogen.py`, `frontend/src/items/DrogenFelder.tsx`. Siehe `docs/wiki/entities/drogen.md`.
- **Verifiziert:** `pytest tests/test_drogen.py`, `tsc -b`. Am Tisch noch nicht geklickt.

**Zuletzt gebaut (05.11.2026 — Droge im Umbauen: Wirkung oben, Nebenwirkung darunter):**
- **Was:** Beim Typ Droge steht der Zeitraum und die positiven Würfel oben. Darunter eine dicke Linie, dann dieselben Würfelzeilen für die Nebenwirkung, plus Initiative, Willenskraft, Schaden und Umwandeln. Der Zeitraum der Nebenwirkung folgt der Wirkung, kein zweiter Umschalter. Mehrere Nebenwirkungs-Boni, nicht mehr ein einzelnes Freitextfeld. Die Felder werden mitgespeichert, auch wenn sonst nichts geändert wird.
- **Wo:** `frontend/src/items/DrogenFelder.tsx`, `CharacterSheetPanel.tsx`. Siehe `docs/wiki/entities/drogen.md`.
- **Verifiziert:** `tsc -b`. Am Tisch noch nicht geklickt.

**Zuletzt gebaut (04.11.2026 — Drogen schlucken):**
- **Was:** Eine Droge schlucken zieht 1 vom Stapel und legt eine Kopie an die Person. Plus bis sofort, Szene oder Rast, danach der Crash. Heilung, Willenskraft, Reduktion auf die aktive Rüstung, Umwandeln, Booster-Zusatzaktion. Gift an einer anderen Person im Kampf nicht dabei.
- **Wo:** `backend/app/items/drogen.py`, Schluck-Route, Rast, Party-Aufenthaltsort, Rüstungstreffer, `GegenstandKachel` „Schlucken“, Umbauen-Block bei Typ Droge. Siehe `docs/wiki/entities/drogen.md`.
- **Verifiziert:** `pytest tests/test_drogen.py tests/test_gegenstand_felder.py`, `tsc -b`. Am Tisch noch nicht geklickt.

**Zuletzt gebaut (04.11.2026 — unverbautes Chrom mit natürlicher Rüstung bleibt umlegbar):**
- **Was:** Vaeliks „Komposit Knochen“ und „Unterarm Prothese“ lagen in
  Mitgeführt mit `istNatuerlich` und ließen sich weder ausrüsten noch in den
  Drop-Leg Bag legen. `kann_ablegen` behandelte das Häkchen als Körperteil,
  der Spieler bekam 409, die Kachel zeigte ihn nicht. Bis zum Einsetzen
  (`verbaut`) verhält sich solches Chrom wie ein normaler Gegenstand:
  Ablage, Behälter, Weitergeben, Tutorial-Rückgabe. Eingesetzt bleibt es
  fest, Weg heraus nur über Chirurgie. Natürliche Rüstung ohne Chrom-Typ
  bleibt für den Spieler gesperrt.
- **Stand:** `tests/test_chirurgie.py` 29 passed. `tsc` am eigenen Diff
  sauber; ein fremder ungenutzter Import in `ReparaturUebersichtSpieler.tsx`
  (parallele Session) nicht angefasst.

**Zuletzt gebaut (04.11.2026 — Ring-Rätsel: Umbenennen entfernt, Screenshot-Check):**
- **Was:** Mark schickte einen Screenshot Spieler- vs. SL-Ansicht. Die
  türkisen „Neonkante"-Ränder, die er bei den Spielern noch sah, waren bereits
  serverseitig entfernt (Fix vom 03.11., Commit `d8a7fe8`) — Bundle-Grep auf
  bebop bestätigt den aktuellen Stand live, das war ein Cache-Stand bei ihm
  (hartes Reload nötig). Neu umgesetzt: die Räume haben jetzt gute, von Mark
  gesetzte Namen und sollen nicht mehr aus Versehen umbenannt werden —
  Stift-Knopf, Umbenennen-Popup und die Route `POST /raetsel/name` sind
  komplett weg (Frontend `RaetselTafel.tsx`/`api.ts`, Backend
  `routes.py`/`schemas.py`). Die reine Funktion `name_setzen` und das Feld
  `namen` bleiben im Backend bestehen (von Tests und der Auto-Nummerierung
  `<Identität>-<Feld>` weiter gebraucht), nur der Schreibzugriff von außen
  ist weg.
- **Dateien:** `backend/app/raetsel/{routes.py,schemas.py}`,
  `backend/tests/test_raetsel.py`, `frontend/src/raetsel/{RaetselTafel.tsx,
  api.ts,raetsel.css}`.
- **Verifiziert:** `pytest tests/test_raetsel.py` (23 Fälle) grün,
  `npx tsc -b` sauber. **Nie im Browser angeklickt.**
- **Nachlesen:** `docs/wiki/entities/ring-raetsel.md`, `docs/api/raetsel.md`.

**Zuletzt gebaut (03.11.2026 — Ring-Rätsel: Praxistest-Korrekturen):**
- **Was:** Mark hat die Tafel am Spieltisch angeklickt und vier Punkte
  nachgezogen. (1) Namensfeld im Umbenennen-Popup war zu schmal zum
  Reinklicken — Popup nicht mehr `schmal`, Eingabefeld füllt jetzt die volle
  Breite auf eigener Zeile. (2) Neonkante (Tür zeigt zur Mitte) verriet
  Spielern einen Lösungshinweis — jetzt nur für die SL sichtbar, Spieler sehen
  alle vier Türen gleich. (3) Der feste Ausgang pro Ring wurde zur freien
  Mehrfachmarkierung: jeder der acht Punkte in der Mitte schaltet per Klick
  aus → blau → rot → aus, beliebig viele gleichzeitig, ohne eigene Logik,
  reine Gedächtnisstütze für die SL (weiterhin unsichtbar für Spieler). (4)
  Räume ohne eigenen Namen zeigen jetzt automatisch `<Identität>-<aktuelles
  Feld>` (z.B. „3-1“), live mitlaufend mit der Drehung — reine
  Frontend-Anzeige, nichts Neues gespeichert; in Mittel zählt Ring „unten“
  zuerst 1–8, dann „oben“ 9–16, ein Ebenenwechsel springt also z.B. von „1-1“
  auf „1-9“.
- **Dateien:** `backend/app/raetsel/{logic.py,schemas.py}`,
  `backend/tests/test_raetsel.py`, `frontend/src/raetsel/{api.ts,
  RaetselTafel.tsx,raetsel.css}`.
- **Verifiziert:** `pytest tests/test_raetsel.py` (23 Fälle) grün,
  `npx tsc -b` sauber. **Nie im Browser angeklickt** (Mark hat die vorige
  Version angeklickt, diese Korrekturen noch nicht).
- **Nachlesen:** `docs/wiki/entities/ring-raetsel.md`, `docs/api/raetsel.md`.

**Zuletzt gebaut (03.11.2026 — Ring-Rätsel: zwei Ebenen, feste Ausgänge, Umschalter):**
- **Was:** Erweiterung der Ring-Tafel vom selben Nachmittag. Umschalter Leicht/
  Mittel oben in der Tafel (SL, mit Bestätigung — setzt Felder auf Start
  zurück, Namen/Freigabe/Ausgänge bleiben). Mittel: 16 statt 8 Räume, zwei
  Ringe nebeneinander dargestellt („Ebene oben“/„Ebene unten“, nicht
  übereinander — „hinter“ war nicht festgelegt). Tür zu wechselt dort
  abwechselnd die Ebene (gleiches Feld, anderer Ring) oder dreht beide Ringe
  gemeinsam; die Kopfzeile zeigt an, was als Nächstes kommt. Neu in beiden
  Modi: ein fester Ausgang pro Ring ist ein Feld, kein Raum — Klick auf einen
  der acht Punkte in der Mitte bei „Ziel“ setzt ihn, derselbe Punkt nochmal
  nimmt ihn weg. Nur die SL sieht die Ausgänge, auch nach Freigabe nicht die
  Spieler.
- **Dateien:** `backend/app/raetsel/{logic.py,routes.py,schemas.py}`,
  `backend/tests/test_raetsel.py`, `frontend/src/raetsel/{api.ts,
  RaetselTafel.tsx,raetsel.css}`.
- **Verifiziert:** `pytest tests/test_raetsel.py` (22 Fälle) grün,
  `npx tsc -b` sauber. **Nie im Browser angeklickt.**
- **Nachlesen:** `docs/wiki/entities/ring-raetsel.md`, `docs/api/raetsel.md`.

**Zuletzt gebaut (03.11.2026 — Ring-Rätsel, eine Ebene):**
- **Was:** Burgermenü „Rätsel“ für SL und Spieler. Acht Räume um ein Ziel, Tür zu dreht den ganzen Ring ein Feld gegen den Uhrzeigersinn. Die Gruppe bleibt im Raum und muss danach extra gesetzt werden, weil Tür auf nicht Durchgehen ist. Zweite Markierung für einen Split, nur eine Tür offen. Spieler sehen dieselbe Tafel ohne Knöpfe, sobald freigegeben, live über WebSocket. Zustand als `raetselJson` an der Kampagne. Zwei Ringe und die Gewinnrechnung sind nicht gebaut.
- **Verifiziert:** `pytest tests/test_raetsel.py` und `npx tsc -b`. Nicht im Browser geklickt.
- **Nachlesen:** `docs/wiki/entities/ring-raetsel.md`, `docs/api/raetsel.md`.

**Zuletzt gebaut (24.10.2026 — Shop-Tipp poppt automatisch im Freebees-Schritt auf):**
- **Was:** Mark: beim Erreichen des Freebees-Schritts soll von selbst ein
  Hinweis aufpoppen, der erklärt, dass Freebees unten gegen Geld (Kredit/
  Eigenkapital) tauschbar sind, und zum Tutorial-Shop einlädt. Kein neuer
  KI-Aufruf — statischer Text im bestehenden `Bestaetigung`-Commlink-Popup
  (Mark ist kostenbewusst beim LLM-Verbrauch, der In-Shop-Kauf-Kommentar vom
  Verkäufer-KI bleibt unverändert). Feuert genau einmal pro Erstellungs-
  Session (`tutorialHinweisGezeigt`-Ref), nicht bei jedem Zurück-/Vor-
  Klicken in der Schritt-Leiste. „Ab in den Shop“ öffnet direkt den
  Tutorial-Shop (ruft dieselbe `shopOeffnen`-Funktion wie der Shop-Knopf im
  Freebees-Schritt, inkl. Rassen-Speicherung davor), „Später“ schließt nur.
- **Dateien:** `frontend/src/traits/Charaktererstellung.tsx`.
- **Verifiziert:** `npx tsc -b` sauber. **Nie im Browser angeklickt.**

**Zuletzt gebaut (24.10.2026 — Spieler-Portrait-Galerie: mehrere Bilder, Anzeigebild wählbar):**
- **Was:** Mark: „weitere Bilder anlegen, und sich eines als Anzeigebild
  aussuchen“. Vorher ersetzte jeder Upload/Foto/KI-Bild/Skizze sofort das
  Portrait — jetzt hängt `POST /api/spieler/mein-bild` nur noch an die
  Galerie an (`galerie_hinzufuegen`), ohne das Anzeigebild zu klauen; nur
  das allererste Bild wird automatisch zum Portrait. Im Spieler-Menü zeigt
  ein Thumbnail-Raster (`port-galerie`, analog `entities/BildGalerie.tsx`)
  alle Bilder; Klick auf ein Nicht-Primärbild ruft den neuen Endpunkt
  `POST /api/spieler/mein-bild-anzeige` (`BildAnzeigeRequest`, prüft über
  `galerie_primaer_waehlen`, dass die URL zur eigenen Galerie gehört).
  `DELETE /api/spieler/mein-bild` nimmt jetzt einen optionalen `url`-Query-
  Parameter, damit auch ein einzelnes Extra-Bild (nicht nur das aktuelle
  Anzeigebild) gezielt entfernbar ist — mit Bestätigungsdialog pro
  Thumbnail. Backend-Galerie-Helfer (`galerie_lesen/_hinzufuegen/
  _primaer_waehlen`) und die Schema-/Query-Erweiterung (`personBilder`)
  kamen aus einem abgebrochenen Vorlauf derselben Session-Reihe (Profil
  neko-chan) vom selben Nachmittag, der nie beim User ankam — hier fertig
  verdrahtet (Routen, Security-Whitelist-Eintrag, Frontend).
- **Dateien:** `backend/app/players/routes.py`,
  `backend/tests/test_zugriffsschutz.py`,
  `frontend/src/players/{CharakterportraitAnsicht.tsx,api.ts,portrait.css}`.
- **Verifiziert:** `pytest tests/test_charakter_galerie.py
  tests/test_zugriffsschutz.py::test_ausnahmeliste_enthaelt_nur_existierende_routen`
  grün, `npx tsc --noEmit` sauber. **Nicht im Browser angeklickt.**

**Zuletzt gebaut (24.10.2026 — Tutorial-Shop lädt Sortiment/Käufe alle 5s automatisch nach):**
- **Was:** Marks Wunsch — ein Spieler soll ohne Reload sehen, wenn die SL
  spontan etwas Neues ins Tutorial-Shop-Sortiment legt. Statt eines
  Aktualisieren-Knopfs (verworfen, Mark: „alle 5 Sekunden würde reichen“)
  nutzt `TutorialShopPopup.tsx` jetzt denselben stillen `useNachladen`-
  Mechanismus wie `ShopSeite.tsx`/`ShopUebersicht.tsx` (Poll alle 5s,
  solange Tab sichtbar, pausiert wenn `offen=false`). Kauf/Rückgabe laden
  danach vollständig per `laden()` statt der alten Mischung aus
  optimistischem lokalem Filtern + separatem `itemsApi.list`-Call — Bonus-
  Fix dabei: Rückgeben aktualisiert jetzt auch das Sortiment selbst (vorher
  nie, ein zurückgegebenes Einzelstück tauchte im Tutorial-Shop nicht wieder
  im Regal auf).
- **Dateien:** `frontend/src/haendler/TutorialShopPopup.tsx`.
- **Verifiziert:** `npm run build` (tsc -b + vite build) sauber. **Live auf
  bebop deployed** (`864277a`, Frontend+Backend neu gebaut — ein beim Pull
  mitgezogener, vorher nicht deployter Commit „Portrait zeichnen“ s.u. ging
  dabei zwangsläufig mit live, Backend-Logs danach fehlerfrei). **Nie im
  Browser angeklickt** — bitte am Spieltisch: Tutorial-Shop als Spieler
  offen lassen, als SL in einem anderen Tab eine neue Ware ins Sortiment
  legen, prüfen dass sie binnen ~5s beim Spieler auftaucht ohne Reload;
  dazu einen gekauften Gegenstand zurückgeben und prüfen, dass er bei einem
  Einzelstück auch im Sortiment wieder sichtbar wird.

**Zuletzt gebaut (24.10.2026 — Portrait zeichnen: Skizze und Klecks):**
- **Was:** Im Spieler-Portrait zwei Wege. „Zeichnen“ ist ein Skizzenblock im Commlink-Fenster (`react-sketch-canvas`, `ZeichenblockPopup.tsx`). „Zeichentisch“ öffnet Klecks (Ebenen, Pinsel, Druck) in einem eigenen Fenster (`frontend/public/klecks/`, Embed von bitbof/klecks, MIT). Beide speichern über `POST /api/spieler/mein-bild`. Im Zeichentisch heißt der Knopf „Portrait“ (deutsche Klecks-Übersetzung dafür angepasst). Bestehendes Portrait liegt als Ebene darunter. Ebenen überleben das Speichern nicht — es wird ein flaches PNG. Zweites Antippen fokussiert das offene Fenster, lädt es nicht neu.
- **Verifiziert:** `npx tsc -b` und `vite build` sauber. Klecks-Embed im Preview geladen (deutsch, Knopf „Portrait“, leere Leinwand). Skizzenblock und der Upload aus dem eingeloggten Spieler-Menü **nicht** angeklickt. Klecks-Neuaufbau: Klone `bitbof/klecks`, `de.json5` Submit-Texte auf Portrait, `npm run lang:build && npm run build:embed`, `dist/` ohne `*.map` nach `frontend/public/klecks/`.
- **Nachtrag (24.10.2026):** per Fast-Forward beim Tutorial-Shop-Deploy (s.o.) ungeplant mit auf bebop gelandet (Backend+Frontend neu gebaut), Backend-Logs danach fehlerfrei. Browser-Klicktest steht weiterhin aus.

**Zuletzt gebaut (25.10.2026 — Whiteboard: mehrere live mitzeichenbare Boards):**
- **Was:** Mark wollte ein gemeinsames Whiteboard, explizit die aufwendigere
  Variante mit echtem Live-Mitzeichnen (nicht nur geteilte Leinwand mit
  Sync-Punkt). Neuer Knotentyp `Zeichnung` (campaign-scoped, kein
  EntityKind — eigenes schlankes Repository statt der generischen
  Entities-Maschinerie): `name`, `pfade` (JSON, react-sketch-canvas-Format,
  ungeprüft durchgereicht), `bildUrl` (optionales Hintergrundbild, z.B. eine
  Karte), `spielerDuerfenZeichnen` (SL-Schalter **pro Board**), Standard-
  Sichtbarkeitsschema (`sichtbarkeit`/`sichtbarFuer`), `geloescht`
  (Papierkorb statt Hard-Delete, eigene `/papierkorb`-Route). Live-Sync über
  eigenen WebSocket `/campaigns/{id}/zeichnungen/{id}/live` (eigener
  `Verteiler`, eine Leitungsgruppe pro Board, nach dem Muster von
  `mitteilungen/verteiler.py`): jede Änderung geht als KOMPLETTER
  Gesamtstand raus, kein inkrementelles Protokoll — der Server speichert bei
  jeder eingehenden Nachricht sofort mit. `darf_zeichnen()` prüft bei jeder
  Nachricht frisch aus der DB (nicht den Verbindungsstand von
  `/live`-Aufbau), damit eine SL die Freigabe mitten in der Sitzung
  umschalten kann. Neuer Burgermenü-Punkt „Whiteboard“ bei SL und Spielern
  (`zeichnungen/ZeichnungenAnsicht.tsx`, geteilte Komponente mit `istGm`-
  Schalter wie `ShopUebersicht`): Kachelliste, „+ Neue Zeichnung“,
  Papierkorb mit Wiederherstellen (nur SL). Die Leinwand
  (`WhiteboardPopup.tsx`) teilt sich `react-sketch-canvas` und die
  `.port-*`-Werkzeugleisten-Klassen mit dem Portrait-Skizzenblock
  (`ZeichenblockPopup.tsx`); Einstellungen (Umbenennen, Zeichenfreigabe,
  Sichtbarkeit, Hintergrundbild, Löschen) sitzen in einem eigenen
  Commlink-Popup (`ZeichnungEinstellungenPopup.tsx`), nicht inline. Rein
  lokale Programmübernahmen eines fremden Standes (`resetCanvas`+
  `loadPaths`) lösen denselben `onChange` aus wie ein echter Strich — eine
  150ms-Sperrfrist nach jeder Fernübernahme unterscheidet beide Fälle (siehe
  Kommentar in `WhiteboardPopup.tsx`).
- **Offener Punkt notiert, NICHT umgesetzt:** automatische/eingeschränkte
  Weg-Auswahl bei bestimmten Rassen — Mark will das separat besprechen
  (siehe Tabellenzeile unten im Ideenschmiede-Abschnitt).
- **Dateien:** `backend/app/zeichnungen/{__init__,schemas,repository,logic,
  verteiler,routes}.py`, `backend/tests/{test_zeichnungen_logic,
  test_zeichnungen_repository}.py`, `backend/app/main.py`,
  `backend/tests/test_zugriffsschutz.py`,
  `frontend/src/zeichnungen/{api.ts,ZeichnungenAnsicht.tsx,
  WhiteboardPopup.tsx,ZeichnungEinstellungenPopup.tsx,whiteboard.css}`,
  `frontend/src/App.tsx`, `frontend/src/players/SpielerAnsicht.tsx`,
  `frontend/src/theme/tokens.css` (`--bereich-whiteboard`).
- **Verifiziert:** `pytest tests/test_zeichnungen_logic.py` grün (6/6).
  `pytest tests/test_zeichnungen_repository.py` einzeln je Test grün (8/8;
  im Verbund mit allen 8 gemeinsam vereinzelt Stolperstein-8-Flakiness,
  siehe unten — kein Logikfehler). `pytest tests/test_zugriffsschutz.py`
  keine neuen Fehlschläge gegenüber vorher. `npx tsc -b` und `npm run build`
  (vite build) sauber. **Live auf bebop deployed** (`7aa47f1`, 25.10.2026,
  Backend+Frontend neu gebaut, Health-Check grün, Code im Image verifiziert
  via `grep`). **Nicht im Browser angeklickt** — bitte am Spieltisch: Whiteboard anlegen, Zeichenfreigabe
  für Spieler umschalten, mit zwei Tabs (SL + Spieler) gleichzeitig
  zeichnen und prüfen, dass Striche in Echtzeit beim jeweils anderen
  ankommen.
- **Bekannter Stolperstein (Windows + Neo4j-Treiber, nicht neu):** mehrere
  `asyncio.run()`-Testfälle mit echtem Neo4j-Zugriff **im selben Lauf**
  können auf Windows mit `AttributeError: 'NoneType' object has no
  attribute 'send'` im ProactorEventLoop fehlschlagen (Treiber schließt
  einen Socket, den der Event-Loop schon abgebaut hat). Isoliert laufen sie
  immer grün. Betraf vorher schon `test_flora_fauna.py` & Co., jetzt auch
  `test_zeichnungen_repository.py`. Kein Bug im eigenen Code, siehe ggf.
  `pnptool-development`-Skill für Details.

**Zuletzt gebaut (24.10.2026 — Vorlage kopieren statt weggeben):**
- **Was:** Im Besitz-Reiter einer Vorlage steht neben „Übergeben“ jetzt „Kopie erstellen“. Übergeben nimmt die Vorlage (weiterhin, besonders weil neue Vorlagen standardmäßig einzigartig sind). Kopie legt dem gewählten Charakter ein eigenes Stück an, die Vorlage bleibt. `POST .../gegenstaende/{id}/zuweisen` nimmt dafür `kopie: true`.
- **Verifiziert:** `pytest tests/test_vorlage_kopie.py` 4/4, `npx tsc -b` sauber. **Nie im Browser angeklickt.**

**Zuletzt gebaut (24.10.2026 — Rassen-Gratis-Kauf: alle Typen):**
- **Was:** Im Rassen-Menü hat „Erster Kauf dieses Typs im Shop ist gratis“ die Option „alle Typen“. Der Sentinel trifft jeden Gegenstand, verbraucht `rassenFeatureGenutzt` aber nach dem ersten Stück — nicht einen Gratis-Kauf je Typ. Anzeige in der Erstellung sagt dann „1. Kauf gratis“, nicht „1. alle Typen gratis“. Der Tutorial-Shop zeigt den ersten passenden Kauf als gratis und sperrt den Knopf nicht mehr am Listenpreis. Die gewählte Rasse wird dafür schon beim Wählen auf den Entwurf geschrieben — sonst kennt der Kauf sie erst nach „Charakter anlegen“.
- **Verifiziert:** `pytest tests/test_gratis_erster_kauf.py` 5/5, `pytest tests/test_bogen.py` mit dabei grün. `tsc -b` und `npm run build` sauber. **Nie im Browser angeklickt.**

**Zuletzt gebaut (24.10.2026 — Attribut-Klick fragt nach der Fähigkeit):**
- **Was:** Antippen eines Attributs auf dem Blatt fragte nach einem zweiten
  Attribut. Jetzt fragt es „Mit welcher Fähigkeit?“ — dieselben drei
  Zehnerblöcke wie auf dem Blatt, plus Zusatz- und Ausrüstungsfertigkeiten.
  Fähigkeit antippen fragt weiter nach dem Attribut. Eine KI sieht dabei
  Matrix statt Körperlich. Ausrüstungsbonus zählt auf der Partnerseite mit.
- **Verifiziert:** `npx tsc -b` ohne Fehler in `Probe.tsx` /
  `Charakterblatt.tsx` / `Kampfkarte.tsx`. **Nie im Browser angeklickt.**

**Zuletzt gebaut (24.10.2026 — Rassenauswahl: Bild auf der Karte, Steckbrief mit Extras):**
- **Was:** In der Charaktererstellung zeigt die Rassenkarte das Bild. Das `?` öffnet den Steckbrief: Bild groß, Text darunter, plus die Extras (Freebees, Gratis-Gegenstand, Zusatzfertigkeit, Fertigkeitsbonus, erster Gratis-Kauf, Hinweis). Namen kommen aus `/erstellung/regeln`, nicht als UUID.
- **Verifiziert:** `pytest tests/test_tutorial_shop_rassen_features.py::test_regelwerk_reicht_fertigkeitsbonus_und_anzeigenamen` 1/1. `tsc -b` meldet nur ungenutzte Symbole in `Probe.tsx` (parallele, uncommittete Änderung, nicht dieser Umbau). **Nie im Browser angeklickt.**

**Zuletzt gebaut (23.10.2026 — Kampfkarte: Ausrüstung im Pool, Waffen-Skill):**
- **Was:** Würfelpools in der Kampfkarte zählen Ausrüstungsboni (z.B. +2
  Schusswaffen vom Augment) mit, wie das Blatt es schon tat. An der Waffe
  steht nur noch „Schaden N + Nettoerfolge“, nicht mehr Körperkraft.
  Neues Feld `kampfFertigkeit` (Schusswaffen/Nahkampf/Handgemenge, leer =
  nicht geraten) an Waffen und an Chrom mit „zählt als Waffe“. Ist es
  gesetzt, steht der passende Pool an der Waffe. Fernkampf ist das Label
  für Schusswaffen.
- **Verifiziert:** `pytest tests/test_waffenbonus.py`, `npx tsc -b`.
  **Nie im Browser angeklickt.** Bestehende Waffen haben das Feld leer,
  bis man im Umbauen auf Fernkampf/Nahkampf/Handgemenge tippt.

**Zuletzt gebaut (23.10.2026 — Spieler können das Burgermenü anpassen):**
- **Was:** Unten im Spieler-Burger derselbe ☰ wie bei der SL. Ausblenden und
  Reihenfolge, PC und Tablet getrennt. Handy scrollt die volle Liste.
  Liegt am Zugang (`Spieler.menueLayouts`), nicht am Charakter.
- **Verifiziert:** `pytest tests/test_spieler_menue.py` 3/3, `npx tsc -b`.
  **Nie im Browser angeklickt.**

**Zuletzt gebaut (23.10.2026 — Rechtsklick im Beziehungsgraphen öffnet Objekt oder Kante):**
- **Was:** Im SL-Bereich Beziehungen öffnet Rechtsklick auf einen Knoten dasselbe
  Detailfenster wie die Liste (PC, NPC, Ort, Event, Fraktion, story-relevanter
  Gegenstand). Rechtsklick auf eine Kante öffnet `VerbindungBearbeiten`.
  Linksklick bleibt die Nachbarschaftsansicht. Das Browser-Menü kommt nicht.
- **Nicht beim Tippen:** der Graph legt sich erst neu, wenn das Fenster zu ist.
  Sonst springt das Layout hinter dem offenen Popup.
- **Verifiziert:** `npx tsc -b` im Frontend. **Nie im Browser angeklickt.**

**Zuletzt gebaut (23.10.2026 — KI-Charakter wählt Ambition und Verlangen nur aus Vorlagen):**
- **Was:** ✨-Charakter (und jeder Pfad über `_idee_anlegen`, also auch Mentor)
  durfte Ambition und Verlangen frei erfinden. Jetzt sind beide Felder ein
  Enum der Archetyp-Namen aus `backend/data/vorlagen.local.json`. Was kein
  exakter Name ist, landet leer — nicht umformuliert. Ziel bleibt Freitext.
  Spieler-Erstellung bleibt Freitext plus Vorschläge.
- **Nicht in den Prompt:** die Erklärungstexte der Vorlagen. Nur die Namen.
- **Verifiziert:** `pytest tests/test_archetyp_vorlagen.py tests/test_ki_idee_typen.py`
  21/21. **Nie im Browser angeklickt.**

**Zuletzt gebaut (23.10.2026 — Steckbrief vor der Übernahme eines vorgefertigten Charakters):**
- **Was:** Die Auswahlkarte sprang direkt in „Charakter fix wählen“ und zeigte
  danach nur den Namen. Jetzt erst ein schlanker Steckbrief (Bild, Spaltenbalance
  Attribute/Fähigkeiten, Konzept, Ambition, Verlangen, Ziel), dann die Bestätigung
  „Charakter dauerhaft übernehmen“.
- **Backend:** `GET /api/spieler/vorgefertigte` liefert zusätzlich Ambition,
  Verlangen, Ziel und die drei Spaltensummen (`players/auswahl_steckbrief.py`).
  `description` bleibt draussen.
- **Verifiziert:** `pytest tests/test_auswahl_steckbrief.py` 6/6, Cypher-`EXPLAIN`
  gegen lokales Neo4j ok, `npm run build` sauber. **Nie im Browser angeklickt.**

**Zuletzt gebaut (13.10.2026 — KI-Charaktererstellung zweistufig, KI kann Regeln nicht mehr verletzen):**
- **Was:** Mark meldete: die KI-Charaktererstellung (Ideenschmiede ✨-Charakter
  + Massenidee, beide über `ki/routes.py::_idee_anlegen`) endete öfter in
  einem 422 „KI hat sich nicht an die Regeln gehalten" — Beispiel aus dem
  Bugreport: `schwerpunkte` und die Summe der eigenen `attributPunkte`
  widersprachen sich im selben JSON, dazu erfundene Namen wie
  „Pilz-Manipulation“ (Fertigkeit) und „Ausstattung“ statt „Ausrüstung“
  (Hintergrund). Ursache: die KI musste in einem Rutsch sämtliche Zahlen
  selbst korrekt ausrechnen (Kontingente, Paketverteilung, Freebee-Budget)
  — reine Arithmetik über ein ganzes JSON hinweg, die Sprachmodelle
  zuverlässig falsch machen. Marks Wunsch: die KI soll „keine Wahl mehr
  haben, sich nicht daran zu halten“, sondern den korrekten Prozess
  durchspielen müssen. Umbau: die KI liefert jetzt nur noch Namen und
  Prioritäten in zwei kleinen Schritten (Stufe 1: Konzept/Rasse/Weg/Paket +
  Attribut-Prioritäten; Stufe 2: Fertigkeiten/Hintergründe/Freebee-Wünsche),
  nie eine Summe oder Endzahl. Der Server baut daraus deterministisch die
  tatsächliche Erstellung zusammen (`erstellung.py::schwerpunkte_aus_rangfolge`,
  `attributpunkte_aus_rangfolge`, `fertigkeitpunkte_aus_rangfolge`,
  `hintergrundpunkte_aus_rangfolge`, `freebees_aus_wunsch`) — das Ergebnis
  besteht `pruefe()` dadurch IMMER, unabhängig davon, wie unvollständig,
  widersprüchlich oder erfunden die KI-Eingabe ist (unbekannte Namen werden
  stillschweigend übersprungen, Freebee-Wünsche über Budget automatisch
  gekürzt, kein Nachbesser-Versuch/422 mehr nötig). `rasse` ist jetzt außerdem
  ein echtes Enum aus den Kampagnen-Rassen (vorher freier Text). Nebenbei
  behoben: die KI-Erstellung berücksichtigte die Kampagnen-Einstellungen
  `mentorAktiv`/`kontakteAktiv`/`schuldenAktiv` bisher gar nicht (einziger
  Erstellungsweg ohne dieses Gate) — jetzt wie beim Spieler-Formular.
- **Gefunden, nicht behoben:** `erstellung.py::freebee_kosten()` berechnet für
  einen Freebee-Punkt auf einen Hintergrund (über `freebeePunkte`, nicht den
  normalen Hintergrund-Pool) Kosten 0 statt 1 (`kategorie_von.get(name)` ist
  `None` für Hintergründe, der Fallback-Key `""` existiert nicht in
  `FREEBEE_KOSTEN_JE_KATEGORIE`) — ein Schlupfloch für unbegrenzte gratis
  Hintergrundpunkte, auch beim normalen Spieler-Formular. Die neue
  `freebees_aus_wunsch()` rechnet das für den KI-Pfad richtig (Kosten 1), das
  Schlupfloch selbst ist aber noch offen. Separates Ticket, nicht Teil dieses
  Umbaus.
- **Dateien:** `backend/app/traits/erstellung.py` (neue reine Funktionen
  `schwerpunkte_aus_rangfolge`, `attributpunkte_aus_rangfolge`,
  `fertigkeitpunkte_aus_rangfolge`, `hintergrundpunkte_aus_rangfolge`,
  `freebees_aus_wunsch`, `ki_konzept_text`, Konstante `ATTRIBUT_NAMEN_ALLE`),
  `backend/app/ki/routes.py` (charakter-Zweig von `_idee_anlegen` komplett
  auf zwei Stufen umgebaut, neue Schemas `_charakter_konzept_schema`/
  `_charakter_fertigkeiten_schema`, alte `_CHARAKTER_SCHEMA`/`_CHARAKTER_SYSTEM`
  entfernt). `erstellung.py::aus_ki_antwort`/`auswahl_aus_ki`/
  `ki_erstellungsregeln_text` (alter Einzelschritt-Pfad) bleiben unverändert
  im Code (nicht mehr aufgerufen, aber weiter getestet) — falls der neue Weg
  sich am Spieltisch nicht bewährt, ist der Rückweg kurz.
- **Verifiziert:** 22 neue Tests (`test_ki_stufenweise_erstellung.py` — jede
  neue Funktion einzeln plus ein Ende-zu-Ende-Test, der für alle 5 Rassen
  und mit absichtlich halluzinierten Namen prüft, dass `pruefe()` IMMER
  besteht), 3 Charakter-Tests in `test_ki_idee_typen.py` auf den neuen
  zweistufigen Ablauf umgeschrieben (der alte „Nachbesser-Versuch“-Test
  ist obsolet, da es den Pfad nicht mehr gibt). Zusätzlich ein echter
  End-to-End-Smoke-Test gegen laufende Neo4j (KI gemockt, Rest echt): Troll-
  Magierin mit absichtlich halluziniertem Freebee-Ziel angelegt, Hexkraft-
  Sockel/Kapital/Schulden/Hintergründe korrekt, erfundener Name sauber
  ignoriert, keine Exception. Komplette Backend-Suite sonst unverändert bei
  denselben vorbestehenden Fehlschlägen (Achievements/Flora&Fauna/Lexikon/
  Shop/Tutorial-Shop-Rassen/Zugriffsschutz — per `git stash` vor dem Umbau
  gegengeprüft, dieselbe Windows/Python-3.14-Neo4j-Async-Flakiness wie in
  anderen `test_*`-Dateien, nicht von diesem Change verursacht). **Nie im
  Browser angeklickt** — die Ideenschmiede-UI (✨-Knopf, Popup) ändert sich
  nicht, nur was im Hintergrund passiert. Bitte am Spieltisch einmal „✨
  Charakter“ mit einem ausführlichen Wunsch (am besten einem Magier/
  NeuroWeaver, damit auch der Sockel-Bonus getestet wird) anlegen und
  prüfen, dass kein Fehler-Popup mehr erscheint und der Charakterbogen
  plausibel aussieht (Rasse/Attribute/Fertigkeiten/Hintergründe/Ausrüstung).
- **Nicht dabei:** kein echter Gemini/Mistral-Call getestet (nur gemockt) —
  die KI bekommt jetzt deutlich engere, enum-beschränkte Schemas statt
  Freitext-Zahlen, das Verhalten eines echten Providers dagegen kann
  abweichen (z.B. wie gut die Prioritäts-Reihenfolgen thematisch zum Konzept
  passen). Zwei KI-Aufrufe statt vorher ein bis zwei — etwas mehr Kosten pro
  Charakter, dafür strukturell kein Fehlschlag mehr möglich.

**Zuletzt gebaut (11.10.2026 — KI-Charakter geht im Tutorial-Shop einkaufen, Mentor/Kontakte-Pipeline):**
- **Was:** Marks Wunsch: die KI-Charaktererstellung (Ideenschmiede ✨-Charakter
  + Massenidee, beide über `ki/routes.py::_idee_anlegen`) lässt das Freebee-
  Kapital nicht mehr ungenutzt liegen, sondern kauft sinnvoll aus dem
  bestehenden Tutorial-Shop-Sortiment (nie Neues erfinden, KI entscheidet
  selbst wieviel vom Budget sinnvoll ist — kein Zwang, alles auszugeben).
  Dazu die bisher fehlende Mentor/Kontakte-Pipeline (analog Kredithai):
  Mentor-Hintergrundpunkte erzeugen sofort einen vollen, KI-ausgearbeiteten
  NPC inkl. Einkauf (bestehenden `istMentor`-NPC wiederverwenden, sonst neu).
  Kontakte-Hintergrundpunkte legen dagegen nur N leere Platzhalter
  (`istBlankoKontakt`) in der Kontaktliste an — der Spieler tippt sie später
  im Spiel selbst an und beschreibt per Freitext, wen er braucht, statt alle
  Kontakte schon bei der Erstellung festzulegen (Marks Entscheidung). Beide
  Pipelines sind idempotent bei erneuter SL-Korrektur-Einreichung (legen nur
  Fehlendes nach, löschen nie).
- **Dateien:** `backend/app/haendler/ki_einkauf.py` (neu), `backend/app/
  hintergruende/{mentor.py (neu), spawn.py, repository.py}`, `backend/app/
  ki/routes.py` (Einkauf-Hook im charakter-Zweig), `backend/app/traits/
  routes.py` (Hook für Mentor/Kontakte-Rating nach Erstellung), `backend/app/
  kontakte/{routes.py, schemas.py, repository.py, security.py}` (neue Route
  `POST .../generieren`), `backend/app/entities/{schemas.py, repository.py}`
  (Felder `istMentor`, `istBlankoKontakt`), `frontend/src/kontakte/
  {KontakteAnsicht.tsx, api.ts, kontakte.css}` (Blanko-Kontakt-Kachel +
  Prompt-Popup).
- **Verifiziert:** neuer Test `test_ki_einkauf_mentor_kontakte.py` (Auswahl-
  Logik, No-Op-Pfade, Idempotenz — einzeln grün, in Kombination mit der
  Gesamtsuite gelegentlich die vorbestehende Neo4j/asyncio-Flakiness dieses
  Projekts unter Windows, siehe andere `test_*`-Dateien mit demselben
  `AttributeError`). Komplette Backend-Suite sonst unverändert grün,
  `test_zugriffsschutz.py` unverändert bei denselben 2 vorbestehenden
  Lücken (nicht von mir verursacht, vor dem Change per `git stash`
  gegengeprüft). `tsc -b` sauber. **Nie im Browser angeklickt, kein echter
  KI-Call getestet** — Mistral/Gemini brauchen eine laufende Kampagne mit
  API-Key.
- **Nicht dabei:** Rassen-Gratis-Erstkauf-Feature (`gratisErsterKaufTyp`)
  gilt beim KI-Einkauf nicht, nur beim echten Spieler-Kauf. Kein Digital-
  Bestellung-Pfad beim KI-Einkauf (Ware landet immer sofort im Inventar).

**Zuletzt gebaut (12.10.2026 — Mechanik-Hintergründe im SL-Baukasten sichtbar + abschaltbar):**
- **Was:** Mark schaute sich die Hintergründe-Verwaltung an und merkte an,
  dass Mentor/Kontakte/Schulden dort unsichtbar sind, weil sie Mechanik statt
  Katalogzeile sind — Wunsch: oben im Menü anzeigen, damit man weiß dass es
  sie gibt, mit Checkbox zum An-/Abschalten je Kampagne. Neue campaign-weite
  Einstellungen `mentorAktiv`/`kontakteAktiv`/`schuldenAktiv` (Default an,
  gleiches Muster wie `messengerAktiv` & Co.). `erstellung.py::regelwerk()`
  filtert deaktivierte Namen aus dem Hintergrund-Pool der Charaktererstellung
  und reicht `freebees.kreditErlaubt` durch (Schulden hängt am Kredit-Freebee,
  nicht am Pool); `erstellung.py::pruefe()` lehnt eine Einreichung serverseitig
  ab, die trotzdem Punkte auf einen deaktivierten Mechanik-Hintergrund legt
  oder den Kredit-Freebee bei abgeschalteten Schulden nutzt — Schutz gegen
  eine veraltete/manipulierte Anfrage, nicht nur Oberflächen-Kosmetik.
- **Dateien:** `backend/app/campaigns/repository.py` (3 neue
  `EINSTELLUNGEN_DEFAULTS`), `backend/app/hintergruende/seed.py` (neu:
  `SYSTEM_HINTERGRUENDE`-Metadaten), `backend/app/hintergruende/routes.py`
  (neu: `GET/PATCH .../hintergruende/system`), `backend/app/traits/
  {erstellung.py, routes.py}` (Einstellungen-Gates in `regelwerk()`/`pruefe()`),
  `frontend/src/hintergruende/{api.ts, HintergruendeVerwaltung.tsx,
  hintergruende.css (neu)}` (Checkbox-Block „Mechanik-Hintergründe“),
  `frontend/src/traits/{bogenApi.ts, Charaktererstellung.tsx}`
  (Kredit-Regler blendet sich aus, wenn `kreditErlaubt` falsch ist).
- **Verifiziert:** 7 neue Backend-Tests grün (Gates in `pruefe()`/`regelwerk()`,
  SYSTEM_HINTERGRUENDE-Konsistenz), komplette Suite sonst unverändert bei
  denselben 21 vorbestehenden Fehlschlägen (Achievements/Flora&Fauna/Shop/
  Zugriffsschutz, fehlende lokale Neo4j-Verbindung — nicht von mir
  verursacht). `tsc -b` sauber. **Nie im Browser angeklickt** — siehe „Offen“
  oben für die konkreten Klickschritte.

**Zuletzt gebaut (11.10.2026 — Tutorial-Shop-Auswahl zurück in die Kampagnen-Einstellungen):**
- **Was:** Mark meldete: Tutorial-Shop-Auswahl steckte als eigener
  Burgermenü-Punkt statt in den Kampagnenoptionen ("wie ausgemacht"), dort
  schien nichts auswählbar. Ursache 1 (echter Bug): Commit 5614883
  (10.10.2026) hat "Kampagnenmenü" als Burgermenü-Punkt missverstanden statt
  als Kampagnen-Einstellungen (⚙-Popup). Jetzt behoben: `TutorialShopVerwaltung`
  sitzt in `EinstellungenFenster.tsx`, Sektion „Tutorial-Shop“, kein eigener
  Bereich mehr. Ursache 2 (kein Bug): die Auswahlliste war leer, weil in
  Marks laufender Kampagne (`3f2b8734-...`) aktuell **kein einziger Ort**
  `istShop=true` hat — die Leer-Meldung "Noch kein Laden..." ist korrektes
  Verhalten, nicht die gemeldete Fehlfunktion. Erst einen Ort unter „Orte“
  zum Laden machen, dann erscheint er hier wählbar.
- **Dateien:** `App.tsx` (Bereich+Render+Import entfernt),
  `campaigns/EinstellungenFenster.tsx` (Sektion ergänzt),
  `haendler/OrtLadenFenster.tsx` + `TutorialShopVerwaltung.tsx` + `docs/api/haendler.md` (Hinweistexte korrigiert).
- **Verifiziert:** echter Browser-Klicktest gegen lokalen Dev-Server
  (Backend befristet gestartet, danach wieder beendet) + echte Neo4j-Daten —
  Burgermenü zeigt den Punkt nicht mehr, Einstellungen-Popup zeigt die neue
  Sektion korrekt inkl. Leer-Zustand. `tsc -b` sauber. Auswahl-Klick selbst
  (Zeile anklicken → Haken setzt sich) nicht gegen einen echten Laden
  getestet, um nicht in Marks laufender Kampagne einen Test-Ort anzulegen —
  Code ist unverändert zum bereits bestehenden `waehlen()`-Handler.

**Zuletzt gebaut (11.10.2026 — Shop-Sortiment: Ware-Auswahl mit Bild/Seltenheit/Steckbrief):**
- **Was:** Mark: das Vorlagen-Dropdown im Sortiment-Editor zeigte außer dem
  Namen nichts — keine Seltenheit, kein Steckbrief, Auswahl "fürs Sortiment"
  praktisch blind. Neues `VorlagenAuswahlPopup.tsx`: durchsuchbares Kachel-
  raster, wiederverwendet `.shop-ware`/`data-seltenheit` (derselbe
  Seltenheitsrahmen wie im Spieler-Shop) plus Typ-Symbol und
  `steckbriefKurz()` (dieselbe Kurzfassung wie auf der normalen
  Gegenstands-Kachel) direkt auf der Kachel. Ersetzt das `<select>` in
  `HaendlerBearbeiten.tsx` durch einen Knopf, der das Popup öffnet.
- **Dateien:** `haendler/VorlagenAuswahlPopup.tsx` (neu),
  `haendler/HaendlerBearbeiten.tsx`, `haendler/shop.css` (`.shop-ware-typ`/
  `.shop-ware-steckbrief`).
- **Verifiziert:** echter Browser-Klicktest live auf bebop (Tutorial-Shop,
  68 echte Vorlagen) — Suche filtert, alle Kacheln zeigen Typ+Steckbrief+
  Seltenheit korrekt (per DOM-Abfrage gegengeprüft, nicht nur Screenshot),
  Klick wählt aus und schließt das Popup, Preis-Feld + Hinzufügen-Knopf
  bleiben unverändert. Testauswahl am Ende bewusst NICHT abgeschickt, um
  Marks echtes Sortiment nicht zu verändern. `tsc -b` sauber.

**Zuletzt gebaut (11.10.2026 — Shop-Sortiment: Mehrfachauswahl statt Ein-Klick-Schließen):**
- **Was:** Mark direkt im Anschluss an die Ware-Auswahl: "ich klicke auf eine
  Sache und das Fenster geht wieder zu" — jeder Klick wählte genau EIN
  Gegenstand und schloss sofort, beim Sortiment-Aufbau mit vielen Gegenständen
  mühsam. `VorlagenAuswahlPopup` toggelt jetzt die Auswahl pro Klick (Neon-
  Outline + Haken-Marke, Popup bleibt offen, Auswahl übersteht auch
  Such-Wechsel dazwischen), ein optionaler gemeinsamer Preis gilt für den
  ganzen Schwung, "N Waren hinzufügen" schickt am Ende alles auf einmal ab.
- **Dateien:** `haendler/VorlagenAuswahlPopup.tsx` (Prop `onWaehlen` →
  `onHinzufuegen(ids[], preis?)`), `haendler/HaendlerBearbeiten.tsx`
  (`neueWareId`/`neuerPreis`-States raus, ein `vorlagenHinzufuegen`-Loop
  rein), `haendler/shop.css` (`[data-gewaehlt]`-Outline + Haken-Marke, bewusst
  `outline` statt `border`/`box-shadow`, damit es den Seltenheitsrahmen nicht
  überschreibt).
- **Verifiziert:** echter Browser-Klicktest live auf bebop gegen den
  Tutorial-Shop — zwei Gegenstände über zwei verschiedene Suchen hinweg
  ausgewählt (Auswahl blieb beim Suche-Wechsel erhalten), Knopf zählte
  korrekt auf "2 Waren hinzufügen" hoch, ein Abschicken hat beide wirklich
  ins Sortiment gelegt (API-Aufrufe real durchgelaufen) — danach bewusst
  wieder entfernt, um Marks echtes Sortiment nicht zu verändern. `tsc -b`
  sauber.

**Zuletzt gebaut (11.10.2026 — Tutorial-Shop-Sektion überlagerte sich im Einstellungen-Popup):**
- **Was:** Mark meldete nach dem obigen Fix: Tutorial-Shop-Sektion ist jetzt
  in den Einstellungen, aber überlagert sich mit der folgenden KI-Sektion
  (Screenshot zeigte Tabellenzeilen und KI-Dropdown übereinander). "Fix
  einprogrammiert" (keine echte Auswahl möglich) war dabei KEIN Bug — in der
  DB stand korrekt nur ein Ort als Laden, der bereits `istTutorialShop=true`
  hatte (Marks eigener Klick hatte funktioniert, nur gab's nichts zum
  Vergleichen).
- **Root Cause (echter Bug, per CDP live auf bebop verifiziert):** `.zf-seite`
  (gemeinsame Klasse mit `ZusatzfertigkeitenVerwaltung`/
  `HintergruendeVerwaltung`) setzt `min-height: 0` — nötig, wenn sie als
  GANZE Bereichsseite den vollen verfügbaren Platz ausfüllt und selbst
  schrumpfen/scrollen muss. Eingebettet zwischen vielen Settings-Abschnitten
  im `.fn-inhalt`-Flex-Stack sorgt genau dieses `min-height:0` dafür, dass
  der Flexbox-Shrink-Algorithmus die GANZE Sektion auf `offsetHeight: 0`
  zusammendrückt, sobald der Dialog nicht genug Platz hat — andere
  Geschwister (h4, Schalter) haben kein `min-height:0`, können also nicht
  schrumpfen, der ganze Druck landet auf `.zf-seite`. `overflow: visible`
  lässt den Inhalt (`scrollHeight` korrekt 171px) trotzdem sichtbar
  rendern — nur eben außerhalb seiner eigenen (kollabierten) Box, über dem
  nächsten Abschnitt liegend.
- **Fix:** `<TutorialShopVerwaltung>` in `EinstellungenFenster.tsx` in einen
  `<div style={{ flexShrink: 0 }}>`-Wrapper gepackt. Macht `.zf-seite` selbst
  zum Kind eines nicht-flexenden Divs, komplett raus aus der Shrink-Rechnung
  — ohne die geteilte `.zf-seite`-Klasse anzufassen (bleibt für ihren
  Vollbild-Einsatz unverändert).
- **Verifiziert:** Fix per `el.style.flexShrink='0'` LIVE im DOM auf
  `pnptool.aurielmc.cloud` getestet, bevor der Code geändert wurde
  (`offsetHeight` 0→171px). Danach Code gebaut, deployed, nochmal live
  gegen den echten Build bestätigt (`offsetHeight === scrollHeight === 171`,
  Screenshot sauber). Generelle Lektion: `min-height: 0` auf einer geteilten
  Komponenten-Klasse ist nicht automatisch sicher in jedem Einsatzkontext —
  bei neuer Einbettung in einen bestehenden Flex-Stack mit vielen
  Geschwistern immer `offsetHeight` der Sektion gegenprüfen, nicht nur
  `tsc -b`.

**Zuletzt gebaut (10.10.2026 — Rüstungs-Steckbrief: Reduktion + Kästchen):**
- **Was:** „Rüstungsbonus“ ist aus Steckbrief und Umbauen raus. Stattdessen
  zwei Zeilen: Reduktion und Kästchen.
- **Dateien:** CharacterSheetPanel, steckbrief.ts, GegenstandKachel.
- **Verifiziert:** `tsc -b`. **Im Browser eine Rüstung öffnen.**

**Zuletzt gebaut (10.10.2026 — Waffen-Schadensart default Tödlich):**
- **Was:** Waffen ohne gesetzte Art gelten als Tödlich. Schlag und Schwerheilbar
  setzt man extra. Dropdown ohne „offen“.
- **Dateien:** `waffenbonus.py`, `_create_data`, Repository-Lesen,
  CharacterSheetPanel, Steckbrief.
- **Verifiziert:** `test_waffenbonus.py`, `test_gegenstand_felder.py`. **Im
  Browser eine Pistole öffnen — Schadensart Tödlich.**

**Zuletzt gebaut (10.10.2026 — Waffenschaden einheitlich, Skala bis 12):**
- **Was:** Label „Schadensbonus“ ist überall „Schaden“. Steckbrief zeigt den
  Wert nur noch einmal. Maximum 12 (1–7 Handwaffe, 8–12 Schiffswaffe).
  KI-Schema-Feld heißt `schaden` (alter Schlüssel `schadensbonus` wird noch
  gelesen). Rüstungsbonus bleibt bei 7.
- **Dateien:** `items/waffenbonus.py`, CharacterSheetPanel, Begleiter,
  KI-Prompts, `docs/reference/Neotopia_Gegenstaende.md`.
- **Verifiziert:** `test_waffenbonus.py` + KI-Waffen-Tests. **Im Browser eine
  Waffe auf 12 stellen und den Steckbrief gegenlesen.**

**Zuletzt gebaut (10.10.2026 — KI-Waffen bekommen einen Schaden):**
- **Was:** Beratung/✨ und Shop-KI haben Waffen ohne `kraft`/`schaden` angelegt.
  Kachel und Kampfkarte zeigten dadurch 0. Schema verlangt jetzt `schaden`
  (1–12, Regelwerk, kein Würfelausdruck); beim Anlegen landen Wert, `schaden`
  und `istWaffe` auf der Waffe. Fehlende Angabe wird 1, nicht 0.
- **Dateien:** `items/waffenbonus.py`, `ki/routes.py`, `haendler/ki_vorschlag.py`,
  Import-Skript setzt `kraft=schaden`.
- **Verifiziert:** drei Tests in `test_ki_idee_typen.py`. Die sechs Live-Entwürfe
  sind direkt in Neo4j nachgezogen. **Im Browser die Kacheln gegenlesen.**

**Zuletzt gebaut (10.10.2026 — Schulden/Kredithai nach Kredit-Freebees):**
- **Was:** Kredit in der Erstellung erzeugt den Systemhintergrund Schulden.
  Bestehenden NPC mit `istKredithai` wiederverwenden, sonst Stub
  „Kredithai“ in der Ideenschmiede. Kanten `HAT_KREDITHAI`,
  `VERBINDUNG` typ Schuldet, `KENNT` mit zu. Rassen-Häkchen
  `kannKredithai`, NPC-Flag im Detail. KI-Füllung kommt mit der
  Kontakt-Pipeline — Erstellung wartet nicht auf LLM.
- **Dateien:** `backend/app/hintergruende/{kredithai,spawn,repository}.py`,
  `backend/app/traits/routes.py`, `frontend/src/rassen/RassenUebersicht.tsx`,
  `frontend/src/entities/NPCDetail.tsx`
- **Verifiziert:** `tests/test_kredithai.py`. Nicht im Browser geklickt.
- **Nicht dabei:** Mentor/Kontakte-Pipeline, Blatt-Button, Achievement-IDs.

**Zuletzt gebaut (10.10.2026 — Charakter-Bildergalerie):**
- **Was:** PC- und NPC-Detail zeigen dieselbe Galerie wie Orte und Fraktionen
  (mehrere Bilder, Primärbild = Anzeigebild auf der Kachel und im
  Spielerportrait). Ein weiteres Bild klaut das Anzeigebild nicht mehr.
  Spieler-Upload ersetzt nur das Primärbild, Extra-Bilder bleiben.
- **Dateien:** `frontend/src/entities/PCDetail.tsx`, `NPCDetail.tsx`,
  `BildGalerie.tsx`, `EntityManager.tsx`, `backend/app/entities/repository.py`,
  `backend/app/players/routes.py`, `backend/tests/test_charakter_galerie.py`
- **Verifiziert:** `tsc -b` und der Galerie-Test. Nicht im Browser geklickt.
- **Nicht dabei:** Gegenstände haben weiter nur ein Bild. Das eigene
  Portrait-Menü des Spielers zeigt weiter nur das Primärbild.

**Zuletzt gebaut (10.10.2026 — KI-Charakter folgt der Spieler-Erstellung):**
- **Was:** ✨-Charakter in der Ideenschmiede schreibt keine Roh-Ratings mehr.
  Dieselbe Prüfung wie ein Spieler: Rasse, Weg, Attribut-Zusatzpunkte nach
  Kontingent (höchstens 3, StartMax 4+Mod), genau ein Fertigkeitspaket,
  Hintergründe bis 5, Freebees inkl. Kredit/Eigenkapital innerhalb des
  Budgets — Geld und ein paar Details, nicht jedes Attribut auf 6.
  Regelwidrig einmal nachgebessert, sonst 422, kein Entwurf.
- **Dateien:** `backend/app/traits/erstellung.py`, `backend/app/ki/routes.py`,
  `backend/tests/test_ki_charakter_erstellung.py`, `backend/tests/test_ki_idee_typen.py`
- **Verifiziert:** die beiden Testdateien grün. Lokales uvicorn auf 8001
  lief noch ohne den Check (Start vor dem Commit, kein `--reload`) und
  wurde neu gestartet. Nicht im Browser geklickt.

**Zuletzt gebaut (10.10.2026 — Achievements: Backend + Frontend):**
- **Was:** Komplettes Feature aus dem Konzept (`docs/wiki/entities/
  achievements.md`) gebaut. 14 AUTO-Trigger (u. a. ERSTER_KILL, MOERDER,
  MEISTE_SCHADEN_GENOMMEN/VERTEILT, CHARAKTER_ERSTELLT, GEHEIMNISTRAEGER,
  parametrisierbares ERSTER_BESITZ_ZIEL/ERSTE_BESCHREIBUNG_ZIEL,
  ERSTER_CRITTER, ERSTE_DROHNE, ENDBOSS_BESIEGT, ERSTE_SITZUNG_UEBERLEBT),
  live aus dem Ereignisprotokoll berechnet, kein persistenter
  Vorschlags-Knoten. Mechanische Belohnung (EP oder Hintergrund, fest am
  Achievement hinterlegt) — einziger Weg, wie ein Hintergrund nach der
  Charaktererstellung noch steigt. `einzigartig`-Häkchen trennt
  campaign-weit einmalige Titel von pro-Person wiederholbaren, bei
  Rekord-Triggern wandert der Titel automatisch (alte Verleihung wird
  abgelöst, bleibt aber als Historie stehen). Spontane manuelle Vergabe
  mit optionalem ✨-KI-Text.
- **Dateien:** `backend/app/achievements/` (`schemas.py`, `repository.py`,
  `trigger.py`, `belohnung.py`, `routes.py`), Migration
  `012_achievements.cypher` (`Person.istEndboss`-Backfill),
  `entities/schemas.py`/`repository.py` (neues `istEndboss`-Feld).
  Frontend: `frontend/src/achievements/` — `AchievementVerwaltung.tsx`
  (SL: Katalog, Baukasten, Auto-Vorschläge, manuelle Vergabe),
  `MeineAchievements.tsx` (Spieler: Scroll-Popup, neuestes zuerst), beide
  über 🏆-Symbol in der Werkzeugleiste (`App.tsx`/`SpielerAnsicht.tsx`).
- **Verifiziert:** `backend/tests/test_achievements.py` (8 Tests, einzeln
  alle grün — derselbe vorbestehende Windows-Proactor-Loop-Flake wie bei
  `test_flora_fauna.py` trifft auch hier jeden zweiten Test im Verbund,
  Stolperstein 8/13), volle Backend-Suite sonst nur die vorbestehenden
  13 Fehlschläge, `tsc -b --force` sauber, Backend startet fehlerfrei gegen
  Neo4j (alle Routen im OpenAPI). **Nie im Browser angeklickt** — siehe
  „Offen" oben, Mark testet bewusst zuerst auf Andromeda.

**Zuletzt gebaut (10.10.2026 — Ideenschmiede: Entwürfe laden wieder):**
- **Was:** Live „Fehler beim Laden der Entwürfe“. Die Meldung kommt aus dem
  Catch-all in `IdeenschmiedeAnsicht`, nicht von `/entwuerfe` (die Route
  schluckt Fehler und liefert `[]`). Die Schmiede lädt parallel
  `GET /personen` — der knallte mit `ResponseValidationError` (28×
  `int_type`/`bool_type`, `input: None`) für `kapitalBasis`,
  `tutorialAusgegeben`, `gratisGegenstandErhalten`, `rassenFeatureGenutzt`.
- **Ursache:** Tutorial-Shop/Rassen-Features (10.10.) stehen in
  `PERSON_FIELDS` und `PersonResponse` als Pflicht-int/bool, fehlten aber in
  `_BOGEN_DEFAULTS`. Neo4j liefert für Altbestand `null`; Pydantic-Default
  greift nur, wenn der Key fehlt, nicht bei explizitem `None` (Stolperstein 9
  / 6-Schichten-Check, Schicht DEFAULTS).
- **Fix:** die vier Felder in `_BOGEN_DEFAULTS` (0 / False). Regression in
  `test_bogenfeld_defaults.py`, plus Netz dass jedes `int`/`bool` in
  `PersonResponse` aus `PERSON_FIELDS` einen Default hat (`ist*`-Konvention
  deckt `kapitalBasis`/`gratisGegenstandErhalten` nicht ab).
- **Verifiziert:** die fünf Defaults-Tests grün. Volle Suite: dieselben
  vorbestehenden Fehlschläge (asyncio/Neo4j-Stolperstein, Zugriffsschutz).
  **In der Schmiede gegenprüfen** — hart neu laden, Entwürfe müssen wieder
  erscheinen; NPCs/PCs ohne die neuen Properties ebenfalls.

**Zuletzt gebaut (09.10.2026 — Charaktererstellung speichert den Person-Schritt als Entwurf):**
- **Was:** Mark hat auf Andromeda Quills Konzept („der Held“) getippt, später
  am Handy denselben Assistenten weitergepflegt — der Text war weg. Ursache:
  der Person-Schritt (Name/Konzept/Alter/Ambition/Verlangen/Ziel) lebte nur
  im React-State. Autosave gab es für Wiki/Beschreibung, nicht für die
  Erstellung. Nginx-/Neo4j-Logs haben keinen Body, der Text war nicht
  rekonstruierbar.
- **Fix:** `useAutosave` schreibt dieselben Felder per bestehendem
  `PATCH .../personen/{id}/steckbrief` auf den Entwurfsknoten (1200ms +
  Flush beim Verlassen). Beim Öffnen hydratisiert der Assistent aus
  `GET .../bogen`. `SteckbriefUpdate` nimmt jetzt auch `name` und `alter`
  (`None` = unangetastet). Leerer Name wird nicht geschrieben. Der Rest
  des Assistenten (Weg/Rasse/Punkte) bleibt lokal bis „Charakter anlegen“.
  Keine Statusanzeige (still, wie Wiki-Autosave).
- **Verifiziert:** `pytest tests/test_steckbrief.py` 2/2, `tsc -b` sauber.
  Zugriffsschutz-Suite: dieselben vorbestehenden Fehlschläge, Steckbrief-
  Ausnahme unverändert. **Am Handy/PC gegenprüfen** — Person-Schritt
  tippen, Tab schließen oder Gerät wechseln, Assistent neu öffnen.

**Zuletzt gebaut (09.10.2026 — Android-Tastatur bleibt über dem Text):**
- **Was:** Mark: Tastatur klappt zu beim Markieren/Caret-Setzen/Autokorrektur,
  Text verschwindet unregelmäßig darunter. Der parallele Chat (Rahmen um
  langen Editor-Text, `097541f`) war ein anderes Thema und ist fertig.
- **Ursache:** PWA fullscreen ändert oft nur den Visual Viewport. Fenster
  blieben `94svh` hoch (unter der Tastatur), `body { overflow: hidden }`
  verhinderte das Nachschieben, und `.ProseMirror { overflow-y: auto }` plus
  `.fn-inhalt` war ein doppelter Scroll-Container — Android nimmt Caret-Tipp
  als Scroll und blendet die IME aus. Messenger hat bei jedem
  `visualViewport.scroll` `scrollIntoView` gemacht, das stiehlt den Fokus.
- **Fix:** `tastatur.ts` setzt `--vv-h`/`--vv-oben`/`--tastatur` und holt
  die Caret-Stelle nur ins Bild, wenn sie wirklich verdeckt ist (nicht bei
  laufender Markierung). Fenster folgt dem Visual Viewport. Viewport-Meta
  `interactive-widget=resizes-content`. Mobil kein intern scrollendes
  contenteditable (Desktop-Rahmen bleibt). Toolbar/Zoom `pointerdown`
  preventDefault. Messenger nutzt dieselben CSS-Vars.
- **Verifiziert:** `tsc --noEmit` sauber. **Am Handy gegenprüfen** — siehe
  „Offen“ oben.

**Zuletzt gebaut (10.10.2026 — Lebenspunkte-Grundwert pro Critter):**
- **Was:** Mark fiel auf, dass Critter (wie PCs/NPCs) standardmäßig 6
  Lebenspunkte haben — für eine Ratte oder einen Rattenschwarm viel zu
  viel, die sollen z.B. nur 2 haben (1 Grundwert + 1 durch
  Widerstandsfähigkeit). Nachträglich in den Optionen änderbar war der
  Wunsch, kein genereller Baukasten für alle Critter-Typen.
- **Neues Feld `Person.gesundheitGrundwert`** (analog `willenskraftBonus`):
  ersetzt für genau DIESE Person den bisher global fixen
  `GESUNDHEIT_GRUNDWERT = 6` (`traits/bogen.py`). Widerstandsfähigkeit zählt
  weiterhin unverändert obendrauf — nur der Sockel ist jetzt personenweise
  überschreibbar. Sentinel `-1` statt `None` als "kein Override": `update_
  node` filtert `None` beim PATCH generell als "Feld nicht anfassen" heraus
  (siehe Stolperstein beim Alias-Feld), ein Zurücksetzen auf den Standard
  wäre mit `None` als Default also unmöglich gewesen.
- **Frontend:** Zahleneingabe „Lebenspunkte-Grundwert“ im Critter-Fenster
  (`CritterFenster.tsx`, Abschnitt Verwaltung) — leer lassen = Standard (6),
  jede Zahl ≥0 überschreibt ihn. Kein eigener Katalog/Dropdown für
  Critter-Typen, bewusst ein einfaches Zahlenfeld.
- **Verifiziert:** `pytest tests/test_bogen.py` (5 neue Fälle: globaler
  Standard ohne Override, Sentinel -1 wie None behandelt, Rattenschwarm-
  Beispiel ergibt exakt 2, Grundwert 0 bleibt 0 und wird nicht ersetzt),
  volle Backend-Suite 539 passed (nur die 8 vorbestehenden, unabhängigen
  Fehlschläge — per `git stash`-Vergleich bestätigt identisch mit und ohne
  diese Änderung), `tsc -b` sauber. **Nie im Browser angeklickt** — siehe
  „Offen“ oben.
- Commit: `914b998`.

**Zuletzt gebaut (09.10.2026 — Vorgefertigte Charaktere als echtes Feld + PC↔NPC-Umwandlung):**
- **Was:** Mark wollte wissen, wie er einen Charakter als "vorgefertigt"
  markiert (bisher implizit: jeder abgeschlossene PC ohne Spieler), und kam
  dabei auf den Wunsch, nicht gewählte Vorgefertigte bei Bedarf zu einem
  NPC machen zu können (und umgekehrt) — ohne den Baustand zu verlieren.
  Teaser-Text für die Spieler-Auswahlkarte ist bewusst **kein** neues Feld:
  das bestehende `konzept` übernimmt diese Rolle, der Spieler passt es nach
  der Wahl selbst an (volle `description` geht ohnehin nie an die
  Auswahl-Route — Geheimnisse waren schon vorher sicher).
- **Neues Feld `Person.istVorgefertigt`** (analog `istHaendler`/`istKI`):
  SL setzt es per Checkbox im PC-Detail-Schnellzugriff. `GET
  /api/spieler/vorgefertigte` filtert jetzt zusätzlich darauf statt wie
  bisher automatisch jeden unclaimed PC zu zeigen. Migration
  `011_istvorgefertigt.cypher` markiert beim ersten Deploy alle
  Bestands-PCs, die die alte Regel erfüllt hätten, damit niemand aus der
  Auswahl verschwindet.
- **PC↔NPC-Umwandlung in-place** (`entities/repository.py::person_zu_npc`/
  `person_zu_pc`, neue Routen `POST .../personen/{id}/zu-npc`/`zu-pc`):
  PC und NPC sind derselbe `Person`-Knoten, `personType` kippt nur ein
  Filterfeld — Inventar, Charakterbogen, Beziehungen, Bilder bleiben
  unangetastet. PC→NPC setzt `istVorgefertigt=false` zurück und löst eine
  bestehende `SPIELT`-Kante (Spieler landet wieder im Ersteinstieg).
  NPC→PC verliert `istHaendler`/`istCritter`/`istKI`/`istPflanzenCritter`
  (ergeben an einem PC keinen Sinn; Mark: "ein NPC der mal Händler war
  seinen Händler Status verliert" — Sortiment bleibt dabei in der DB,
  nur das Flag kippt). Beide loggen `CharakterEntwicklung`
  (`ZU_NPC_GEMACHT`/`ZU_PC_GEMACHT`).
- **Frontend:** Checkbox + "⇄ Zu NPC machen" im PC-Detail-Schnellzugriff,
  "⇄ Zu PC machen" im NPC-Detail — je mit Commlink-`Bestaetigung`-Dialog
  (Marks Standardregel für destruktive/folgenreiche Aktionen).
- **Verifiziert:** echter E2E-Test gegen laufende Neo4j — Filter zeigt nur
  `istVorgefertigt=true`, PC→NPC setzt Flag zurück + Baustand bleibt
  (`konzept` als Stichprobe), NPC→PC in Gegenrichtung, ehemaliger Händler
  verliert `istHaendler`, falscher Ausgangstyp liefert `None` statt Crash;
  Migration separat getestet (Bestandsdaten werden markiert, idempotent,
  überschreibt keinen manuell gesetzten Wert erneut). Backend-Suite: die
  von dieser Änderung berührten 511 Tests grün (`tsc -b` sauber).
  **Hinweis:** beim Testlauf liefen parallel 6 unabhängige Fehlschläge aus
  einer zeitgleich laufenden zweiten Session (Umbau `zeigeInGraph` →
  `storyRelevant`, Migrationen 009/010 — nicht von dieser Änderung
  verursacht, per `git diff` auf die dortigen Dateien bestätigt). Eigene
  Migration von `009` auf `011_istvorgefertigt.cypher` umbenannt, weil
  `009`/`010` von der Parallel-Session zwischenzeitlich belegt wurden.
  **Nie im Browser angeklickt** — siehe „Offen“ oben.

**Zuletzt gebaut (04.–08.10.2026 — Urlaubs-Woche mit Chibi Neko auf bebop):**
- **Was:** 45 Commits auf `main`, HEAD `be2a6ff`. Gebaut und live geschaltet von Chibi Neko
  über Telegram, während Andromeda aus war. Windows-Klon hing bis 09.10. auf
  `19c78e9` und ist per Fast-Forward nachgezogen. Live-Frontend-Image vom
  08.10. 13:54 (letzter Commit), Backend-Image vom 07.10. 20:28 (letzter
  Backend-Commit war 18:00 — Kontakte/Ideenschmiede danach nur Frontend).
- **Inhalt (alles live, chronologisch):** Ort zum Laden + Shop-Regressionen;
  Zusatzfertigkeiten zwischen Fertigkeiten und Hexkraft/Sphäre/NeuroWeaving;
  Massen-KI als Hintergrund-Job, Anzahl-Feld-Clamp, Beratung-Prompt thematisch
  fokussiert; Begleiter-Label „KI“→„Æ“; Rucksack 🎒 im Burgermenü; Alias-Feld
  plus Anzeige „Alias aka echter Name“; Charaktererstellung überlagert
  Einfluss/Verwaltung nicht mehr; Flora & Fauna (Entität Gewächs, Kante
  `LEBT_IN`, eigener Burgermenü-Punkt mit Suche/Anlegen); Rassen-Baukasten
  Stale-Closure bei Modifikator-Klicks; Gegenstand-Anlegen mit Vorlage statt
  Platzhalter; Gegenstandstyp nachträglich nur SL; Popup schließt nicht mehr
  bei Textauswahl über den Rand; Gemini HTTP-503-Retry; Beratung
  Mistral-Fallback + Anbieter-Label; Kontakte: Messenger-Hinweis statt stillem
  Fehler + Suchfeld PC/NPC; Ideenschmiede-Geschichte-Entwurf speichert wirklich
  (Autosave). Rassen-Fairness (immer 24) steht extra im nächsten Block.
- **Doku:** Bis 09.10. war hier nur die Rassen-Fairness nachgetragen. Dieser
  Block schließt die Lücke. Keine offenen Feature-Branches, Working Tree sauber.

**Zuletzt gebaut (04.10.2026 — Rassen-Fairness: Nachteile geben jetzt einen Punkt zurück):**
- **Was:** Mark meldete einen vermuteten Logikfehler bei den Rassen ("ich
  glaube es wird nur der erste - Wert gerechnet, aber alle + Werte... Und
  das führt zu einem Ungleichgewicht"). Nachgerechnet: kein Rechenfehler
  (jeder Nachteil wurde schon immer korrekt summiert, 15/15 Tests grün),
  aber die Formel selbst war unfair — Nachteile brachten keine freien
  Punkte ein, also kamen Rassen mit Schwächen am Ende auf weniger
  Gesamtpunkte (24 − Σ Nachteile) als der Mensch (immer 24). Mark wollte
  stattdessen: "ein Minus Punkt gibt einen Punkt zurück, es soll also immer
  24 rauskommen". Neue Formel: Freie Punkte + Σ Vorteile − Σ Nachteile = 15
  (statt vorher ohne das Minus). Die fünf eingebauten Rassen wurden
  entsprechend neu balanciert: Ork 6/5/3→6/6/3, Elf/Zwerg 5/5/3→5/6/3, Troll
  5/4/3→5/6/3 — alle landen jetzt exakt bei 24. Die "Nachteile = aufgerundet
  halbe Vorteile"-Mindestregel bleibt (verhindert weiterhin ein reines
  Vorteils-Volk ohne erzählerische Schwäche, ist aber kein Budget-Mechanismus
  mehr, das erledigt die neue Formel von selbst).
- **Dateien:** `rassen/balance.py` (Formel + Docstring), `traits/erstellung.py`
  (RASSEN-Werte), `tests/test_rassen_balance.py`, `rassen/RassenUebersicht.tsx`
  (Hinweistext), `docs/api/rassen.md`, `docs/regeln-neotopia.md`.
- **Verifiziert:** `pytest tests/test_rassen_balance.py tests/test_rassen_grenzen.py`
  + volle Suite + `tsc -b`/`vite build`. Im Browser: Rassen-Baukasten zeigt
  alle fünf Rassen als "✓ ausgewogen" mit der neuen Bilanz; eine testweise
  angelegte Troll-Erstellung kommt in Summe auf 24 Attributpunkte.

**Zuletzt gebaut (10.10.2026 — Shops nur noch über den Ort):**
- **Was:** Mark: Shops nicht über NPCs anlegen. Laden, Ware, Spezialisierung,
  Vertriebsart und Tutorial-Flag hängen am Ort (`OrtLadenFenster`: Zum Laden
  machen, Haken Tutorial-Shop, Sortiment). Verkäufer-NPC ist optional und nur
  für Verhandeln/Kontakte. Kein Auto-Ort mehr aus `istHaendler`. NPC-Detail
  hat keinen „Zum Händler machen“-Knopf mehr.
- **Dateien:** `haendler/repository.py`, `haendler/OrtLadenFenster.tsx`,
  `NPCDetail.tsx`, `HaendlerBearbeiten.tsx` (Standort-Dropdown weg),
  `HaendlerEinstellungenFenster.tsx` gelöscht, `ki/routes.py`
  (`shop_id_von_gesicht`).
- **Verifiziert:** pytest shop/tutorial/massenidee + `tsc -b`.


**Ältere Einträge (vor 04.10.2026):** vollständiges Build-Log in
`docs/ENTWICKLUNGSHISTORIE.md`, Abschnitt „Build-Log-Archiv“ — chronologisch,
nichts gekürzt. Viele Themen stehen zusätzlich aktuell gehalten im Wiki (immer
zuerst `docs/wiki/index.md` prüfen, siehe oben).

## Wichtige Design-Entscheidungen

*(Details in `docs/api/` — hier nur die Kurzfassung)*

### Mitteilungen (`docs/api/mitteilungen.md`)
- **Kein Absender** — Ansagen kommen "aus der Spielwelt"
- **4 Arten:** TEXT, BILD, WARNUNG (Bildschirm pulsiert), NACHRICHT (Chat)
- **Ausblenden statt Löschen** — Spieler räumen nur die eigene Liste auf (pro Charakter). Die SL zieht mit dem ✕ zurück: die Ansage ist weg für alle, nicht nur in der SL-Liste versteckt. `anAlle` gilt für die Empfänger zum Sendezeitpunkt, nicht für später angelegte Charaktere.
- **WebSocket** mit Reconnect (Android schläfert Tabs ein)

### Kontakte/Messenger (`docs/api/kontakte.md`)
- **`chatOffen` getrennt von `stufe`** — Nummer haben ≠ kennen
- **Spieler sehen NPCs nur unter Alias** (kein echter Name)
- **Persona-5-Stil** — schräge Sprechblasen, Neon-Farben

### Kampf (`docs/api/kampf.md`)
- **Initiative vom Spieler eingeben** — physische Würfel
- **Reflex-Booster** — Zusatzaktion, Ampel, Paralyse
- **NPC-Namen verborgen** — Spieler sehen "Unbekannter Ork"
- **Waffen tragen eine Schadensart** — `schadenArt`: `schlag` / `schwer` /
  `aggraviert`, am Tisch Schlag / Tödlich / Schwerheilbar. Leer = noch nicht
  gesetzt, nichts wird geraten. Im Umbau wählbar, auf der Kachel sobald
  gesetzt.

### Rüstung (`docs/api/ruestung.md`)
- **Kästchen + Schadensreduktion statt flachem Bonus** — Rüstung nutzt sich ab
- **Reduktion: höher ist besser** (18.09.2026 gedreht — vorher "Durchlass",
  niedriger=besser, von Mark nach dem Praxistest als unintuitiv verworfen:
  *"Durchlass ist ein dummer Wert"*). Wie viel Schaden pro Treffer abgefangen
  wird; sinkt gestuft mit dem Kästchen-Anteil (>50% voll, >25% halb, sonst
  ein Viertel) statt einen eigenen "Aktuell"-Wert zu brauchen
- **Abstufen statt Blocken** — Schwerheilbar→Tödlich→Schlag, nur Schlag wird
  halbiert (unterste Stufe)
- **Kein separater Aktuell-Wert für die Reduktion mehr** — die effektive
  Reduktion wird aus dem Kästchen-Verhältnis berechnet. Das war zugleich der
  Fix für einen Bug (18.09.2026): der alte Durchlass-Aktuell-Wert zog beim
  nachträglichen Aktivieren über PATCH nicht mit, wodurch frische Rüstung
  fälschlich als zerschossen galt
- **Alles Getragene ist EIN Pool** — Kästchen summiert, Reduktion vom Teil
  mit der besten Basis. **Keine Körperzonen**, kein Zielen (zu kompliziert)
- **Beste Reduktion wird zuerst aufgebraucht**, Überlauf ins nächste. Killt
  nebenbei den "kugelsicheres Suspensorium"-Trick von selbst
- **Zerstörte Rüstung (0 Kästchen) fliegt aus der Ausrüstung** — landet im
  Mitgeführten (reparierbar, wie ausgebautes Chrom), Wiederanlegen gibt 409
- **Treffer hängt an der Person, nicht am Gegenstand** — welche Teile dran
  sind, ist Regelfrage, nicht Angabe des Aufrufers
- **Reparatur noch ohne Probe/Preis** — SL trägt das Ergebnis von Hand ein,
  bis Hardware-Skill-Check und Shop-System stehen

### Rassen (`docs/api/rassen.md`)
- **Katalog global, Freigabe je Kampagne** — der SL hakt an, was in dieser
  Runde wählbar ist; neu gebaute Rassen sind bewusst noch nicht freigegeben
- **Balance-Regel aus den Daten gefunden, nicht erfunden:** freie Punkte +
  positive Modifikatoren = 15, Nachteile = halbe Vorteile (aufgerundet).
  Alle fünf gewachsenen Rassen erfüllen sie exakt
- **Baukasten warnt, blockiert nicht** — ein übermächtiges NPC-Volk bleibt
  möglich
- **Nur Attribute** — Fertigkeitsboni o.ä. gäbe es nicht mehr nachrechenbar
- **Erstellungsgrenze ≠ Lebensmaximum:** `startmaxima` = 4+Mod (nur bei der
  Erstellung), `lebensmaxima` = 6+Mod (dauerhaft, als `maxOverride` am Blatt)
- **Rassen-Kennung ist eine UUID ohne Namen** — Lehre aus Stolperstein 6,
  damit Umbenennen im Baukasten nichts zerreisst

### Cyberware
- **`verbaut` statt `ausgeruestet`** — Chrom sitzt im Körper
- **Chirurgisch entfernen** — kein "Ablegen"-Button
- **Kein generisches Bonus-Feld** — Initiative-Bonus nur für Reflex-Booster

### Allgemein
- **Bestätigungsdialog** für destruktive Aktionen
- **Papierkorb** statt echtem Löschen (SL-sichtbar)
- **Keine harten Farbwerte** außerhalb `frontend/src/theme/`

## Bekannte Stolpersteine

1. **`uvicorn --reload` auf Windows** — Zombie-Prozesse. Beide PIDs killen, ohne `--reload` starten.
2. **Cytoscape + `text-align: center`** — Canvas verschoben. Fix: `textAlign: "left"` auf Container.
3. **Neue Pydantic-Felder + Bestandsdaten** — `coalesce`-Fallback in `_decode()` nicht vergessen!
4. **WebSocket nicht an `require_campaign_zugang`** — wirft HTTPException, Client sieht nur Abbruch.
5. **6-Schichten-Check bei neuen Feldern:** DB-Property → Repository FIELDS+DEFAULTS → Create-Schema → Update-Schema → Response-Schema → Frontend-Interface
6. **TraitDef-Umbenennen braucht eine Migration!** Die Kennung ist
   `ruleset:category:name` (`traits/seed.py`). Wer einen Wert umbenennt,
   ändert damit die Kennung — `MERGE` legt dann einen **neuen, leeren**
   Knoten an, während der alte samt aller Charakterwerte (`HAS_TRAIT`, dort
   sitzt das `rating`) stehen bleibt. Genau so entstand der Arete/Hexkraft-
   Doppelgänger (10.09.2026): Blatt zeigte die alten Punkte, Kampfkarte den
   neuen leeren Wert, und weil die alte Kategorie keine Magie-Kategorie mehr
   war, sah plötzlich jeder Charakter die Zeile. Vorlage für den Fix:
   `seed.py::_migriere_arete_zu_hexkraft` (Werte umhängen, alten Knoten erst
   löschen wenn nichts mehr dranhängt).
7. **Neo4j NIE mit `docker run` starten — sonst Datenverlust!** Das
   neo4j:5-Image deklariert `VOLUME /data`; ein `docker run` ohne explizites
   `-v` erzeugt jedes Mal ein **anonymes Volume** → DB startet leer → wirkt
   wie „Kampagne gelöscht". Die alten Daten liegen dann in verwaisten
   anonymen Volumes. Immer `docker compose up -d neo4j` nutzen (benanntes
   Volume `pnptool_neo4j_data`). Am 15.09.2026 behoben: aktuelle Daten aus
   dem anonymen Volume ins benannte Volume kopiert, Container über compose
   neu erstellt. Diagnose-Hinweis: `docker volume ls` zeigt anonyme
   Hash-Volumes als Verräter; ein Re-Start eines alten Containers
   (`docker start pnptool-neo4j-1`) endet mit Exit 3 (Server startet+stoppt
   sofort) — stattdessen `docker rm` + `docker compose up -d neo4j`.
8. **`tests/test_shop_am_ort.py` instabil im Verbund, isoliert stabil**
   (gefunden 10.10.2026, vorbestehend, siehe `docs/ENTWICKLUNGSHISTORIE.md`
   Stolperstein 13 für die volle Herleitung) — `asyncio.run()` pro Test +
   Modul-Singleton-Treiber. Ein Fehlschlag im vollen Lauf dieser Datei ist
   kein neuer Bug, Test isoliert laufen lassen. Dasselbe Muster auch in
   `tests/test_tutorial_shop_rassen_features.py` (23.10.2026 bestätigt).
9. **Rassen-Feature-Felder haben ZWEI Durchreich-Stellen, nicht nur eine**
   (23.10.2026, Mark: Vael/Mimikry — Fähigkeit liess sich zwar auswählen,
   aber nie automatisch mit 1 Punkt). `_rassen_der_kampagne` (routes.py)
   reichte `gratisZusatzfertigkeitId` schon korrekt durch (Stolperstein 5
   war dafür schon mal gefixt), aber `erstellung.regelwerk()` — die Funktion
   hinter dem öffentlichen `/erstellung/regeln`, das die Charaktererstellung
   im Frontend lädt — baute die `rassen`-Liste selbst nochmal zusammen und
   liess das Feld dabei unter den Tisch fallen. Jedes neue `gratis*`/Rassen-
   Feature-Feld muss an BEIDEN Stellen eingetragen werden:
   `routes.py::_rassen_der_kampagne` UND `erstellung.py::regelwerk()`
   (rassen-Liste) — plus dem Frontend-`Rasse`-Interface in `bogenApi.ts`
   (ein zweites, zum GM-Baukasten paralleles Interface in `rassen/api.ts`
   existiert, aber nur `bogenApi.ts` zählt für die Erstellung). Die
   automatische 1-Punkt-Vergabe selbst sitzt unverändert serverseitig in
   `routes.py::erstelle_charakter` — bewusst GETRENNT von
   `zusatzfertigkeitPunkte`/dem Fertigkeiten-Budget, siehe Kommentare dort
   und an `gratisZf` in `Charaktererstellung.tsx`. Frontend zeigt das
   Rassen-Geschenk jetzt als eigene, nicht wegklickbare Zeile mit
   `DotPool fest={1}` im Zusatzfertigkeiten-Raster, komplett unabhängig vom
   normalen Auswahl-Popup/Budget.

## Git-Workflow

- Remote: `https://github.com/Auriel-McCloud/PnPTool.git`
- Branch: `main` (direkt committen)
- Commit-Messages: Deutsch, eine Zeile, fachliches Ergebnis
- Session-Start: `git log --oneline -5`, `git status`
- Session-Ende: committen + pushen (Mark arbeitet von PC und Handy)

## Server-Status

- **Neo4j:** Docker Compose, Container `pnptool-neo4j-1`, Port 7687 — benanntes Volume `pnptool_neo4j_data` (nie `docker run`, siehe Stolperstein 7)
- **Backend:** `127.0.0.1:8001` (Port 8001 wegen Zombie-Prozessen)
- **Frontend:** `localhost:5173`, Vite-Proxy → 8001


## Geplante Features — Status & Doku-Verweise

Ausführliche Herleitung/Historie jedes Punkts: `docs/ENTWICKLUNGSHISTORIE.md`,
Abschnitt „Geplante-Features-Archiv“ (nichts gekürzt, nur hierher verschoben).
Wo es bereits eine Wiki-Seite gibt, ist die die aktuellere Quelle (Stand wird
dort weitergepflegt, hier nicht mehr).

| # | Feature | Status | Doku |
|---|---|---|---|
| 1 | Shop-System + Händler-Spam | Kern+Sortiment+Verhandeln ✅ gebaut; Spam/Scammer/I.C.E.-Skalierung **offen** | `docs/api/haendler.md`, [[waehrung-und-preise]] |
| 2 | Augment-Differenzierung (Hexware/Bioware/Cyberware exklusiv) | ✅ fertig | [[cyberware-bioware]] |
| 3 | KI-Integration (NPC-Gen, Bild, Wiki-Import, Auto-Verknüpfung, Prüfung, Beratung, alle Welttypen) | ✅ größtenteils gebaut; Chatbots an Gegenständen **nicht umgesetzt**; Jev **geparkt** | [[ki-integration]], `docs/api/ki.md` |
| 4 | Spotify | ✅ fertig | [[spotify-anbindung]] |
| 5 | Deploy (Debian/nginx) | ✅ erledigt (bebop) | `docs/api/tech-stack` s.u. |
| 6 | Drei-Ebenen-Architektur (Regelsystem→Kampagne→Ideenschmiede) | ✅ fertig | [[architektur-drei-ebenen]] |
| 7 | Rüstungssystem inkl. Reparatur | ✅ fertig | `docs/api/ruestung.md`, [[ruestung-kaestchen-durchlass]] |
| 8 | KI+Critter als echte NPCs, Einfluss-System, Matrix-Attribut | ✅ Backend+Frontend fertig; KI-Auto-Steigerung **offen** (braucht Party-Besuchs-Log) | nur Archiv (noch keine eigene Wiki-Seite) |
| 9 | Decker/Neuroweaver 6-Skill-System | ✅ fertig | [[neuroweaving-decking]] |
| 10 | KI-Chatbots für Gegenstände (Decker-Deck, TTS) | reine Idee, **nicht begonnen** | nur Archiv |
| 11 | Charakterportrait im Spieler-Menü | ✅ Upload/Kamera/KI + Skizze + Klecks-Zeichentisch + Galerie mit wählbarem Anzeigebild | [[ki-integration]] (Bildgenerierung); Klecks-Embed `frontend/public/klecks/` |
| 12 | Steckbrief nachträglich bearbeiten | ✅ erledigt | — |
| 13 | Handy-Ansicht Story-Wiki + Ideenschmiede | ✅ gebaut | [[ingame-wiki-feature]], [[ui-konzept-commlink]] |
| 14 | Häretiker-Flavor (Magier-Reskin) | ✅ fertig | [[magie-hexkraft]] |
| 15 | Critter-Tamagotchi/Desktop-Pet | Erste Stufe ✅ 11.11.2026 (Drache läuft/wandert, Streicheln, Häufchen); weitere Animationen, Popup-Klettern, Bedürfnisse **offen**; Idee 12.11.: Drachen wachsen je Sitzung, Bärbel schaltet Fähigkeiten frei (**offen**, Achsen im Wiki) | [[critter-pet]] |
| 16 | Inventar-Transfer + neue Gegenstandstypen | Party-Weitergabe ✅; Schlucken ✅, am Tisch noch nicht geklickt; Credstick ✅ (05.11.2026, Tresor-Modell; Laden sitzt im Objekt und im Spieler-Fenster); Rest (gleicher Ort, Geld-Weitergabe, Granate) **offen**. Gift an jemand anderem im Kampf später | [[gegenstand-transfer]], [[drogen]] |
| 17 | Ereignisprotokoll / Sitzungs-Log | Backend+Hooks+SL-Zeitleiste ✅; Korrektur/Papierkorb-UI + NPC-Wissen + ein paar KI-Nebenpfade **offen** | [[ereignisprotokoll]], `docs/api/ereignisprotokoll.md` |
| 18 | Gezielter NPC-Gegenstands-Scan per Augment (statt Dauer-Tab „Anderswo gesehen") | reine Idee, **nicht begonnen** — Tab 24.10.2026 ausgeblendet (`ANDERSWO_GESEHEN_AKTIV = false` in `SpielerAnsicht.tsx`), weil er frischen Charakteren pauschal alle fremden Gegenstände mit Sichtbarkeit ALLE/SPEZIFISCH zeigte | `ideen für später.txt` |
| 19 | Automatische Wege / eingeschränkte Weg-Auswahl bei bestimmten Rassen (z.B. manche Rassen nur Magier, manche nur Neuroweaver, manche beides offen) | ✅ gebaut (20.11.2026) — `Rasse.erlaubteWege`, Erstellung fragt Rasse vor Weg; automatische Wege darüber hinaus nicht geplant | [[rassen]] |
| 20 | Temporäres Deaktivieren (Decker/Neuroweaver): Fenster, ICE-Pool, Aufteilung, Umbau-Feld mit vierter Option „Nicht hackbar“ (05.11.), Kampfkarte zeigt Ausgeschaltetes. Konsole wirft aus dem Drohnen-Hot, Neurolink aus beidem. Gehacktes Deck zieht auf Kampfkarte und Blatt von allein nach. Neuroweaver: restliche Willenskraft ist Kampf-ICE, Überschuss ungedeckelter Schlagschaden, nichts schalten. Hot-Decker: Wahl schalten oder Schlagschaden. Drohne: dieselbe Wahl, Fahrzeug nur schalten, Hot-Rigger nimmt die Hälfte. Offen: Ki-Tama als eigene Hack-Zeile, Automata als eigener Typ | **teilweise umgesetzt** (01.11.) | [[neuroweaving-decking]] |
| 21 | Ki-Tama-Beschwörung nur einmal pro Kampf, auch Stufe 1; Fehlwurf verbraucht nicht, Patzer schon; verbrauchte Kachel verschwindet | ✅ gebaut (01.11.) | [[augments-ausruestung]] |
| 23 | Ki-Tamas und Rüstung von Ifrit und Shiva; Blizzard, Inferno, Feuer, Eis | **offen**, Notiz — Zuordnung nicht entschieden | [[augments-ausruestung]] |
| 24 | Vorgefertigte Auswahl zeigt Häretiker als Magier | ✅ gebaut (01.11.) — Anzeige „Häretiker“, `weg` bleibt MAGIER | [[auth-und-rollen]] |
| 25 | Critter und NPCs kopieren, für 0815-Mobs | **offen**, Notiz — Umfang der Kopie nicht entschieden | [[neo4j-datenmodell]] |
| 26 | Battlemap (Hex-Grid, Tokens aus der Initiative, Live-Zeichnen) | **teilweise umgesetzt** (06.11.2026) — gebaut, Spieltisch-Klicktest offen | [[battlemap]] |
| 27 | Sphären umbenennen: Korrespondenz→Raum, Zeit→Chronurgie, Entropie→Schicksal. Götter bleiben. Kräfte, Leben, Materie bleiben. | ✅ gebaut (09.11.). Gedanken weiter offen | [[magie-hexkraft]] |
| 28 | Rassen-Referenzbilder: pro Rasse optionale Bildvorlagen für die PC-/NPC-Generierung, Pool wächst mit übernommenen Portraits, zufällige Vorlage, Galerie zum Aussortieren | ✅ gebaut (20.11.2026) — nur bei Übernehmen, Start-Pool leer, Dug'Rah/Sephari/Quill an | [[rassen-referenzbilder]] |

