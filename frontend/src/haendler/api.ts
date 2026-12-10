import { api } from "../api/client";

/** Shop-System — siehe backend/app/haendler/ und docs/api/haendler.md. */

export interface SortimentEintrag {
  gegenstandId: string;
  name: string;
  bildUrl: string;
  typ: string;
  preis: number;
  istVorlage: boolean;
  automatisch: boolean;
  /** Sonderangebot (24.09.2026): 0 = kein Rabatt. Der tatsächliche Kaufpreis
   * kommt bereits vom Server berechnet — hier nur zur Anzeige (Grundpreis
   * durchgestrichen + Rabattzeile). */
  rabattProzent: number;
  rabattHinweis: string;
  /** Steckbrief, damit der Tutorial-Shop die Werte zeigen kann, ohne den
   * Gegenstand extra zu laden. */
  seltenheit: number;
  kraft: number;
  schaden: number;
  schadenArt: string;
  kampfFertigkeit: string;
  paradeBonus: number;
  reichweite: number;
  istWaffe: boolean;
  ruestungReduktionBasis: number;
  ruestungKaestchenAktuell: number;
  ruestungKaestchenMax: number;
  wVerlust: number;
  initiativeBonus: number;
  zusatzaktionen: number;
  traitBoni: Record<string, number>;
  ausruestungsfertigkeiten: Record<string, number>;
  stufe: number;
  riggerBonus: number;
  maxDrohnen: number;
  cyberwall: number;
  deckBruteForce: number;
  deckSchleichen: number;
  deckDaten: number;
  deckKompilieren: number;
  deckElectronicWarfare: number;
  deckMatrixNavigation: number;
  istBehaelter: boolean;
  kapazitaet: number;
  /** Stapelbarkeit (20.11.2026): mehr als 1 Stück pro Kauf nur bei
   * istVorlage && !einzigartig. hatMenge/menge = Packungsgröße der Vorlage —
   * N Stück gekauft ergeben EINEN Stapel mit N × menge. */
  einzigartig: boolean;
  hatMenge: boolean;
  menge: number;
}

export interface HaendlerGesicht {
  id: string;
  name: string;
  bildUrl: string;
}

/** Tierladen (18.11.2026): ein fertig gebauter Critter, den die SL über
 * denselben Laden anbietet wie Gegenstände — Kauf erzeugt eine BEGLEITET-
 * statt eine BESITZT-Kante. */
export interface PetSortimentEintrag {
  critterId: string;
  name: string;
  bildUrl: string;
  petArt: string;
  preis: number;
}

export interface PetKaufResponse {
  critter: Record<string, unknown> | null;
  kapitalNeu: number;
}

export interface HaendlerEintrag {
  id: string;
  name: string;
  bildUrl: string;
  beschreibung: string;
  spezialisierung: string[];
  vertriebsart: "PHYSISCH" | "DIGITAL";
  shopHintergrundUrl: string;
  ortId: string | null;
  ortName: string | null;
  sichtbarkeit: string;
  sichtbarFuer: string[];
  haendler: HaendlerGesicht[];
  /** Tutorial-Shop (10.10.2026): nur im Freebees-Schritt sichtbar, nicht in
   * der normalen Shop-Übersicht. */
  istTutorialShop?: boolean;
  /** Steht der Spieler gerade in diesem Laden (Aufenthaltsort der Party,
   * 10.12.2026)? null/fehlt = an keinen Ort gebunden (SL, Online-Laden,
   * Tutorial-Shop). false = nur schauen, kaufen geht nur vor Ort. */
  vorOrt?: boolean | null;
}

export interface KaufResponse {
  gegenstand: Record<string, unknown> | null;
  kapitalNeu: number;
  tutorialAusgegeben?: number | null;
  bestellung: BestellungResponse | null;
}

/** Warenkorb an der Kasse (20.11.2026) — siehe backend/app/haendler/kauf.py. */
export interface WarenkorbZeileErgebnis {
  gegenstandId: string;
  name: string;
  anzahl: number;
  /** Zeilensumme: bezahlt bzw. (bei fehlgeschlagen) nicht berechnet/erstattet. */
  preis: number;
}

export interface WarenkorbKaufResponse {
  gekauft: WarenkorbZeileErgebnis[];
  fehlgeschlagen: WarenkorbZeileErgebnis[];
  gegenstaende: Record<string, unknown>[];
  bestellungen: BestellungResponse[];
  bezahlt: number;
  erstattet: number;
  kapitalNeu: number;
  tutorialAusgegeben?: number | null;
}

export interface BestellungResponse {
  id: string;
  haendlerId: string;
  haendlerName: string;
  kaeuferPersonId: string;
  gegenstandId: string;
  gegenstandName: string;
  /** Gesamtpreis der Bestellung (anzahl × Stückpreis). */
  preis: number;
  /** Stückzahl (20.11.2026) — fehlt bei älteren Backends, dann 1. */
  anzahl?: number;
  status: "OFFEN" | "GELIEFERT";
  bestelltAm: string;
  geliefertAm: string;
}

