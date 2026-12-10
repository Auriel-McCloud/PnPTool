import { useEffect, useMemo, useState, type FormEvent } from "react";
import { AuthProvider, useAuth } from "./auth/AuthContext";
import { AnmeldeFenster } from "./auth/AnmeldeFenster";
import { ViewAsSwitcher } from "./auth/ViewAsSwitcher";
import { useCampaign } from "./campaigns/useCampaign";
import { KampagnenAuswahl } from "./campaigns/KampagnenAuswahl";
import { Fenster } from "./shell/Fenster";
import { EntityManager, type WeltAnsicht } from "./entities/EntityManager";
import { CampaignGraphView } from "./graph/CampaignGraphView";
import { GegenstaendeUebersicht } from "./items/GegenstaendeUebersicht";
import { FloraFaunaUebersicht } from "./entities/FloraFaunaUebersicht";
import { ShopUebersicht } from "./haendler/ShopUebersicht";
import { RassenUebersicht } from "./rassen/RassenUebersicht";
import { ZusatzfertigkeitenVerwaltung } from "./zusatzfertigkeiten/ZusatzfertigkeitenVerwaltung";
import { HintergruendeVerwaltung } from "./hintergruende/HintergruendeVerwaltung";
import { BegleiterVerwaltung } from "./begleiter/BegleiterVerwaltung";
import { PartyVerwaltung } from "./party/PartyVerwaltung";
import { Kampfmodus } from "./kampf/Kampfmodus";
import { SpielerAnsicht } from "./players/SpielerAnsicht";
import { SpielerVerwaltung } from "./players/SpielerVerwaltung";
import { WerkbankUebersicht } from "./werkbank/WerkbankUebersicht";
import { CommlinkShell, type Bereich } from "./shell/CommlinkShell";
import { MenueAnpassen } from "./shell/MenueAnpassen";
import {
  erkenneGeraet,
  LEER_LAYOUTS,
  menueApi,
  sichtbareBereiche,
  type Geraet,
  type MenueLayouts,
} from "./shell/menue";
import { ProtokollAnsicht } from "./ereignisprotokoll/ProtokollAnsicht";
import { WikiAnsicht } from "./wiki/WikiAnsicht";
import { MitteilungenAnbieter } from "./mitteilungen/MitteilungenKontext";
import { MitteilungSenden } from "./mitteilungen/MitteilungSenden";
import { MitteilungenBlitz } from "./mitteilungen/MitteilungenBlitz";
import { MitteilungPopup } from "./mitteilungen/MitteilungPopup";
import { AlltagswunschFreigabePopup } from "./haendler/AlltagswunschFreigabePopup";
import { EinstellungenFenster } from "./campaigns/EinstellungenFenster";
import { AugmentsAnsicht } from "./augments/AugmentsAnsicht";
import { KontakteGm } from "./kontakte/KontakteGm";
import { beiChatOeffnen } from "./kontakte/chatZiel";
import { VollbildKnopf } from "./shell/VollbildKnopf";
import { IdeenschmiedeAnsicht } from "./ideenschmiede/IdeenschmiedeAnsicht";
import { AchievementVerwaltung } from "./achievements/AchievementVerwaltung";
import { RastenVerwaltung } from "./traits/RastenVerwaltung";
import { BuendelAnsicht } from "./buendel/BuendelAnsicht";
import { ZeichnungenAnsicht } from "./zeichnungen/ZeichnungenAnsicht";
import { BattlemapAnsicht } from "./battlemap/BattlemapAnsicht";
import { RaetselTafelAnsicht } from "./raetsel/RaetselTafel";
import { DrohnenUebersicht } from "./drohnen/DrohnenUebersicht";
import { SpielStart } from "./campaigns/SpielStart";
import { GridFiguren } from "./gridmonster/GridFiguren";
import { GridBoden } from "./gridmonster/GridBoden";

/**
 * Bereiche der SL-Ansicht.
 *
 * PCs, NPCs, Orte, Events und Verbindungen sind eigene Commlink-Bereiche.
 * So bleibt die jeweilige Übersicht fokussiert; die Daten kommen weiterhin
 * aus demselben EntityManager, damit die Verbindungs-Auswahl alle Entitäten
 * kennt.
 */
