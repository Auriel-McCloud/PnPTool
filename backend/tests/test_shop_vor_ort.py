"""Shop vor Ort (10.12.2026, Mark): Spieler kaufen in einem Laden vor Ort nur,
solange ihre Party dort steht — vorher reichte die Sichtbarkeit des Ladens,
und man konnte von überall weiter einkaufen.

Echte Neo4j-Abfragen (dev-Container), Routen-Funktionen direkt mit Viewer.
"""

import asyncio
import uuid
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException

from app.auth.dependencies import Viewer
from app.db.neo4j_driver import close_driver, get_driver
from app.ereignisprotokoll import hooks
from app.haendler import alltagswunsch
from app.haendler import repository as haendler_repository
from app.haendler.routes import alle, alltagswunsch_stellen, einzeln, kaufen, kaufen_warenkorb, pet_kaufen
from app.haendler.schemas import (
    AlltagswunschRequest,
    KaufRequest,
    PetKaufRequest,
    WarenkorbKaufRequest,
    WarenkorbPosition,
)
from app.items import repository as items_repository
from app.items.routes import _create_data
from app.items.schemas import GegenstandCreate


def _run(coro):
    async def wrapped():
        try:
            return await coro
        finally:
            await close_driver()

    return asyncio.run(wrapped())


@pytest.fixture(autouse=True)
def _protokoll_stumm(monkeypatch):
    monkeypatch.setattr(hooks, "handel", AsyncMock())
    monkeypatch.setattr(hooks, "geld", AsyncMock())


async def _welt(vertriebsart: str = "PHYSISCH") -> dict:
    """Kampagne mit Laden, einem anderen Ort, einer Szene (Event) und einer
    Käuferin in einer Party ohne Aufenthaltsort."""
    ids = {k: str(uuid.uuid4()) for k in ("shop", "anderswo", "szene", "pid", "party")}
    ids["cid"] = f"test-shop-vor-ort-{uuid.uuid4()}"
    driver = get_driver()
    async with driver.session() as session:
        await session.run(
            """
            CREATE (c:Campaign {id: $cid, name: 'Vor-Ort-Test'})
            CREATE (o:Ort {
                id: $shop, campaignId: $cid, name: 'Futterkiste',
                istShop: true, istTutorialShop: false, vertriebsart: $art,
                spezialisierung: [], sichtbarkeit: 'ALLE', sichtbarFuer: []
            })
            CREATE (a:Ort {id: $anderswo, campaignId: $cid, name: 'Gasse',
                           sichtbarkeit: 'ALLE', sichtbarFuer: []})
            CREATE (e:Event {id: $szene, campaignId: $cid, title: 'Szene 1',
                             sichtbarkeit: 'ALLE', sichtbarFuer: []})
            CREATE (p:Person {
                id: $pid, campaignId: $cid, name: 'Käuferin', personType: 'PC',
                kapital: 100, rasse: '', erstellungAbgeschlossen: true,
                tutorialAusgegeben: 0, sichtbarkeit: 'ALLE', sichtbarFuer: []
            })
            CREATE (pa:Party {id: $party, campaignId: $cid, name: 'Squad', aktiv: true})
            CREATE (p)-[:MITGLIED_VON]->(pa)
            CREATE (c)-[:HAT_ENTITAET]->(o)
            """,
            art=vertriebsart,
            **ids,
        )
    body = GegenstandCreate(name="Seil", typ="Sonstiges", preis=10, automatischImShop=False,
                            einzigartig=False, hatMenge=False)
    g = await items_repository.create_gegenstand(ids["cid"], None, _create_data(body, True, "GM", []))
    assert await haendler_repository.verkauft_hinzufuegen(ids["cid"], ids["shop"], g["id"], None)
    ids["seil"] = g["id"]
    return ids


async def _party_nach(w: dict, ziel_id: str | None) -> None:
    driver = get_driver()
    async with driver.session() as session:
        await session.run("MATCH (:Party {id: $party})-[r:BEFINDET_SICH_AN]->() DELETE r", party=w["party"])
        if ziel_id:
            await session.run(
                "MATCH (pa:Party {id: $party}), (z {id: $ziel}) CREATE (pa)-[:BEFINDET_SICH_AN]->(z)",
                party=w["party"],
                ziel=ziel_id,
            )


async def _verbinden(a: str, b: str) -> None:
    driver = get_driver()
    async with driver.session() as session:
        await session.run(
            "MATCH (x {id: $a}), (y {id: $b}) CREATE (x)-[:VERBINDUNG {typ: 'Ort'}]->(y)", a=a, b=b
        )


async def _kapital(w: dict) -> int:
    driver = get_driver()
    async with driver.session() as session:
        r = await session.run("MATCH (p:Person {id: $pid}) RETURN p.kapital AS k", pid=w["pid"])
        return (await r.single())["k"]


async def _weg(cid: str) -> None:
    driver = get_driver()
    async with driver.session() as session:
        await session.run("MATCH (n {campaignId: $cid}) DETACH DELETE n", cid=cid)
        await session.run("MATCH (c:Campaign {id: $cid}) DETACH DELETE c", cid=cid)


