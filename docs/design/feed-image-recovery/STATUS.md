# Bildereparasjon 10. desember 2026

## OBSERVERT
37 produkter valgte Interoptik som bildekilde. Kontroll av eksempelbildet hos Interoptik ga HTTP 403, error code 1010. Dette dokumenterer avvist tilgang fra testmiljøet, ikke årsaken hos leverandøren. Publisert HTML før og etter årskostnadsendringen hadde identisk bildemarkup på de to rapporterte sidene; ingen statiske bilder var fjernet.

## IMPLEMENTERT – ikke publisert
25 produktbilder er hentet fra Lensway/Lenson-feedkilder, kontrollert visuelt og lagret lokalt. Alle 12 Dailies-produkter som valgte Interoptik er dekket. Eksisterende bildevalg bruker manual_image; neste katalogbygg beholder valget fra products_meta.json. Manifestet registrerer original feed-URL, høyoppløst URL til samme asset og SHA256. Ingen importlogikk, tilbud, pris, affiliateadresse, produktadresse eller sporing er endret.

## Kontroller
15 eksisterende bilde-/assettester bestått. Fullt nettsted bygget; validate_build bestått (227/233 med tilbud; seks eksisterende produkter uten tilbud). Alle 25 produktsider refererer eksisterende lokale, innholdshashede bildefiler. Nettleserkontroll av rapportert produktside og Dailies-merkeside i 390/1440 px med eksterne forespørsler blokkert dokumenteres i browser-checks.json og skjermbilder.

## ÅPENT
12 produkter gjenstår. Alternative bilder viste andre merker/pakningsstørrelser eller var utilgjengelige. Biofinity XR-alternativet viser 3 linser, ikke 6; Biotrue presbyopia viser 30, ikke 90. Brillelands MiSight-bilde ga også 403. Ingen slike bilder er brukt.

- Biofinity XR 6-pack (`biofinity-xr-6pk`)
- Biotrue ONEday for Presbyopia 90-pack (`biotrue-oneday-presbyopia-90pk`)
- Miru 1day UpSide Toric 30-pack (`miru-1day-upside-astigmatism-30pk`)
- Miru 1day UpSide Multifocal 30-pack (`miru-1day-upside-multifocal-30pk`)
- Miru 1day Flat Pack Toric 30-pack (`miru-1day-flatpack-astigmatism-30pk`)
- Miru 1day Flat Pack Multifocal 30-pack (`miru-1day-flatpack-multifocal-30pk`)
- MyDay MiSight 1 day 30-pack (`myday-misight-1day-30pk`)
- MiSight 1 day 30-pack (`misight-1day-30pk`)
- Miru 1month 6-pack (`miru-1month-6pk`)
- Miru 1month Toric 6-pack (`miru-1month-toric-6pk`)
- Miru 1month Multifocal 6-pack (`miru-1month-multifocal-6pk`)
- Miru 1day Flat Pack 30-pack (`miru-1day-flatpack-30pk`)

## Neste steg og læring
Vis forhåndsvisning og få godkjenning før publisering. Hent godkjente produsentbilder eller korrekte feedbilder for de resterende produktene. Lokale kopier av lisensierte, kontrollerte bilder reduserer avhengigheten av butikkens bildeserver. En fungerende bilde-URL alene dokumenterer ikke riktig produkt eller pakningsstørrelse.
