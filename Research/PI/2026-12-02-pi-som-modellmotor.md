# Pi som gemensam modellmotor under Hermes

**Ärende:** JN-RESEARCH-PI-002 · isolerad experimentfas
**Datum:** 2026-12-02
**Status:** Experiment genomfört. Produktionslösning B/C **ej** byggd. Beslut inväntas.
**Omfattning:** arkitektur A (pi-proxy-gateway) verifierad; B och C undersökta och jämförda.

---

## 0. Sammanfattning

Pi kan användas som modellmotor under Hermes, men **endast över en processgräns**. Pi:s modellager är TypeScript (`@earendil-works/pi-ai`), Hermes är Python; det finns ingen delad processväg. Den enda realistiska kopplingen är att Pi exponerar ett OpenAI-kompatibelt HTTP-gränssnitt som Hermes anropar som en namngiven custom provider.

Detta verifierades end-to-end i en fullständigt isolerad miljö:

- **14/14** funktionstester mot gatewayen passerade (auth, modellkatalog, streaming, historik, sekventiella och parallella verktygsanrop, strukturerade verktygsresultat, reasoning, felvägar).
- **Hermes → gateway → Pi → Ollama** svarade korrekt, och Hermes skapade en fil via sitt eget `write_file`-verktyg. Verktygsexekveringen låg bevisligen hos Hermes; gatewayen returnerade bara `tool_calls`.
- **Protokoll-overhead är försumbar:** −13 ms median (inom brus) jämfört med direktanslutning när anropet avslutas naturligt.
- **Men pi-ai fortsätter generera förbi klientens `max_tokens`.** Vid `max_tokens: 48` producerade vägen via Pi 1183 output-tokens och 25,2 s, mot 48 tokens och 1,1 s direkt. Det är en 20–35× latensförsämring som inte beror på HTTP-hoppet utan på Pi:s längd-continuation. Detta är den enskilt viktigaste kostnaden med arkitektur A och C.

**Rekommendation:** behåll A som bevisad PoC men **publicera inte** som produktionsmotor förrän längd-continuation kan stängas av eller kringgås, och tills en modell med tillförlitlig tool calling i 18-verktygsläget är vald. Utred C (fristående `pi-ai`) som produktionsspår: samma modellager, men utan agentloop, utan sessionshantering och utan den fortsatta genereringen — C-proben visade att `pi-ai` ensamt klarar text, native tool calls och usage på ~100 MB RSS.

---

## 1. Frågan och avgränsningen

Frågan var om Pi kan integreras i Hermes som en *gemensam modellmotor* — det vill säga att Hermes egna agentloop, verktyg och profiler behålls, medan modellåtkomst, autentisering och providerabstraktion flyttas till Pi.

PM godkände ett avgränsat proof-of-concept enligt arkitektur A, en jämförande bedömning av B, samt en undersökning av C. Produktionslösning B eller C fick **inte** byggas.

---

## 2. Arkitekturer

### A — pi-proxy-gateway (prövad)

```
Hermes (Python)                      Pi (Node/TS)
┌──────────────────┐   OpenAI-kompatibelt   ┌─────────────────────────┐
│ agentloop        │   HTTP på loopback     │ pi-proxy-gateway 0.4.1  │
│ verktyg (ägare)  │ ─────────────────────► │  ↓ modellregistry       │
│ profiler         │ ◄───────────────────── │  ↓ pi-ai streamSimple   │
└──────────────────┘   SSE + tool_calls     └───────────┬─────────────┘
                                                        │ provider-API
                                                   ┌────▼─────┐
                                                   │ Ollama / │
                                                   │ OpenAI / │
                                                   │ Anthropic│
                                                   └──────────┘
```

Gatewayen är ett Pi-*extension*. Den startar en HTTP-server inuti en löpande Pi-instans och lånar Pi:s modellregistry, vilket innebär att den ärver Pi:s inloggningar och providerkonfiguration utan att själv lagra nycklar. Den har `/v1/models`, `/v1/chat/completions`, `/v1/messages` och `/health` — **ingen `/v1/responses`**.