const BEREICHE: Bereich[] = [
  // Die Farben stehen als Tokens in theme/tokens.css (--bereich-*), damit ein
  // Themewechsel sie mitzieht. Hier steht nur noch, WELCHES Token gilt.
  { id: "pcs", name: "PCs", symbol: "◉", farbe: "var(--bereich-pcs)" },
  { id: "npcs", name: "NPCs", symbol: "◌", farbe: "var(--bereich-npcs)" },
  // Nebenfiguren (10.11.2026, Mark): Kontakte, Familie & Co. ohne Bogen und
  // Inventar — eigenes Menü, damit die NPC-Liste nicht überläuft.
  { id: "nebenfiguren", name: "Nebenfiguren", symbol: "○", farbe: "var(--bereich-npcs)" },
  { id: "orte", name: "Orte", symbol: "🧭", farbe: "var(--bereich-orte)" },
  { id: "events", name: "Events", symbol: "◆", farbe: "var(--bereich-events)" },
  { id: "fraktionen", name: "Fraktionen", symbol: "⬡", farbe: "var(--bereich-fraktionen)" },
  { id: "verbindungen", name: "Verbindungen", symbol: "⬡", farbe: "var(--bereich-verbindungen)" },
  // Violett wie die Gegenstands-Knoten im Graphen. Rucksack statt ◈ (Mark,
  // 06.10.2026): das Rautensymbol sagte im Menü nichts aus, der Rucksack ist
  // das Inventar-Bild, das jeder sofort liest. Die Farbe trägt weiter der
  // Rahmen/Schein des Eintrags (--ton). ◈ bleibt Gegenstands-Kürzel in
  // Graph, Filtern und Kacheln.
  { id: "gegenstaende", name: "Gegenstände", symbol: "🎒", farbe: "var(--bereich-gegenstaende)" },
  // Shop-System (24.09.2026): Händler und ihr Sortiment — eigener Punkt
  // statt Unterreiter bei Gegenständen, weil hier gekauft wird, nicht nur
  // verwaltet. Gedecktes Gold statt der Gegenstandsfarbe: der Shop selbst
  // ist ein Ort des Handelns, kein reiner Datensatz.
  { id: "shop", name: "Shop", symbol: "¥", farbe: "var(--bereich-shop)" },
  // Tutorial-Shop (11.10.2026, Mark): KEIN eigener Burgermenü-Punkt mehr —
  // das war ein Missverständnis ("Kampagnenmenü" statt "Kampagnenoptionen").
  // Die Auswahl sitzt jetzt in EinstellungenFenster.tsx, Sektion KAMPAGNE,
  // wie ursprünglich ausgemacht.
  // Sprites, Geister und Verbündete — eigener Bereich, weil sie ein eigenes
  // Blatt haben und keine Gegenstände sind.
  { id: "begleiter", name: "Begleiter", symbol: "❊", farbe: "var(--bereich-begleiter)" },
  // Flora & Fauna (06.10.2026, Mark: eigener Burgermenü-Punkt mit
  // Suchleiste+Neu-Button statt nur versteckt im Ort-Tab). Fauna (Critter)
  // bewusst zusätzlich hier gelistet, obwohl schon unter Begleiter
  // vorhanden — Mark hat das explizit so gewollt, keine zweite Datenquelle,
  // nur dieselbe API/Komponenten nochmal eingebunden.
  { id: "flora-fauna", name: "Flora & Fauna", symbol: "🌿", farbe: "var(--bereich-flora-fauna)" },
  // Wer gerade zusammen unterwegs ist — eigener Bereich, weil es eine
  // eigene Beziehungslogik ist (Mitgliedschaft + Aufenthaltsort + Aktiv-
  // Exklusivität), keine Fraktion mit Zielen/Ressourcen.
  { id: "party", name: "Party", symbol: "👥", farbe: "var(--bereich-party)" },
  { id: "graph", name: "Beziehungen", symbol: "⬡", farbe: "var(--bereich-graph)" },
  { id: "zugang", name: "Zugang", symbol: "⚿", farbe: "var(--bereich-zugang)" },
  // SL-Kontaktverwaltung: wer kennt wen, wer kann mit wem chatten
  { id: "kontakte", name: "Kontakte", symbol: "📇", farbe: "var(--bereich-npcs)" },
  // Rot für den Kampf, Bernstein fürs Regelwerk, Grün für eigene Notizen
  { id: "kampf", name: "Kampfmodus", symbol: "⚔", farbe: "var(--bereich-kampf)" },
  // Das Kampagnen-Wiki: Geschichten, Kapitel, Session-Notizen (docs/produktvision-wiki.md)
  { id: "wiki", name: "Wiki", symbol: "❋", farbe: "var(--bereich-wiki)" },
  // Sitzungs-Log: nur SL, Auto-Hooks füllen es. Eigener Burger-Punkt (29.09.).
  { id: "protokoll", name: "Protokoll", symbol: "▤", farbe: "var(--bereich-protokoll)" },
  { id: "augments", name: "Augments", symbol: "⚕", farbe: "var(--bereich-regeln)" },
  // Der Rassen-Baukasten: Völker bauen und je Kampagne freigeben. Wie die
  // Augments ein Regelwerks-Bereich, deshalb dieselbe Leitfarbe.
  { id: "rassen", name: "Rassen", symbol: "🧬", farbe: "var(--bereich-regeln)" },
  // Zusatzfertigkeiten (28.09.2026): campaign-gebundener Katalog optionaler
  // Fertigkeiten (Sprengstoffe, Esoterik, ...) — SL pflegt Name+Beschreibung,
  // Spieler wählen über einen eigenen Popup an Erstellung/LevelUp.
  { id: "zusatzfertigkeiten", name: "Zusatzfertigkeiten", symbol: "◬", farbe: "var(--bereich-regeln)" },
  { id: "hintergruende", name: "Hintergründe", symbol: "◈", farbe: "var(--bereich-regeln)" },
  // Ideenschmiede: Entwürfe und KI-generierte Ideen sammeln, prüfen, verschieben
  { id: "ideenschmiede", name: "Schmiede", symbol: "🔧", farbe: "var(--bereich-schmiede)" },
  // Bündel-Export (23.10.2026, Phase 1): wiederverwendbare Welt-Inhalte als
  // ZIP für andere Runden teilen (siehe backend/app/campaigns/buendel_export.py).
  { id: "buendel", name: "Bündel", symbol: "🎁", farbe: "var(--bereich-buendel)" },
  // Whiteboard (25.10.2026): mehrere live mitzeichenbare Boards, Freigabe
  // fürs Mitzeichnen und Sichtbarkeit pro Board (siehe backend/app/zeichnungen).
  { id: "whiteboard", name: "Whiteboard", symbol: "🖊", farbe: "var(--bereich-whiteboard)" },
  { id: "battlemap", name: "Battlemap", symbol: "⬡", farbe: "var(--bereich-battlemap)" },
  // Drohnen & Fahrzeuge (25.10.2026, Phase 3): eigenes Blatt, Riggerkonsole-
  // Slots, Nuyen-Kauf — siehe docs/wiki/concepts/drohnen-fahrzeuge.md.
  { id: "drohnen", name: "Fahrzeuge & Drohnen", symbol: "⛭", farbe: "var(--bereich-drohnen)" },
  // Werkbank (29.10.2026, vorher "Reparatur" — Mark: "nennen wir das Menü
  // einfach Werkbank, Reparieren ist nur eine Option"): zwei Reiter,
  // Reparatur UND Augments (Zielfernrohr & Co. montieren), siehe
  // docs/wiki/concepts/augments-ausruestung.md.
  { id: "reparatur", name: "Werkbank", symbol: "🔧", farbe: "var(--bereich-drohnen)" },
  // Ring-Rätsel (03.11.2026): eine Ebene, acht Räume, SL klickt, Spieler sehen zu.
  { id: "raetsel", name: "Rätsel", symbol: "▣", farbe: "var(--bereich-protokoll)" },
];

