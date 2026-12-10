"""Shop-Repository: Sortiment (VERKAUFT-Kanten + automatische Vorlagen) und
Standort. Kauf-Logik selbst liegt in routes.py, weil sie items/repository.py
und entities/repository.py orchestriert (Guthaben prüfen, Ware kopieren/
übergeben) — dieselbe Aufteilung wie bei kontakte/routes.py, das
mitteilungen_repo für den Seiteneffekt aufruft.

**Ort = der Shop** (04.10.2026). Ware, Spezialisierung, Vertriebsart und
Kulisse hängen am `Ort`. Die Person bleibt Händler (`istHaendler=true`) für
Kontakte/Messenger/Verhandeln und hängt per `BETREIBT` am Laden — ein Ort
kann mehrere Händler haben.

    (:Person {istHaendler:true})-[:BETREIBT]->(:Ort {istShop:true})-[:VERKAUFT {preis: int}]->(:Gegenstand)

Zeigt VERKAUFT auf eine **Vorlage** (istVorlage=true), ist die Ware unendlich
verfügbar. Zeigt sie auf ein **einzigartiges Stück**, ist sie nach dem ersten
Kauf weg.
"""

import json

from app.db.neo4j_driver import get_driver

import uuid
from datetime import datetime, timezone

_SHOP_FELDER = """
    o.id AS id, o.name AS name, o.description AS beschreibung,
    o.spezialisierung AS spezialisierung, o.vertriebsart AS vertriebsart,
    coalesce(o.shopHintergrundUrl, o.bildUrl, '') AS shopHintergrundUrl,
    o.sichtbarkeit AS sichtbarkeit, o.sichtbarFuer AS sichtbarFuer,
    coalesce(o.istTutorialShop, false) AS istTutorialShop
"""


def _decode_shop(record: dict) -> dict:
    daten = dict(record)
    daten["beschreibung"] = daten.get("beschreibung") or ""
    daten["spezialisierung"] = daten.get("spezialisierung") or []
    daten["vertriebsart"] = daten.get("vertriebsart") or "PHYSISCH"
    daten["shopHintergrundUrl"] = daten.get("shopHintergrundUrl") or ""
    daten["sichtbarkeit"] = daten.get("sichtbarkeit") or "GM"
    daten["sichtbarFuer"] = daten.get("sichtbarFuer") or []
    daten["istTutorialShop"] = bool(daten.get("istTutorialShop"))
    gesichter = []
    for roh in daten.get("haendler") or []:
        if not roh or not roh.get("id"):
            continue
        gesichter.append({
            "id": roh["id"],
            "name": roh.get("name") or "",
            "bildUrl": roh.get("bildUrl") or "",
        })
    daten["haendler"] = gesichter
    # Erstes Gesicht als bildUrl — ältere Aufrufer (Kachel/Verhandeln) erwarten das Feld.
    daten["bildUrl"] = gesichter[0]["bildUrl"] if gesichter else ""
    daten["ortId"] = daten["id"]
    daten["ortName"] = daten["name"]
    return daten


async def shops_auf_orte_heben(campaign_id: str) -> None:
    """Hebt alte Person-Shops auf den Ort, an dem der Händler schon steht.

    Legt keinen Laden an. Ein Shop entsteht nur, wenn die SL einen Ort dazu
    macht (`istShop` / `istTutorialShop`). Ein bloßes `istHaendler` ohne Ort
    bleibt ein Gesicht — kein Auto-Ort aus dem NPC-Namen (10.10.2026, Mark:
    Shops werden über Orte angelegt, nicht über NPCs).

    Nur Altbestand mit echter Shop-Ladung (Ware, Spezialisierung oder
    Kulisse) an einem Ort, der noch nie als Laden markiert wurde
    (`istShop IS NULL`), wird gehoben. Ein explizites `istShop=false` bleibt
    false — sonst würde die nächste Shop-Liste einen abgeschalteten Laden
    wieder anschalten. Das Tutorial-Flag wird hier nicht von der Person
    kopiert; Quelle ist `Ort.istTutorialShop`.
    """
    driver = get_driver()
    async with driver.session() as session:
        await session.run(
            """
            MATCH (h:Person {campaignId: $cid, istHaendler: true})-[:BEFINDET_SICH_AN]->(o:Ort)
            WHERE o.istShop IS NULL
              AND (
                (h)-[:VERKAUFT]->(:Gegenstand)
                OR (h.spezialisierung IS NOT NULL AND size(h.spezialisierung) > 0)
                OR (h.shopHintergrundUrl IS NOT NULL AND h.shopHintergrundUrl <> '')
              )
            SET o.istShop = true,
                o.spezialisierung = CASE
                    WHEN o.spezialisierung IS NOT NULL AND size(o.spezialisierung) > 0
                    THEN o.spezialisierung ELSE coalesce(h.spezialisierung, []) END,
                o.vertriebsart = coalesce(o.vertriebsart, h.vertriebsart, 'PHYSISCH'),
                o.shopHintergrundUrl = CASE
                    WHEN o.shopHintergrundUrl IS NOT NULL AND o.shopHintergrundUrl <> ''
                    THEN o.shopHintergrundUrl
                    ELSE coalesce(h.shopHintergrundUrl, o.bildUrl, '') END
            MERGE (h)-[:BETREIBT]->(o)
            """,
            cid=campaign_id,
        )
        await session.run(
            """
            MATCH (h:Person {campaignId: $cid, istHaendler: true})-[r:VERKAUFT]->(g:Gegenstand)
            MATCH (h)-[:BETREIBT]->(o:Ort)
            MERGE (o)-[r2:VERKAUFT]->(g)
            SET r2.preis = coalesce(r2.preis, r.preis),
                r2.rabattProzent = coalesce(r2.rabattProzent, r.rabattProzent, 0),
                r2.rabattHinweis = coalesce(r2.rabattHinweis, r.rabattHinweis, '')
            DELETE r
            """,
            cid=campaign_id,
        )