### B — egen Pi-brygga

Egen Node/Bun-tjänst på `@earendil-works/pi-ai` plus ett Hermes-plugin i `$HERMES_HOME/plugins/model-providers/pi/` som registrerar en `ProviderProfile`. Ger Hermes en riktig provider i modellväljaren, modellkatalog och deklarerade kapaciteter, i stället för en anonym `custom:`-endpoint. Kräver att man själv äger HTTP-lagret, SSE-konverteringen och livscykeln.

### C — fristående pi-ai-modellager

Samma som B men utan Hermes-plugin: en minimal modellmotor som bara är `pi-ai` bakom ett OpenAI-kompatibelt gränssnitt. Ingen Pi Coding Agent, ingen agentloop, inga verktyg, inga sessioner. Minsta möjliga yta som fortfarande ger Pi:s providerabstraktion, autentisering och kostnadsberäkning.

---

## 3. Versioner och källor

| Komponent | Version | Källa |
| --- | --- | --- |
| Pi Coding Agent | 1.7.0 | global npm-installation, `pi --version` |
| `@earendil-works/pi-ai` | 1.7.0 | npm, installerad fristående för C |
| `pi-proxy-gateway` | 0.4.1 | npm, shasum `cc627368e3dd9d6d63ff999a97d3d84f5c5e6a28` |
| Hermes Agent | 0.23.6 (2026.9.24 stable) | `hermes --version` |
| Node / npm | 22.23.5 / 10.9.9 | `node -v`, `npm -v` |
| Ollama | 0.40.16 | `ollama -v` |
| Testmodell | `qwen3.5:9b` (Q4, 6,6 GB) | `ollama list`, `ollama show` |
| Hårdvara | 12 trådar, 60 GiB RAM, **ingen NVIDIA-GPU** | `nproc`, `free`, `nvidia-smi` |

Källor som lästs direkt: gatewayens publicerade källkod (20 filer ur npm-tarballen), `pi --help`/`pi install --help`, `@earendil-works/pi-ai` paketets exportschema och `dist/`, Hermes `hermes_cli/config.py`, `hermes_cli/config_providers.py`, `hermes_cli/runtime_provider.py`, `hermes_cli/providers.py`, `tools/toolsets.py`, `hermes_scope.py`, `hermes_constants.py`, samt JAR-NILS `Research/README.md`.

---

## 4. Granskning av pi-proxy-gateway före installation

Granskningen gjordes på npm-tarballen innan något installerades.

**Beroenden:** paketet har **noll runtime-beroenden**. `dependencies: {}`; `@earendil-works/pi-ai` och `pi-coding-agent` är peerDependencies (`*`), och devDependencies är pinnade till 1.5.0 för test. Installationen lade till exakt ett paket.

**Installationsskript:** inga `preinstall`/`postinstall`. Endast `test` och `typecheck`.

**Kodens yta (alla 20 filer lästa):** ingen telemetri, inga subprocesser, ingen `child_process`, ingen `eval`, inga dynamiska importer. Filskrivningar sker bara mot config-defaulten (`~/.pi/proxy-gateway.json`) och loggfilen. Nätverksanrop går uteslutande till providern via Pi:s registry.

**Autentisering:** valfri `apiKey` kontrolleras som `Authorization: Bearer` eller `x-api-key`. `/health` och `/` är oautentiserade per design.

**Kända begränsningar i koden:** ingen `/v1/responses`; en enda instans kan äga porten (övriga väntar 15 s och tar över); request-loggen skriver modell, status, latens och tokenantal — inte meddelandeinnehåll.

**Dom:** koden är liten, läsbar och gör vad den säger. Risken ligger inte i kodkvaliteten utan i att paketet är tredjepart med låg ålder (första release 2026-10-28, ~530 nedladdningar/vecka) och att det får Pi:s fulla modellåtkomst.

---

## 5. Experimentmiljö och isolering