def _spieler(w: dict) -> Viewer:
    return Viewer(role="PLAYER", person_id=w["pid"])


async def _kaufen_scheitert(w: dict) -> None:
    with pytest.raises(HTTPException) as fehler:
        await kaufen(w["cid"], w["shop"], KaufRequest(gegenstandId=w["seil"]), _spieler(w))
    assert fehler.value.status_code == 409
    assert "nur vor Ort" in fehler.value.detail
    korb = WarenkorbKaufRequest(positionen=[WarenkorbPosition(gegenstandId=w["seil"], anzahl=1)])
    with pytest.raises(HTTPException) as fehler:
        await kaufen_warenkorb(w["cid"], w["shop"], korb, _spieler(w))
    assert fehler.value.status_code == 409
    assert await _kapital(w) == 100


def test_ohne_aufenthaltsort_kein_kauf():
    async def szenario():
        w = await _welt()
        try:
            await _kaufen_scheitert(w)
            assert (await einzeln(w["cid"], w["shop"], _spieler(w)))["vorOrt"] is False
        finally:
            await _weg(w["cid"])

    _run(szenario())


def test_party_woanders_kein_kauf_und_alle_meldet_es():
    async def szenario():
        w = await _welt()
        try:
            await _party_nach(w, w["anderswo"])
            await _kaufen_scheitert(w)
            liste = await alle(w["cid"], _spieler(w))
            assert [h["vorOrt"] for h in liste if h["id"] == w["shop"]] == [False]
        finally:
            await _weg(w["cid"])

    _run(szenario())


def test_party_im_laden_kauft_und_nach_dem_weggehen_nicht_mehr():
    async def szenario():
        w = await _welt()
        try:
            await _party_nach(w, w["shop"])
            assert (await einzeln(w["cid"], w["shop"], _spieler(w)))["vorOrt"] is True
            antwort = await kaufen(w["cid"], w["shop"], KaufRequest(gegenstandId=w["seil"]), _spieler(w))
            assert antwort.kapitalNeu == 90
            await _party_nach(w, w["anderswo"])
            with pytest.raises(HTTPException) as fehler:
                await kaufen(w["cid"], w["shop"], KaufRequest(gegenstandId=w["seil"]), _spieler(w))
            assert fehler.value.status_code == 409
            assert await _kapital(w) == 90
        finally:
            await _weg(w["cid"])

    _run(szenario())


def test_szene_mit_verbindung_zum_laden_zaehlt_als_vor_ort():
    async def szenario():
        w = await _welt()
        try:
            await _party_nach(w, w["szene"])
            await _kaufen_scheitert(w)  # Szene ohne Verbindung zum Laden
            await _verbinden(w["shop"], w["szene"])
            antwort = await kaufen(w["cid"], w["shop"], KaufRequest(gegenstandId=w["seil"]), _spieler(w))
            assert antwort.kapitalNeu == 90
        finally:
            await _weg(w["cid"])

    _run(szenario())


def test_verbindung_zwischen_zwei_orten_zaehlt_nicht():
    async def szenario():
        w = await _welt()
        try:
            await _party_nach(w, w["anderswo"])
            await _verbinden(w["shop"], w["anderswo"])
            await _kaufen_scheitert(w)
        finally:
            await _weg(w["cid"])

    _run(szenario())


def test_sl_kauft_fuer_abwesende_spielerin():
    async def szenario():
        w = await _welt()
        try:
            gm = Viewer(role="GM", person_id=None)
            antwort = await kaufen(w["cid"], w["shop"], KaufRequest(gegenstandId=w["seil"], kaeuferPersonId=w["pid"]), gm)
            assert antwort.kapitalNeu == 90
            assert (await einzeln(w["cid"], w["shop"], gm))["vorOrt"] is None
        finally:
            await _weg(w["cid"])

    _run(szenario())


def test_online_laden_geht_von_ueberall():
    async def szenario():
        w = await _welt("DIGITAL")
        try:
            antwort = await kaufen(w["cid"], w["shop"], KaufRequest(gegenstandId=w["seil"]), _spieler(w))
            assert antwort.bestellung is not None
            assert (await einzeln(w["cid"], w["shop"], _spieler(w)))["vorOrt"] is None
            assert [h["vorOrt"] for h in await alle(w["cid"], _spieler(w)) if h["id"] == w["shop"]] == [None]
        finally:
            await _weg(w["cid"])

    _run(szenario())


def test_tierladen_und_alltagswunsch_nur_vor_ort(monkeypatch):
    ki = AsyncMock()
    monkeypatch.setattr(alltagswunsch, "wunsch_erstellen", ki)

    async def szenario():
        w = await _welt()
        try:
            with pytest.raises(HTTPException) as fehler:
                await pet_kaufen(w["cid"], w["shop"], PetKaufRequest(critterId="egal"), _spieler(w))
            assert fehler.value.status_code == 409
            with pytest.raises(HTTPException) as fehler:
                await alltagswunsch_stellen(w["cid"], w["shop"], AlltagswunschRequest(text="Klebeband"), _spieler(w))
            assert fehler.value.status_code == 409
            ki.assert_not_awaited()
        finally:
            await _weg(w["cid"])

    _run(szenario())
