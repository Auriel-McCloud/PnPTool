"""Letzte Sicht auf der Battlemap, ohne Datenbank.

Vorne sind drei von sechs Hex-Richtungen. Dahinter bleibt der Stand vom
letzten Hinsehen, drei Kampfrunden lang, auch hinter Wänden und nach
eigener Bewegung. Versteckt schlägt den Kegel. Rundumsicht sieht immer
den aktuellen Stand. Die Party teilt die Augen nicht.
"""

import math

from app.battlemap.hex import NACHBARN_DELTA

# Felder, die ein Spieler von einem Token sehen darf. Keine Wahrheit
# außerhalb der eigenen Augen.
SICHT_FELDER = (
    "id",
    "name",
    "personId",
    "personType",
    "begleiterId",
    "hexQ",
    "hexR",
    "hexDrehung",
    "bildUrl",
    "istGross",
    "istDrohne",
    "istFahrzeug",
    "istCritter",
    "besitzerId",
    "blickrichtung",
    "rundumsicht",
    "versteckt",
    "veraltet",
)


def sektor(von_q: int, von_r: int, nach_q: int, nach_r: int) -> int | None:
    """Hex-Richtung 0–5 vom Beobachter zum Ziel. None = dasselbe Feld."""
    dq, dr = nach_q - von_q, nach_r - von_r
    if dq == 0 and dr == 0:
        return None
    dx, dz = dq, dr
    dy = -dx - dz
    best_i = 0
    best = None
    for i, (nq, nr) in enumerate(NACHBARN_DELTA):
        nx, nz = nq, nr
        ny = -nx - nz
        punkt = dx * nx + dy * ny + dz * nz
        if best is None or punkt > best:
            best = punkt
            best_i = i
    return best_i


def vorderkegel(blick: int) -> set[int]:
    """Drei von sechs: die Blickrichtung und die beiden Nachbarn."""
    b = int(blick) % 6
    return {(b - 1) % 6, b, (b + 1) % 6}


def gehoert(token: dict, person_id: str | None) -> bool:
    if not person_id:
        return False
    if token.get("personId") == person_id:
        return True
    return token.get("besitzerId") == person_id


def ist_auge(token: dict, person_id: str | None) -> bool:
    """Wessen Sensoren zählen. Ein Hot-Körper ist ausgestiegen, die Drohne sieht."""
    if token.get("hotKoerper"):
        return False
    return gehoert(token, person_id)


def zentrum(q: float, r: float) -> tuple[float, float]:
    """Hex-Mitte in Einheiten, unabhängig von Pixelgröße und Ursprung."""
    return (math.sqrt(3) * (q + r / 2), 1.5 * r)


def _orientierung(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def segmente_kreuzen(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float], d: tuple[float, float]) -> bool:
    """Echte Kreuzung. Ein bloßes Antippen der Enden blockiert nicht."""
    eps = 1e-8
    d1 = _orientierung(c, d, a)
    d2 = _orientierung(c, d, b)
    d3 = _orientierung(a, b, c)
    d4 = _orientierung(a, b, d)
    if abs(d1) < eps or abs(d2) < eps or abs(d3) < eps or abs(d4) < eps:
        return False
    return (d1 > 0) != (d2 > 0) and (d3 > 0) != (d4 > 0)


def blockiert(von_q: int, von_r: int, nach_q: int, nach_r: int, waende: list[dict] | None) -> bool:
    """Schneidet die Sichtlinie eine Wand? Dasselbe Feld bleibt frei."""
    if not waende or (von_q == nach_q and von_r == nach_r):
        return False
    a = zentrum(von_q, von_r)
    b = zentrum(nach_q, nach_r)
    for wand in waende:
        try:
            c = (float(wand["ax"]), float(wand["ay"]))
            d = (float(wand["bx"]), float(wand["by"]))
        except (KeyError, TypeError, ValueError):
            continue
        if segmente_kreuzen(a, b, c, d):
            return True
    return False