Experimentet låg i en egen katalog utanför både den aktiva Hermes-installationen och JAR-NILS produktkod, med tre separata lager av isolering:

1. **Separat Pi-hem:** `HOME=<experiment>/config/home`, med egen `models.json`, `settings.json` och en **tom** `auth.json` (`{}`). Ingen befintlig inloggning återanvändes.
2. **Separat gateway-config:** hamnade i experimenthemmet eftersom gatewayen läser `homedir()`. Egen port (19876), bunden till `127.0.0.1`, med genererad API-nyckel (48 hex-tecken, `0600`), `allowedOrigins` begränsad till loopback, 60 req/min och logg in i experimentet.
3. **Separata Hermes-hem:** `HERMES_HOME=<experiment>/config/hermes-home` respektive `.../hermes-profile-b`, var och en med egen `config.yaml` och egen `.env`.

**Testbackend:** enbart `qwen3.5:9b` i lokal Ollama — kostnadsfri, redan behörig, ingen leverantörsåtkomst, inga nya kostnader. 30B-modellen valdes bort eftersom den inte svarade inom 120 s på CPU med 1,6 GiB ledigt RAM.

**Verifierad frånvaro av sidoeffekter efter körning:**

- `~/.pi/` innehåller fortfarande **ingen** `proxy-gateway.json`; `auth.json` är fortfarande 2 byte; inga filer under `~/.pi` har ändrats under de senaste två timmarna.
- `~/.hermes/` saknar fortfarande `config.yaml`; aktiv Hermes-konfiguration är orörd.
- Hermes-installationens git-arbetsträd hade två modifierade filer (`kanban_worker_preflight.py`, `ProfilesPage.tsx`) som **förelåg** experimentet och inte rördes.

**En iakttagelse värd att notera:** Pi läser stdin som piped prompt. Utan `< /dev/null` blockerar `pi --print` tills stdin stängs. Det kostade en felsökningsrunda och är relevant för varje framtida headless-integration.

---

## 6. Experiment och resultat

### 6.1 OpenAI-kompatibel kommunikation (uppgift 5) — PASS

`/v1/models` listade `ollama/qwen3.5:9b`. Icke-streaming och streaming (SSE) fungerade, med `stream_options.include_usage` respekterat. Flerturshistorik fungerade: modellen kom ihåg ett tal som angivits i en tidigare tur.

### 6.2 Native tool calling (uppgift 6) — PASS

| Test | Resultat |
| --- | --- |
| Två oberoende anrop i en tur | PASS — `get_weather` + `convert_currency` |
| **Sekventiellt beroende** (resultat → nästa anrop) | PASS — hämtade kurs med `get_exchange_rate`, skickade sedan `rate: 11.2` vidare till `convert_currency` |
| Parallella anrop i ett assistentmeddelande | PASS — två `get_weather` i samma svar |
| Strukturerat JSON-resultat tolkat korrekt | PASS — läste `result` ur JSON och återgav 2800 |

Det sekventiella testet är det viktigaste: det visar att verktygsresultat går tillbaka in i kontexten och att modellen kan kedja anrop, inte bara emitta ett enskilt `tool_call`.

### 6.3 Hermes äger verktygsexekveringen (uppgift 7) — PASS

Gatewayen har ingen verktygskörning i källkoden; den översätter `tools` in och `tool_calls` ut. Verifierat i tre steg:

1. Ett anrop med verktygsdefinitioner returnerar `tool_calls` och **inga** `tool_results`.
2. Genom den loggande proxyn sågs Hermes skicka 18 verktyg (`write_file`, `read_file`, `terminal`, …) och därefter skicka tillbaka `role: "tool"`-meddelanden i nästa request.
3. En riktig fil skapades på disk med exakt innehållet `HERMES_OWNS_TOOLS` — utförd av Hermes, inte av gatewayen. Loopen omfattade 10 HTTP-anrop.

