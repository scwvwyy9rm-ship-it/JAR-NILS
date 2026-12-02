# PI — Pi som modellmotor under Hermes

Tematiskt forskningsprogram för frågan om Pi kan användas som gemensam modellmotor under Hermes. Separat forskningsprogram, inte veckorapport eller implementationsmandat.

## Frågan

Kan Pi:s modellager användas som gemensam modellmotor under Hermes — det vill säga att Hermes behåller sin agentloop, sina verktyg och sina profiler, medan modellåtkomst, autentisering och providerabstraktion flyttas till Pi?

Svaret är ja, men endast över en processgräns: Pi:s modellager är TypeScript, Hermes är Python. Kopplingen sker via ett OpenAI-kompatibelt HTTP-gränssnitt som Hermes anropar som custom provider.

## Rapporter

| Datum | Rapport | Innehåll |
| --- | --- | --- |
| 2026-12-02 | [Pi som gemensam modellmotor](2026-12-02-pi-som-modellmotor.md) | JN-RESEARCH-PI-002. Granskning av pi-proxy-gateway, isolerad experimentmiljö, 14 funktionstester, latensmätning, modellstöd per protokoll, profilisolering, säkerhetsbedömning och jämförelse av tre arkitekturer. |

## Arkitekturer i korthet

- **A — pi-proxy-gateway:** tredjepartstillägg som startar en OpenAI-kompatibel server inuti en löpande Pi-instans och lånar Pi:s modellregister. Verifierad end-to-end.
- **B — egen brygga:** egen Node/Bun-tjänst på `@earendil-works/pi-ai` plus ett Hermes-plugin i `$HERMES_HOME/plugins/model-providers/pi/`. Inte byggd.
- **C — fristående pi-ai:** minimal modellmotor på enbart `@earendil-works/pi-ai`, utan Pi Coding Agent. Undersökt som probe, inte byggd som produktionslösning.

## Huvudresultat

- 14 av 14 funktionstester passerade: auth, modellkatalog, streaming, historik, sekventiella och parallella verktygsanrop, strukturerade verktygsresultat, reasoning och felvägar.
- Hermes ägde verktygsexekveringen; gatewayen returnerade endast `tool_calls` och exekverade ingenting.
- Protokoll-overhead var försumbar: −13 ms median mot direktanslutning.
- Pi:s `max_tokens` är inte ett hårt tak: `pi-ai` fortsätter generera tills svaret är klart. Vid `max_tokens: 48` gav vägen via Pi 1183 output-tokens och 25,2 s mot 48 tokens och 1,1 s direkt.

## Status

Experimentfas avslutad. Produktionslösning B eller C är inte byggd; beslut inväntas. Rapporten är forskningsunderlag, inte ett godkänt tekniskt beslut.