def im_kegel(auge: dict, ziel: dict) -> bool:
    """Vorderer Halbkreis, oder rundum. Noch ohne Wand."""
    if auge.get("hexQ") is None or ziel.get("hexQ") is None:
        return False
    if auge.get("rundumsicht"):
        return True
    richtung = sektor(int(auge["hexQ"]), int(auge["hexR"]), int(ziel["hexQ"]), int(ziel["hexR"]))
    if richtung is None:
        return True
    return richtung in vorderkegel(int(auge.get("blickrichtung") or 0))


def sieht_live(auge: dict, ziel: dict, waende: list[dict] | None = None) -> bool:
    """Kegel oder Rundumsicht, und keine Wand dazwischen."""
    if not im_kegel(auge, ziel):
        return False
    return not blockiert(int(auge["hexQ"]), int(auge["hexR"]), int(ziel["hexQ"]), int(ziel["hexR"]), waende)


def _schnappschuss(token: dict) -> dict:
    return {feld: token.get(feld) for feld in SICHT_FELDER if feld != "veraltet"}


# Wie der EW-Bonus: die Runde des letzten echten Hinsehens und zwei weitere.
ERINNERUNG_RUNDEN = 3


def _stempel(runde: int | None) -> dict:
    if runde is None:
        return {}
    return {"gesehenRunde": int(runde)}


def erinnerung_vorbei(snap: dict | None, runde: int | None) -> bool:
    """Physische Erinnerung älter als drei Kampfrunden.

    Matrix-Ping hält bis zum nächsten Blick oder Ping, nicht nach Runden.
    Ohne Runde oder ohne Stempel kein Verfall: Altbestand wird beim nächsten
    ``aktualisiere`` gestempelt, Tests ohne Kampfzähler bleiben stabil.
    """
    if runde is None or not isinstance(snap, dict) or snap.get("matrixGeortet"):
        return False
    gesehen = snap.get("gesehenRunde")
    if gesehen is None:
        return False
    return int(runde) > int(gesehen) + (ERINNERUNG_RUNDEN - 1)


def start_speicher(teilnehmer: list[dict], waende: list[dict] | None = None, runde: int | None = None) -> dict:
    """Kampfbeginn: jedes Auge kennt den Stand, den es sehen kann. Wände auch bei Rundumsicht."""
    augen = [t for t in teilnehmer if not t.get("zusatzzug") and t.get("hexQ") is not None]
    speicher: dict = {}
    for auge in augen:
        kontrolleur = auge.get("besitzerId") or auge.get("personId")
        ged = {}
        for ziel in augen:
            if ziel["id"] != auge["id"] and blockiert(int(auge["hexQ"]), int(auge["hexR"]), int(ziel["hexQ"]), int(ziel["hexR"]), waende):
                continue
            if ziel.get("versteckt") and not gehoert(ziel, kontrolleur):
                continue
            ged[ziel["id"]] = {**_schnappschuss(ziel), **_stempel(runde)}
        speicher[auge["id"]] = ged
    return speicher


