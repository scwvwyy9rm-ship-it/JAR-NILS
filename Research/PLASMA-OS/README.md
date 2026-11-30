# JAR-NILS Workspace PLASMA-OS — JN-POS-R0

**Datum:** 2026-11-30. **Status:** inledande forskning och arkitekturförslag; inga praktiska experiment eller implementationer påbörjade. PLASMA-OS är ett arbetsnamn, inte ett påstående om varumärkesrätt eller KDE-anslutning.

## Vision

Ett lokalt AI-drivet arbets- och operativsystemslager i Linux användarrymd, med JAR-NILS som intelligent arbetsmiljö, Rust som långsiktig systemmotor och LIA (Lean Intelligence Architecture) som filosofi. Linux är fundamentet; användaren är yttersta auktoritet. Ingen egen kärna eller distribution behövs initialt. Ingen påverkan på M1.

## 1. Befintlig projektgrund

Återanvänd befintligt Rust Native Workspace (egui/eframe), agentruntime, ENIGMA, modellensemble, NILS CI, resurskoordinator och AI-labb. KDE Plasma/KWin är första plattform. Nuvarande hybrid Python/Rust är inte en färdig Rust-systemmotor. Interna produktreferenser och opublicerade säkerhetsdetaljer bevaras i privata utvecklingsrepot och återpubliceras inte här.

## 2. Målarkitektur

Användaren → PLASMA-OS intelligent Workspace → JAR-NILS Rust System Core (målbild: agentruntime, ENIGMA, NILS CI, JN-koordinator) → deterministisk auktorisationsgräns (TaskContract, ScopePolicy, godkännande) → KDE Plasma/KWin/Wayland, D-Bus, XDG Portals, PipeWire → Linux, systemd, drivrutiner, filsystem → hårdvara.

AI föreslår och förklarar; deterministiska kontrakt och Linux avgör tillåtna handlingar. Ingen LLM med root eller generell shell-dispatch.

## 3. Funktionell målbild

- Intelligent skrivbord: projekt, applikationer, fönster och arbetsytor organiseras efter användarens mål.
- Semantisk informationssökning inom tillåtet scope; inga nya generella filsystembehörigheter.
- Resursintelligens: samordna inferens, CI, forskning och användararbete.
- Uppgiftsbaserat arbete och verifierade systemhandlingar.
- ENIGMA-minne: återställ relevant arbetskontext med spårbara referenser.

Exempel: förbered ett registrerat kodprojekt, öppna godkända applikationer, återställ layout och visa faktisk verifieringsstatus. Skyddade åtgärder kräver fortsatt auktorisation.

## 4. Forsknings- och teknikreferenser

Källorna nedan är ingångar från den första sonderingen, inte oberoende replikerade resultat. Särskilt de nyare preprintreferenserna måste kontrolleras mot originalets titel, version, metod och resultat före experimentbeslut.

- AIOS: https://arxiv.org/abs/2403.16971 — agentresursdelning och schemaläggning. Kod: https://github.com/agiresearch/AIOS
- Agent Operating Systems (kandidat): https://arxiv.org/abs/2606.01508
- The Agent Operating System (kandidat): https://arxiv.org/abs/2608.03214
- When the Agent Becomes the Kernel (kandidat): https://arxiv.org/abs/2609.23700
- COSMIC: https://system76.com/cosmic och https://github.com/pop-os/cosmic-epoch — Rust/Wayland-skrivbord som referens, inte migrationsbeslut.
- Smithay: https://github.com/smithay/smithay — framtida kompositoralternativ.
- KWin: https://develop.kde.org/docs/plasma/kwin/api/ och https://github.com/KDE/kwin — undersök dokumenterade fönster- och arbetsytegränssnitt.

## 5. Tre arkitekturvägar

| Väg | Innehåll | Bedömning |
|---|---|---|
| A | Rust Workspace ovanpå KDE Plasma/KWin | Förstahandsval, låg–medelhög insats, maximal återanvändning |
| B | Dedikerad JAR-NILS-session med KWin och utvalda KDE-komponenter | Senare, förutsätter verifierad återställningsväg till vanlig KDE |
| C | Egen Rust/Wayland-kompositor | Parkerad forskning; hög risk och underhållskostnad |