async def liste(campaign_id: str) -> list[dict]:
    """Alle Shops (Orte) dieser Kampagne, mit Händler-Gesichtern.

    Tutorial-Shops (10.10.2026, Marks Konzept) sind hier bewusst
    ausgeschlossen — sie tauchen NUR im Freebees-Schritt der
    Charaktererstellung auf (eigener Aufruf über `hole()`), nicht in der
    normalen Shop-Übersicht.
    """
    await shops_auf_orte_heben(campaign_id)
    driver = get_driver()
    query = f"""
        MATCH (o:Ort {{campaignId: $campaign_id, istShop: true}})
        WHERE coalesce(o.istTutorialShop, false) = false
        OPTIONAL MATCH (h:Person {{istHaendler: true}})-[:BETREIBT]->(o)
        WITH o, collect({{id: h.id, name: h.name, bildUrl: h.bildUrl}}) AS haendler
        RETURN {_SHOP_FELDER}, haendler
        ORDER BY o.name
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id)
        return [_decode_shop(dict(r)) async for r in result]


async def tutorial_shop(campaign_id: str) -> dict | None:
    """Der EINE Tutorial-Shop dieser Kampagne, falls eingerichtet — für den
    Freebees-Schritt der Charaktererstellung. Mehrere Tutorial-Shops sind
    technisch möglich, aber unnötig (Mark wollte EINEN, der außerhalb der
    Erstellung nicht sichtbar ist); diese Funktion nimmt bewusst den ersten.
    """
    await shops_auf_orte_heben(campaign_id)
    driver = get_driver()
    query = f"""
        MATCH (o:Ort {{campaignId: $campaign_id, istShop: true, istTutorialShop: true}})
        OPTIONAL MATCH (h:Person {{istHaendler: true}})-[:BETREIBT]->(o)
        WITH o, collect({{id: h.id, name: h.name, bildUrl: h.bildUrl}}) AS haendler
        RETURN {_SHOP_FELDER}, haendler
        LIMIT 1
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id)
        record = await result.single()
        return _decode_shop(dict(record)) if record else None