// RPGrid (26.11.2026): Jede Kampagne gehört zu einem Spiel (Regelsystem).
// GridMonster bekommt eigene Figurenbereiche plus die systemneutralen
// Bereiche; alles NeotopiA-Spezifische (Bogen, Kampf, Shop, Rassen …) bleibt
// dort ausgeblendet. Ideenschmiede ist ausgeblendet, weil ihre KI-Entwürfe
// NeotopiA-Bögen erzeugen.
const GRIDMONSTER_BEREICHE: Bereich[] = [
  { id: "gm-menschen", name: "Menschen", symbol: "◉", farbe: "var(--bereich-pcs)" },
  { id: "gm-monster", name: "Monster", symbol: "✦", farbe: "var(--bereich-begleiter)" },
];
const SYSTEMNEUTRAL = new Set([
  "orte", "events", "fraktionen", "verbindungen", "graph", "wiki", "protokoll", "whiteboard", "battlemap", "raetsel",
]);

function bereicheFuer(spiel: string): Bereich[] {
  if (spiel === "GridMonster") return [...GRIDMONSTER_BEREICHE, ...BEREICHE.filter((b) => SYSTEMNEUTRAL.has(b.id))];
  return BEREICHE;
}

const SPIEL_SCHLUESSEL = "rpgrid:spiel";

