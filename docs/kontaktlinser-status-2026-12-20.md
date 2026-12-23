# Kontaktlinser.no – prisstatus, nye pakninger og nyheter

20. desember 2026

## Observert

Fire linser mistet alle tilbud. Siste måling var fra Extra Optical 1. desember. Grafen brukte siste historiske punkt som «Pris nå» også uten et aktivt tilbud. Ingen endring i butikkens pausestatus.

## Besluttet og implementert

- #62 skiller tom tilbudsliste fra en historisk pris, beholder grafen og viser dato. Ingen fiktiv pris eller aktivt tilbud i produktdata.
- #63 legger til everclear 10918, 10923, 10924, 10926, 10927, 10928 og 10929. Modell, antall og bilder kontrollert hos Lenson. Begge eksisterende Tradedoubler-feeder ga samme varianter og 14 aktive tilbud gjennom ordinær mapper i kontroll 50641575970. Ingen eksterne sporingstreff i testen. De 233 eksisterende katalogoppføringene ble sammenlignet før og etter. Ingen endringer i import eller dagsjobb.
- #64 legger til Nyheter etter Guider, redaksjonell forsideblokk, produktnyhet, sammenligningsguide og første daterte prisrapport. Visuell kontroll 50642318116 ved 390, 1024 og 1440 px, inkludert menyvalg på mobil. Ikke bruk PR-status som bekreftelse på produksjonsstatus. Kontroller Pages etter merge.

## Metode og videre arbeid

117 faste pakninger med måling den 20. august, september, oktober, november og desember 2026. Laveste viste produktpris uten frakt. Ingen kjedenavn. Fjern focus-dailies-30pk og dailies-all-day-comfort-90pk fra beregningen som dubletter. De daterte prisene i tabellen er bevart med intern produktlenke. August er 100. Del summen for den aktuelle datoen på augustsummen 62 174,10 kr og multipliser med 100. Ikke erstatt manglende observasjoner med 0 eller endre historiske rapporter ved dagsbygg.

Neste måledato er 20. januar. Bruk samme utvalg. Ved hull må dekning og eventuell ny basis forklares før publisering. Ingen automatisk redaksjonell publisering. Kontroller norsk tilgjengelighet før MyDay Toric Multifocal omtales som lansert i Norge.

## Oppfølging av fire kandidater – PR #65

Ny henting 20.12.2026 (50662110145) bekreftet fem aktive tilbud. Alle fire pakningene er kontrollert mot butikkene og koblet i eksisterende import. Ingen endring i ruting, daglig jobb eller priskilde.

- Shopping4net LAOA er Air Optix Aqua 6, ikke HydraGlyde. Bruk merket egen illustrasjon fordi leverandørbildet viser begge. CL er FreshLook ColorBlends 2, ikke ONE-DAY. Begge har begrenset utvalg av styrker.
- Shopping4net LB1 er Starlens Supra 55 UV Tint 1 ifølge tittel, bilde og produktnummer selv om URL-en nevner Biomedics.
- Lensway og Lenson viser 10 stk. for SWATI 10975, dagslinse med fargevalg. Ikke koblet til en bestemt farge, måneds- eller halvårslinsen.

Kontroll 50662429138 bestod med 19 tester og forhåndsvisning ved 390, 1024 og 1440 px. Lokalt kontrollert pris, årskostnad, canonical, bilder og sitemap. Neste steg er å kontrollere Pages etter merge og følge med på begrenset vareutvalg og neste prisimport. Bytt gjerne Aqua-illustrasjonen når et entydig lisensiert bilde foreligger.

## 22. desember – Gullstandard, fase 2, første endringsforslag

Observert i fase 1: 47 sider oppga null i Offer når frakt var ukjent. Artikkelmalen hadde fast dato. Begge Precision1 for Astigmatism-pakninger hadde sfærisk BC.

Implementert i gren: frakt utelates i JSON-LD når ukjent i alle tre malene. Beholder kjent null og kjent betalt frakt. Synlig artikkeldato og datePublished bruker samme dato per artikkel. Tre opprinnelige datoer beholdes. Fire Precision1-pakninger har modellspesifikke fakta, måleforutsetning for Dk/t og kilder. BC for torisk er 8,5 mm og sfærisk 8,3 mm. Dokumentasjon hos Alcon Norge og Alcon Professional USA er lenket i produktene. Ingen endring i feed, tilbud, affiliate eller publiseringsjobber.

