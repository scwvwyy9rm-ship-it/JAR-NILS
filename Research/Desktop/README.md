# JAR-NILS Desktop Roadmap — JN-DESKTOP-R0

Datum: 2026-12-03. Status: sammanställning av tidigare produkt-, design- och forskningsinriktningar. Ingen ny produktarkitektur eller implementation beslutas här.

## Tre skilda spår, en gemensam vision

| Spår | Syfte | Status |
| --- | --- | --- |
| Native Desktop / M1 | Installerbar lokal arbetsmiljö, verklig backend och verifierade funktioner | Slutleverans; installation och produktacceptans inte bekräftade |
| Retro Desktop 1.0 | Visuell målbild för Linux/KDE, återställningsbart tema och arbetsmiljö | Godkänd visuell riktning; designspecifikation på separat gren, ej mergad vid sammanställningen |
| PLASMA-OS | Intelligent arbets- och operativsystemslager i Linux användarrymd | Forskningsvision, inte produktion |

Ordningen nedan är en föreslagen utvecklingslinje, inte en utfäst tidsplan. Befintliga produkt- och säkerhetskontrakt har företräde. Retro är inte ett krav för M1, och PLASMA-OS är inte ett nytt operativsystem eller en egen kärna.

## Etapp D0 – Native Desktop: M1 först

Befintlig Rust-native arbetsyta (egui/eframe) och Python-backend återanvänds. Verkliga data, lokal modell, godkännandeflöden, tydliga blockerade tillstånd och verifierad installationskopia. Ingen Chromium/Tkinter som användargränssnitt för den aktuella Linuxprodukten. Följ den auktoritativa M1-planen; nya forskningsfrågor får inte försena leveransen.

Utgångskriterium: M1 accepterad enligt sitt befintliga kontrakt; inga nya eller försvagade releasegrindar genom denna roadmap.

## Etapp D1 – Retro Desktop: återställningsbar arbetsmiljö

Bevara den fastställda visuella riktningen: svart bas, neongröna tunna skarpa konturer, monospace, kompakt kontrollrumsestetik, toppanel och dock, vänsternavigation, central arbetsyta, högerinspektör, resurs-/runtimepanel och statusrad. Alternativa teman Amber, Teal, Purple och Light; status får inte enbart uttryckas med färg.

KDE ska fungera helt utan agenten. Tema, paneler och widgets separeras från auktorisation och exekvering. Mätdata är källmärkta eller UNKNOWN. Originalkonceptbildens incheckning och pixelparitet är inte bekräftade. Ändringar av låst design kräver separat beslut.

Forskningsfråga: hur kan målbilden uppnås med befintligt Rust Workspace och KDE utan dubblerad frontend eller konkurrerande kontrollplan? Det äldre förslaget om webbaserad arbetsyta ska inte automatiskt återinföras i den senare Rust-native produkten.

## Etapp D2 – Intelligent KDE-overlay

Föreslagen väg A enligt PLASMA-OS: befintligt Workspace ovanpå KDE Plasma/KWin. Undersök typade, begränsade Linux-adaptrar, användarinitierad arbetsyteorganisation, källstödd telemetri, ENIGMA-kontext och verifierade effekter. Ingen generell modellstyrd shell eller D-Bus.

Utgångskriterium för eventuell prototyp: separat mandat, hotmodell, frysta uppgifter, negativa kontrollfall, återställningsväg och oberoende granskning.

## Etapp D3 – Dedikerad JAR-NILS-session

Väg B enligt PLASMA-OS är en senare möjlighet, endast om overlay visar mätbara begränsningar och nyttan överstiger kostnaden. Behåll fungerande konventionell KDE-session, manuell kontroll och säker inloggning. Utvärdera selektiv Rust-migrering komponentvis; ingen total omskrivning.

Egen Wayland-kompositor (väg C) förblir parkerad forskning om inte konkreta begränsningar motiverar den.

## Tvärgående forskning

- ENIGMA Desktop Context och Memory Firewall: selektiv, spårbar kontext med sekretess och tydliga behörigheter.
- ENIGMA Compute och resurskoordinator: interaktiv respons, RAM/VRAM, CPU/GPU-delning och energi per löst uppgift.
- Native Rust och Linuxintegration: kontraktsparitet, felhantering, underhåll, portabilitet och återställning.
- PLASMA-Bench: faktisk uppgiftsframgång, negativa kontrollfall och observerade effekter; mätningar saknas tills de genomförts.
- Academy: egna källbaserade anteckningar och experimenthypoteser.

## Läs vidare

- [PLASMA-OS JN-POS-R0 — detaljerad forskning R0–R10, POS-INN, POS-EXP och PLASMA-Bench](../PLASMA-OS/README.md)
- [Freebuff forskningsbrief](FREEBUFF-RESEARCH-BRIEF.md)
- [JAR-NILS Academy](../Academy/README.md)
- [Befintliga forskningskopplingar](../2026-11-21-repo-crosswalk.md)

Källgrund: tidigare godkänd Retro-visuell riktning 2026-11-10, Linuxarkitekturinriktning 2026-11-10, Rust Native Desktop RC1-produktuppdrag 2026-11-15 samt publicerade JN-POS-R0 2026-11-30. Interna utvecklingsreferenser stannar i privata utvecklingsrepot. Sammanställningen ersätter inte originalbesluten och hävdar inte att historiska implementationsplaner är aktuella.

**M1 DELIVERY FIRST.** Ingen produktkod, ny modell, systemkonfiguration, kostnad eller ny aktiv arbetskö godkänns genom detta dokument.