const TITEL: Record<string, string> = {
  augments: "Körperkarte: wo sitzt welches Implantat",
  pcs: "Spielercharaktere",
  npcs: "Nichtspielercharaktere",
  nebenfiguren: "Nebenfiguren: Kontakte und Bekannte ohne Charakterbogen",
  orte: "Orte",
  events: "Ereignisse",
  verbindungen: "Beziehungen zwischen Entitäten",
  gegenstaende: "Gegenstände",
  shop: "Shop",
  graph: "Beziehungsgeflecht",
  zugang: "Spielerzugänge",
  wiki: "Kampagnen-Wiki",
  protokoll: "Ereignisprotokoll",
  kontakte: "Kontakte: wer kennt wen",
  party: "Party: wer gerade zusammen unterwegs ist",
  rassen: "Rassen: Baukasten und Freigabe",
  zusatzfertigkeiten: "Zusatzfertigkeiten: Katalog optionaler Fertigkeiten",
  hintergruende: "Hintergründe: narrativer Katalog",
  ideenschmiede: "Ideenschmiede: Entwürfe und Ideen",
  buendel: "Bündel: wiederverwendbare Welt-Inhalte als ZIP exportieren",
  whiteboard: "Whiteboard: gemeinsame Boards zum Live-Mitzeichnen",
  battlemap: "Battlemap: Hex-Karten für den Kampf",
  drohnen: "Fahrzeuge & Drohnen: eigenes Blatt, Riggerkonsole, Enyu-Kauf",
  reparatur: "Werkbank: Reparatur (Material + Probe) und Upgraden (montieren/demontieren)",
  raetsel: "Rätsel: acht Räume um das Ziel, die SL dreht den Ring",
  "gm-menschen": "Menschen",
  "gm-monster": "Monster",
};

const ENTITY_ANSICHT: Partial<Record<string, WeltAnsicht>> = {
  pcs: "pcs",
  npcs: "npcs",
  nebenfiguren: "nebenfiguren",
  orte: "orte",
  events: "events",
  fraktionen: "fraktionen",
  verbindungen: "verbindungen",
};

function CreateCampaignForm({
  onCreate,
  hinweis = "Noch keine Kampagne vorhanden.",
  onFertig,
}: {
  onCreate: (name: string) => Promise<unknown>;
  hinweis?: string;
  onFertig?: () => void;
}) {
  const [name, setName] = useState("");
  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    await onCreate(name);
    setName("");
    onFertig?.();
  }
  return (
    <form onSubmit={handleSubmit} style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center" }}>
      <p style={{ width: "100%" }}>{hinweis}</p>
      <input placeholder="Kampagnenname" value={name} onChange={(e) => setName(e.target.value)} required />
      <button type="submit">Kampagne anlegen</button>
    </form>
  );
}

