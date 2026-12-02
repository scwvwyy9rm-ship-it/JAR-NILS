# JN-RESEARCH-PI-002 — uppdrag och acceptanskriterier

**Utgångspunkt:** JN-RESEARCH-PI-001 (avslutat). Det verifierade Pi-experimentet
2026-12-02 är baslinje och **ska inte upprepas utan konkret anledning**.

**Status:** förslag till forskningsuppdrag. Ingen implementation är påbörjad och
ingen ändring av aktiv Hermes-arkitektur är gjord.

## 1. Syfte

Avgöra om Pi kan användas i JAR-NILS som (a) verktygsharness kopplad till Hermes
agentloop och (b) fristående modellager via `pi-ai`, utan att ENIGMA Core,
scope-checks, operatörsgodkännanden eller fail-closed-budgetar kringgås.

## 2. Verifierad baslinje

- Pi `@earendil-works/pi-coding-agent` 1.7.0, `@earendil-works/pi-ai` 1.7.0.
- `NATIVE_CHAIN_OBSERVED`: modell → strukturerat `toolCall` → Pi-extension →
  extern exekutor → `toolResult` → slutsvar som använder resultatet,
  `agent_settled: true`.
- `toolCallId` bevaras genom hela kedjan.
- Inget per-request-verktygsfält finns i RPC; verktyg bestäms vid start.
- Detaljer: [`README.md`](README.md), [`probe/`](probe/).

## 3. Arbetsströmmar

### W1 — Bryggkontrakt (Pi ↔ extern exekutor)

Definiera det minimala kontraktet: verktygsschema, `toolCallId`, uppdragsidentitet,
beslut, felmodell, timeout, idempotens. Kontraktet ska vara transportoberoende
och testas med en dummy-exekvator innan Hermes kopplas in.

*Leverans:* `BRIDGE-CONTRACT.md` + negativa tester (SR-1, SR-2, SR-5, SR-6, SR-7).

### W2 — Hermes agentloop

Utred integrationspunkten mot Hermes **utan att ändra aktiv arkitektur**: var
verktygsregistrering, godkännandeflöde och avbrott ska kopplas, och om Pi ska
köras som separat RPC-process eller in-process via SDK. Jämför alternativen mot
latens, isolering och granskningsbarhet.

*Leverans:* beslutsunderlag med rekommendation, ingen merge till `main`.

### W3 — `pi-ai` som fristående modellager

Pröva om `pi-ai` kan ersätta leverantörsspecifik modellkod i JAR-NILS: enhetlig
tool_call-hantering, kostnadsräkning, katalog. Mäta beroendeyta, licenser,
offline-beteende och faktisk kodmängd som kan tas bort.

*Leverans:* mätning + rekommendation (ersätt / komplettera / avstå).

### W4 — ENIGMA Core-söm

Fastställa gränssnittet: ENIGMA kompilerar kontext och sätter budget; Pi får
endast kompilerad kontext som explicit indata och en härledd verktygslista.
Pröva att Pi:s auto-kompaktion är avstängd och att budgetöverskridande
fail-closes av ENIGMA.

*Leverans:* söm-beskrivning + test som visar fail-closed (SR-10).

### W5 — Säkerhet

Verifiera [`security-requirements.md`](security-requirements.md) punkt för punkt
med verktygsstöd (statisk analys + negativa tester). Stäng luckan som noterats
där.

### W6 — Utvärdering

Definiera ett litet, reproducerbart uppsättning arbetsordrar där Pi och nuvarande
väg jämförs på: korrekthet, antal modellanrop, latens, kostnad och andel
verktygsanrop som avvisas korrekt. Ingen bred benchmark.

## 4. Icke-mål

- Ingen ändring av aktiv Hermes-arkitektur, modellkonfiguration eller
  behörighetspolicy utan nytt PM-beslut.
- Ingen produktionsaktivering, ingen deploy, inga nya kostnader.
- Ingen upprepning av det verifierade experimentet utan konkret anledning.
- Ingen egen modellträning eller finjustering.

## 5. Bindande villkor

- All data stannar på Lillen 2; inga hemligheter i loggar, sessionsfiler eller
  modellkontext.
- Pi får inte bli en väg runt ENIGMA Core, scope-checks eller godkännanden.
- Avgiftsbelagda modeller kräver PM-mandat; PM behåller modellvalet.
- Arbetsordrar som kräver verktygsfunktionalitet får inte startas med en modell
  som saknar native tool calling.

## 6. Acceptans för 002

Uppdraget är godkänt när:

1. W1-kontraktet finns och negativa tester för SR-1/2/5/6/7 passerar.
2. W2 ger ett jämförande beslutsunderlag (RPC vs SDK) med rekommendation.
3. W3 redovisar uppmätt beroendeyta och en motiverad rekommendation.
4. W4 visar att ENIGMA:s budget är auktoritativ och att Pi inte komprimerar
   tyst.
5. W5 redovisar varje säkerhetskrav som uppfyllt eller inte uppfyllt, utan
   "delvis" utan motivering.
6. W6 redovisar mätning på den definierade uppsättningen, inklusive vad som
   **inte** kunde mätas.
7. Inga ändringar är gjorda i aktiv Hermes-arkitektur.

## 7. Risker

| Risk | Effekt | Motåtgärd |
|---|---|---|
| Dubbel kontextkompilering | Tyst tappad evidens | SR-10, ENIGMA äger indata |
| Inbyggda verktyg aktiveras | Förbikopplad scope | SR-1, explicit allowlist |
| Modellfallback | Ändrad kostnad/förmåga | SR-9, modellåsning |
| Stor beroendeyta | Underhålls- och licensrisk | W3-mätning, pinnade versioner |
| Övertro på probe-resultatet | Felaktig produktionskvalificering | Uttrycklig "inte bevisat"-lista |

## 8. Föreslagen ordning

W1 → W5 (löpande) → W4 → W2 → W3 → W6.

W4 före W2 eftersom sömmen mot ENIGMA avgör vilken åtkomstmodell som är möjlig.
W3 kan köras parallellt och kräver ingen Hermes-koppling.

## 9. Vad PM behöver besluta

1. Ska 002 startas med den föreslagna ordningen?
2. Är RPC (separat process) eller SDK (in-process) den föredragna
   integrationsformen att utreda först?
3. Ska `pi-ai` utredas som kandidat för JAR-NILS gemensamma modellager, eller
   endast inom Pi-spåret?