Lokalt kontrollert mot 22.12-katalogen: 47 ukjent, 174 kjent null, 574 betalt frakt i publiserbare Offer på ordinære produkt- og pleiesider. 22 tester bestod. Ikke publisert ved opprettelse av PR.

Neste steg: kontroller GitHub-bygg, visuell forhåndsvisning og godkjenning før produksjon. Fortsett kildekontroll for flere modeller og datoavgrensning ved hull i prishistorikken. Synlige spørsmål og svar beholdes der nyttige. Ingen satsing på FAQPage eller særskilt AI-merking.


## 22. desember – Dailies Total1, utvidet kildekontroll

Syv eksisterende oppføringer (sfærisk 30/90/180, multifokal 30/90, torisk 30/90) har modellspesifikke verdier for materiale, vanninnhold, BC, diameter og Dk/t ved −3,00 D. Alcon Norge og Alcon Professional USA lenkes per modell. BC/diameter/Dk/t: sfærisk og multifokal 8,5/14,1/156; torisk 8,6/14,5/127. Norske styrke- og sylinderkombinasjoner er ikke verifisert; amerikansk sortiment overføres ikke. 180-pakningen er en eksisterende katalogoppføring, ikke en ny produsentbekreftet pakningsstørrelse. Ingen medisinsk anbefaling.

Begge katalogfiler oppdatert; alle andre felt, tilbud, URL-er, priser og sporing bevart. 23 lokale regresjonstester bestått og 795 Offer kontrollert. Lokalt bygg generert; full validering har manglende lokale bildefiler, og Chromium-binær mangler. Full GitHub-validering og visuell sluttkontroll før publisering. Neste: øvrige modellserier og prisintelligens, uten å endre historiske prisrapporter eller dagsjobben.


## 22. desember – Acuvue og Biofinity

Forrige GitHub-bygg #840 bestod (Dailies Total1). 32 ytterligere linsepakninger (21 Acuvue og 11 Biofinity, 20 modeller) er kildekontrollert i eksisterende produktdata og live-katalog. Biofinity XR 3- og 6-pakning hadde feilaktige toriske mål 8,7/14,5 mm; korrigert til 8,6/14,0 mm fra CooperVision Norge. Dk/t i XR oppgis som produsentens referanseverdi, ikke som måling på den faktiske styrken. Biofinity multifocal 142 med N-linse/ADD +1,00 ved −3 D. Acuvue Oasys multifocal 14-dagers modell har styrkeområde −9 til +6 D, ikke −10 til +6. For Acuvue Moist oppgir norsk produsentside 41 % vann, mens pakningsvedlegget og andre produsentmarkeder oppgir 58 %; beholdt 58 % med dokumentert avvik og lenke. Vita UV-klasse spriker mellom UK/Canada; vis kun at filter finnes. Vita bygger på UK/Canada-kilder (norsk fagproduktside kunne ikke verifiseres). Utelat uavklarte modellområder/parameterkombinasjoner og lenk til full produsenttabell. Ingen påstand om norsk lagerført reseptkombinasjon, utskiftbarhet eller medisinsk egnethet. Ingen endring i URL-er, tilbud, prisdata, affiliate, lagerstatus eller dagsjobb.

24 lokale regresjonstester bestått. 32 produktsider kontrollert for canonical, lenker utenfor spesifikasjoner og uendret JSON-LD bortsett fra egenskaper. 795 Offer kontrollert. Lokal bygging bestod; full visuell kontroll og full validering med alle bilder gjenstår i et komplett arbeidsmiljø. Fullt sett etter fase 2: 43 av 176 linseoppføringer med denne gjennomgangens modellkilder. Neste: MyDay/Clariti og øvrige serier; deretter prisintelligens og felles markedstester. Ingen merge eller publisering.


## 22. desember – MyDay, Clariti, MiSight og Air Optix

