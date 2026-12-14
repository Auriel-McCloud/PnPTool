"""Kartennebel (14.12.2026): unerkundet dunkel, erkundet gedimmt, Sicht hell.

Reine Geometrie in `battlemap/sicht.py` plus `kampf/routes.py::_nebel` mit
gemocktem Karten-Repository.
"""

import asyncio
import math

from app.battlemap import repository as karten_repo
from app.battlemap.hex import felder_im_rechteck
from app.battlemap.sicht import sicht_felder
from app.kampf import routes as kampf_routes


def auge(q, r, blick=0, **extra):
    basis = {"id": f"t{q}{r}", "hexQ": q, "hexR": r, "blickrichtung": blick, "personId": "pc", "besitzerId": None}
    basis.update(extra)
    return basis


def ecke(q, r, i):
    """Hex-Ecke i in Einheiten (wie naechsteEcke im Frontend)."""
    cx = math.sqrt(3) * (q + r / 2)
    cy = 1.5 * r
    w = math.radians(60 * i - 30)
    return cx + math.cos(w), cy + math.sin(w)


FELDER = [(q, r) for q in range(-6, 7) for r in range(-6, 7)]


class TestSichtFelder:
    def test_vorderer_halbkreis_sichtbar_hinten_nicht(self):
        sicht = sicht_felder([auge(0, 0, blick=0)], FELDER, [])
        assert "3,0" in sicht
        assert "-3,0" not in sicht
        assert "0,0" in sicht

    def test_rundumsicht_sieht_hinten(self):
        sicht = sicht_felder([auge(0, 0, blick=0, rundumsicht=True)], FELDER, [])
        assert "-3,0" in sicht

    def test_wand_saum_deckt_erste_reihe_hinter_der_wand_auf(self):
        # Wand auf der Kante zwischen (2,0) und (3,0): West-Kante von (3,0)
        # = Ecken 3 (150°) und 4 (210°).
        ax, ay = ecke(3, 0, 3)
        bx, by = ecke(3, 0, 4)
        # Wand lang genug, dass sie die ganze Reihe abschirmt.
        dx, dy = bx - ax, by - ay
        wand = {"ax": ax - 4 * dx, "ay": ay - 4 * dy, "bx": bx + 4 * dx, "by": by + 4 * dy}
        sicht = sicht_felder([auge(0, 0, blick=0)], FELDER, [wand])
        assert "2,0" in sicht  # vor der Wand
        assert "3,0" in sicht  # direkt hinter der Wand: Saum
        assert "5,0" not in sicht  # weiter hinten: verdeckt

    def test_ohne_saum_endet_sicht_an_der_wand(self):
        ax, ay = ecke(3, 0, 3)
        bx, by = ecke(3, 0, 4)
        dx, dy = bx - ax, by - ay
        wand = {"ax": ax - 4 * dx, "ay": ay - 4 * dy, "bx": bx + 4 * dx, "by": by + 4 * dy}
        sicht = sicht_felder([auge(0, 0, blick=0)], FELDER, [wand], saum=0.0)
        assert "3,0" not in sicht

    def test_mehrere_augen_vereinigt(self):
        sicht = sicht_felder([auge(0, 0, blick=0), auge(0, 1, blick=3)], FELDER, [])
        assert "3,0" in sicht and "-3,1" in sicht


class TestFelderImRechteck:
    def test_deckt_bild_ab(self):
        felder = set(felder_im_rechteck(480, 300, 48, 0, 0))
        assert (0, 0) in felder
        assert (5, 0) in felder  # ~83px Abstand je Feld, Bild 480 breit
        assert (0, 3) in felder or (-1, 3) in felder

    def test_leeres_bild(self):
        assert felder_im_rechteck(0, 300, 48, 0, 0) == []


class TestNebelImKampf:
    def _kampf(self, teilnehmer):
        return {
            "_campaignId": "c",
            "battlemapId": "k",
            "teilnehmer": teilnehmer,
            "_hotDrohnen": [],
            "_npcIds": {"npc"},
            "_waende": [],
        }

    def _karte(self, **extra):
        basis = {
            "bildUrl": "/x.png",
            "bildBreite": 800,
            "bildHoehe": 600,
            "hexGroesse": 48,
            "originX": 0.0,
            "originY": 0.0,
            "waende": [],
        }
        basis.update(extra)
        return basis

    def test_erkundet_waechst_und_bleibt_je_charakter(self, monkeypatch):
        gespeichert: dict = {"alt": ["99,99"]}
        geschrieben = []

        async def holen(cid, kid):
            return self._karte()

        async def erkundet_holen(cid, kid):
            return {k: list(v) for k, v in gespeichert.items()}

        async def erkundet_setzen(cid, kid, daten):
            geschrieben.append(daten)
            gespeichert.clear()
            gespeichert.update(daten)

        monkeypatch.setattr(karten_repo, "holen", holen)
        monkeypatch.setattr(karten_repo, "erkundet_holen", erkundet_holen)
        monkeypatch.setattr(karten_repo, "erkundet_setzen", erkundet_setzen)

        pc = {"id": "a", "hexQ": 2, "hexR": 2, "blickrichtung": 0, "personId": "pc", "besitzerId": None}
        drohne = {"id": "d", "hexQ": 4, "hexR": 4, "blickrichtung": 3, "personId": "dr", "besitzerId": "pc"}
        npc = {"id": "n", "hexQ": 6, "hexR": 2, "blickrichtung": 3, "personId": "npc", "besitzerId": None}
        ergebnis = asyncio.run(kampf_routes._nebel(self._kampf([pc, drohne, npc])))
        assert ergebnis is not None
        sicht, erkundet = ergebnis
        assert set(sicht) == {"pc"}  # Drohne zählt zum Besitzer, NPC bekommt nichts
        assert "2,2" in sicht["pc"] and "4,4" in sicht["pc"]
        assert set(sicht["pc"]) <= set(erkundet["pc"])
        assert erkundet["alt"] == ["99,99"]  # fremder Charakter bleibt unangetastet

        # Umdrehen: altes Sichtfeld bleibt erkundet, ist aber nicht mehr Sicht.
        vorher = set(sicht["pc"])
        pc2 = dict(pc, blickrichtung=3)
        ergebnis2 = asyncio.run(kampf_routes._nebel(self._kampf([pc2])))
        assert ergebnis2 is not None
        sicht2, erkundet2 = ergebnis2
        assert vorher <= set(erkundet2["pc"])
        assert set(sicht2["pc"]) != vorher

        # Nichts Neues gesehen: kein Schreibzugriff.
        anzahl = len(geschrieben)
        asyncio.run(kampf_routes._nebel(self._kampf([pc2])))
        assert len(geschrieben) == anzahl

    def test_ohne_kartenbild_kein_nebel(self, monkeypatch):
        async def holen(cid, kid):
            return self._karte(bildUrl="", bildBreite=None)

        monkeypatch.setattr(karten_repo, "holen", holen)
        assert asyncio.run(kampf_routes._nebel(self._kampf([]))) is None