async def hole(campaign_id: str, shop_id: str) -> dict | None:
    await shops_auf_orte_heben(campaign_id)
    driver = get_driver()
    query = f"""
        MATCH (o:Ort {{id: $shop_id, campaignId: $campaign_id, istShop: true}})
        OPTIONAL MATCH (h:Person {{istHaendler: true}})-[:BETREIBT]->(o)
        WITH o, collect({{id: h.id, name: h.name, bildUrl: h.bildUrl}}) AS haendler
        RETURN {_SHOP_FELDER}, haendler
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id, shop_id=shop_id)
        record = await result.single()
        return _decode_shop(dict(record)) if record else None


async def laden_vor_ort(campaign_id: str, person_id: str) -> set[str]:
    """IDs der Läden, an denen diese Person gerade steht.

    10.12.2026, Mark: Spieler konnten bei einem Händler weiter einkaufen,
    obwohl sie längst nicht mehr bei ihm waren — der Kauf prüfte nur die
    Sichtbarkeit des Ladens. Maßstab ist jetzt der Aufenthaltsort der
    eigenen Party (PCs haben keinen eigenen Standort, siehe
    `items/repository.py::moegliche_ablageziele`). Es zählt:

    - die Party steht direkt am Laden-Ort, oder
    - die Party steht an einem Event (Szene), das über eine normale
      Verbindung mit dem Laden-Ort verknüpft ist — dasselbe Signal „gehört
      hierher“ wie in `party/repository.py::kampf_kandidaten`.
    """
    driver = get_driver()
    async with driver.session() as session:
        result = await session.run(
            """
            MATCH (:Person {id: $person_id, campaignId: $campaign_id})
                  -[:MITGLIED_VON]->(:Party)-[:BEFINDET_SICH_AN]->(ziel)
            OPTIONAL MATCH (ziel)-[:VERBINDUNG]-(verbunden:Ort)
            WHERE ziel:Event
            WITH collect(DISTINCT ziel) + collect(DISTINCT verbunden) AS orte
            UNWIND orte AS o
            WITH o WHERE o:Ort AND coalesce(o.istShop, false)
            RETURN collect(DISTINCT o.id) AS ids
            """,
            campaign_id=campaign_id,
            person_id=person_id,
        )
        record = await result.single()
        return set(record["ids"]) if record else set()


async def standort_setzen(campaign_id: str, haendler_id: str, ort_id: str | None) -> dict | None | bool:
    """Bindet einen Händler an einen Laden-Ort (BETREIBT + BEFINDET_SICH_AN).

    Rückgabe ist dreiwertig, weil "erfolgreich entbunden" (kein Ort mehr,
    nichts zum Zurückgeben) und "Händler/Ort nicht gefunden" sich sonst
    beide als None nicht unterscheiden ließen — die Route braucht die
    Unterscheidung, um bei Erfolg kein 404 zu werfen (Regression
    05.10.2026: "Entfernen" in HaendlerBearbeiten/OrtLadenFenster räumte
    die Kante serverseitig korrekt weg, meldete dem Frontend aber trotzdem
    404, weil beide Fälle vorher identisch None zurückgaben). False =
    Händler nicht gefunden (echtes 404), None = erfolgreich entbunden,
    dict = neuer Standort gesetzt.
    """
    driver = get_driver()
    async with driver.session() as session:
        if ort_id:
            query = """
                MATCH (h:Person {id: $haendler_id, campaignId: $campaign_id, istHaendler: true})
                MATCH (neu:Ort {id: $ort_id, campaignId: $campaign_id})
                OPTIONAL MATCH (h)-[altOrt:BEFINDET_SICH_AN]->()
                OPTIONAL MATCH (h)-[altBetrieb:BETREIBT]->()
                DELETE altOrt, altBetrieb
                SET neu.istShop = true
                CREATE (h)-[:BEFINDET_SICH_AN]->(neu)
                CREATE (h)-[:BETREIBT]->(neu)
                RETURN neu.id AS id
            """
            result = await session.run(query, campaign_id=campaign_id, haendler_id=haendler_id, ort_id=ort_id)
        else:
            query = """
                MATCH (h:Person {id: $haendler_id, campaignId: $campaign_id, istHaendler: true})
                OPTIONAL MATCH (h)-[altOrt:BEFINDET_SICH_AN]->()
                OPTIONAL MATCH (h)-[altBetrieb:BETREIBT]->()
                DELETE altOrt, altBetrieb
                RETURN h.id AS id
            """
            result = await session.run(query, campaign_id=campaign_id, haendler_id=haendler_id)
        record = await result.single()
    if not record:
        return False
    if ort_id:
        return await hole(campaign_id, ort_id)
    return None


async def shop_id_von_gesicht(campaign_id: str, person_id: str) -> str | None:
    """Der Laden, den diese Person betreibt — oder None.

    Ware hängt am Ort, nicht an der Person. KI-Zuordnung auf einen
    Verkäufer muss deshalb den Ort treffen, nicht die Personen-ID.
    """
    driver = get_driver()
    async with driver.session() as session:
        result = await session.run(
            """
            MATCH (h:Person {id: $pid, campaignId: $cid})-[:BETREIBT]->(o:Ort {istShop: true})
            RETURN o.id AS id
            LIMIT 1
            """,
            cid=campaign_id,
            pid=person_id,
        )
        record = await result.single()
        return record["id"] if record else None


# --- Sortiment --------------------------------------------------------------

# Steckbrief für die Ladenansicht. coalesce, weil Bestands-Gegenstände die
# Properties nicht haben — ein nacktes null lässt die Pydantic-Antwort mit
# 500 platzen (Stolperstein 9). Maps bleiben roh und werden in Python dekodiert.
_STECKBRIEF_FELDER = """
    coalesce(g.seltenheit, 1) AS seltenheit,
    coalesce(g.kraft, 0) AS kraft,
    coalesce(g.schaden, 0) AS schaden,
    coalesce(g.schadenArt, '') AS schadenArt,
    coalesce(g.kampfFertigkeit, '') AS kampfFertigkeit,
    coalesce(g.paradeBonus, 0) AS paradeBonus,
    coalesce(g.reichweite, 1) AS reichweite,
    coalesce(g.istWaffe, false) AS istWaffe,
    coalesce(g.ruestungReduktionBasis, 0) AS ruestungReduktionBasis,
    coalesce(g.ruestungKaestchenAktuell, 0) AS ruestungKaestchenAktuell,
    coalesce(g.ruestungKaestchenMax, 0) AS ruestungKaestchenMax,
    coalesce(g.wVerlust, 0) AS wVerlust,
    coalesce(g.initiativeBonus, 0) AS initiativeBonus,
    coalesce(g.zusatzaktionen, 0) AS zusatzaktionen,
    g.traitBoni AS traitBoni,
    g.ausruestungsfertigkeiten AS ausruestungsfertigkeiten,
    coalesce(g.stufe, 0) AS stufe,
    coalesce(g.riggerBonus, 0) AS riggerBonus,
    coalesce(g.maxDrohnen, 0) AS maxDrohnen,
    coalesce(g.cyberwall, 0) AS cyberwall,
    coalesce(g.deckBruteForce, 0) AS deckBruteForce,
    coalesce(g.deckSchleichen, 0) AS deckSchleichen,
    coalesce(g.deckDaten, 0) AS deckDaten,
    coalesce(g.deckKompilieren, 0) AS deckKompilieren,
    coalesce(g.deckElectronicWarfare, 0) AS deckElectronicWarfare,
    coalesce(g.deckMatrixNavigation, 0) AS deckMatrixNavigation,
    coalesce(g.istBehaelter, false) AS istBehaelter,
    coalesce(g.kapazitaet, 0) AS kapazitaet,
    coalesce(g.einzigartig, true) AS einzigartig,
    coalesce(g.hatMenge, false) AS hatMenge,
    coalesce(g.menge, 1) AS menge
"""

_EXPLIZIT_FELDER = f"""
    g.id AS gegenstandId, g.name AS name, g.bildUrl AS bildUrl, g.typ AS typ,
    coalesce(r.preis, g.preis) AS preis, g.istVorlage AS istVorlage,
    coalesce(r.rabattProzent, 0) AS rabattProzent, coalesce(r.rabattHinweis, '') AS rabattHinweis,
    {_STECKBRIEF_FELDER}
"""

_AUTOMATISCH_FELDER = f"""
    g.id AS gegenstandId, g.name AS name, g.bildUrl AS bildUrl, g.typ AS typ,
    g.preis AS preis, g.istVorlage AS istVorlage,
    {_STECKBRIEF_FELDER}