GitHub-bygg #841 for forrige leveranse bestod. 19 nye pakningssider (15 modellidentiteter) dokumentert: 4 MyDay, 5 Clariti, 3 MiSight inkl. MyDay MiSight, 6 Air Optix samt Clariti 3-add. Totalt 62 av 176 linseoppføringer i denne gjennomgangen. MyDay toric: norsk nettside avviker fra norsk teknisk PDF og britisk modellside; BC 8,6 mm, Dk/t 80 ved −3 D benyttes og avviket oppgis synlig ved kildene. Clariti multifocal original og 3-add har ulik addisjon og styrkeområde. Original MiSight og MyDay MiSight har ulike materialer og Dk/t. Air Optix Colors: Alcon UK oppgir lotrafilcon B (33 %); bruker den tekniske UK-kilden, ikke avvikende amerikansk materialbetegnelse. HydraGlyde multifocal og torisk Dk/t fra Alcon Canada og produsentens australske produktguide, ikke generell familiedata. Aqua eldre modell dokumentert separat fra HydraGlyde med arkivert pakningsvedlegg og parameteroversikt. Brukstid for Night & Day angis som månedslinse, uten generelt løfte om kontinuerlig bruk. Styrkeområder beskriver modell, ikke norsk lagerført kombinasjon. 25 lokale regresjonstester bestod. Ingen endringer i øvrige produktfelt, pris, URL, sporing, tilbud eller dagsjobb. Visuell sluttkontroll før publisering gjenstår; neste gruppe: Proclear, Avaira, Live, Dailies AquaComfort Plus og Total30. Ingen merge eller publisering.


## 22. desember – Proclear, Avaira Vitality og Live

GitHub-bygg 51102320285 for MyDay/Clariti/MiSight/Air Optix er grønt inkl. full validering. Repositorytilgang bekreftet: admin/push, PR mergeable, automatisk Pages-publisering på push til main; PR-bygg kan ikke endre produksjon. 15 ytterligere linseoppføringer (11 modeller: 11 Proclear-pakninger, 2 Avaira Vitality, 2 Live), totalt 77/176. Avaira Vitality korrigert fra enfilcon A/46 % til fanfilcon A/55 % og modellspesifikke BC/Dk/t. Proclear månedslinser: omafilcon B/62 %, ikke omafilcon A/60 % (som beholdes for dagslinser). Ny teknisk tabell rev. 01/2026 benyttes, også Dk/t med produksjons-/designavhengige målinger. Avvik mot norske generelle produktsider synlig dokumentert. XR multifocal: nyere teknisk tabell er internt inkonsistent (torisk design uten sylinder og avvikende BC); 8,7 mm og multifokal design fra norsk modellside og 2024-tabell, nyere Dk/t med referansebetingelser. Styrkeområder er modellområder og ikke lagerførte kombinasjoner. Alle 26 lokale regresjonstester består. Data i begge kataloger synkronisert uten endringer i andre felter. Full visuell sluttkontroll og godkjenning før merge; neste Dailies AquaComfort Plus/Total30. Ingen publisering.


## 22. desember – PR #66 godkjent og merget

Kandidat b545ef1: GitHub-bygg 51188542184 og visuell kjøring 51188542228 bestod. Åtte representative sider ved 390/1440 px (16 kombinasjoner); skjermbilder av pristabell, produktspesifikasjoner, kilder og artikler gjennomgått, ingen overflyt eller manglende synlige bilder. Cookie-dialogen lukkes via Kun nødvendige under testen. Kai godkjente publisering når alle kontroller bestod. PR #66 merget til main som 228d0e0cc598e07ae288511debd75a8d12275425. Produksjonsjobb 51189270806 bestod, inkludert Pages-publisering. Ny offentlig produktside verifisert med BC 8,5 mm og Alcon-kilder; ordinær URL viste først mellomlagret eldre versjon. Ingen endringer i prisimport, affiliate, sporing eller Chillout.

## 22. desember – Dailies AquaComfort Plus og Total30 (neste kandidat)

