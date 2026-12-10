"""Shop-System: Sortiment und Kauf. Kern-Baustein (22.09.2026), siehe
CLAUDE.md Punkt 1 und docs/api/haendler.md.

Ein Händler ist KEIN eigenes Entitäts-Label — er ist ein `Person`-Knoten mit
`istHaendler=true` (analog `istKI`/`istCritter`, siehe
app/entities/schemas.py). Anlegen/Bearbeiten läuft daher über die
bestehenden `/personen`-Routen (`app/entities/routes.py`); dieses Modul deckt
nur das Shop-spezifische ab: Sortiment (welche Ware zu welchem Preis) und
Kaufen (Guthaben prüfen, Ware übergeben).
"""

from pydantic import BaseModel, Field
from typing import Literal


class SortimentEintrag(BaseModel):
    """Eine Ware im Sortiment eines Händlers — entweder explizit über eine
    VERKAUFT-Kante eingetragen, oder automatisch aus dem globalen Katalog
    (Vorlage mit automatischImShop=true, passend zur Spezialisierung)."""

    gegenstandId: str
    name: str
    bildUrl: str
    typ: str
    preis: int
    # Unendlich verfügbar (Vorlage) oder ein einziges Exemplar, das nach dem
    # Kauf aus dem Sortiment verschwindet.
    istVorlage: bool
    # Ob diese Ware explizit vom SL eingetragen wurde oder automatisch aus
    # dem globalen Katalog stammt (nur zur Anzeige im SL-Editor: automatische
    # Einträge lassen sich nicht direkt entfernen, nur über die Vorlage
    # selbst oder die Spezialisierung des Händlers).
    automatisch: bool
    # Sonderangebot (24.09.2026): nur bei explizit eingetragener Ware
    # möglich (Rabatt braucht eine VERKAUFT-Kante als Träger) — 0 = kein
    # Rabatt. Der tatsächliche Kaufpreis wird serverseitig aus preis und
    # rabattProzent berechnet (repository.py::effektiver_preis), preis oben
    # bleibt der Grundpreis für die Anzeige ("durchgestrichen").
    rabattProzent: int = 0
    rabattHinweis: str = ""
    # Steckbrief-Werte (Tutorial-Shop muss sie lesen können, ohne den vollen
    # Gegenstand nachzuladen — und ohne die Sichtbarkeitsfilter von listAlle,
    # die eine verkaufte Vorlage vor dem Käufer verstecken könnten).
    seltenheit: int = 1
    kraft: int = 0
    schaden: int = 0
    schadenArt: str = ""
    kampfFertigkeit: str = ""
    paradeBonus: int = 0
    reichweite: int = 1
    istWaffe: bool = False
    ruestungReduktionBasis: int = 0
    ruestungKaestchenAktuell: int = 0
    ruestungKaestchenMax: int = 0
    wVerlust: int = 0
    initiativeBonus: int = 0
    zusatzaktionen: int = 0
    traitBoni: dict[str, int] = Field(default_factory=dict)
    ausruestungsfertigkeiten: dict[str, int] = Field(default_factory=dict)
    stufe: int = 0
    riggerBonus: int = 0
    maxDrohnen: int = 0
    cyberwall: int = 0
    deckBruteForce: int = 0
    deckSchleichen: int = 0
    deckDaten: int = 0
    deckKompilieren: int = 0
    deckElectronicWarfare: int = 0
    deckMatrixNavigation: int = 0
    istBehaelter: bool = False
    kapazitaet: float = 0
    # Stapelbarkeit (20.11.2026): Anzahl > 1 beim Kauf nur für Vorlagen, die
    # nicht einzigartig sind. hatMenge/menge = Packungsgröße der Vorlage —
    # ein Kauf von N Stück ergibt EINEN Stapel mit N × menge.
    einzigartig: bool = True
    hatMenge: bool = False
    menge: int = 1