**Viktig begränsning:** med 18 verktyg i kontexten valde `qwen3.5:9b` att svara med ett `bash`-kodblock i stället för att anropa `write_file`; med 4 verktyg (`-t file`) anropade den korrekt. Det är modellkvalitet, inte arkitektur — men det innebär att PoC:n **inte** bevisar tool-call-tillförlitlighet för de modeller som är tänkta i produktion. Efter lyckat filskrivningsanrop fortsatte modellen dessutom anropa verktyg utan att avsluta med text, vilket fick Hermes att rapportera "No reply … even after retries" trots att uppgiften var utförd.

### 6.4 Streaming, reasoning, historik, strukturerade resultat (uppgift 8) — PASS

Streaming: flera chunkar, korrekt `finish_reason`, usage i sista chunken. Reasoning: `reasoning_effort: medium` skickades av Hermes och gatewayen mappade det till Pi:s thinking-nivå; resonemang kom tillbaka som `reasoning_content`. Historik och strukturerade verktygsresultat enligt 6.1–6.2.

### 6.5 Autentisering även på loopback (uppgift 3) — PASS

Utan nyckel: **401**. Med fel nyckel: **401**. Med rätt nyckel: 200. Hermes visade felet rent vidare i profil B: *"custom rejected your API key … HTTP 401: Invalid API key"* — och gjorde **ingen** automatisk fallback.

### 6.6 Modellstöd (uppgift 9)

Se avsnitt 8.

### 6.7 Profilisolering (uppgift 10)

Se avsnitt 9.

---

## 7. Mätvärden (uppgift 12)

### 7.1 Ren protokoll-overhead

Samma korta anrop (`"Svara bara med ordet OK"`, `max_tokens: 256`, som avslutas naturligt), 3 körningar per väg, varm modell:

| Väg | Median wall | Median TTFT | Output-tokens |
| --- | --- | --- | --- |
| Direkt Ollama `:11434` | 4721 ms | 4699 ms | 221 |
| Via gateway `:19876` | **4708 ms** | **4686 ms** | 221 |
| **Delta** | **−13 ms** | **−13 ms** | 0 |

Överhoppet kostar alltså ingenting mätbart. En extra loggande proxy mellan Hermes och gatewayen (`:19877`) adderade i samma storleksordning: 25163 ms mot 25191 ms i den längre körningen nedan, dvs. ~0.

### 7.2 Den verkliga kostnaden: längd-continuation

Samma anrop med `max_tokens: 48` (avsiktligt trångt), 5 körningar:

| Väg | Median wall | TTFT | Output-tokens |
| --- | --- | --- | --- |
| Direkt Ollama | **1087 ms** | – (ingen text) | 48 (allt reasoning) |
| Via gateway | **25191 ms** | 24576 ms | **1183** |
| Gateway + loggproxy | 25163 ms | 24544 ms | 1183 |

Direkt ger 48 tokens och `finish_reason: length`. Via Pi blir det 1183 tokens och `stop`. Isolerat i `pi-ai` utan gateway och utan HTTP:

- `maxTokens: 48` → 900 output-tokens, 19,2 s
- `maxTokens: 48, thinkingLevel: "off"` → 1865 output-tokens, 39,4 s

`pi-ai` behandlar alltså längdtrunkering som återhämtningsbar och fortsätter tills svaret är "klart". Klientens `max_tokens` är inte ett hårt tak. **Detta gäller både A och C**, eftersom båda använder samma `streamSimple`. Det syns också i usage: gatewayen rapporterade ärligt 1183 output-tokens — den döljer inte kostnaden, men den uppstår.

### 7.3 Resursförbrukning (RSS)

| Process | RSS |
| --- | --- |
| Pi + gateway (långlivad) | 133 MB |
| Loggande proxy (Node) | 80 MB |
| Fristående `pi-ai`-prob (C), max | 90–102 MB |
| Direkt Ollama | 0 MB extra (men modellen ligger i Ollama) |

En långlivad Pi-instans är alltså ~30–50 MB dyrare än en ren `pi-ai`-process, och båda är små jämfört med modellens 6,6 GB.

### 7.4 Extra round trips