10 pakningssider, seks modeller, oppdatert med modellspesifikke Alcon-kilder (totalt 87/176 linseoppføringer i gjennomgangen). Dailies AquaComfort Plus sfærisk/multifokal 8,7/14,0 mm, torisk 8,8/14,4 mm, Dk/t 26. Total30 sfærisk/multifokal 8,4/14,2 mm, Dk/t 154; torisk 8,6/14,5 mm, Dk/t 123. Kildemarked oppgitt ved styrkeområder, ikke påstand om norsk lagerhold eller medisinsk egnethet. Alle andre produktfelter og tilbud uendret i begge katalogfiler. 27 lokale regresjonstester bestått. Kandidat i separat kladd; GitHub- og visuell QA gjenstår. Videre: Bausch + Lomb, øvrige modellserier og private labels der produsentidentitet kan bekreftes; deretter prisintelligens og felles internasjonale kontrakttester.


## 23. desember – PR #67 oppdatert mot dagskjøring

Begge GitHub-jobber på 66956b1 bestod (51189623597 og 51189623526). Ny dagsoppdatering på main f6371ea bevart fullt ut; kun de ti pakningssidenes specs/spec_sources overført til fersk katalog. Ingen øvrige felt, tilbud eller priser endret. Ny CI og visuell kontroll kreves på oppdatert kandidat.


## 23. desember – PR #67 merget; Bausch + Lomb neste kandidat

Oppdatert kandidat 861e974 bestod GitHub CI 51324151939 og visuell jobb 51324151888 (28/28 viewport/sider). Skjermbilder av alle seks nye modeller kontrollert på mobil og desktop. PR #67 merget som 7d52ab04eb3fada2b191950ec21ad1a1bff526b1; produksjonsjobb følger. 87/176 linseoppføringer i gjennomgangen.

23 ytterligere pakningssider, 19 modeller (ULTRA, Biotrue ONEday, PureVision og SofLens), dokumentert fra norske modellspesifikasjoner, britisk produktkatalog oktober 2026 og modellspesifikke pakningsvedlegg. Totalt 110/176 ved godkjent publisering. Korrigert ULTRA ONE DAY til kalifilcon A/55 %, SofLens Toric til alphafilcon A/66 %, SofLens Multi-Focal til polymacon/38,6 %. Korrigert også motstridende brødtekst. Norske produsentsider har flere avvik: SofLens 59 materiale, PureVision 2 toric vanninnhold, PureVision 2 Presbyopia diameter, ULTRA toric basiskurve og ULTRA Presbyopia diameter. Teknisk dokumentasjon brukt og avvik synlig oppgitt; UV-filter på ULTRA månedslinser utelatt på grunn av motstridende kilder. Styrkeområder fra andre markeder merket; ingen påstand om norsk lagerhold for enkeltparametre. Ubekreftede Dk/t-verdier utelatt. Alle andre felt, nettbutikktilbud, URL-er, priser, sporing og dagsjobb uendret. 28 lokale regresjonstester og lokalt bygg bestod; visuell regresjon utvidet med ni representative Bausch + Lomb-sider. Ingen publisering av denne kandidaten før GitHub- og visuell sluttkontroll.


## 23. desember – Bausch + Lomb merget; Biomedics og Precision7

PR #67 bekreftet i produksjon 51324896848 og live TOTAL30 6-pack. PR #68: bygg 51325038760 og visuell jobb 51325038759 (46/46) bestått, skjermbilder av ni representative modeller inspisert i to bredder. Godkjent av Kai, merget som c12514df9d69ab1f8f751bfe387902d06a2a55c7; produksjonskjøring kontrolleres separat. 110/176 ved publisering.

Ny kandidat: ni pakningssider for seks modeller i Biomedics og Precision7. CooperVision Norge teknisk tabell rev. januar 2026 (modellspesifikke sider som tillegg); Alcon AU/NZ, Frankrike og USA. Motstridende UV- og akseopplysninger for Biomedics 1 day Extra Toric: UV-felt utelatt, akse henviser til kombinasjonstabell. Dk/t fra teknisk tabell. Biomedics Toric styrkeområde utelatt ved motstrid. Internasjonale Precision7-styrkeområder merket per marked. 843 tilbud og øvrige produktfelt uendret. 119/176 ved godkjenning. Ingen publisering før bestått test og visuell kontroll samt godkjenning.


## 23. desember – Brilleland: ny nettbutikkadresse