class SortimentHinzufuegenRequest(BaseModel):
    gegenstandId: str
    # None = Preis folgt live dem Grundpreis des Gegenstands (05.11.2026,
    # ändert sich die Vorlage später, zieht der Shop automatisch nach).
    # Explizit gesetzt friert einen Sonderpreis auf dieser Kante ein
    # (Auf-/Abschlag, Schwarzmarkt teurer, Kontakt-Rabatt günstiger).
    preis: int | None = None


class KaufRequest(BaseModel):
    gegenstandId: str
    # Nur von der Spielleitung genutzt — ein Spieler kauft immer für den
    # eigenen Charakter, dasselbe Muster wie beim Messenger
    # (kontakte/routes.py::nachricht_senden).
    kaeuferPersonId: str | None = None
    # Stückzahl (20.11.2026): > 1 nur bei stapelbarer Ware (Vorlage, nicht
    # einzigartig) — ergibt EINEN Stapel im Inventar, siehe haendler/kauf.py.
    anzahl: int = Field(default=1, ge=1, le=99)


class WarenkorbPosition(BaseModel):
    gegenstandId: str
    anzahl: int = Field(default=1, ge=1, le=99)


class WarenkorbKaufRequest(BaseModel):
    """Warenkorb an der Kasse (20.11.2026): alles wird zuerst geprüft und
    erst dann gekauft — scheitert die Prüfung, wird nichts gekauft."""

    positionen: list[WarenkorbPosition] = Field(min_length=1, max_length=50)
    # Nur von der Spielleitung genutzt — dasselbe Muster wie KaufRequest.
    kaeuferPersonId: str | None = None


class WarenkorbZeileErgebnis(BaseModel):
    gegenstandId: str
    name: str
    anzahl: int
    # Gesamtpreis dieser Zeile (bezahlt bzw. bei Fehlschlag nicht berechnet/erstattet).
    preis: int


class WarenkorbKaufResponse(BaseModel):
    gekauft: list[WarenkorbZeileErgebnis]
    # Mittendrin gescheiterte Zeilen — nicht berechnet bzw. zurückgebucht.
    fehlgeschlagen: list[WarenkorbZeileErgebnis] = []
    # Physischer Laden: die übergebenen Stücke/Stapel.
    gegenstaende: list[dict] = []
    # Digitaler Laden: eine Bestellung pro Zeile (mit ihrer Anzahl).
    bestellungen: list[dict] = []
    bezahlt: int
    erstattet: int = 0
    kapitalNeu: int
    tutorialAusgegeben: int | None = None


class KaufResponse(BaseModel):
    # Bei sofortiger Übergabe (physischer Shop) gesetzt. Bei digitalem Kauf
    # None — die Ware existiert dem Spieler gegenüber noch nicht, siehe
    # bestellung.
    gegenstand: dict | None = None
    kapitalNeu: int
    # Während der Charaktererstellung: wieviel im Tutorial-Shop schon weg ist.
    # Der Regler darf das nicht unterschreiten.
    tutorialAusgegeben: int | None = None
    # Nur bei digitalem Kauf gesetzt (Vertriebsart DIGITAL): die angelegte
    # Bestellung, die SL löst die tatsächliche Lieferung später manuell aus
    # (siehe BestellungResponse, POST .../bestellungen/{id}/liefern).
    bestellung: dict | None = None


class RabattRequest(BaseModel):
    """Sonderangebot auf einen expliziten Sortiment-Eintrag. prozent=0 nimmt
    den Rabatt wieder weg (Normalpreis)."""

    prozent: int = Field(ge=0, le=95)
    hinweis: str = ""


class BestellungResponse(BaseModel):
    """Eine Online-Bestellung bei einem digitalen Händler (Vertriebsart
    DIGITAL) — Ware kommt nicht sofort, die SL gibt die Lieferung manuell
    frei (kein fester Termin, Marks Vorgabe 24.09.2026: "nur ein Knopf
    'jetzt liefern'"). Kapital wird bereits bei der Bestellung abgezogen,
    nicht erst bei Lieferung."""

    id: str
    haendlerId: str
    haendlerName: str
    kaeuferPersonId: str
    gegenstandId: str
    gegenstandName: str
    # Gesamtpreis der Bestellung (bei anzahl > 1 also anzahl × Stückpreis).
    preis: int
    # Stückzahl (20.11.2026) — die Lieferung übergibt einen Stapel dieser Größe.
    anzahl: int = 1
    status: Literal["OFFEN", "GELIEFERT"] = "OFFEN"
    bestelltAm: str = ""
    geliefertAm: str = ""