Vid varje Hermes-start mot endpoints som ser Ollama-lika ut gjorde Hermes fem onödiga förfrågningar som gatewayen besvarade med 404: `/api/v1/models`, `/api/tags`, `/v1/props`, `/props`, `/version`. Det är ~5 ms och ofarligt, men det betyder att Hermes probing inte kan skilja gatewayen från en Ollama-server och att loggen fylls av brus.

### 7.5 End-to-end-genomlopp

`hermes -z "Svara bara med ordet OK"` mot gatewayen: **6,48 s** väggtid, varav gatewayens egen request 2141 ms, 2050 input- och 35 output-tokens. Det är Hermes systemprompt som dominerar input-sidan, inte Pi.

---

## 8. Modellstöd per protokoll

Pi 1.7.0 och `pi-ai` 1.7.0 levererar providers för bl.a. `anthropic`, `openai`, `openai-codex`, `opencode`, `opencode-go`, `deepseek`, `google`, `google-vertex`, `amazon-bedrock`, `mistral`, `groq`, `cerebras`, `xai`, `nvidia`, `moonshotai`, `minimax`, `zai`, `openrouter`, `github-copilot` och `faux`. Hermes har transports för `chat_completions`, `codex_responses`, `anthropic_messages`, `bedrock_converse` och `codex_app_server`.

Av detta följer vilka kombinationer som är möjliga **via arkitektur A**:

| Backend | Pi-provider | Pi-API | Kräver | Fungerar via A? |
| --- | --- | --- | --- | --- |
| **Ollama** (lokal) | custom `openai-completions` | chat completions | – | **Ja, verifierat** |
| **Claude / Anthropic** | `anthropic` | `anthropic-messages` | `/v1/messages` | **Ja, i princip** — gatewayen har endpointen; ej testat (inga uppgifter) |
| **Codex / OpenAI Responses** | `openai-codex` | `codex-responses` | `/v1/responses` | **Nej** — gatewayen saknar endpointen. Kräver B eller C |
| **OpenCode / OpenCode Zen** | `opencode`, `opencode-go` | chat completions / responses | beror på modell | **Delvis** — chat-completions-modeller ja, responses-modeller nej |
| **DeepAI** | – | – | – | **Nej, inte som egen provider.** Ingen `deepai`-provider finns i `pi-ai` 1.7.0; `deepseek` finns. DeepAI Code-miljön kan bara anslutas som custom `openai-completions`-endpoint, förutsatt att den exponerar ett sådant API |

Hermes sida har redan plugins för `openai-codex`, `opencode-zen`, `anthropic`, `ollama-cloud` och `custom`, så ingen av dessa kräver ny Hermes-kod — men **transporten måste matcha**. Codex går inte genom en gateway utan `/v1/responses`, oavsett konfiguration.

---

## 9. Isolering mellan Hermes agentprofiler

Hermes profiler är separata hemkataloger (`HERMES_HOME`, `hermes -p <profil>`), och en scope-bunden profil byter hela scope-state: hem, hemlighetsmappning och terminalpolicy. Det ger **konfigurationsisolering**: separata `config.yaml`, separata `.env`, separata sessioner och minnen.

Verifierat med två profiler mot samma gateway:

- Profil B med avsiktligt fel nyckel: ren **401**, inget svar, ingen fallback.
- Profil B med egen giltig nyckel: fungerande svar.

**Men:** gatewayen är en enda Pi-process med en enda identitet. Profilerna isolerar *vilken konfiguration* som används, inte *vilken modellåtkomst* som är möjlig. Alla profiler som kan nå porten delar samma Pi-inloggning, samma rate limit (60 req/min gemensamt) och samma uppströmskvot. Vill man ha verklig åtkomstisolering per profil krävs antingen en gateway per profil (egen port, egen Pi-instans, eget hem) eller en brygga som delegerar identitet — vilket är precis vad B skulle kunna göra och A inte kan.

Dessutom: gatewayen har `allowedOrigins` och API-nyckel, men **ingen per-klient kvot eller modellallowlist**. Vem som helst som får nyckeln får hela Pi:s modellregister.