"""


def _json_map(roh) -> dict:
    """traitBoni/ausruestungsfertigkeiten liegen als JSON-String am Knoten."""
    if isinstance(roh, dict):
        quelle = roh
    elif not roh:
        return {}
    else:
        try:
            quelle = json.loads(roh)
        except (json.JSONDecodeError, TypeError):
            return {}
    if not isinstance(quelle, dict):
        return {}
    ergebnis = {}
    for name, wert in quelle.items():
        if isinstance(wert, bool) or not isinstance(wert, (int, float)):
            continue
        ergebnis[str(name)] = int(wert)
    return ergebnis


def _steckbrief_normalisieren(eintrag: dict) -> None:
    """Null und JSON-Strings in die Form bringen, die SortimentEintrag erwartet."""
    eintrag["traitBoni"] = _json_map(eintrag.get("traitBoni"))
    eintrag["ausruestungsfertigkeiten"] = _json_map(eintrag.get("ausruestungsfertigkeiten"))
    eintrag["schadenArt"] = eintrag.get("schadenArt") or ""
    eintrag["kampfFertigkeit"] = eintrag.get("kampfFertigkeit") or ""
    eintrag["istWaffe"] = bool(eintrag.get("istWaffe"))
    eintrag["istBehaelter"] = bool(eintrag.get("istBehaelter"))
    eintrag["kapazitaet"] = float(eintrag.get("kapazitaet") or 0)
    # Stapelbarkeit (20.11.2026, Anzahl beim Kauf): fehlendes `einzigartig`
    # gilt wie überall in items/repository.py::_decode als einzigartig.
    eintrag["einzigartig"] = eintrag.get("einzigartig") is not False
    eintrag["hatMenge"] = bool(eintrag.get("hatMenge"))
    eintrag["menge"] = int(eintrag.get("menge") if eintrag.get("menge") is not None else 1)
    eintrag["seltenheit"] = int(eintrag.get("seltenheit") or 1)
    for feld in (
        "kraft",
        "schaden",
        "paradeBonus",
        "reichweite",
        "ruestungReduktionBasis",
        "ruestungKaestchenAktuell",
        "ruestungKaestchenMax",
        "wVerlust",
        "initiativeBonus",
        "zusatzaktionen",
        "stufe",
        "riggerBonus",
        "maxDrohnen",
        "cyberwall",
        "deckBruteForce",
        "deckSchleichen",
        "deckDaten",
        "deckKompilieren",
        "deckElectronicWarfare",
        "deckMatrixNavigation",
    ):
        wert = eintrag.get(feld)
        eintrag[feld] = int(wert) if wert is not None else 0


async def sortiment(campaign_id: str, haendler_id: str) -> list[dict]:
    """Explizit eingetragene Ware + automatischer Katalog-Bestand, dedupliziert.

    Automatisch = globale Vorlagen mit `automatischImShop=true`, gefiltert
    nach `spezialisierung` (leer = Gemischtwarenladen, zeigt alles) — Marks
    Vorgabe: "bei einem Waffenladen sollte es keinen Brokkoli geben". Eine
    Vorlage, die zusätzlich explizit eingetragen ist (z.B. mit Sonderpreis),
    erscheint nur einmal mit dem expliziten Preis.
    """
    driver = get_driver()
    async with driver.session() as session:
        explizit = await session.run(
            f"""
            MATCH (o:Ort {{id: $shop_id, campaignId: $campaign_id, istShop: true}})
                  -[r:VERKAUFT]->(g:Gegenstand)
            RETURN {_EXPLIZIT_FELDER}
            ORDER BY g.name
            """,
            campaign_id=campaign_id,
            shop_id=haendler_id,
        )
        explizite_eintraege = [dict(r) async for r in explizit]
        explizite_ids = {e["gegenstandId"] for e in explizite_eintraege}

        automatisch = await session.run(
            """
            MATCH (o:Ort {id: $shop_id, campaignId: $campaign_id, istShop: true})
            MATCH (g:Gegenstand {
                campaignId: $campaign_id, istVorlage: true,
                automatischImShop: true, istEntwurf: false
            })
            WHERE size(coalesce(o.spezialisierung, [])) = 0 OR g.typ IN o.spezialisierung
            RETURN """ + _AUTOMATISCH_FELDER + """
            ORDER BY g.name
            """,
            campaign_id=campaign_id,
            shop_id=haendler_id,
        )
        automatische_eintraege = [dict(r) async for r in automatisch if dict(r)["gegenstandId"] not in explizite_ids]

    ergebnis = [{**e, "automatisch": False} for e in explizite_eintraege]
    ergebnis += [{**e, "automatisch": True, "rabattProzent": 0, "rabattHinweis": ""} for e in automatische_eintraege]
    for e in ergebnis:
        e["bildUrl"] = e.get("bildUrl") or ""
        e["preis"] = e.get("preis") or 0
        _steckbrief_normalisieren(e)
    return ergebnis


async def effektiver_preis(campaign_id: str, haendler_id: str, gegenstand_id: str) -> int | None:
    """Der tatsächliche Kaufpreis (Grundpreis minus Rabatt), zu dem dieser
    Händler dieses Stück verkauft — oder None, wenn es nicht (mehr) in
    seinem Sortiment ist. Prüft explizit vor automatisch, weil ein
    expliziter Eintrag den automatischen überschreibt (siehe sortiment())."""
    fuer_sortiment = await sortiment(campaign_id, haendler_id)
    for eintrag in fuer_sortiment:
        if eintrag["gegenstandId"] == gegenstand_id:
            return preis_nach_rabatt(eintrag)
    return None


def preis_nach_rabatt(eintrag: dict) -> int:
    """Stückpreis eines Sortiment-Eintrags nach Rabatt, ganzzahlig abgerundet
    (das Frontend rechnet in haendler/warenkorb.ts::stueckpreis genauso)."""
    rabatt = eintrag.get("rabattProzent") or 0
    return eintrag["preis"] * (100 - rabatt) // 100


async def verkauft_hinzufuegen(campaign_id: str, haendler_id: str, gegenstand_id: str, preis: int | None) -> bool:
    """`preis=None` heißt „immer dem aktuellen Vorlagen-Grundpreis folgen"
    (05.11.2026, Mark: Preisänderungen an der Vorlage sollen sich nicht mehr
    nur durch Rausschmeißen+Neu-Hinzufügen im Shop zeigen) — die Kante trägt
    dann gar kein eigenes `preis`, `sortiment()` liest dann live `g.preis`
    (siehe `_EXPLIZIT_FELDER`: `coalesce(r.preis, g.preis)`). Nur ein
    tatsächlich übergebener Wert friert einen Sonderpreis auf dieser einen
    Kante ein."""
    driver = get_driver()
    query = """
        MATCH (o:Ort {id: $shop_id, campaignId: $campaign_id, istShop: true})
        MATCH (g:Gegenstand {id: $gegenstand_id, campaignId: $campaign_id})
        MERGE (o)-[r:VERKAUFT]->(g)
        REMOVE r.preis
        SET r += CASE WHEN $preis IS NULL THEN {} ELSE {preis: $preis} END
        RETURN o.id AS id
    """
    async with driver.session() as session:
        result = await session.run(
            query, campaign_id=campaign_id, shop_id=haendler_id, gegenstand_id=gegenstand_id, preis=preis
        )
        return await result.single() is not None


async def verkauft_entfernen(campaign_id: str, haendler_id: str, gegenstand_id: str) -> bool:
    driver = get_driver()
    query = """
        MATCH (o:Ort {id: $shop_id, campaignId: $campaign_id, istShop: true})
              -[r:VERKAUFT]->(g:Gegenstand {id: $gegenstand_id})
        DELETE r
        RETURN count(r) AS geloescht
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id, shop_id=haendler_id, gegenstand_id=gegenstand_id)
        record = await result.single()
        return bool(record and record["geloescht"])