/** KI-Alltagsgegenstand-Wunsch (24.09.2026) — Spieler fragt einen Verkäufer
 * nach etwas, das nicht im Sortiment steht (Marks Beispiel: Panzerklebeband).
 * Die KI schätzt Preis + Typ, geht sofort als Popup an die SL. NIE für
 * Waffen/Rüstung — technisch erzwungen, siehe app/haendler/alltagswunsch.py. */
export interface AlltagswunschResponse {
  id: string;
  haendlerId: string;
  haendlerName: string;
  spielerPersonId: string;
  spielerName: string;
  wunschText: string;
  vorschlagName: string;
  vorschlagBeschreibung: string;
  vorschlagPreis: number;
  vorschlagTyp: string;
  status: "OFFEN" | "ANGENOMMEN" | "ABGELEHNT" | "AUTO_ABGELEHNT";
  ablehnungsGrund: string | null;
  gegenstandId: string | null;
  erstelltAm: string;
}

function base(cid: string, haendlerId: string) {
  return `/api/campaigns/${cid}/haendler/${haendlerId}`;
}

export const haendlerApi = {
  alle: (cid: string) => api.get<HaendlerEintrag[]>(`/api/campaigns/${cid}/haendler`),
  /** Tutorial-Shop (10.10.2026): nur für den Freebees-Schritt der
   * Charaktererstellung — null, falls die SL noch keinen eingerichtet hat. */
  tutorial: (cid: string) => api.get<HaendlerEintrag | null>(`/api/campaigns/${cid}/haendler/tutorial`),
  einzeln: (cid: string, haendlerId: string) => api.get<HaendlerEintrag>(base(cid, haendlerId)),
  sortiment: (cid: string, haendlerId: string) =>
    api.get<SortimentEintrag[]>(`${base(cid, haendlerId)}/sortiment`),
  sortimentHinzufuegen: (cid: string, haendlerId: string, gegenstandId: string, preis?: number) =>
    api.post<SortimentEintrag[]>(`${base(cid, haendlerId)}/sortiment`, { gegenstandId, preis }),
  sortimentEntfernen: (cid: string, haendlerId: string, gegenstandId: string) =>
    api.delete<SortimentEintrag[]>(`${base(cid, haendlerId)}/sortiment/${gegenstandId}`),
  rabattSetzen: (cid: string, haendlerId: string, gegenstandId: string, prozent: number, hinweis: string) =>
    api.put<SortimentEintrag[]>(`${base(cid, haendlerId)}/sortiment/${gegenstandId}/rabatt`, {
      prozent,
      hinweis,
    }),
  standortSetzen: (cid: string, haendlerId: string, ortId: string | null) =>
    // null = Standort entfernt, serverseitig gibt es dann keinen Shop-Eintrag
    // mehr für DIESEN Händler zurück (repository.py::standort_setzen).
    api.put<HaendlerEintrag | null>(`${base(cid, haendlerId)}/standort`, { ortId }),
  /** `anzahl` > 1 nur bei stapelbarer Ware — ergibt EINEN Stapel (20.11.2026). */
  kaufen: (cid: string, haendlerId: string, gegenstandId: string, kaeuferPersonId?: string, anzahl = 1) =>
    api.post<KaufResponse>(`${base(cid, haendlerId)}/kaufen`, { gegenstandId, kaeuferPersonId, anzahl }),
  /** Ganzen Warenkorb bezahlen: Server prüft alles, bevor irgendetwas gekauft wird. */
  kaufenWarenkorb: (
    cid: string,
    haendlerId: string,
    positionen: { gegenstandId: string; anzahl: number }[],
    kaeuferPersonId?: string,
  ) =>
    api.post<WarenkorbKaufResponse>(`${base(cid, haendlerId)}/kaufen-warenkorb`, { positionen, kaeuferPersonId }),
  tutorialZurueck: (cid: string, haendlerId: string, gegenstandId: string, kaeuferPersonId?: string) =>
    api.post<KaufResponse>(`${base(cid, haendlerId)}/tutorial-zurueck`, { gegenstandId, kaeuferPersonId }),

  /** SL-Liste: alle offenen Online-Bestellungen über alle Händler hinweg. */
  bestellungenOffen: (cid: string) =>
    api.get<BestellungResponse[]>(`/api/campaigns/${cid}/haendler/bestellungen/offen`),
  /** Eigene Bestellungen (Spieler-Sicht): was noch unterwegs ist / schon da war. */
  bestellungenEigene: (cid: string) =>
    api.get<BestellungResponse[]>(`/api/campaigns/${cid}/haendler/bestellungen/eigene`),
  bestellungLiefern: (cid: string, bestellungId: string) =>
    api.post<BestellungResponse>(`/api/campaigns/${cid}/haendler/bestellungen/${bestellungId}/liefern`),

  /** Spieler fragt nach einem Alltagsgegenstand, der nicht im Sortiment
   * steht — KI erzeugt sofort einen Vorschlag inkl. Preis, geht als Popup
   * an die SL. Eine erkannte Waffen-/Rüstungsanfrage kommt automatisch mit
   * status "AUTO_ABGELEHNT" zurück, ohne die SL zu behelligen. */
  alltagswunschStellen: (cid: string, haendlerId: string, text: string) =>
    api.post<AlltagswunschResponse>(`${base(cid, haendlerId)}/alltagswunsch`, { text }),
  /** SL-Liste: alle offenen KI-Wünsche über alle Händler hinweg (Popup-
   * Aufholliste beim Laden, analog zu Verhandlungen). */
  alltagswuenscheOffen: (cid: string) =>
    api.get<AlltagswunschResponse[]>(`/api/campaigns/${cid}/haendler/alltagswuensche/offen`),
  /** Eigene Wünsche (alle Status) — Spieler sieht, was gerade geprüft wird. */
  alltagswuenscheEigene: (cid: string) =>
    api.get<AlltagswunschResponse[]>(`/api/campaigns/${cid}/haendler/alltagswuensche/eigene`),
  /** SL entscheidet: annehmen (Gegenstand entsteht sofort im Sortiment)
   * oder ablehnen (mit optionalem Grund für den Spieler). */
  alltagswunschBeantworten: (
    cid: string,
    wunschId: string,
    angenommen: boolean,
    ueberschreibung?: { name?: string; beschreibung?: string; preis?: number },
    ablehnungsGrund?: string,
  ) =>
    api.post<AlltagswunschResponse>(`/api/campaigns/${cid}/haendler/alltagswuensche/${wunschId}/antwort`, {
      angenommen,
      name: ueberschreibung?.name,
      beschreibung: ueberschreibung?.beschreibung,
      preis: ueberschreibung?.preis,
      ablehnungsGrund,
    }),

  /** Tutorial-Shop (10.10.2026, 04.11.2026): KI-Kommentar des "Verkäufers"
   * zum GESAMTEN Einkauf einer Shopping-Session — rein kosmetisch, EIN
   * Aufruf beim Schließen des Shops statt einem pro Einzelkauf (das
   * blockierte sonst den nächsten Kauf, bis der Kommentar da war). */
  tutorialKommentar: (cid: string, haendlerId: string, gegenstaende: { gegenstandName: string; gegenstandTyp: string }[]) =>
    api.post<{ kommentar: string }>(`${base(cid, haendlerId)}/tutorial-kommentar`, {
      gegenstaende,
    }),

  /** Legt per KI eine Ware in der gewählten Kategorie an und hängt sie an den Laden. */
  wareAnlegen: (cid: string, haendlerId: string, prompt: string, typ: string, bild: boolean, einmalig = false) =>
    api.post<{ name: string; preis: number; bildHinweis: string }>(`${base(cid, haendlerId)}/ware-anlegen`, {
      prompt,
      typ,
      bild,
      einmalig,
    }),
  /** Einzelstück: gibt es nur einmal, der Kauf übergibt genau diesen Knoten. */
  unikatAnlegen: (cid: string, haendlerId: string, name: string, typ: string, preis: number, description: string) =>
    api.post<SortimentEintrag[]>(`${base(cid, haendlerId)}/unikat`, { name, typ, preis, description }),
  unikatEinhaengen: (cid: string, haendlerId: string, gegenstandId: string, preis?: number) =>
    api.post<SortimentEintrag[]>(`${base(cid, haendlerId)}/unikat-einhaengen`, { gegenstandId, preis }),

  /** Tierladen (18.11.2026): Critter, die dieser Laden gerade verkauft. */
  petsSortiment: (cid: string, haendlerId: string) =>
    api.get<PetSortimentEintrag[]>(`${base(cid, haendlerId)}/pets`),
  /** SL: hängt einen fertig gebauten, besitzerlosen Critter als Ware an den Laden. */
  petVerkaufen: (cid: string, haendlerId: string, critterId: string, preis: number) =>
    api.post<PetSortimentEintrag[]>(`${base(cid, haendlerId)}/pets`, { critterId, preis }),
  /** SL: nimmt einen Critter wieder aus dem Angebot. */
  petAusSortiment: (cid: string, haendlerId: string, critterId: string) =>
    api.delete<PetSortimentEintrag[]>(`${base(cid, haendlerId)}/pets/${critterId}`),
  /** Kauft einen Critter — 1-Begleiter-Limit gilt nur hier, siehe Backend. */
  petKaufen: (cid: string, haendlerId: string, critterId: string, kaeuferPersonId?: string) =>
    api.post<PetKaufResponse>(`${base(cid, haendlerId)}/pets/kaufen`, { critterId, kaeuferPersonId }),
};
