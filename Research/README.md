# Research – JAR-NILS

Det här avsnittet är JAR-NILS löpande forskningslogg för **resurssnåla, lokala AI-agenter**. Varje veckorapport arkiveras som en separat Markdown-fil och kan följas upp med mätbara lokala experiment.

## Omfattning

- Selektiv kontext, kontextkomprimering och ENIGMA Core
- Routing mellan modeller, verktyg och beräkningsvägar
- Kvantisering och minnes-/kvalitetsavvägningar
- CPU/GPU-delning, RAM/VRAM och latens
- Energiförbrukning **per framgångsrikt löst uppgift**, inte bara per token

## Rapporter

Startomgång 21 november 2026. Ordinarie rapporter publiceras på fredagar kl. 17.00 svensk tid. Varje rapport avser **enbart nya artiklar, tekniska rapporter eller benchmarkresultat publicerade under de föregående sju dagarna**. Om inget relevant nytt material hittas ska det framgå uttryckligen.

| Vecka | Rapport |
| --- | --- |
| 2026-11-21 (extra startomgång) | [Första forskningsrapporten](2026-11-21.md) |
| 2026-11-21 (repo-koppling) | [Forskning ↔ befintliga JAR-NILS-spår](2026-11-21-repo-crosswalk.md) |
| 2026-11-27 | [Veckorapport – selektiv evidens och små agenter](2026-11-27.md) |
| 2026-12-11 | [Veckorapport – evidensurval, verktygsselektion och KV-precision](2026-12-11.md) |
| 2026-12-18 | [Veckorapport – minnesmedveten lokal inferens](2026-12-18.md) |
| 2026-12-25 | [Veckorapport – komprimering och lokala agentbenchmark](2026-12-25.md) |

## Tematiska forskningsprogram

- [PI — modellager och verktygsharness](PI/README.md): Pi 1.7.0 som harness och `pi-ai` som fristående modellager, med krav på att ENIGMA Core behåller kontext- och behörighetsägandet. Verifierad verktygskedja (`NATIVE_CHAIN_OBSERVED`); inget är aktiverat i produktion.
- [JAR-NILS Workspace PLASMA-OS – JN-POS-R0](PLASMA-OS/README.md): framtida AI-drivet arbets- och operativsystemslager ovanpå Linux med Rust-motor. Separat forskningsprogram, inte veckorapport eller implementationsmandat.

- [JAR-NILS Academy](Academy/README.md): utbildnings- och kunskapsbank med egna kursanteckningar, forskningskopplingar och experimentförslag. Separat från veckorapporterna och utan implementationsmandat.

- [JAR-NILS Desktop Roadmap](Desktop/README.md): samlad utvecklingslinje för Native Desktop, Retro Desktop och PLASMA-OS, med separat forskningsbrief. M1 först; inget implementationsmandat.

- [JAR-NILS HABITAT — Bio-Inspired Autonomous Intelligence](HABITAT/README.md): sammanhållande framtidsvision för ENC, digitalt hem, biologisk inspiration, Lean, 5S, OP, homeostas och Kaizen. Forskningsplan; M1 först.

## Filformat

Spara varje körning i `Research/YYYY-MM-DD.md` (datum i svensk tid). Varje rapport bör innehålla:

1. **Bevakningsperiod** och kort sammanfattning.
2. **Nya fynd**, med publiceringsdatum, direktlänkar till originalkällor, vad som faktiskt mätts och viktiga begränsningar.
3. **Relevans för JAR-NILS/ENIGMA Core**, inklusive kompromisser i uppgiftsframgång, kvalitet, latens, RAM/VRAM, energi och implementationskostnad.
4. **Högst tre experiment att pröva**, prioriterade och med mätvärden, baslinje samt acceptanskriterier.
5. **Osäkerheter**: skilj verifierade mätresultat från preprints, författarpåståenden, tredjepartsbenchmark och egna hypoteser.

Förändra inte produktionskod, modellkonfiguration, hårdvarubeslut eller säkerhetspolicy baserat på forskningsrapporterna. Sådana ändringar kräver separat utvärdering och uttryckligt godkännande.

Rapporterna är forskningsunderlag, **inte** automatiskt godkända tekniska beslut.