---

## 10. Säkerhetsbedömning

**Verifierat:**

- Ingen delning av befintlig `auth.json`: experimentets Pi-hem hade `{}` som auth och enbart en lokal Ollama-provider. Hela experimentet krävde inga leverantörsuppgifter.
- Ingen kringgång av åtkomstkontroller: allt gick via Ollama på loopback.
- Ingen automatisk fallback: Hermes returnerade 401 rakt upp i profil B.
- Ingen ny kostnad: endast lokal modell; gatewayen rapporterade `cost: 0` och `cost_from_provider: false`.
- Ingen åtkomst till privat produktkod: experimentet läste bara Hermes installerade paket (för API-verifiering) och JAR-NILS publika README.
- Ingen ändring av aktiv Hermes-konfiguration eller aktivt Pi-hem: verifierat efter körning.
- Ingen påverkan på M1: experimentet var isolerat i egen katalog; inga M1-filer rördes.
- Ingen återintroduktion av Freebuff.

**Kvarstående risker:**

| Risk | Bedömning |
| --- | --- |
| Tredjepartspaket med full modellåtkomst | Hög. Liten kod men låg ålder; en komprometterad version får allt Pi kan nå. Nålas till version + shasum, granskas vid uppdatering. |
| Gatewayen är en förtroendegräns | Hög. `apiKey` skyddar porten, men nyckeln är en delad hemlighet utan per-klient spårbarhet. |
| Credential blast radius | Medel. I A ligger Pi:s inloggningar i gatewayprocessen; i C kan man begränsa till en provider i taget. |
| Ingen `/v1/responses` | Medel. Stänger ute Codex/Responses-modeller genom A. |
| En enda Pi-identitet | Medel. Ingen profilisolering på åtkomstnivå. |
| Långlivad Pi måste köras | Låg/medel. Gatewayen dör med Pi; andra instanser tar över efter 15 s, vilket ger ett kort avbrottsfönster. |
| Tyst fortsatt generering | **Hög kostnadsrisk.** `max_tokens` är inte ett tak; en klient som sätter 48 kan få 1183 tokens. |

---

## 11. Jämförelse A / B / C

| | A — pi-proxy-gateway | B — egen brygga + Hermes-plugin | C — fristående pi-ai |
| --- | --- | --- | --- |
| Kod att underhålla | ~0 (tredjepart) | Hög (HTTP, SSE, plugin, katalog) | Medel (HTTP + SSE) |
| Tid till fungerande PoC | Minuten | Veckor | Dagar |
| Modeller i Hermes väljare | Nej (`custom:pi`) | Ja, riktig providerprofil | Nej (eller via plugin) |
| Modellkatalog/kapaciteter | Manuellt i config | Deklareras i plugin | Manuellt |
| `/v1/responses` (Codex) | Nej | Ja (byggs) | Ja (finns i `pi-ai`) |
| Pi:s inloggningar återanvänds | Ja, automatiskt | Ja, medvetet | Ja, medvetet |
| Per-profil åtkomstisolering | Nej | Möjlig | Möjlig |
| Agentloop/sessioner i vägen | Ja (hela Pi) | Nej | Nej |
| RSS | 133 MB | ~100 MB | 90–102 MB |
| `max_tokens` hårt tak | Nej | Nej (samma `streamSimple`) | Nej, om inte continuation stängs av |
| Kontroll över fortsatt generering | Ingen | Full (egen kod) | Full (egen kod) |
| Leverantörsoberoende | Pi:s registry | Pi:s registry | Pi:s registry |
| Granskningsbarhet | 20 filer, noll beroenden | Egen kod | Egen kod + 87 transitiva paket |

**Slutsats:** A bevisar att konceptet håller och är rätt val för vidare PoC. B ger den integration Hermes egentligen vill ha (providerprofil, katalog, `/v1/responses`, per-profil kontroll). C är den minsta möjliga motor som fortfarande är Pi — den enda varianten där man äger continuation-beteendet helt, men den drar in 87 transitiva paket (AWS SDK, Google GenAI, OpenAI, Anthropic).