OBSERVERT: 77 lagrede Brilleland-tilbud har eldre URL-struktur. AquaComfort Plus 30: faktisk gammel klikkdestinasjon ga 404; ny produktadresse åpnet riktig 30-pakning med affiliate-parametre. Offisielle produktsider bekrefter også produktkodene for AquaComfort Plus Multifocal 30 og Acuvue Oasys HydraLuxe 90. Feedens gamle hash varierer over tid, også i testfixture. Endring i forhandlerens URL-system er sannsynlig, intern årsak ukjent. Pris og frakt må avstemmes mot fersk feed/forhandler (ikke endret i denne kandidaten).

KANDIDAT: SKU-spesifikk rettelse for tre dokumenterte produkter, med avgrenset mønster for eldre AquaComfort-hash, nye feedadresser overstyrer rettelsen. Katalogens tre destinasjoner oppdatert uten å endre andre tilbudsfelt. Regresjon for tracking, kodet URL, varierende hash og ny feedadresse. Full kontroll av øvrige 74 tilbud, prisavvik og fraktgrense gjenstår. Ingen generalisering av produktkodene til andre forhandlere. Publisering avventer bestått CI og sluttkontroll.

Daglig feedobservasjon: den eksisterende dagsimporten logger antall matchede rader med gammelt URL-format og antall allerede verifiserte nye destinasjoner, samt status per korrigert SKU. Ingen klikk eller forespørsler til affiliate-tracking utføres av kontrollen (CPC). En ny feedadresse beholdes uendret; avvik logges for identitetskontroll. Direkte landingssider for resten av katalogen må fortsatt verifiseres. 

## 23. desember – full Brilleland-lenkeavstemming (kandidat)

Direkte kildefeed lest: 907 rader totalt; de tre første SKU-ene inneholdt fremdeles gammel adresse. Brillelands offentlige sitemap inneholder 65 produktadresser med ny kode. 64 tilbud i katalogen matcher en ny adresse etter butikkens modell/variant/pakningsstørrelse; 13 øvrige gamle destinasjoner kontrollert uten affiliatelenker: 11 gir 404 og to lander på feil modell. Holds er midlertidige og gjelder bare disse SKU-ene, med daglig logg hvis feedadressen endres. Nye feedlenker for korrigerte tilbud vinner som før. Produktidentitet og pakningsstørrelse må bekreftes før holds oppheves. Ingen pris- eller fraktendringer. Direkte kontroll av alle nye landingssider, CI og visuell sluttkontroll før publisering. 

## 23. desember – Brilleland pris- og fraktavstemming

Fersk Adtraction-feed (907 rader) og tre offentlige Brilleland-kategorisider (65 produkter) avstemt mot 64 aktive tilbud. 63 ordinærpriser stemmer; 46 har lavere salgsprisfelt som ikke vises i nettbutikken, inkludert 212,43 mot 219 NOK. En separat avvikende SKU 40000320 (iWear Oxygen XR 6 / Biofinity XR 6): ordinær feedpris 709 mot 519 NOK i både produkt- og kategoriside. Midlertidig hold i stedet for å gjette eller overstyre feedpris. 13 tidligere URL-holds beholdes. Feedens fraktfelt er 0 for alle 907, fraktgrense tom; dette er ikke butikkens virkelige frakt. Direkte handlekurvtest uten kjøp bekreftet 59 NOK frakt og 1200 NOK fri-frakt-grense (59 NOK vare, 1141 NOK gjenstår); testkurv tømt. Kjøpsvilkår sier fortsatt 1000 NOK, men kategori/produkt og kurv sier 1200. 

Kandidat: 46 varepriser oppdatert til verifisert ordinær feedpris, 63 Brilleland-tilbud aktive, 1 pris-hold, fraktpolicy 59/1200 for alle aktive tilbud. Daglig prisavstemming henter opptil fire offentlige kategorisider med robots-sjekk og forsinkelse, uten affiliate-klikk. Bare en salgspris som faktisk vises og matcher feeden brukes; ved manglende offentlig observasjon brukes ordinær feedpris (kjent avvik holdes). Ved offentlig pris som ikke matcher noen feedpris holdes tilbudet; slippes når samme produkt og feedpris stemmer. Intentional holds ekskluderes fra dropout-vern. Ikke endret andre forhandlere, historiske observasjoner, affiliate-parametre, produkter, URL-mapping eller tidsplan. CI, visuell kontroll og produksjon må verifiseres. Første ordinære dagskjøring etter endringen gjenstår.