def aktualisiere(
    teilnehmer: list[dict],
    speicher: dict | None,
    waende: list[dict] | None = None,
    runde: int | None = None,
) -> dict:
    """Vorderen Halbkreis auffrischen. Hinten bleibt der alte Stand.

    Eine Wand oder die eigene Bewegung löscht die letzte Sichtung nicht.
    Sie bleibt drei Kampfrunden als Erinnerung, auch wenn man hinter die
    Wand geht. Versteckt löscht sofort. Matrix-Ping verfällt nicht an
    Wänden und nicht nach Runden.
    """
    neu = {k: dict(v) for k, v in (speicher or {}).items()}
    augen = [t for t in teilnehmer if not t.get("zusatzzug") and t.get("hexQ") is not None]
    lebendig = {t["id"] for t in augen}
    for auge in augen:
        kontrolleur = auge.get("besitzerId") or auge.get("personId")
        ged = dict(neu.get(auge["id"]) or {})
        for ziel in augen:
            if ziel["id"] == auge["id"]:
                ged[ziel["id"]] = {**_schnappschuss(ziel), **_stempel(runde)}
                continue
            verborgen = bool(ziel.get("versteckt")) and not gehoert(ziel, kontrolleur)
            if im_kegel(auge, ziel):
                if verborgen:
                    ged.pop(ziel["id"], None)
                elif blockiert(int(auge["hexQ"]), int(auge["hexR"]), int(ziel["hexQ"]), int(ziel["hexR"]), waende):
                    vorher = ged.get(ziel["id"])
                    if isinstance(vorher, dict) and vorher.get("matrixGeortet"):
                        # Funkortung, keine Sichtlinie — Wand lässt den Ping stehen.
                        pass
                    elif erinnerung_vorbei(vorher, runde):
                        ged.pop(ziel["id"], None)
                    # sonst: letzte gesehene Position bleibt, auch wenn die
                    # aktuelle hinter einer Wand liegt.
                else:
                    ged[ziel["id"]] = {**_schnappschuss(ziel), **_stempel(runde)}
        for tid, snap in list(ged.items()):
            if tid == auge["id"] or not isinstance(snap, dict) or snap.get("hexQ") is None:
                continue
            if snap.get("matrixGeortet"):
                # Matrix-Ping statt Sichtkontakt: kein Wand-Verfall und kein
                # Drei-Runden-Ablauf. Sonst löscht der nächste Kartenzug den
                # Ping, obwohl die Ortung keine Sichtlinie braucht.
                continue
            if snap.get("gesehenRunde") is None and runde is not None:
                snap = {**snap, "gesehenRunde": int(runde)}
                ged[tid] = snap
            if erinnerung_vorbei(snap, runde):
                ged.pop(tid, None)
        neu[auge["id"]] = {k: v for k, v in ged.items() if k in lebendig}
    return {k: v for k, v in neu.items() if k in lebendig}


def ping(
    teilnehmer: list[dict],
    speicher: dict | None,
    auge_id: str,
) -> dict:
    """Matrix-Ping: EIN Auge aktualisiert seine Erinnerung an ALLE Ziele —
    per Geräte-/Signatur-Ortung im Netz, keine Sichtlinie. Ignoriert
    Blickrichtung UND Wände (anders als Rundumsicht, die nur die
    Blickrichtung ignoriert); Versteckte bleiben versteckt (Mark,
    06.11.2026, siehe docs/wiki/entities/battlemap.md).

    **Bugfix 06.11.2026:** erste Fassung respektierte Wände wie Rundumsicht —
    auf einer Karte mit mehreren Wandsegmenten blieb dadurch der Großteil der
    Teilnehmer unsichtbar, obwohl der Ping laut Spec „alle Tokens“ zeigen
    soll. Matrix-Ortung ist kein Sichtkontakt, Mauern halten kein Funksignal
    auf.

    Einmaliger Schnappschuss: veraltet wieder normal, sobald sich jemand
    bewegt und dieses Auge nicht erneut pingt oder hinschaut.
    """
    neu = {k: dict(v) for k, v in (speicher or {}).items()}
    augen = [t for t in teilnehmer if not t.get("zusatzzug") and t.get("hexQ") is not None]
    lebendig = {t["id"] for t in augen}
    auge = next((a for a in augen if a["id"] == auge_id), None)
    if auge is None:
        return {k: v for k, v in neu.items() if k in lebendig}
    kontrolleur = auge.get("besitzerId") or auge.get("personId")
    ged = dict(neu.get(auge_id) or {})
    for ziel in augen:
        if ziel["id"] == auge_id:
            continue
        if ziel.get("versteckt") and not gehoert(ziel, kontrolleur):
            continue
        # matrixGeortet markiert die Quelle als Funk-/Signaturortung, nicht
        # Sichtkontakt — aktualisiere() lässt diese Markierung beim
        # Wand-Verfallscheck unten in Ruhe (sonst löscht der nächste
        # Kartenzug irgendwo auf der Karte den Ping sofort wieder).
        ged[ziel["id"]] = {**_schnappschuss(ziel), "matrixGeortet": True}
    neu[auge_id] = ged
    return {k: v for k, v in neu.items() if k in lebendig}