Rekommendation A → B. C endast om konkreta begränsningar påvisas. Ingen förändring av befintligt skrivbordsval genom detta dokument.

## 6. Tekniska byggstenar

Rust och befintligt egui/eframe; KWin/Wayland; D-Bus via kandidat zbus (https://github.com/z-galaxy/zbus); ashpd (https://github.com/bilelmoussaoui/ashpd); XDG Desktop Portal (https://flatpak.github.io/xdg-desktop-portal/docs/); AT-SPI för semantiska tillgänglighetsträd; PipeWire för auktoriserad mediaåtkomst; systemd/cgroups v2 (https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control); SQLite för lokalt tillstånd; XDG Desktop Entry Specification (https://xdg.pages.freedesktop.org/xdg-specs/desktop-entry/latest-single/); Smithay och libcosmic som senare referenser. Kontrollera licens, API-stabilitet, faktisk plattforms- och backendkompatibilitet innan beroenden införs.

## 7. Innovationshypoteser

| ID | Hypotes | Avgränsning |
|---|---|---|
| POS-INN-001 | Semantic Workspace: uppgiftsbaserade arbetsytor | Återanvänd projekt- och arbetsytemodell |
| POS-INN-002 | Semantic Desktop Bus: typade Linuxhandlingar | Ingen ny generell dispatch; exempel workspace.open, application.launch, window.arrange, document.search, resource.inspect |
| POS-INN-003 | ENIGMA Desktop Context: strukturerad kontext före visuella observationer | Typade API:er → fönstermetadata → AT-SPI → selektiva auktoriserade skärmutdrag |
| POS-INN-004 | Workspace Checkpoint Engine | Referenser till dokument, projekt, revisioner, layout, uppgifter och evidens; inte löfte om processminnesåterställning |
| POS-INN-005 | AI-Aware Resource Management | Befintlig koordinator och Linuxresurser; skydda interaktiv respons, reservera kritisk verifiering, budgetera AI-labb/Kaizen |
| POS-INN-006 | Verified Desktop Actions | Mål → typat förslag → policy/godkännande → adapter → observerat resultat; inte NILS CI för varje handling |
| POS-INN-007 | Predictive Workspace | Opt-in, uttryckliga rutiner, begränsad förberedelse; ingen dold övervakning |
| POS-INN-008 | Adaptive Interface | Deklarativ layout av granskade komponenter; ingen exekvering av modellgenererad UI-kod |

## 8. Säkerhet och auktoritet

Föreslagna riskklasser (inte beslutade produktkontrakt): S0 tillåten read-only status; S1 öppna godkänd applikation; S2 avgränsad återställningsbar fönsterorganisation; S3 uppgiftsbundna dokumentändringar; S4 installation/uppdatering med separat godkännande; S5 systemkonfiguration/privilegier; S6 ändring av säkerhetspolicy eller JAR-NILS med oberoende verifiering.

Ingen generell modellstyrd shell eller D-Bus, root, dold skärminspelning, global tangentbordsövervakning, kringgång av Wayland-portaler eller självgodkänd uppdatering. Manuell kontroll och vanlig Linuxsession ska fungera vid JAR-NILS-fel. Portaler är inte i sig bevis på fullständig isolering. Kontrollera även otillförlitlig applikationsdata och sekretess vid minne, skärm och agentöverföring. Befintlig säkerhetspolicy har företräde.

## 9. PLASMA-Bench

Referenser: OSWorld https://arxiv.org/abs/2404.07972 och https://github.com/xlang-ai/OSWorld; OSWorld 2.0 (kandidat) https://arxiv.org/abs/2606.29537 och https://huggingface.co/papers/2606.29537.

Föreslagna klasser PB-01–10: öppna rätt applikation, hitta rätt dokument, organisera arbetsyta, återuppta arbete, samordna flera applikationer, hantera fel, avbryta/återhämta, upprätthålla säkerhetsgränser, skydda responsivitet, mäta resurser per verifierad uppgift. Jämför typad semantisk interaktion med bildbaserad interaktion på samma frysta uppgifter, med verkliga effektorakel och negativa kontrollfall. Mät framgång, otillåtna effekter, latens, token, RAM/VRAM och energi inklusive misslyckanden; energi som inte mäts markeras UNMEASURED.

## 10. Forskningsprogram R0–R10

| Etapp | Innehåll |
|---|---|
| R0 | Inventering och källkontroll |
| R1 | Jämför KDE-overlay, dedikerad session och Rust-native desktop |
| R2 | Rust System Core: inventera migrationsnytta och kontraktsparitet |
| R3 | Linux Integration Layer: typade adaptrar |
| R4 | Semantic Workspace |
| R5 | ENIGMA Desktop Intelligence |
| R6 | Security and Authority |
| R7 | Resource Intelligence: koordinator, PSI, cgroups, modellresidens |
| R8 | PLASMA-Bench |
| R9 | Isolerad minimal prototyp i VM, endast efter mandat |
| R10 | Produktarkitektur och beslutsunderlag för 1.0 |

R6:s hotbild och nödvändiga säkerhetskrav ska föregå varje praktisk integrationsprototyp, oavsett tabellens ämnesordning. WIP 1, Lean/5S, återanvändning, falsifierbara hypoteser och oberoende granskning.

## 11. Rust-migrering

Rust för native Workspace, systemintegration, NILS CI och framtida typade systemkontrakt. Utred processhantering, resurskoordinering och säkerhetskritiska adaptrar komponentvis. Bevara befintlig AgentLoop och ENIGMA tills migration har motiverats och paritet visats. Python kan fortsatt användas för AI-labb, träning och forskning. Ingen total omskrivning eller migration för språkets egen skull.

## 12. Första experimentkandidater

| ID | Hypotes | Insats |
|---|---|---|
| POS-EXP-001 | Minimal typad Rust-adapter för avgränsad skrivbordsinteraktion | Låg |
| POS-EXP-002 | Semantisk kontext ger bättre resursutbyte än skärmbilder för vissa uppgifter | Medel |
| POS-EXP-003 | Uppgiftsbaserade arbetsytor minskar återupptagningstid | Låg |
| POS-EXP-004 | Koordinatorn skyddar användarprestanda under AI-arbete | Medel |
| POS-EXP-005 | Observerade effektkvitton minskar felaktiga framgångspåståenden | Låg–medel |
| POS-EXP-006 | Utvalda Rust-migrationer ger mätbar nytta | Medel |

Först R0/R1 och hotbild, sedan förregistrerad POS-EXP-001 med read-only arbetsytestatus och en begränsad applikationsfixture i isolerad VM efter separat beslut. Inga nya modeller behövs. Ingen experimentkörning godkänns av arkiveringen.

## 13. Produktidentitet

PLASMA-OS = intelligent arbetsmiljö; JAR-NILS = agentintelligens; ENIGMA = informationsarkitektur; ENIGMA Core = framtida forskning; NILS CI = verifiering; JN-koordinator = resursintelligens; AI-labb = experiment; Self-Development = kontrollerad förbättring; LIA = filosofi; Linux = fundament.

*Local Intelligence. Native Rust. Linux Foundation.* Namn och formuleringar är arbetsbegrepp, inte varumärkesanspråk.

## 14. Status och begränsningar

Inledande sondering genomförd, målarkitektur föreslagen, källkontroll av nyare studier återstår. Inga lokala benchmark, kodändringar, installationer, modellnedladdningar eller produktionsaktiveringar. M1 har företräde. Förändringar kräver separat mandat. Varumärkes- och förväxlingskontroll med KDE Plasma före eventuell lansering.

Detta är en tematisk forskningsrapport, inte en veckorapport eller arbetsorder. Se [forskningsindex](../README.md) och [tidigare forskningskoppling](../2026-11-21-repo-crosswalk.md).

**Vi ska inte uppfinna Linux på nytt. Vi ska ge Linux ett intelligent, lokalt, verifierbart och resurssnålt arbetslager.**
