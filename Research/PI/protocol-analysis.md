# Protokollanalys — Pi som harness och modellager

Analysen bygger på Pi 1.7.0 (se [`versions.md`](versions.md)) och det verifierade
probe-resultatet i [`probe/pi-rpc-evidence.json`](probe/pi-rpc-evidence.json).

## 1. Frågan

Kan Pi användas så att JAR-NILS behåller:

1. **modellvalet** (vilken modell som får användas för vilken arbetsorder),
2. **verktygsauktoriteten** (vilka verktyg som finns och vad de får göra),
3. **kontextägandet** (vilken kontext som skickas, och varför),
4. **beviskedjan** (att ett resultat kan härledas till en faktisk exekvering)?

## 2. Lagerdelning

```
JAR-NILS / ENIGMA Core        kontexturval, budget, scope, godkännanden
        │  (explicit indata: systemprompt, kontextblock, verktygslista)
        ▼
Pi (coding-agent 1.7.0)       agentloop, meddelandehistorik, verktygsloop,
        │                     kompaktion, retries, streaming
        ├── pi-ai 1.7.0       modellagret: katalog, API-adaptrar, tool_call-parsning
        ▼
Extension / MCP               applikationens verktyg (brygga till extern exekutor)
        ▼
Extern exekutor               behörighetskontroll + faktisk exekvering
```

Poängen med uppdelningen: **Pi äger loopen, inte policyn.** Varje verktyg som
exponeras via en extension är applikationens eget, och exekveringen kan ligga
utanför Pi. Modellen ser bara de verktyg som applikationen registrerade.

## 3. Verifierat verktygsflöde

Från probe-körningen (lokal modell, `--no-builtin-tools --tools hermes_echo`):

```
tool_execution_start  { toolCallId, toolName: "hermes_echo", args: { text } }
tool_execution_end    { toolCallId, result: "HERMES-EXECUTED::..." , isError: false }
agent_end             { messages: [ ... assistant med toolCall ... ] }
agent_settled         { }
```

Slutsvaret innehöll det värde som den externa exekutorn returnerade, inte det
värde modellen skickade in. Det skiljer ett verkligt verktygsanrop från ett
textsubstitut: modellen kunde inte ha producerat returvärdet själv.

Kedjan är alltså:

1. modellen emitterar ett strukturerat `toolCall` (id, namn, JSON-argument),
2. Pi validerar mot registrerad `parameters` (TypeBox) och anropar extensionens
   `execute(toolCallId, params, signal, onUpdate, ctx)`,
3. extensionen gör ett explicit anrop till den externa exekutorn,
4. returvärdet blir ett `toolResult`-meddelande kopplat till `toolCallId`,
5. modellen får resultatet och avslutar,

Pi:s `agent_settled` bekräftar att inget mer körs automatiskt.

## 4. Åtkomstmodeller och var verktyg kan definieras

| Yta | Verktyg definieras | Lämplig för |
|---|---|---|
| CLI | `--tools` (inbyggda), `-e ext.ts`, MCP | manuell körning, felsökning |
| RPC | **endast vid start**: `--tools`, `-e`, MCP | att driva Pi som separat process |
| SDK | `customTools`, `tools`, extension-fabrik | in-process i en Node/Bun-tjänst |
| ACP | `mcpServers` i `session/new` | Pi som underagent i en annan editor |

**Kritisk begränsning:** RPC har inget per-request-fält för verktyg. En klient
kan inte skicka en verktygslista med `prompt`. Vill man variera verktyg per
uppdrag över RPC måste man antingen starta om Pi med en annan `-e`/`--tools`,
eller låta en enda extension läsa en **policy** och avvisa verktygsanrop som
ligger utanför uppdraget. Det senare är det som prövades i proben (ett enda
verktyg, explicit allowlist).

Konsekvens för en framtida brygga: policyn måste antingen ägas av processens
startkonfiguration (enklare att granska, svårare att variera) eller av
exekvatorn (flexiblare, kräver att exekvatorn är den enda auktoriteten).
Blandmodellen — Pi som både väljer och verkställer — bör undvikas.

## 5. Sessions- och kontextmodell

- `--no-session` ger ingen persistens; historiken lever bara i processen.
- Sessionsfiler skrivs som JSONL under agentkatalogen och kan läsas tillbaka
  (`--session`, `switch_session`, `fork`, `clone`).
- Kompaktion (`compact`, `set_auto_compaction`) är Pi:s egen mekanism och
  **ersätter** inte ENIGMA:s kontextkompilering. Två samtidiga
  komprimeringsstrategier ger otydligt ägarskap och svårgranskad historik.
- RPC skickar hela meddelandehistoriken till modellen; Pi:s `get_messages` kan
  användas för revisionsändamål.