def ansicht(
    teilnehmer: list[dict],
    speicher: dict | None,
    *,
    rolle: str,
    person_id: str | None,
    waende: list[dict] | None = None,
    runde: int | None = None,
) -> list[dict]:
    """Was dieser Betrachter auf die Karte bekommt. Die SL sieht die Wahrheit."""
    roh = [t for t in teilnehmer if not t.get("zusatzzug")]
    if rolle == "GM":
        return [dict(t) for t in roh]
    eigene = [t for t in roh if ist_auge(t, person_id)]
    live: set[str] = set()
    geister: dict[str, dict] = {}
    for auge in eigene:
        if auge.get("hexQ") is None:
            continue
        ged = (speicher or {}).get(auge["id"]) or {}
        for tid, snap in ged.items():
            ziel = next((t for t in roh if t["id"] == tid), None)
            if ziel is None or ziel.get("hexQ") is None:
                continue
            if sieht_live(auge, ziel, waende) and not (ziel.get("versteckt") and not gehoert(ziel, person_id)):
                live.add(tid)
            elif snap.get("hexQ") is None:
                continue
            elif not snap.get("matrixGeortet") and erinnerung_vorbei(snap, runde):
                continue
            else:
                # Erinnerung bleibt drei Runden stehen, auch wenn die Linie
                # zur letzten Sichtung jetzt eine Wand schneidet oder man
                # selbst woanders steht. Matrix-Ping zusätzlich ohne Ablauf.
                geister.setdefault(tid, snap)
    for auge in eigene:
        live.add(auge["id"])
    out = []
    for t in roh:
        if t["id"] in live:
            zeile = dict(t)
            zeile["veraltet"] = False
            out.append(zeile)
        elif t["id"] in geister:
            snap = geister[t["id"]]
            zeile = dict(t)
            zeile["hexQ"] = snap.get("hexQ")
            zeile["hexR"] = snap.get("hexR")
            zeile["blickrichtung"] = snap.get("blickrichtung")
            zeile["veraltet"] = True
            zeile["versteckt"] = False
            out.append(zeile)
    return out


def ansicht_jetzt(
    teilnehmer: list[dict],
    *,
    rolle: str,
    person_id: str | None,
    waende: list[dict] | None = None,
) -> list[dict]:
    """Was die Augen jetzt sehen. Kegel oder Rundumsicht, Wände blockieren. Kein Gedächtnis.

    Ohne eigene Figur auf der Karte gibt es keinen Standpunkt, also alles.
    """
    roh = [t for t in teilnehmer if not t.get("zusatzzug")]
    if rolle == "GM":
        return [dict(t) for t in roh]
    eigene = [t for t in roh if ist_auge(t, person_id) and t.get("hexQ") is not None]
    if not eigene:
        return [dict(t) for t in roh]
    sichtbar: set[str] = set()
    for auge in eigene:
        sichtbar.add(auge["id"])
        for ziel in roh:
            if ziel["id"] in sichtbar or ziel.get("hexQ") is None:
                continue
            if ziel.get("versteckt") and not gehoert(ziel, person_id):
                continue
            if sieht_live(auge, ziel, waende):
                sichtbar.add(ziel["id"])
    return [dict(t) for t in roh if t["id"] in sichtbar]


def ansicht_waende(
    teilnehmer: list[dict],
    *,
    rolle: str,
    person_id: str | None,
    waende: list[dict] | None,
) -> list[dict]:
    """Aktuelle Positionen, 360 Grad, Wände blockieren falls vorhanden. Kein
    Gedächtnis. Versteckt schlägt IMMER, auch ganz ohne gezeichnete Wände —
    das ist ein eigener Schalter, kein Teil von Fog of War (06.11.2026,
    Bugfix: vorher gab die fehlende Wand Versteckte lautlos frei).

    Ohne eigene Figur auf der Karte gibt es keinen Standpunkt, also alles.
    """
    roh = [t for t in teilnehmer if not t.get("zusatzzug")]
    if rolle == "GM":
        return [dict(t) for t in roh]
    eigene = [t for t in roh if ist_auge(t, person_id) and t.get("hexQ") is not None]
    if not eigene:
        return [dict(t) for t in roh]
    sichtbar: set[str] = set()
    for auge in eigene:
        sichtbar.add(auge["id"])
        for ziel in roh:
            if ziel.get("hexQ") is None or ziel["id"] in sichtbar:
                continue
            if ziel.get("versteckt") and not gehoert(ziel, person_id):
                continue
            if not waende or not blockiert(
                int(auge["hexQ"]), int(auge["hexR"]), int(ziel["hexQ"]), int(ziel["hexR"]), waende
            ):
                sichtbar.add(ziel["id"])
    return [dict(t) for t in roh if t["id"] in sichtbar]