async def rabatt_setzen(
    campaign_id: str, haendler_id: str, gegenstand_id: str, prozent: int, hinweis: str
) -> bool:
    """Sonderangebot auf einen EXPLIZITEN Sortiment-Eintrag (Rabatt braucht
    eine VERKAUFT-Kante als Träger, siehe schemas.py::SortimentEintrag).
    prozent=0 nimmt den Rabatt wieder weg."""
    driver = get_driver()
    query = """
        MATCH (o:Ort {id: $shop_id, campaignId: $campaign_id, istShop: true})
              -[r:VERKAUFT]->(g:Gegenstand {id: $gegenstand_id})
        SET r.rabattProzent = $prozent, r.rabattHinweis = $hinweis
        RETURN count(r) AS gesetzt
    """
    async with driver.session() as session:
        result = await session.run(
            query,
            campaign_id=campaign_id,
            shop_id=haendler_id,
            gegenstand_id=gegenstand_id,
            prozent=prozent,
            hinweis=hinweis,
        )
        record = await result.single()
        return bool(record and record["gesetzt"])


# --- Bestellungen (digitaler Shop) ------------------------------------------
#
# Ein digitaler Kauf (Vertriebsart DIGITAL) übergibt die Ware nicht sofort —
# stattdessen entsteht eine Bestellung, die SL löst die Lieferung manuell per
# Knopf aus (kein fester Termin, Marks Vorgabe 24.09.2026). Eigener
# Node-Typ statt Wiederverwendung von :Verhandlung — eine Bestellung hat
# keinen Annehmen/Ablehnen-Schritt (Kapital ist beim Bestellen schon weg),
# nur einen Status offen->geliefert.

_BESTELLUNG_FELDER = """
    b.id AS id, b.haendlerId AS haendlerId, b.haendlerName AS haendlerName,
    b.kaeuferPersonId AS kaeuferPersonId, b.gegenstandId AS gegenstandId,
    b.gegenstandName AS gegenstandName, b.preis AS preis, b.status AS status,
    b.bestelltAm AS bestelltAm, b.geliefertAm AS geliefertAm,
    coalesce(b.anzahl, 1) AS anzahl
"""


def _jetzt() -> str:
    return datetime.now(timezone.utc).isoformat()


def _decode_bestellung(record: dict) -> dict:
    b = dict(record)
    b["status"] = b.get("status") or "OFFEN"
    b["geliefertAm"] = b.get("geliefertAm") or ""
    b["anzahl"] = int(b.get("anzahl") or 1)
    return b


async def bestellung_anlegen(
    campaign_id: str,
    haendler_id: str,
    haendler_name: str,
    kaeufer_person_id: str,
    gegenstand_id: str,
    gegenstand_name: str,
    preis: int,
    anzahl: int = 1,
) -> dict:
    """`preis` ist der Gesamtpreis der Bestellung, `anzahl` die Stückzahl
    (20.11.2026) — die Lieferung übergibt später einen Stapel dieser Größe."""
    driver = get_driver()
    query = f"""
        MATCH (c:Campaign {{id: $campaign_id}})
        CREATE (b:Bestellung {{
            id: $bid, campaignId: $campaign_id,
            haendlerId: $haendler_id, haendlerName: $haendler_name,
            kaeuferPersonId: $kaeufer_person_id,
            gegenstandId: $gegenstand_id, gegenstandName: $gegenstand_name,
            preis: $preis, anzahl: $anzahl, status: 'OFFEN', bestelltAm: $jetzt, geliefertAm: ''
        }})
        CREATE (c)-[:HAT_BESTELLUNG]->(b)
        RETURN {_BESTELLUNG_FELDER}
    """
    async with driver.session() as session:
        result = await session.run(
            query,
            campaign_id=campaign_id,
            bid=str(uuid.uuid4()),
            haendler_id=haendler_id,
            haendler_name=haendler_name,
            kaeufer_person_id=kaeufer_person_id,
            gegenstand_id=gegenstand_id,
            gegenstand_name=gegenstand_name,
            preis=preis,
            anzahl=anzahl,
            jetzt=_jetzt(),
        )
        record = await result.single()
        return _decode_bestellung(dict(record))