---

## 12. Rekommendation

1. **Behåll A som referensimplementation.** Den är verifierad och kostar inget att köra. Använd den för att testa modeller, inte som produktionsmotor.
2. **Blockera inte på `max_tokens`-frågan.** Den måste lösas innan någon av A eller C används med riktiga modeller: antingen genom att stänga av `pi-ai`:s längd-continuation (om API:t medger det), eller genom att sätta `maxTokens` till modellens faktiska tak och acceptera full generering.
3. **Utred C som produktionsspår före B.** C ger samma modellager med en bråkdel av B:s kod och utan Pi:s agentloop i vägen. Om C visar sig hantera continuation korrekt är B sannolikt onödig komplexitet.
4. **Välj modell efter tool-call-förmåga, inte efter storlek.** 9B-modellen klarade 4 verktyg men inte 18. En acceptanskörning med den verkliga verktygsuppsättningen krävs innan beslut.
5. **Publicera ingen motor förrän Codex-frågan är avgjord.** Om Codex/Responses behövs faller A bort som huvudväg.

---

## 13. Osäkerheter och vad som inte gjordes

- **Claude/Anthropic via `/v1/messages` är inte testat.** Endpointen finns i källkoden men kräver leverantörsuppgifter som medvetet inte användes.
- **Codex, OpenCode och DeepAI är analyserade, inte körda.** Bedömningen bygger på Pi:s providerlista, `pi-ai`:s API-adaptrar och gatewayens endpointtabell — inte på trafik.
- **Tool-call-tillförlitlighet är inte mätt statistiskt.** Varje verktygstest kördes en gång. 9B-modellen är inte representativ för produktionsmodeller.
- **Ingen GPU.** Alla latenssiffror gäller CPU-only med 12 trådar; absoluta tal är inte överförbara, men förhållandet mellan vägarna är det.
- **Ingen belastningsmätning.** Rate limit, samtidiga sessioner och långa kontexter är inte testade.
- **Ingen långkörare.** Stabilitet över timmar och beteende när Pi-instansen dör (15 s-övertagandet) är inte verifierat i praktiken.
- **B och C är inte byggda** enligt PM:s beslut. C finns endast som ~60-radig probe.

---

## 14. Reproduktion

Experimentkatalogen innehöll:

```
config/home/            isolerat Pi-hem (tom auth.json, en Ollama-provider)
config/hermes-home/     Hermes-profil A (custom:pi → gateway)
config/hermes-profile-b/ Hermes-profil B (samma provider, egen hemlighet)
config/experiment.env   gateway-nyckel (0600, ej publicerad)
harness/test-gateway.mjs  14 funktionstester
harness/measure.mjs       latens över tre vägar
harness/overhead.mjs      ren protokoll-overhead
harness/capture-proxy.mjs loggande proxy (Hermes → gateway)
alt-c/probe.mjs           fristående pi-ai-probe
results/                  JSON-resultat
logs/                     gateway- och proxy-loggar
```

Startsekvens:

```bash
# 1. isolerad Pi med gateway (kräver --approve för projektlokala paket)
HOME=<exp>/config/home PI_OFFLINE=1 pi --mode rpc --approve \
  --no-skills --no-prompt-templates --no-context-files --no-mcp

# 2. Hermes mot gatewayen
HERMES_HOME=<exp>/config/hermes-home hermes -z "..."
```

Hermes-providerkonfigurationen (saniterad):

```yaml
model:
  provider: custom:pi
  default: ollama/qwen3.5:9b
providers:
  pi:
    api: http://127.0.0.1:19876/v1
    key_env: PI_GATEWAY_KEY
    transport: chat_completions
    default_model: ollama/qwen3.5:9b
    context_length: 131072
```

---

*Rapporten är forskningsunderlag, inte ett godkänt tekniskt beslut. Inga ändringar av produktionskod, modellkonfiguration eller säkerhetspolicy är gjorda.*