function Dashboard() {
  const { me, logout } = useAuth();
  const { campaigns, loading, aktive, waehleKampagne, createCampaign, nachImportUebernehmen } = useCampaign();
  // Mobile Browser/PWAs werfen die Seite im Hintergrund aus dem Speicher —
  // beim Entsperren lädt sie neu. Der zuletzt offene Bereich wird deshalb
  // gemerkt, damit dieser Neustart nicht wie ein Rücksprung zur Startseite wirkt.
  const BEREICH_SCHLUESSEL = "pnptool:bereich:gm";
  const [bereichGemerkt, setBereichRoh] = useState(
    () => (typeof localStorage !== "undefined" && localStorage.getItem(BEREICH_SCHLUESSEL)) || "pcs",
  );
  const setBereich = (b: string) => {
    setBereichRoh(b);
    localStorage.setItem(BEREICH_SCHLUESSEL, b);
  };
  const [menueLayouts, setMenueLayouts] = useState<MenueLayouts>(LEER_LAYOUTS);
  // „Zum Chat“ im Nachrichten-Popup: auf die Kontakte schalten, dort öffnet sich der Chat.
  useEffect(() => beiChatOeffnen(() => setBereich("kontakte")), []);
  const [geraet, setGeraet] = useState<Geraet>(() => (typeof window === "undefined" ? "pc" : erkenneGeraet()));
  const [menueOffen, setMenueOffen] = useState(false);
  // Person-ID der SL-Vorschau, null = normale SL-Sicht. Dient zugleich als
  // React-key der Ansichten: bei einem Wechsel werden sie neu aufgebaut und
  // laden ihre Daten frisch gefiltert.
  const [viewAs, setViewAs] = useState<string | null>(null);

  const kampagne = aktive;

  // RPGrid-Startseite (Mark, 26.11.2026): erst das Spiel wählen, dann die
  // Kampagne. sessionStorage statt localStorage: ein neuer Login (neue
  // Sitzung) zeigt wieder die Spiel-Kacheln, ein Neuladen im selben Tab nicht.
  const [spiel, setSpielRoh] = useState<string | null>(() =>
    typeof sessionStorage === "undefined" ? null : sessionStorage.getItem(SPIEL_SCHLUESSEL),
  );
  const setSpiel = (s: string | null) => {
    setSpielRoh(s);
    if (s) sessionStorage.setItem(SPIEL_SCHLUESSEL, s);
    else sessionStorage.removeItem(SPIEL_SCHLUESSEL);
  };
  const spielDerKampagne = kampagne?.regelsystem ?? "NeotopiA";
  const imSpiel = !!spiel && !!kampagne && spielDerKampagne === spiel;
  const istGridMonster = spielDerKampagne === "GridMonster";
  const systemBereiche = useMemo(() => bereicheFuer(spielDerKampagne), [spielDerKampagne]);
  // Ein gemerkter Bereich aus dem anderen Spiel gilt hier nicht — dann der erste.
  const bereich = systemBereiche.some((b) => b.id === bereichGemerkt) ? bereichGemerkt : systemBereiche[0].id;
  const [neueKampagneSpiel, setNeueKampagneSpiel] = useState("NeotopiA");
  // Spiel-Optik (theme/gridmonster.css): gilt nur, solange man IN einer
  // GridMonster-Kampagne ist; Startseite und NeotopiA bleiben beim Theme.
  const gridOptik = imSpiel && istGridMonster;
  // Zählt jeden animierten Menüwechsel — der 3D-Boden fährt damit gleichzeitig
  // mit dem Wegfahren der alten Ansicht an, nicht erst beim Einparken.
  const [bodenFahrt, setBodenFahrt] = useState(0);
  useEffect(() => {
    if (gridOptik) document.documentElement.dataset.spiel = "gridmonster";
    else delete document.documentElement.dataset.spiel;
    return () => {
      delete document.documentElement.dataset.spiel;
    };
  }, [gridOptik]);
  const abmelden = () => {
    sessionStorage.removeItem(SPIEL_SCHLUESSEL);
    logout();
  };

  const [einstellungenOffen, setEinstellungenOffen] = useState(false);
  const [neueKampagneOffen, setNeueKampagneOffen] = useState(false);
  const [achievementsOffen, setAchievementsOffen] = useState(false);
  const [rastenOffen, setRastenOffen] = useState(false);
  // Zählt bei jeder erfolgreichen Rasten-/Vollheilung-Aktion hoch (siehe
  // RastenVerwaltung::onGeaendert) — PCKacheln.tsx hängt ihre bogenApi-Abfrage
  // daran, damit LP/Tödlich/Schwerheilbar sich ohne F5 aktualisieren.
  const [rastenVersion, setRastenVersion] = useState(0);

  useEffect(() => {
    menueApi.laden().then(setMenueLayouts).catch(() => undefined);
  }, []);

  useEffect(() => {
    const tick = () => setGeraet(erkenneGeraet());
    window.addEventListener("resize", tick);
    return () => window.removeEventListener("resize", tick);
  }, []);

  const menueBereiche = useMemo(() => {
    const slot = geraet === "tablet" ? menueLayouts.tablet : menueLayouts.pc;
    return sichtbareBereiche(systemBereiche, slot, geraet, bereich);
  }, [menueLayouts, geraet, bereich, systemBereiche]);

  // Kennung, mit der jede Ansicht neu aufgebaut wird: Wechsel der Kampagne
  // oder der Rollen-Sicht (viewAs) muss die Ansicht frisch laden lassen.
  const ansichtKennung = `${kampagne?.id ?? "keine"}:${viewAs ?? "gm"}:${bereich}`;

  const werkzeuge = (
    <>
      {/* Zurück zur RPGrid-Startseite (Spiel-Kacheln). */}
      <button type="button" className="cl-werkzeug" onClick={() => setSpiel(null)} title="Spiel wechseln">
        ⌂
      </button>
      {/* Aktive Kampagne wechseln bzw. neu anlegen — nur Kampagnen dieses Spiels. */}
      <KampagnenAuswahl
        kampagnen={(campaigns ?? []).filter((k) => (k.regelsystem ?? "NeotopiA") === spielDerKampagne)}
        aktiveId={kampagne?.id ?? null}
        onWaehlen={waehleKampagne}
        onNeu={() => {
          setNeueKampagneSpiel(spielDerKampagne);
          setNeueKampagneOffen(true);
        }}
      />
      {/* Geplante Werkzeuge (docs/ui-konzept.md): SL-Popups an Spieler und der
          Schalter fürs Tooltip-System. Sichtbar, aber deaktiviert — ein
          Schalter, der nichts tut, wäre irreführender als einer, der sagt,
          dass er noch nicht kann. */}
      {/* War laut docs/ui-konzept.md als "SL-Popups" vorgesehen und bis jetzt
          deaktiviert — hier ist die Funktion dahinter. */}
      {kampagne && <MitteilungSenden campaignId={kampagne.id} />}
      {/* Blitz-Symbol für die SL, um Nachrichten zu sehen (Chat-Benachrichtigungen). */}
      {kampagne && <MitteilungenBlitz personId={null} />}
      {/* Pokal-Symbol (27.09.2026, Marks Vorgabe): Achievement-Verwaltung,
          kein eigener Burgermenü-Eintrag. SL bekommt das volle
          Verwaltungsfenster (Katalog/Baukasten/Vorschläge/Vergabe). */}
      {kampagne && !istGridMonster && (
        <button type="button" className="cl-werkzeug" onClick={() => setAchievementsOffen(true)} title="Achievements">
          🏆
        </button>
      )}
      {kampagne && (
        <button
          type="button"
          onClick={() => setEinstellungenOffen(true)}
          title="Kampagnen-Einstellungen"
        >
          ⚙
        </button>
      )}
      <button type="button" className="cl-werkzeug" disabled title="Erklärungen einblenden — kommt noch">
        ?
      </button>
      <VollbildKnopf />
      <button type="button" className="cl-werkzeug" onClick={abmelden} title="Abmelden">
        ⏻
      </button>
    </>
  );

  const fuss = (
    <>
      <button type="button" onClick={() => setMenueOffen(true)} title="Burgermenü anpassen">
        ☰
      </button>
      <div className="cl-menue-fuss-text">
        <div style={{ color: "var(--text-leise)" }}>{me?.username}</div>
        <div>{me?.role === "GM" ? "Spielleitung" : me?.role}</div>
      </div>
    </>
  );

  // Neue Kampagne anlegen — über das Dropdown in der Kopfleiste oder die
  // Spiel-Kacheln erreichbar; das Spiel steht dabei schon fest.
  const neueKampagneFenster = (
    <Fenster
      offen={neueKampagneOffen}
      titel={`Neue ${neueKampagneSpiel}-Kampagne`}
      kennung="neue-kampagne"
      onSchliessen={() => setNeueKampagneOffen(false)}
    >
      <CreateCampaignForm
        hinweis="Name der neuen Kampagne:"
        onCreate={async (name) => {
          const neu = await createCampaign(name, neueKampagneSpiel);
          setSpiel(neueKampagneSpiel);
          return neu;
        }}
        onFertig={() => setNeueKampagneOffen(false)}
      />
    </Fenster>
  );

  const shell = (
    <>
      {/* 3D-Gitterboden der GridMonster-Optik, fährt bei jedem Menüwechsel kurz an. */}
      {gridOptik && <GridBoden fahrt={`${kampagne?.id}:${bodenFahrt}`} />}
      <CommlinkShell
      bereiche={menueBereiche}
      aktiv={bereich}
      onBereichWechsel={setBereich}
      titel={kampagne ? `${kampagne.name} — ${TITEL[bereich] ?? ""}` : "Keine Kampagne"}
      werkzeuge={werkzeuge}
      fuss={fuss}
      atmosphaere={!istGridMonster}
      wechsel={istGridMonster ? "fahrt" : "balken"}
      onWechselStart={istGridMonster ? () => setBodenFahrt((n) => n + 1) : undefined}
      themeWahl={!istGridMonster}
      marke={istGridMonster ? { zeichen: "✦", name: "GridMonster", zeile: "RPGrid // v0.1" } : undefined}
      /* Jede fokussierte Weltansicht teilt sich ihre Fläche selbst ein;
         lange Detailinhalte öffnen weiterhin im Fenster. */
      statisch={
        bereich === "pcs" ||
        bereich === "npcs" ||
        bereich === "nebenfiguren" ||
        bereich === "orte" ||
        bereich === "events" ||
        bereich === "verbindungen" ||
        bereich === "gegenstaende" ||
        bereich === "shop" ||
        bereich === "graph" ||
        bereich === "begleiter" ||
        bereich === "kampf" ||
        bereich === "wiki" ||
        bereich === "protokoll" ||
        bereich === "augments" ||
        bereich === "gm-menschen" ||
        bereich === "gm-monster"
      }
    >
      {loading && <p style={{ color: "var(--text-leise)" }}>Lade Kampagnen…</p>}
      {!loading && campaigns && campaigns.length === 0 && <CreateCampaignForm onCreate={createCampaign} />}

      {!loading && kampagne && (
        <>
          {/* Spieler-Vorschau gibt es für GridMonster noch nicht (Spieler-Seite folgt). */}
          {!istGridMonster && <ViewAsSwitcher campaignId={kampagne.id} value={viewAs} onChange={setViewAs} />}

          <EinstellungenFenster
            campaignId={kampagne.id}
            campaignName={kampagne.name}
            offen={einstellungenOffen}
            onSchliessen={() => setEinstellungenOffen(false)}
            onImportiert={(neu) => nachImportUebernehmen(neu.id)}
          />

          <Fenster
            offen={achievementsOffen}
            breit
            titel="🏆 Achievements"
            unterzeile="Katalog, Baukasten, Auto-Vorschläge, manuelle Vergabe"
            kennung="achievement-verwaltung"
            onSchliessen={() => setAchievementsOffen(false)}
          >
            <AchievementVerwaltung campaignId={kampagne.id} />
          </Fenster>

          <Fenster
            offen={rastenOffen}
            titel="🏕️ Rasten"
            unterzeile="Heilung über Zeit, kein Würfeln"
            kennung="rasten-verwaltung"
            onSchliessen={() => setRastenOffen(false)}
          >
            <RastenVerwaltung campaignId={kampagne.id} onGeaendert={() => setRastenVersion((v) => v + 1)} />
          </Fenster>

          {ENTITY_ANSICHT[bereich] && (
            <EntityManager
              key={ansichtKennung}
              campaignId={kampagne.id}
              ansicht={ENTITY_ANSICHT[bereich]!}
              onRastenOeffnen={() => setRastenOffen(true)}
              rastenVersion={rastenVersion}
            />
          )}
          {bereich === "gegenstaende" && <GegenstaendeUebersicht key={ansichtKennung} campaignId={kampagne.id} />}
          {bereich === "shop" && <ShopUebersicht key={ansichtKennung} campaignId={kampagne.id} eigenePersonId={null} istGm />}
          {bereich === "begleiter" && <BegleiterVerwaltung key={ansichtKennung} campaignId={kampagne.id} />}
          {bereich === "flora-fauna" && <FloraFaunaUebersicht key={ansichtKennung} campaignId={kampagne.id} />}
          {bereich === "party" && <PartyVerwaltung key={ansichtKennung} campaignId={kampagne.id} />}
          {bereich === "rassen" && <RassenUebersicht key={ansichtKennung} campaignId={kampagne.id} />}
          {bereich === "zusatzfertigkeiten" && (
            <ZusatzfertigkeitenVerwaltung key={ansichtKennung} campaignId={kampagne.id} />
          )}
          {bereich === "hintergruende" && (
            <HintergruendeVerwaltung key={ansichtKennung} campaignId={kampagne.id} />
          )}
          {bereich === "kampf" && <Kampfmodus key={ansichtKennung} campaignId={kampagne.id} />}
          {/* GridMonster-Grundgerüst (26.11.2026) */}
          {bereich === "gm-menschen" && <GridFiguren key={ansichtKennung} campaignId={kampagne.id} art="mensch" />}
          {bereich === "gm-monster" && <GridFiguren key={ansichtKennung} campaignId={kampagne.id} art="monster" />}
          {bereich === "graph" && <CampaignGraphView key={ansichtKennung} campaignId={kampagne.id} />}
          {bereich === "zugang" && <SpielerVerwaltung campaignId={kampagne.id} />}
          {bereich === "wiki" && (
            <WikiAnsicht
              key={ansichtKennung}
              campaignId={kampagne.id}
              onNavigateToIdeenschmiede={() => setBereich("ideenschmiede")}
            />
          )}

          {bereich === "protokoll" && <ProtokollAnsicht key={ansichtKennung} campaignId={kampagne.id} />}

          {/* Augments: Koerperkarte (wo sitzt welches Implantat). */}
          {bereich === "augments" && <AugmentsAnsicht key={ansichtKennung} campaignId={kampagne.id} />}

          {/* Kontakte: SL verwaltet wer wen kennt und wer mit wem chatten kann. */}
          {bereich === "kontakte" && <KontakteGm key={ansichtKennung} campaignId={kampagne.id} />}

          {/* Ideenschmiede: Entwürfe und KI-Ideen sammeln, prüfen, verschieben. */}
          {bereich === "ideenschmiede" && <IdeenschmiedeAnsicht key={ansichtKennung} campaignId={kampagne.id} />}

          {/* Bündel-Export (Phase 1): wiederverwendbare Welt-Inhalte als ZIP teilen. */}
          {bereich === "buendel" && <BuendelAnsicht key={ansichtKennung} campaignId={kampagne.id} />}

          {/* Whiteboard: mehrere live mitzeichenbare Boards. */}
          {bereich === "whiteboard" && (
            <ZeichnungenAnsicht key={ansichtKennung} campaignId={kampagne.id} istGm />
          )}
          {bereich === "battlemap" && (
            <BattlemapAnsicht key={ansichtKennung} campaignId={kampagne.id} istGm />
          )}

          {/* Drohnen & Fahrzeuge (Phase 3): Burgermenü, Riggerkonsole-Slots, Nuyen-Kauf. */}
          {bereich === "drohnen" && <DrohnenUebersicht key={ansichtKennung} campaignId={kampagne.id} istGm />}

          {/* Werkbank (29.10.2026, vorher "Reparatur"): Reparatur + Augments in einem Burgermenü. */}
          {bereich === "reparatur" && <WerkbankUebersicht key={ansichtKennung} campaignId={kampagne.id} />}
          {bereich === "raetsel" && (
            <RaetselTafelAnsicht key={ansichtKennung} campaignId={kampagne.id} istGm />
          )}
        </>
      )}
    </CommlinkShell>

      {neueKampagneFenster}
      <MenueAnpassen
        offen={menueOffen}
        onSchliessen={() => setMenueOffen(false)}
        bereiche={systemBereiche}
        layouts={menueLayouts}
        geraet={geraet}
        onSpeichern={async (layouts) => {
          const gespeichert = await menueApi.speichern(layouts);
          setMenueLayouts(gespeichert);
        }}
      />
    </>
  );

  // RPGrid-Startseite: solange kein Spiel gewählt ist (oder die gemerkte
  // Kampagne zu einem anderen Spiel gehört), die Spiel-Kacheln zeigen.
  if (!loading && campaigns && !imSpiel) {
    return (
      <>
        <SpielStart
          kampagnen={campaigns}
          onBetreten={(s, id) => {
            waehleKampagne(id);
            setSpiel(s);
          }}
          onNeueKampagne={(s) => {
            setNeueKampagneSpiel(s);
            setNeueKampagneOffen(true);
          }}
          onAbmelden={abmelden}
        />
        {neueKampagneFenster}
      </>
    );
  }

  // Ohne Kampagne gibt es keine Leitung, die man öffnen könnte.
  if (!kampagne) return shell;

  return (
      <MitteilungenAnbieter campaignId={kampagne.id} personId={null} istSl>
        {shell}
        {/* Popup für Chat-Benachrichtigungen (NACHRICHT-Art) von Spielern. */}
        <MitteilungPopup />
        {/* KI-Alltagswunsch-Freigabe (24.09.2026): ein Spieler hat einen
            Verkäufer nach etwas Alltäglichem gefragt, die KI schlägt Preis
            vor — die SL entscheidet hier. */}
        <AlltagswunschFreigabePopup />
      </MitteilungenAnbieter>
    );
}

