# PI — modellager och verktygsharness

**Program:** JN-RESEARCH-PI · **Startpunkt:** JN-RESEARCH-PI-002
**Baslinje verifierad:** 2026-12-02 · **Status:** `NATIVE_CHAIN_OBSERVED` (experimentellt, utanför produktion)

Pi är en öppen agentharness (`@earendil-works/pi-coding-agent`, MIT) som kan köras
som CLI, över RPC, via TypeScript-SDK eller som ACP-agent. Det här programmet
undersöker om Pi kan användas som **modellager och verktygsharness** utan att
JAR-NILS tappar kontrollen över behörigheter, verktygsexekvering eller kontext.

## Vad som är bevisat

Ett strukturerat verktygsanrop kan gå hela vägen från modell till en **extern
exekutor** och tillbaka, med exekveringen utanför Pi:

```
modell → strukturerat tool_call (id, namn, JSON-argument)
       → Pi (harness) → extension.execute()
       → extern exekutor (loopback, bearer) → beslut + exekvering
       → resultat → Pi → modell → slutsvar som använder resultatet
```

Beviset ligger i [`probe/pi-rpc-evidence.json`](probe/pi-rpc-evidence.json):
`tool_execution_start` → `tool_execution_end` → `agent_end` → `agent_settled`,
med `toolCallId`, argument och resultat, och ett slutsvar som innehåller det
externa resultatet. Probe-koden är [`probe/pi_rpc_probe.py`](probe/pi_rpc_probe.py)
och [`probe/pi-bridge-extension.ts`](probe/pi-bridge-extension.ts).

## Vad som *inte* är bevisat

- Ingen integration med Hermes agentloop är byggd eller aktiverad.
- Ingen ändring av aktiv Hermes-arkitektur, modellkonfiguration eller
  behörighetspolicy är gjord eller föreslagen som beslut.
- Inga prestanda-, latens- eller kostnadssiffror för produktion finns.
- Resultatet gäller en **lokal** modell i experimentet, inte någon extern
  leverantör.

## Material

| Fil | Innehåll |
|---|---|
| [`versions.md`](versions.md) | Exakta versioner, paket, API-ytor och källor |
| [`protocol-analysis.md`](protocol-analysis.md) | Protokollanalys: RPC, SDK, extensions, MCP, ACP, verktygsflöde |
| [`security-requirements.md`](security-requirements.md) | Säkerhetskrav för en verktygsbrygga till en extern agent |
| [`handoff-JN-RESEARCH-PI-002.md`](handoff-JN-RESEARCH-PI-002.md) | Uppdrag, frågor, avgränsningar och acceptans för 002 |
| [`probe/`](probe/) | Körbar probe, extension och sanerat bevis |

## Reproduktion

```bash
# lokal Ollama-modell med tool-stöd krävs; 0 kr, ingen extern tjänst
python3 probe/pi_rpc_probe.py --model qwen3.5:9b
cat probe/pi-rpc-evidence.json
```

Experimentet **upprepas inte utan konkret anledning** (PM-beslut). Materialet är
utgångspunkt för JN-RESEARCH-PI-002.

## Förhållande till JAR-NILS

Pi får inte bli en väg runt ENIGMA Core, scope-checks, operatörsgodkännanden
eller fail-closed-budgetar. All integration ska behandlas som ett förslag som
kräver separat utvärdering och PM-beslut. Se
[`handoff-JN-RESEARCH-PI-002.md`](handoff-JN-RESEARCH-PI-002.md).
