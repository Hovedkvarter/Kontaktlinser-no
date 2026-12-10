# Årskostnad — publisert 10.12.2026

## Beslutning og leveranse
Kai godkjente v2-designet og publisering på alle kontaktlinser, inklusive egne merkevarer og hele linsetemplaten.
Boksen viser årskjøp og dokumentert prisforskjell; esker og innstillinger ligger under «Tilpass og se beregningen».

## Publisert
- Kontaktlinser.no: PR57, merge 65122cce23fba88a3006557c4341a8c3e53ff435. Bygg 48616968497 og Pages 48617458703 bestått. Boksen er kontrollert i publiserte gh-pages-filer for Dailies Total1 90-pack og iwear Oxygen.
- Katalogkontroll: 161 av 165 ordinære linseprodukter og 92 egne merkevaresider hadde gyldig prisgrunnlag. Fire uten tilbud viser ingen oppdiktet årspris.
- BestPriceLenses UK: versjon95, commit 998e7fb564ae75c7ab6bb70242256c234b309de4, publisering bekreftet. 55 produktsider med kvalifiserte priser.
- BestPriceLenses US: versjon73, commit cb856378d7dbe969cbbd5df5b5405f07b3bc2b17, publisering bekreftet. 113 produktsider med kvalifiserte priser.
- Den kanoniske BestPriceLenses family-kilden har beregningskjerne, UI, CSS/JS og eksplisitte GB/US-lokaliseringsressurser. Nye markeder gjenbruker funksjonen med eget språk, valuta og prisgrunnlag.

## Beregning
Eksakte heltallsbeløp, hele esker per øye og dokumentert bytteintervall. Standard er begge øyne, separate esker, daglig bruk og uten frakt. Samme linseverdier, ett øye og deltidsbruk for dagslinser kan velges. Frakt gjelder ett samlet kjøp, etter eksisterende markedsregler. Ukjent frakt er aldri gratis.
Egne merkevarer bruker eksisterende verifisert kobling til originalprodukt; produktet oppgis.
Manglende/foreldede priser eller ukjent intervall gir ingen boks. Besparelsen er forskjellen mot dyreste sammenlignede butikk på samme produkt/pakning, ikke historisk rabatt. Ingen garanti for fremtidig pris, styrke eller mengdetilgjengelighet.

## Kontroller
- NO: 17 målrettede tester bestått; v2 kontrollert ved 1440/390/320px, valg og uten JavaScript.
- UK: åtte målrettede tester; 281 sider / 18115 lokale lenker / null valideringsfeil.
- US: ti målrettede tester; 226 sider / 15163 lokale lenker / null valideringsfeil.
- Samtlige 55 UK og113 US sider med boksen: identiske lenker, canonical og JSON-LD før/etter.
- Ingen endringer i feedimport, katalogpriser, affiliate-ruting, sporing eller samtykke.
- Ny nettleserkontroll av Sites-versjonene var utilgjengelig i kjøremiljøet. Samme godkjente CSS/JS, med automatiserte innholds- og beregningskontroller.

## Åpne forhold og neste steg
UKs brede eldre testsuite har seks feil som også oppstår med årskostnadsboksen deaktivert: spesifikasjonstabell, to care-host-fixtures, tidligere AggregateOffer-forventning og to Acuvue-serieforventninger. Disse er dokumentert i UK-status og ikke endret som del av denne leveransen.
Følg opp visuelt på de aktive sidene ved neste designrunde. Katalogens eksisterende prisoppdateringer beregner nye årspriser ved ordinære bygg. Ingen ny plattformintegrasjon er etablert.