/**
 * Weiche zwischen den drei Zuständen: Spielleitung, Spieler, niemand.
 *
 * Die Rolle kommt aus dem Sitzungs-Cookie (/api/auth/me). Spieler und
 * Spielleitung teilen sich dasselbe Cookie — es kann also immer nur eine
 * Rolle gleichzeitig aktiv sein. Für Marks Aufbau (ein Gerät, eine Rolle)
 * ist das richtig; wer beides zugleich braucht, nimmt ein zweites
 * Browserprofil oder ein privates Fenster.
 */
function Shell() {
  const { me, loading } = useAuth();

  if (loading) {
    return (
      <div className="cl-start" role="status">
        Commlink
      </div>
    );
  }

  // Der Charakter haengt fest am Zugang, es gibt also nichts mehr zu waehlen.
  if (me?.role === "PLAYER") {
    return <SpielerAnsicht onAbgemeldet={() => window.location.reload()} />;
  }

  if (me) return <Dashboard />;

  // Gemeinsames Anmeldefenster (Mark, 22.09.2026): Spieler sehen den
  // Anmelde-Weg zuerst, die SL muss extra klicken — deutlich mehr
  // Spieler- als SL-Logins am Tisch, das vermeidet Verwechslungen.
  return <AnmeldeFenster />;
}

function App() {
  return (
    <AuthProvider>
      <Shell />
    </AuthProvider>
  );
}

export default App;
