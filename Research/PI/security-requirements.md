# Säkerhetskrav — Pi-brygga mot extern exekutor

Kraven gäller en framtida integration där Pi får anropa JAR-NILS-verktyg.
De är **krav för utvärdering**, inte implementerade eller godkända. Varje krav
ska kunna verifieras med ett test innan en integration får aktiveras.

## SR-1 — Ingen inbyggd fil- eller shellåtkomst

Pi startas med `--no-builtin-tools` (eller motsvarande SDK-konfiguration) så att
`read`, `write`, `edit`, `bash` inte är tillgängliga för modellen. All åtkomst
går via registrerade, scope-kontrollerade verktyg.

*Varför:* annars får modellen filsystem och shell förbi ENIGMA:s scope-checks.
*Verifiering:* `get_state`/verktygslista visar endast allowlistade verktyg;
försök att anropa ett inbyggt verktyg avvisas.

## SR-2 — Verktygsallowlist per uppdrag

Den verktygsuppsättning som exponeras ska härledas ur uppdragets
behörighetsprofil. Ett verktygsanrop utanför profilen ska avvisas **och
returneras som fel** (`isError: true`), aldrig som tomt resultat.

*Varför:* ett tyst tomt resultat kan tolkas som framgång av modellen.
*Verifiering:* negativt test med ett verktyg utanför profilen ger
`tool_execution_end` med `isError: true` och ett maskinläsbart skäl.

## SR-3 — Auktorisation i exekvatorn, inte i modellen

Behörighetsbeslutet fattas av den externa exekvatorn utifrån en signerad eller
på annat sätt autentiserad uppdragsidentitet. Modellens argument får aldrig
utgöra behörighetsbevis.

*Varför:* modellutdata är ett förslag, inte ett beslut (JAR-NILS-principen).
*Verifiering:* manipulerade argument (t.ex. annan sökväg, annat objekt-ID) ger
avslag i exekvatorn.

## SR-4 — Autentiserad, loopback-bunden transport

Bryggan använder en unik, slumpad token per session (minst 32 byte), skickad i
`Authorization`-header, och lyssnar endast på loopback. Token får inte skrivas
till logg, konfiguration som versionshanteras eller modellkontext.

*Verifiering:* anrop utan token → 401; anrop från annat gränssnitt → avvisas;
`grep` i loggar och repo visar ingen token.

## SR-5 — Indata-validering före exekvering

Verktygsparametrar valideras mot ett strikt schema (TypeBox/JSON Schema) med
okända fält avvisade, storleksgränser per fält och total argumentstorlek.

*Varför:* modellen kan skicka godtyckliga eller mycket stora argument.
*Verifiering:* schemafel, för stora argument och okända fält ger strukturerat
fel utan sidoeffekt.

## SR-6 — Tidsgräns och resursgräns per anrop

Varje verktygsanrop har egen timeout, maximal utdatastorlek och ett tak för
samtidiga anrop. Timeout avbryter det externa anropet via `AbortSignal` och
returnerar ett fel till modellen.

*Verifiering:* ett långsamt verktyg avbryts och loopen fortsätter utan låsning.

## SR-7 — Idempotens per `toolCallId`

Exekvatorn deduplicerar på `toolCallId` och returnerar samma svar vid
upprepning, så att Pi:s retries eller parallella anrop inte dubbelutför en
sidoeffekt.

*Verifiering:* samma `toolCallId` två gånger ger ett sidoeffekt-spår, inte två.

## SR-8 — Granskningslogg utan hemligheter

Varje anrop loggas med tidsstämpel, uppdrags-ID, verktygsnamn, `toolCallId`,
beslut och resultatstatus. Argument loggas **inte** i klartext om de kan
innehålla hemligheter eller personuppgifter; loggen ska vara tillräcklig för att
återskapa beslutsordningen, inte för att återskapa nyttolasten.

*Verifiering:* granskning av en körning kan svara på vem/vad/när/varför utan att
hemligheter förekommer i loggen.

## SR-9 — Kontrollerad modellåsning

Ett uppdrag som kräver en viss modell ska låsa modellen. Tyst fallback eller
`set_model` mitt i en arbetsorder ska vara otillåtet eller loggas som avvikelse.

*Varför:* kostnad och förmåga får inte ändras utan PM-beslut.
*Verifiering:* modellbyte under pågående uppdrag avvisas eller flaggas.

## SR-10 — Avgränsad kontext och avstängd auto-kompaktion

ENIGMA Core äger vilken kontext som skickas. Pi:s automatiska kompaktion ska vara
avstängd (eller dess resultat aldrig bli auktoritativt) eftersom två samtidiga
komprimeringsstrategier kan tappa evidens.

*Verifiering:* en kontext som överskrider budgeten fail-closes av ENIGMA, inte av
Pi:s kompaktion.

## SR-11 — Extensioner är betrodd kod

Endast extensioner från en granskad, versionslåst källa får laddas. Extensioner
kör med processens rättigheter och får därför inte hämtas dynamiskt från nätet
eller från modellutdata.

*Verifiering:* `-e`-sökvägar och npm-paket är pinnade; ingen dynamisk import.

## SR-12 — Beroende- och licensgranskning

Pi och `pi-ai` drar in leverantörs-SDK:er. Innan en integration godkänns ska
transitiva beroenden, licenser och offline-krav inventeras, och versionen pinnas
exakt (inte `^`).

*Verifiering:* låst versionsfil och genomförd inventering finns dokumenterad.

## SR-13 — Ingen hemlighet i modellkontext

API-nycklar, tokens och interna sökvägar får inte skickas till modellen eller
hamna i Pi:s sessionsfiler. Sessionsfiler ska behandlas som känsliga.

*Verifiering:* granskning av sessionsfil och skickad kontext visar inga
hemligheter; filbehörighet är begränsad.

## Kvarstående lucka

Automatisk statisk analys (Aikido/Semgrep/Bandit) fanns inte tillgänglig på
arbetsmaskinen vid framtagningen. Granskningen är manuell och ska upprepas med
verktygsstöd innan en implementation godkänns.