async def offene_bestellungen(campaign_id: str) -> list[dict]:
    """Alle offenen Bestellungen dieser Kampagne — für die SL-Liste mit dem
    'Jetzt liefern'-Knopf (alle Händler zusammen, nicht pro Händler gescoped,
    da die SL global den Überblick behalten soll)."""
    driver = get_driver()
    query = f"""
        MATCH (b:Bestellung {{campaignId: $campaign_id, status: 'OFFEN'}})
        RETURN {_BESTELLUNG_FELDER}
        ORDER BY b.bestelltAm ASC
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id)
        return [_decode_bestellung(dict(r)) async for r in result]


async def bestellungen_fuer_person(campaign_id: str, person_id: str) -> list[dict]:
    """Eigene Bestellungen (offen + geliefert) — für die Spieler-Ansicht im
    Online-Shop, damit sichtbar ist, was noch unterwegs ist."""
    driver = get_driver()
    query = f"""
        MATCH (b:Bestellung {{campaignId: $campaign_id, kaeuferPersonId: $person_id}})
        RETURN {_BESTELLUNG_FELDER}
        ORDER BY b.bestelltAm DESC
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id, person_id=person_id)
        return [_decode_bestellung(dict(r)) async for r in result]


async def bestellung_hole(campaign_id: str, bestellung_id: str) -> dict | None:
    driver = get_driver()
    query = f"""
        MATCH (b:Bestellung {{id: $bid, campaignId: $campaign_id}})
        RETURN {_BESTELLUNG_FELDER}
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id, bid=bestellung_id)
        record = await result.single()
        return _decode_bestellung(dict(record)) if record else None


async def bestellung_liefern(campaign_id: str, bestellung_id: str) -> dict | None:
    driver = get_driver()
    query = f"""
        MATCH (b:Bestellung {{id: $bid, campaignId: $campaign_id, status: 'OFFEN'}})
        SET b.status = 'GELIEFERT', b.geliefertAm = $jetzt
        RETURN {_BESTELLUNG_FELDER}
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id, bid=bestellung_id, jetzt=_jetzt())
        record = await result.single()
        return _decode_bestellung(dict(record)) if record else None


# --- KI-Alltagsgegenstand-Wünsche (24.09.2026) -------------------------------
#
# Ein Spieler fragt einen Verkäufer nach etwas, das nicht im Sortiment steht
# (Marks Beispiel: Panzerklebeband) — die KI (siehe alltagswunsch.py) schätzt
# Preis+Typ, die SL bestätigt oder lehnt ab. Eigener Node-Typ statt
# Wiederverwendung von :Verhandlung: das ist kein Preis-Feilschen um ein
# bekanntes Sortiment-Stück, sondern eine neue Ware, die es beim Händler noch
# gar nicht gibt — und die KI kann schon VOR der SL automatisch ablehnen
# (AUTO_ABGELEHNT), das passt nicht ins Verhandlungs-Statusmodell
# (OFFEN/ANGENOMMEN/ABGELEHNT).

_ALLTAGSWUNSCH_FELDER = """
    w.id AS id, w.haendlerId AS haendlerId, w.haendlerName AS haendlerName,
    w.spielerPersonId AS spielerPersonId, w.text AS text, w.status AS status,
    w.vorschlagName AS vorschlagName, w.vorschlagTyp AS vorschlagTyp,
    w.vorschlagBeschreibung AS vorschlagBeschreibung, w.vorschlagPreis AS vorschlagPreis,
    w.ablehnungsGrund AS ablehnungsGrund, w.gegenstandId AS gegenstandId,
    w.erstelltAm AS erstelltAm, w.beantwortetAm AS beantwortetAm
"""


def _decode_alltagswunsch(record: dict) -> dict:
    w = dict(record)
    w["status"] = w.get("status") or "OFFEN"
    w["vorschlagBeschreibung"] = w.get("vorschlagBeschreibung") or ""
    w["ablehnungsGrund"] = w.get("ablehnungsGrund") or ""
    w["gegenstandId"] = w.get("gegenstandId") or None
    w["beantwortetAm"] = w.get("beantwortetAm") or ""
    return w


async def alltagswunsch_anlegen(
    campaign_id: str,
    haendler_id: str,
    haendler_name: str,
    spieler_person_id: str,
    text: str,
    status: str,
    vorschlag_name: str,
    vorschlag_typ: str,
    vorschlag_beschreibung: str,
    vorschlag_preis: int,
    ablehnungs_grund: str,
) -> dict:
    driver = get_driver()
    query = f"""
        MATCH (c:Campaign {{id: $campaign_id}})
        CREATE (w:Alltagswunsch {{
            id: $wid, campaignId: $campaign_id,
            haendlerId: $haendler_id, haendlerName: $haendler_name,
            spielerPersonId: $spieler_person_id, text: $text, status: $status,
            vorschlagName: $vorschlag_name, vorschlagTyp: $vorschlag_typ,
            vorschlagBeschreibung: $vorschlag_beschreibung, vorschlagPreis: $vorschlag_preis,
            ablehnungsGrund: $ablehnungs_grund, gegenstandId: '',
            erstelltAm: $jetzt, beantwortetAm: ''
        }})
        CREATE (c)-[:HAT_ALLTAGSWUNSCH]->(w)
        RETURN {_ALLTAGSWUNSCH_FELDER}
    """
    async with driver.session() as session:
        result = await session.run(
            query,
            campaign_id=campaign_id,
            wid=str(uuid.uuid4()),
            haendler_id=haendler_id,
            haendler_name=haendler_name,
            spieler_person_id=spieler_person_id,
            text=text,
            status=status,
            vorschlag_name=vorschlag_name,
            vorschlag_typ=vorschlag_typ,
            vorschlag_beschreibung=vorschlag_beschreibung,
            vorschlag_preis=vorschlag_preis,
            ablehnungs_grund=ablehnungs_grund,
            jetzt=_jetzt(),
        )
        record = await result.single()
        return _decode_alltagswunsch(dict(record))