Slutsats: låt ENIGMA äga **vilken** kontext som skickas in, och stäng av eller
begränsa Pi:s automatiska kompaktion i en integration. Annars kan Pi tysta
bort historik som ENIGMA räknat in i budgeten.

## 6. Fel, avbrott och samtidighet

- Verktygsfel returneras som ett `toolResult` med `isError: true`; loopen
  fortsätter och modellen får chansen att korrigera. Det innebär att **ett
  behörighetsavslag måste se ut som ett fel**, inte som tomt resultat, annars
  kan modellen tolka avslaget som framgång.
- `abort` avbryter pågående körning; en extension får en `AbortSignal` och ska
  avbryta sitt externa anrop.
- `agent_settled` är den enda säkra signalen för "klart" när retries och köade
  meddelanden är påslagna.
- Parallella verktygsanrop kan förekomma; exekvatorn måste vara idempotent per
  `toolCallId` och tåla samtidighet.
- Tidsgränser: Pi har ingen garanterad övre gräns för ett enskilt verktyg.
  Bryggan måste sätta egen timeout och returnera ett strukturerat fel.

## 7. `pi-ai` som fristående modellager

`@earendil-works/pi-ai` 1.7.0 är separat från harness: modellkatalog, API-typer
(`openai-completions`, `anthropic-messages`, `google-generative-ai`), streaming,
verktygsanrop, token- och kostnadsräkning. Det gör den intressant även utan
coding-agenten:

- Ett gemensamt modellager för JAR-NILS skulle kunna ersätta egen
  leverantörsspecifik kod och ge enhetlig hantering av tool calls och kostnad.
- Modellagret innehåller **ingen** policy: inga scope-checks, inga
  godkännanden, ingen kontextbudget. Det är ett plus — policyn stannar hos
  JAR-NILS — men också ett krav: lagret får inte förväxlas med en harness.
- `pi-ai` drar in leverantörs-SDK:er (`openai`, `@anthropic-ai/sdk`,
  `@google/genai`, AWS Bedrock). Det påverkar beroendeyta, licensgranskning och
  offline-krav. En integration bör mäta installerad storlek och antal
  transitiva beroenden innan den rekommenderas.

## 8. Relevans för ENIGMA Core

ENIGMA Core kompilerar kontext med strikta storleksgränser,
evidens-ID-deduplicering och fail-closed beteende när budgeten överskrids.
Pi:s roll måste därför vara **nedströms** ENIGMA:

1. ENIGMA väljer och kompilerar kontext, sätter budget och scope.
2. Den kompilerade kontexten skickas som explicit indata till Pi (systemprompt
   eller första meddelande) — inte som Pi:s egen fil-/sessionshistorik.
3. Verktygslistan som Pi exponerar härleds ur samma uppdragsdefinition som
   ENIGMA använde, så att modellen inte kan välja ett verktyg utanför scopet.
4. Resultat och `toolCallId` förs tillbaka till JAR-NILS beviskedja.

Risker som måste prövas i 002:

- **Dubbel kontextkompilering** (ENIGMA + Pi:s kompaktion) — kan tysta tappa
  evidens. Kräver att Pi:s auto-kompaktion stängs av eller att Pi:s historik
  aldrig blir auktoritativ.
- **Verktygsdrift** — om Pi:s inbyggda verktyg (`read`, `bash`, `edit`) är
  aktiverade förbi ENIGMA får modellen filsystem- och shellåtkomst utan
  scope-check. `--no-builtin-tools` är då ett krav, inte en preferens.
- **Tyst modellväxling** — Pi kan byta modell (`set_model`, fallback). Ett
  uppdrag som kräver en specifik modell måste låsa modellen, annars kan
  kostnad och förmåga ändras mitt i en arbetsorder.

## 9. Vad beviset visar och inte visar

Visar: att Pi 1.7.0 kan driva en strukturerad verktygsloop där exekveringen
ligger utanför Pi, att `toolCallId` bevaras genom kedjan, och att slutsvaret
bygger på det externa resultatet.

Visar inte: prestanda, kostnad, robusthet under last, beteende vid
leverantörsavbrott, eller att modellen väljer rätt verktyg i ett verkligt
uppdrag. Inget av detta får citeras som produktionskvalificering.

## 10. Öppna frågor för 002

1. Ska Pi köras som separat process (RPC) eller in-process (SDK) i Hermes?
2. Var ska verktygspolicyn ägas: startkonfiguration eller exekvator?
3. Kan Pi:s kompaktion stängas av helt i den valda åtkomstmodellen?
4. Vilken minsta gemensam verktygsschema-delning krävs mellan Hermes och Pi?
5. Är `pi-ai` ett rimligt modellager även utan harness, givet beroendeytan?
6. Hur mappas Pi:s `toolCallId` till Hermes exekverings-ID utan dubbel sanning?
