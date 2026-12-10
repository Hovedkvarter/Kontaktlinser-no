# Årskostnad – forhåndsvisning 10.12.2026

## Vedtatt omfang
Kai ba om en forhåndsvisning på en faktisk produktside og gjenbrukbar beregning
for linsetemplaten. Ingen publisering før visuell godkjenning. Arbeidet er på
`feat/annual-cost-preview`, basert på main `65d7624c32739cbd2b0142f013d108a480fda50c`.

## Implementert i kandidaten, ikke publisert
- Produktmalen har en valgfri `annual_cost_preview=False`. Ordinær generator
  aktiverer ikke boksen. Ingen endringer i feed, katalog, URL-er, canonical,
  strukturert data, samtykke, sporing, affiliate-ruting eller prishistorikk.
- Boksen står etter butikklisten og før prisutviklingen. Mulish, eksisterende
  farger, mobiltilpasning, native details og serverrendret standardberegning.
- Egen kjerne `annual_cost.py`: heltall i minste valutaenhet, én valuta og ett
  produkt/pakningsformat per sammenligning; ingen nettverk eller forhandlerkode.
- `annual_cost_view.py` adapterer eksisterende, avstemte norske tilbud og lager
  språkinnhold. `annual-cost.js` velger blant serverberegnede scenarioer; ingen
  parallelle regneregler, nettverkskall, lagring eller sporing i komponenten.
- Norske specs mappes eksplisitt til dagslinse, månedslinse og 14-dagerslinse.
  Ukjent bytteintervall/pakning eller ingen gyldige tilbud skjuler komponenten.
- Ett/begge øyne, samme/ulike linseverdier, 1–7 bruksdager for dagslinser,
  med/uten frakt. Månedslinser regnes etter kalenderen, ikke antall bruksdager.
- Standard: begge øyne, separate esker per øye, daglig bruk, uten frakt.
  90-pakning gir 10 esker/900 linser for 730 brukte linser og 170 til overs.
  Ved identiske linseverdier kan eskene deles: 9 esker/810 linser.
- Samme butikk telles én gang. Utsolgte, foreldede og ugyldige priser utelates.
  Frakt regnes på hele ordren; ukjent frakt er aldri gratis. Ingen påstand om
  garantert fremtidig pris, mengderabatt eller tilgjengelighet for valgt styrke.

## Observert og kontrollert
Dailies Total1 90-pack, katalogens observasjoner fra 10.12.2026, fem butikker:
10 esker uten frakt koster fra 7 675,50 kr (Brilleland) til 10 830 kr
(Interoptik), en forskjell på 3 154,50 kr. Dette er samme pakningsstørrelse.
Forhåndsvisningen er en datert kopi; den oppdaterer ikke prisene automatisk.

15 Python-tester bestått (`test_annual_cost`, `test_product_tile_savings`).
De dekker avrunding per øye, deltid, kalenderintervall, fraktgrense/ukjent
frakt, én butikk, duplikater, eksakte ørebeløp, blandede valutaer, ugyldige
priser, foreldede/utsolgte tilbud og uendrede SEO-data/lenker i produktmalen.
JavaScript syntakskontroll bestått. Nettleserkontroll med Chromium 131:
1440, 390 og 320 px, lukket/åpen boks, alle valg, ingen horisontal overflow
eller JS-feil. Uten JS: standardpris og utvidbar butikkberegning fungerer,
interaktive valg skjules. Se `browser-checks.json`.

## Gjenbruk og avgrensninger
Kjernen kan brukes i andre linsetemplater med egne adaptere, språk og valuta.
Den forutsetter konsistent avgiftsgrunnlag og 2-desimals valuta; ingen
valutakonvertering eller import av norske avtaler/fraktregler til andre land.
BestPriceLenses-repositorier er ikke endret eller koblet til automatisk.
Ingen spesialregler for Lensit er endret; eksisterende reconcile-policy kjøres
før data sendes til komponenten.

## Læring / neste steg
Pakningsavrunding må gjøres per øye når linseverdiene er ulike. Sammenligningen
må også skille ukjent frakt fra null frakt. Begge tilfeller har regresjonstester.
Eier vurderer plassering, tekst og standardvalg i forhåndsvisningen. Deretter
kan aktivering og eventuell utrulling til øvrige linsetemplater godkjennes.
Ingen merge, Actions-dispatch eller produksjonspublisering er utført.

## Visuell revisjon 2 – 10.12.2026
Etter eierens gjennomgang er boksen strammet inn: overskrift/forutsetninger,
årspris og besparelse i én rad på desktop, to prisfelt ved siden av hverandre
på mobil. Fjernet overlinje og datobadge. Hele esker, butikkdetaljer og
regnegrunnlag vises under «Tilpass og se beregningen». Kort forutsetning om
øyne/bruksdager, frakt og dagens priser er fortsatt synlig. Ingen endring i
beregningskjernen eller aktivering. Samme 15 tester og nettleserkontroller på
1440/390/320 px bestått på ny variant; ingen overflow eller JS-feil.
Fortsatt forhåndsvisning, avventer visuell godkjenning før publisering.

## Godkjent utrulling 10.12.2026
Eier godkjente premiumvarianten og ba om utrulling på alle kontaktlinser,
inkludert egne merkevarer og hele linsetemplaten. Standardvisning aktivert i
ordinær produktmal og private-label-mal. Private label bruker eksisterende
bekreftet produktkobling, og boksen navngir sammenligningsproduktet eksplisitt.
Uke-, tre- og seksmånederslinser støttes via katalogens konkrete Brukstid.
Lokalt kontrollert: 165 linseprodukter, 161 med gyldige tilbud og boks;
fire uten gyldig prisgrunnlag får ingen oppdiktet beregning. Alle 92 koblede
private-label-sider har boks. 16 tester bestått; årskostnadstest lagt i CI.
UK/USA-adaptere undersøkes separat; norsk publisering beviser ikke utrulling der.
