# Freebuff — Desktop Research Brief (JN-DESKTOP-R0)

Status: förslag till forskningsuppdrag, ej dispatchat genom publiceringen. Läs [Desktop Roadmap](README.md) och [PLASMA-OS](../PLASMA-OS/README.md) först.

## Mål

Ta fram ett källbaserat beslutsunderlag för att på sikt utveckla den befintliga Native Desktop-produkten till en intelligent, resurssnål och verifierbar Linuxarbetsmiljö. Bevara M1-fokus och låst visuell riktning. Återanvänd POS R0/R1 och POS-INN/POS-EXP; skapa inte en konkurrerande forskningsserie.

## Första arbetsblock: R0/R1, dokumentationsforskning

1. Inventera dokumenterade Linux/KDE/KWin/Wayland- och XDG Portal-gränssnitt. Vilka arbetsyte-, fönster-, applikations- och tillgänglighetsfunktioner kan nås på dokumenterat och begränsat sätt?
2. Jämför väg A (overlay), B (dedikerad KDE-session) och C (egen kompositor) mot verkliga krav. Sök också relevanta erfarenheter från COSMIC och Smithay, utan att förutsätta migration.
3. Undersök hur befintlig Rust-native arbetsyta och KDE-tema kan återanvändas utan dubbla frontends, falsk runtime-status eller nya privilegier.
4. Utred typad semantisk kontext före visuella observationer, säkra arbetsytecheckpoints och AI-resurskoordinering med PSI/cgroups, ROCm/AMD SMI där relevant. Identifiera plattforms- och licensbegränsningar.
5. Kartlägg hotbild och negativa fall: otillförlitlig applikationsdata, promptinjektion, överprivilegierad IPC, skärm-/minnessekretess, avbrott, återställning och fallback till manuell KDE. Ingen praktisk integration före säkerhetsgranskning.

Källingångar: [KWin](https://develop.kde.org/docs/plasma/kwin/api/), [XDG Desktop Portal](https://flatpak.github.io/xdg-desktop-portal/docs/), [COSMIC](https://github.com/pop-os/cosmic-epoch), [Smithay](https://github.com/Smithay/smithay), [systemd resource control](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html), [AMD ROCm Hub](https://www.amd.com/en/developer/resources/rocm-hub.html). Verifiera aktuell dokumentation, version, licens och evidens; länkarna är ingångar, inte bekräftade integrationsresultat.

## Leverans

En kort forskningsrapport med källor och datum, kravmatris, trevägsjämförelse, risker, kunskapsluckor och högst tre prioriterade experimentförslag. Föreslå först en isolerad read-only adapter eller arbetsytefixture enligt befintligt POS-EXP-001, om underlaget motiverar det.

För varje experiment: hypotes, baslinje, testvariant, reproducerbar metod, effektorakel, negativa fall, uppgiftsframgång, latens, RAM/VRAM, energi per löst uppgift och kostnad. Om energi inte mätts: UNMEASURED. Skilj källpåstående, egen hypotes och verifierat resultat.

Arkivera en framtida godkänd rapport under Research/Desktop med datum och länka relevanta POS-hypoteser. Detta är tematisk forskning, inte veckorapport.

## Begränsningar

WIP högst 1 inom detta forskningsblock. Ingen påverkan på aktiva M1-roller eller produktkandidat. Ingen installation, prototypkörning, ny modell, systemändring, kostnad, cloud-aktivering, generell shellåtkomst eller policyändring utan särskilt PM-mandat. Ingen åtkomst till hemligheter eller privata kursmaterial. Ingen påstådd lokal verifiering utan faktisk evidens.

Publicera endast delbart material i det publika forskningsrepot. Interna produktreferenser hanteras i behörig miljö.