# --- Kartennebel (14.12.2026) -------------------------------------------
# Fog of War dunkelt auch das Kartenbild ab: unerkundet dunkel, schon
# gesehen gedimmt, gerade im Blick hell. Einheit ist das Hex-Feld, dieselbe
# Sicht wie bei den Tokens (vorderer Halbkreis bzw. Rundumsicht, keine
# Reichweitengrenze, Wände blockieren).

# Saum in Hex-Radien (Ecke zu Mitte = 1): eine Wand, die das Zielfeld selbst
# berührt, verdeckt es nicht. Wände stellen oft Objekte dar (Auto, Tisch);
# ohne Saum endet die Sicht genau auf der Linie und man sieht das Objekt mit
# Pech nie. Weil Wände an Hex-Ecken einrasten, deckt 1.0 genau die erste
# Feldreihe hinter der Wand mit auf (Mitte–Kante = 0.866). Annahme Neko,
# nach dem Praxistest nachjustieren.
WAND_SAUM = 1.0


def _abstand_punkt_strecke(p: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    laenge2 = dx * dx + dy * dy
    if laenge2 <= 1e-12:
        return math.hypot(p[0] - ax, p[1] - ay)
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / laenge2))
    return math.hypot(p[0] - (ax + t * dx), p[1] - (ay + t * dy))


def _wand_strecken(waende: list[dict] | None) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    strecken = []
    for wand in waende or []:
        try:
            strecken.append(((float(wand["ax"]), float(wand["ay"])), (float(wand["bx"]), float(wand["by"]))))
        except (KeyError, TypeError, ValueError):
            continue
    return strecken


def sieht_kartenfeld(
    auge: dict,
    q: int,
    r: int,
    strecken: list[tuple[tuple[float, float], tuple[float, float]]],
    saum: float = WAND_SAUM,
) -> bool:
    """Liegt das Feld im Blick dieses Auges? Wände mit Saum (siehe oben)."""
    if auge.get("hexQ") is None or auge.get("hexR") is None:
        return False
    aq, ar = int(auge["hexQ"]), int(auge["hexR"])
    if not auge.get("rundumsicht"):
        richtung = sektor(aq, ar, q, r)
        if richtung is not None and richtung not in vorderkegel(int(auge.get("blickrichtung") or 0)):
            return False
    if aq == q and ar == r:
        return True
    a = zentrum(aq, ar)
    b = zentrum(q, r)
    x0, x1 = min(a[0], b[0]), max(a[0], b[0])
    y0, y1 = min(a[1], b[1]), max(a[1], b[1])
    for c, d in strecken:
        # Grober Rahmen-Test zuerst: läuft bei jedem Kartenzug für alle Felder.
        if max(c[0], d[0]) < x0 or min(c[0], d[0]) > x1 or max(c[1], d[1]) < y0 or min(c[1], d[1]) > y1:
            continue
        if segmente_kreuzen(a, b, c, d) and _abstand_punkt_strecke(b, c, d) > saum:
            return False
    return True


def sicht_felder(
    augen: list[dict],
    felder: list[tuple[int, int]],
    waende: list[dict] | None,
    saum: float = WAND_SAUM,
) -> set[str]:
    """Kartenfelder (``"q,r"``), die mindestens eins der Augen gerade sieht."""
    strecken = _wand_strecken(waende)
    sichtbar: set[str] = set()
    for q, r in felder:
        for auge in augen:
            if sieht_kartenfeld(auge, q, r, strecken, saum):
                sichtbar.add(f"{q},{r}")
                break
    for auge in augen:
        if auge.get("hexQ") is not None and auge.get("hexR") is not None:
            sichtbar.add(f"{int(auge['hexQ'])},{int(auge['hexR'])}")
    return sichtbar