async def alltagswunsch_hole(campaign_id: str, wunsch_id: str) -> dict | None:
    driver = get_driver()
    query = f"""
        MATCH (w:Alltagswunsch {{id: $wid, campaignId: $campaign_id}})
        RETURN {_ALLTAGSWUNSCH_FELDER}
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id, wid=wunsch_id)
        record = await result.single()
        return _decode_alltagswunsch(dict(record)) if record else None


async def alltagswuensche_offen(campaign_id: str) -> list[dict]:
    """Für die SL-Liste — nur echte Entscheidungen (AUTO_ABGELEHNT braucht
    sie nicht zu sehen, das war schon erledigt)."""
    driver = get_driver()
    query = f"""
        MATCH (w:Alltagswunsch {{campaignId: $campaign_id, status: 'OFFEN'}})
        RETURN {_ALLTAGSWUNSCH_FELDER}
        ORDER BY w.erstelltAm ASC
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id)
        return [_decode_alltagswunsch(dict(r)) async for r in result]


async def alltagswuensche_fuer_person(campaign_id: str, person_id: str) -> list[dict]:
    """Eigene Wünsche (alle Status) — Spieler-Ansicht, damit sichtbar ist,
    was gerade geprüft wird oder wie entschieden wurde."""
    driver = get_driver()
    query = f"""
        MATCH (w:Alltagswunsch {{campaignId: $campaign_id, spielerPersonId: $person_id}})
        RETURN {_ALLTAGSWUNSCH_FELDER}
        ORDER BY w.erstelltAm DESC
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id, person_id=person_id)
        return [_decode_alltagswunsch(dict(r)) async for r in result]


async def alltagswunsch_antwort(
    campaign_id: str, wunsch_id: str, status: str, ablehnungs_grund: str, gegenstand_id: str | None
) -> dict | None:
    driver = get_driver()
    query = f"""
        MATCH (w:Alltagswunsch {{id: $wid, campaignId: $campaign_id, status: 'OFFEN'}})
        SET w.status = $status, w.ablehnungsGrund = $ablehnungs_grund,
            w.gegenstandId = $gegenstand_id, w.beantwortetAm = $jetzt
        RETURN {_ALLTAGSWUNSCH_FELDER}
    """
    async with driver.session() as session:
        result = await session.run(
            query,
            campaign_id=campaign_id,
            wid=wunsch_id,
            status=status,
            ablehnungs_grund=ablehnungs_grund,
            gegenstand_id=gegenstand_id or "",
            jetzt=_jetzt(),
        )
        record = await result.single()
        return _decode_alltagswunsch(dict(record)) if record else None


async def tutorial_kapital_schreiben(campaign_id: str, person_id: str, vermoegen: int) -> dict | None:
    """Setzt kapital auf Vermögen minus bereits ausgegeben, in EINER Anweisung.

    Liest `tutorialAusgegeben` nicht vorher in Python — sonst gewinnt ein
    langsamer Regler-Request, der vor dem Kauf loslief, und legt das Geld
    wieder drauf. None, wenn die Person fehlt. `gedeckt` ist falsch, wenn
    die Regler das schon Ausgegebene unterschreiten; dann bleibt kapital
    unangetastet.
    """
    driver = get_driver()
    query = """
        MATCH (p:Person {id: $person_id, campaignId: $campaign_id})
        WITH p, coalesce(p.tutorialAusgegeben, 0) AS ausgegeben, $vermoegen AS vermoegen
        WITH p, ausgegeben, vermoegen, vermoegen >= ausgegeben AS gedeckt
        SET p.kapital = CASE WHEN gedeckt THEN vermoegen - ausgegeben ELSE p.kapital END,
            p.kapitalBasis = CASE WHEN gedeckt THEN vermoegen - ausgegeben ELSE p.kapitalBasis END
        RETURN gedeckt, ausgegeben, p.kapital AS kapital
    """
    async with driver.session() as session:
        result = await session.run(
            query, campaign_id=campaign_id, person_id=person_id, vermoegen=vermoegen
        )
        record = await result.single()
    if record is None:
        return None
    return {
        "gedeckt": bool(record["gedeckt"]),
        "ausgegeben": int(record["ausgegeben"]),
        "kapital": int(record["kapital"] or 0),
    }


async def tutorial_ausgabe_buchen(campaign_id: str, person_id: str, preis: int) -> dict | None:
    """Zieht den Kaufpreis ab und zählt ihn in derselben Anweisung dazu.

    None, wenn das Guthaben nicht reicht oder die Person fehlt.
    """
    driver = get_driver()
    query = """
        MATCH (p:Person {id: $person_id, campaignId: $campaign_id})
        WHERE coalesce(p.kapital, 0) >= $preis
        SET p.kapital = coalesce(p.kapital, 0) - $preis,
            p.kapitalBasis = coalesce(p.kapital, 0) - $preis,
            p.tutorialAusgegeben = coalesce(p.tutorialAusgegeben, 0) + $preis
        RETURN p.kapital AS kapital, p.tutorialAusgegeben AS ausgegeben
    """
    async with driver.session() as session:
        result = await session.run(
            query, campaign_id=campaign_id, person_id=person_id, preis=preis
        )
        record = await result.single()
    if record is None:
        return None
    return {"kapital": int(record["kapital"]), "ausgegeben": int(record["ausgegeben"])}


async def tutorial_ausgabe_erstatten(campaign_id: str, person_id: str, preis: int) -> None:
    """Macht eine Buchung rückgängig, wenn die Ware danach nicht ankam."""
    await tutorial_rueckerstatten(campaign_id, person_id, preis)


async def tutorial_rueckerstatten(campaign_id: str, person_id: str, preis: int) -> dict | None:
    """Legt höchstens so viel zurück, wie als Ausgabe gezählt wurde."""
    driver = get_driver()
    query = """
        MATCH (p:Person {id: $person_id, campaignId: $campaign_id})
        WITH p, coalesce(p.tutorialAusgegeben, 0) AS alt
        WITH p, alt, CASE WHEN alt < $preis THEN alt ELSE $preis END AS rueck
        SET p.kapital = coalesce(p.kapital, 0) + rueck,
            p.kapitalBasis = coalesce(p.kapital, 0) + rueck,
            p.tutorialAusgegeben = alt - rueck
        RETURN rueck, p.kapital AS kapital, p.tutorialAusgegeben AS ausgegeben
    """
    async with driver.session() as session:
        result = await session.run(
            query, campaign_id=campaign_id, person_id=person_id, preis=preis
        )
        record = await result.single()
    if record is None:
        return None
    return {
        "rueck": int(record["rueck"]),
        "kapital": int(record["kapital"]),
        "ausgegeben": int(record["ausgegeben"]),
    }


async def besitzer_loesen(campaign_id: str, item_id: str) -> bool:
    """Nimmt nur die Besitzer-Kante weg, ohne das Stück zur Vorlage zu machen."""
    driver = get_driver()
    query = """
        MATCH (p:Person)-[r:BESITZT]->(g:Gegenstand {id: $item_id, campaignId: $campaign_id})
        DELETE r
        RETURN g.id AS id
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id, item_id=item_id)
        return await result.single() is not None