class PetSortimentEintrag(BaseModel):
    """Ein zum Verkauf stehender Critter (18.11.2026, Tierladen) — die SL baut
    ihn fertig (voller Bogen) und bietet ihn über denselben `VERKAUFT`-
    Kantentyp wie bei einem Unikat-Gegenstand an, nur das Ziel ist ein
    Critter statt ein Gegenstand. Kein Vorlage/Kopie-Konzept nötig, jeder
    gelistete Critter ist schon ein fertiges Einzelstück."""

    critterId: str
    name: str
    bildUrl: str
    petArt: str = ""
    preis: int


class PetVerkaufenRequest(BaseModel):
    critterId: str
    preis: int = 0


class PetKaufRequest(BaseModel):
    critterId: str
    # Nur von der Spielleitung genutzt — dasselbe Muster wie KaufRequest.
    kaeuferPersonId: str | None = None


class PetKaufResponse(BaseModel):
    critter: dict | None = None
    kapitalNeu: int


class HaendlerGesicht(BaseModel):
    """Porträt eines Händlers am Laden — Person bleibt für Kontakt/Verhandeln."""

    id: str
    name: str
    bildUrl: str = ""


class HaendlerEintrag(BaseModel):
    """Ein Shop (Ort) für Kachel/Seite — Ware hängt am Ort, Gesichter extra."""

    id: str
    name: str
    bildUrl: str
    beschreibung: str
    spezialisierung: list[str]
    vertriebsart: str
    shopHintergrundUrl: str = ""
    ortId: str | None = None
    ortName: str | None = None
    sichtbarkeit: str
    sichtbarFuer: list[str]
    haendler: list[HaendlerGesicht] = []
    # Steht der Spieler gerade in diesem Laden (Aufenthaltsort der Party,
    # 10.12.2026)? None = an keinen Ort gebunden: SL, Online-Laden,
    # Tutorial-Shop. False = nur schauen, kaufen nur vor Ort.
    vorOrt: bool | None = None


class StandortRequest(BaseModel):
    ortId: str | None = None


class AlltagswunschRequest(BaseModel):
    """Spieler fragt einen Verkäufer nach einem Alltagsgegenstand, den es im
    Sortiment nicht gibt (Marks Beispiel: Panzerklebeband)."""

    text: str = Field(min_length=1, max_length=300)


class AlltagswunschResponse(BaseModel):
    """Ein KI-bewerteter Alltagsgegenstand-Wunsch, siehe alltagswunsch.py.

    AUTO_ABGELEHNT = die KI hat sofort erkannt, dass es Kampf-/Sicherheits-
    ausrüstung wäre (nie automatisch erzeugt) — die SL sieht diesen Fall gar
    nicht erst, es wird niemand mit unsinnigen Anfragen behelligt."""

    id: str
    haendlerId: str
    haendlerName: str
    spielerPersonId: str
    text: str
    status: Literal["OFFEN", "ANGENOMMEN", "ABGELEHNT", "AUTO_ABGELEHNT"] = "OFFEN"
    vorschlagName: str
    vorschlagTyp: str
    vorschlagBeschreibung: str = ""
    vorschlagPreis: int
    ablehnungsGrund: str = ""
    gegenstandId: str | None = None
    erstelltAm: str = ""
    beantwortetAm: str = ""


class AlltagswunschAntwortRequest(BaseModel):
    """SL-Entscheidung — Name/Beschreibung/Preis lassen sich vor der Annahme
    noch anpassen (die KI schätzt nur, die SL hat das letzte Wort)."""

    angenommen: bool
    name: str = ""
    beschreibung: str = ""
    preis: int = 0
    ablehnungsGrund: str = ""