async def shop_hat_vorlage_namens(campaign_id: str, shop_id: str, name: str) -> bool:
    """True, wenn der Laden eine Vorlage dieses Namens führt — dann ist das
    zurückgegebene Stück eine Kopie und darf weg."""
    driver = get_driver()
    query = """
        MATCH (o:Ort {id: $shop_id, campaignId: $campaign_id, istShop: true})
              -[:VERKAUFT]->(g:Gegenstand {istVorlage: true, name: $name})
        RETURN g.id AS id
        LIMIT 1
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id, shop_id=shop_id, name=name)
        return await result.single() is not None


# --- Tierladen: Pets im Sortiment (18.11.2026) -------------------------------
#
# Mark: ein Laden soll auch fertig gebaute Critter verkaufen können, wie bei
# "Tieren und Tiernahrung" im echten Leben. Die SL baut den Critter komplett
# fertig (voller Bogen, Begleiter-Verwaltung) OHNE ihn an einen Spieler zu
# binden, und hängt ihn über dieselbe `VERKAUFT`-Kante wie ein Unikat-
# Gegenstand an den Laden — nur das Ziel ist ein `Person{istCritter:true}`
# statt ein `Gegenstand`. Der Kauf erzeugt eine `BEGLEITET`-Kante statt einer
# `BESITZT`-Kante (siehe haendler/uebergabe.py::critter_uebergeben).


async def pets_sortiment(campaign_id: str, haendler_id: str) -> list[dict]:
    """Critter, die dieser Laden gerade im Angebot hat."""
    driver = get_driver()
    query = """
        MATCH (o:Ort {id: $shop_id, campaignId: $campaign_id, istShop: true})
              -[r:VERKAUFT]->(c:Person {istCritter: true})
        WHERE NOT coalesce(c.geloescht, false)
        RETURN c.id AS critterId, c.name AS name, coalesce(c.bildUrl, '') AS bildUrl,
               coalesce(c.petArt, '') AS petArt, coalesce(r.preis, 0) AS preis
        ORDER BY c.name
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id, shop_id=haendler_id)
        return [dict(r) async for r in result]


async def pet_verkaufen(campaign_id: str, haendler_id: str, critter_id: str, preis: int) -> bool:
    """Hängt einen besitzerlosen Critter als Ware an den Laden.

    Erlaubt bewusst auch einen Critter, der schon einem anderen Laden
    gehört (MERGE auf dieselbe Kante dort wäre ein anderer Ort) — zwei Läden
    könnten denselben Critter führen; das ist eine spätere SL-Entscheidung,
    keine technische Sperre hier (siehe Notiz im Wiki).
    """
    driver = get_driver()
    query = """
        MATCH (o:Ort {id: $shop_id, campaignId: $campaign_id, istShop: true})
        MATCH (c:Person {id: $critter_id, campaignId: $campaign_id, istCritter: true})
        WHERE NOT coalesce(c.geloescht, false)
        MERGE (o)-[r:VERKAUFT]->(c)
        SET r.preis = $preis
        RETURN o.id AS id
    """
    async with driver.session() as session:
        result = await session.run(
            query, campaign_id=campaign_id, shop_id=haendler_id, critter_id=critter_id, preis=max(0, preis)
        )
        return await result.single() is not None


async def pet_aus_sortiment_entfernen(campaign_id: str, haendler_id: str, critter_id: str) -> bool:
    driver = get_driver()
    query = """
        MATCH (o:Ort {id: $shop_id, campaignId: $campaign_id, istShop: true})
              -[r:VERKAUFT]->(c:Person {id: $critter_id})
        DELETE r
        RETURN count(r) AS geloescht
    """
    async with driver.session() as session:
        result = await session.run(query, campaign_id=campaign_id, shop_id=haendler_id, critter_id=critter_id)
        record = await result.single()
        return bool(record and record["geloescht"])


async def pet_regal_raeumen(campaign_id: str, critter_id: str) -> None:
    """Nimmt den Critter aus jedem Laden-Angebot (nach dem Verkauf)."""
    driver = get_driver()
    query = """
        MATCH (:Ort {campaignId: $campaign_id})-[r:VERKAUFT]->(c:Person {id: $critter_id, campaignId: $campaign_id})
        DELETE r
    """
    async with driver.session() as session:
        await session.run(query, campaign_id=campaign_id, critter_id=critter_id)
