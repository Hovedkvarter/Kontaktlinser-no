# Kommersiell SEO – GSC-pilot 25.12.2026

Publisert og verifisert 25.12.2026. [PR #103](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/103), merge `4cd51e3`, Pages `6f0a629af`.

GSC, nettsøk 24.09–23.12.2026 (alle enheter/land): 

| Side | Visninger | Klikk | Posisjon |
| --- | ---: | ---: | ---: |
| ACUVUE OASYS 1-Day HydraLuxe 90 | 1199 | 1 | 18,3 |
| 1-Day ACUVUE Moist Astigmatism 90 | 886 | 0 | 18,5 |
| Dailies AquaComfort Plus 90 | 684 | 4 | 12,8 |
| ACUVUE OASYS 1-Day HydraLuxe 30 | 661 | 1 | 19,0 |
| ACUVUE OASYS 1-Day HydraLuxe 180 | 659 | 2 | 17,7 |

Sum: 4089 visninger / 8 klikk. Fem eksakte URL-er i kohorten (se render_templates.py). Kortere tittel og prisledet beskrivelse, med eksplisitt uten frakt og bare ferske, gyldige lagerførte tilbud. Ingen forhandlerantall i snippet, jf. tidligere beslutning. HTML/OG bruker samme metadata, ingen ny schema- eller helsepåstand. Resten av produktene beholder eksisterende metadata. Ingen endring av produktnavn, URL, synlig pris, affiliate, feed, sporing eller layout.

[Kandidatbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51786236096) og [336 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51786236051) besto. Ti faktiske skjermbilder fra Actions ble gjennomgått, ett per produkt ved 390 og 1440 px. [Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51787185263) og [Pages-utrullingen](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51787674556) besto. Produksjonsbygget brukte lagret katalog. Automatisk commit etter merge berørte bare `site_generator/lastmod_state.json` for fem sider.

Offentlig HTML ble kontrollert før og etter utrulling på alle fem ordinære URL-er. De nye metabeskrivelsene viste 799, 775, 599, 287 og 1 535 kr uten frakt i tabellrekkefølge. Tittel og beskrivelse samsvarer med Open Graph. H1, canonical, 25 strukturerte tilbud og affiliate-lenker var identiske i før- og etterkontrollen.

Mål de første 28 hele dagene i GSC, 26.12.2026–22.01.2027, når hele perioden er tilgjengelig. Utgangspunktet over er 0,20 % CTR over tre måneder. Bruk en like lang førperiode til sammenligning og se CTR sammen med visninger, rangering og sesong. Følg også «kontaktlinser», «billige kontaktlinser» og «billige linser på nett». Google velger selv tekst i treffet.

Neste runde gjelder [#102](https://github.com/Hovedkvarter/Kontaktlinser-no/issues/102). Offentlig kontroll 25.12 bekreftet Product uten offers, review eller aggregateRating for Opti-Free Express 120 ml og den toriske iWear Oxygen XR-varianten i serievisningen. Begge historiske Precision7-adresser returnerte 404. Sjekk [åpen forside-PR #50](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/50) før et eventuelt nytt tiltak for brede kommersielle søkeord.

## Teknisk SEO #102

Offentlig kontroll 25.12.2026 bekreftet at Opti-Free Express 120 ml og iWear Oxygen Astigmatism XR i serievisningen ble merket som Product uten tilbud. Kandidaten bruker kun ferske lagerførte tilbud med positiv, endelig varepris i disse to malene. En pleieside uten slike tilbud beholder brødsmuler og synlig produktinformasjon. En variant uten tilbud beholder navn, URL og posisjon i seriens ItemList og merkes som WebPage.

De to historiske Precision7-adressene for sekspakninger returnerer 404. Den norske katalogen og [Alcons sfæriske](https://www.myalcon.com/professional/contact-lenses/weekly/precision7/) og [toriske spesifikasjoner](https://www.myalcon.com/professional/contact-lenses/weekly/precision7-for-astigmatism/) dokumenterer salgspakninger på 12 og 27. Ingen tilsvarende sekspakning ble identifisert. Begge 404-svarene beholdes. Cloudflares e-poststi er utenfor produktkatalogen.

Lokalt kandidatbygg passerte valideringen. Sammenligning med samme katalog og klokke ga 510 identiske HTML-adresser og 20 filer med forskjeller avgrenset til JSON-LD. Den offentlige katalogeksporten var byteidentisk. Produktregresjoner besto med 26 tester for produktsidene og 16 for SEO. [Kandidatbygg](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51788625124) og [338 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51788625182) besto. Begge rapporterte sider er visuelt gjennomgått ved 390 og 1440 px.

Publisert og verifisert 25.12.2026 fra [PR #104](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/104), merge `a0c2806`, Pages `1f3a321`. [Produksjonsbygg](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51789550386) og [Pages-utrulling](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51790090820) besto. Katalogeksporten endret bare genereringstid. Sitemap beholdt alle adresser. Offentlig HTML bekreftet riktig merking på de to rapporterte sidene og tilbud på kontrollproduktet Opti-Free Express 355 ml. Synlig innhold, affiliate-lenker og canonical samsvarte med førmålingen, og begge Precision7-adressene ga fortsatt 404.

## Kommersiell internlenke

Direkte Search Console, nettsøk 26.11–23.12.2026, alle enheter og land. Prisundersøkelsen hadde 830 visninger, 2 klikk, 0,2 % CTR og plassering 12,1. Landingssiden «Billige linser på nett» hadde 770 visninger, 5 klikk, 0,6 % CTR og plassering 27,8. Forside-PR #50 er et eget utkast.

Tiltaket legger inn én kontekstuell lenke fra den daterte prisundersøkelsen til den eksisterende, løpende prissammenligningen. Prisdata, dato og tabeller i undersøkelsen beholdes. Nettlesertesten kontrollerer lenketekst, mål, HTTP 200 og skjermbilder ved 390 og 1440 px. Etter publisering brukes de første 28 hele dagene til en sammenligning av organisk synlighet per side. Search Console måler klikk fra Google, ikke bruk av internlenken. Tiltaket isolerer derfor ikke en kausal endring i søketrafikken.

Publisert og verifisert 25.12.2026 fra [PR #105](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/105), merge `c1c30cb` og Pages `6b88b3b`. [Kandidatbygg](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51791708726), [340 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51791708725), [produksjonsbygg](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51792632473) og [Pages-utrulling](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51793083048) besto. Skjermbildene av guiden og lenken er gjennomgått ved 390 og 1440 px.

Før- og etterkontrollen på det offentlige domenet viste én ny lenke, HTTP 200 på målet og identisk tittel, metabeskrivelse, canonical, pristabeller, JSON-LD, affiliate-lenker og katalogdata. Bare genereringstiden endret seg i katalogeksporten. Bygget hentet ikke nye priser. Første fulle måleperiode for lenketiltaket er 26.12.2026–22.01.2027. Den avgrensede runden er ferdig med #103, #102 og dette tiltaket verifisert i produksjon.

## Produktpilot, runde 2 (#106)

Publisert og verifisert 25.12.2026. [PR #107](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/107), merge `28e85f5`, Pages `c30eb1f`. Alle de fem opprinnelige kandidatene ble valgt. Direkte Search Console for nettsøk 26.11–23.12.2026, alle land og enheter, viste 582 visninger og 0 klikk.

| Produkt | Visninger | Klikk | Posisjon | Laveste varepris ved kontroll | Ferske tilbud |
| --- | ---: | ---: | ---: | ---: | ---: |
| [1-Day Acuvue Moist 90-pack](https://kontaktlinser.no/kontaktlinser/acuvue/1-day-acuvue-moist-90-pack/) | 134 | 0 | 22,4 | 639 kr | 6 |
| [Dailies Total1 30-pack](https://kontaktlinser.no/kontaktlinser/dailies/dailies-total1-30-pack/) | 116 | 0 | 16,4 | 349 kr | 4 |
| [1-Day Acuvue Moist for Astigmatism 30-pack](https://kontaktlinser.no/kontaktlinser/acuvue/1-day-acuvue-moist-for-astigmatism-30-pack/) | 115 | 0 | 17,3 | 289 kr | 6 |
| [Acuvue Oasys 6-pack](https://kontaktlinser.no/kontaktlinser/acuvue/acuvue-oasys-6-pack/) | 113 | 0 | 17,1 | 279 kr | 6 |
| [everclear ELITE 90-pack](https://kontaktlinser.no/kontaktlinser/everclear/everclear-elite-90-pack/) | 104 | 0 | 8,8 | 559 kr | 2 |

Den eksisterende metadatafunksjonen ga fem oppdaterte beskrivelser med varepris uten frakt og fire kortere titler. Astigmatism 30-pack hadde allerede den korte tittelen. Lokal før/etter-render med samme katalog og klokke sammenlignet 176 linseprodukter. Bare title, description og tilsvarende Open Graph-felt endret seg på de fem sidene. Første kohort ga identisk HTML.

[Kandidatbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51828532897) og [348 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51828532892) besto. Ti faktiske kandidatbilder ble gjennomgått ved 390 og 1440 px med riktig produkt, pakning og synlig pris. Acuvue Oasys 6-pack viser 14-dagers bytteintervall under den eksisterende kategorien Månedslinser. Kategoriavviket er registrert i [#78](https://github.com/Hovedkvarter/Kontaktlinser-no/issues/78).

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51829520538) og [Pages-utrullingen](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51830026915) besto. GitHub Actions brukte lagret dagskatalog og hoppet over prishenting, prisarkivering og tilbakeskriving av dagsfeeden. Automatisk commit `d0f27d6` endret bare `lastmod_state.json`. Offentlig HTML på de fem ordinære URL-ene bekreftet metadata, identiske canonical-adresser, synlige priser, 24 strukturerte tilbud og affiliate-lenker. Katalogeksporten var identisk bortsett fra genereringstiden.

Sammenlign de fem eksakte GSC-adressene 26.11–23.12.2026 med de første 28 hele dagene etter utrulling, 26.12.2026–22.01.2027, når Search Console har full dekning. Rapporter visninger, klikk, CTR og gjennomsnittlig posisjon per side og samlet. Registrer eventuell sesong- og posisjonsendring. Google velger selv treffutdrag.

Neste avgrensede steg i [#106](https://github.com/Hovedkvarter/Kontaktlinser-no/issues/106) er felles mal- og testkontrakt for norsk, US og UK SEO. Kartlegg de faktiske BestPriceLenses-kildene og verifiser kontrakten med markedsdata og lokale formater før eventuell markedspublisering. Internasjonal paritet gjenstår.

## Internasjonal malparitet, kandidat 25.12.2026

BestPriceLenses US er familiekilden for `comparison_core`; UK har egen Sites-kilde, egne ressurser og egen publisering. Kilde-HEAD samsvarte med de vellykkede Sites-publiseringene US v120 (`fd36bfdbc9c430f67f17bed802649b87c5339624`) og UK v110 (`c41fbb4872d1bdeb543c684db94319ebd6795b26`). Det eksisterende `scripts/sync_family_source.py` beskriver speiling av familiekilden med beholdt hostingmanifest og `dist/`. `comparison_core/pricing.py` har samme innhold i begge kilder. Produktmalen og runtime har divergerte revisjoner, blant annet rundt affiliate-rendering. Avstemm disse før en eventuell synkronisering. Kontaktlinser.no har egen GitHub Pages-generator.

Testkandidaten i [PR #108](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/108) bruker de eksisterende produktbyggerne med én eksplisitt produktadresse per marked. Felles kontrakt krever eksakt modell og pakning, eksplisitt markedsoversettelse, markedsvaluta og vanlig pris for én eske uten frakt. Markedets tilbudsfunksjon avgjør ferskhet. Bare eksplisitt bekreftet lagerstatus kvalifiserer prisen til metadata. Ukjent lagerstatus, utløpt tilbud, kampanje, abonnement eller feil valuta gir trygg tekst uten beløp. Fremtidige språk trenger egne gjennomgåtte tekstmaler og prisformatering. HTML, Open Graph, Twitter og eventuelle speilede WebPage-felt skal samsvare. Product/Offer, priser i siden, canonical, eventuelle hreflang-adresser, affiliate-lenker, samtykke og sporing sammenlignes mot uendret renderer. Testkandidaten har ingen feed- eller publiseringskall.

Direkte Search Console, nettsøk 26.11–23.12.2026, alle land og enheter:

| Marked | Kontrollert produkt | Visninger | Klikk | Posisjon | Prisgrunnlag |
| --- | --- | ---: | ---: | ---: | --- |
| UK | [Acuvue Oasys 1-Day for Astigmatism 30-pack](https://bestpricelenses.co.uk/contact-lenses/acuvue-oasys-1-day-for-astigmatism-30-pack/) | 586 | 0 | 33,3 | Én nylig GBP-observasjon, men avklaring av lager hos forhandler kreves. |
| US | [Dailies Total1 90-pack](https://bestpricelenses.com/contact-lenses/dailies-total1-90-pack/) | 23 | 0 | 35,0 | Ingen ferske tilbud i kilden. Offentlig HTML og schema viste fortsatt to priser fra 15.12. |

Den amerikanske kilden ga 0 av 135 produkter med ferske tilbud da den norske pilotoppfølgingen ble gjennomført 25.12. Den lokale byggeren anvender åttedagersgrensen og utelater tilbud for Dailies Total1. Den offentlige siden var fortsatt bygget med eldre data. Skill driftsavviket fra metadataeksperimentet. Bekreft ordinær lokal prisoppdatering og faktisk publisert HTML før en pilot med pris. En kjøring av den brede prisinnhentingen er ikke del av dette arbeidet. Det er ikke satt opp noe nytt eksperiment i markedene.

**Verifisert.** Fire felles testgrupper med NOK, GBP og USD besto. Fem norske før/etter-filer fra de faktiske Pages-commitene besto den samme kontrollen. De to lokale kandidatene mot US- og UK-kildene besto sammenligningen. I tillegg besto 16 eksisterende SEO-tester per marked. Kandidatene er upubliserte, og prisbeløpene i bekreftet-lager-testen er syntetiske. Lokale prøvebygg dokumenterer ikke visuell QA eller produksjonsparitet i US/UK. [PR #108](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/108) er et utkast med testkode. En eventuell aktivering krever et eget publiseringsmandat per marked og kontroll av reelle 390/1440 px-kandidatbilder, ferske godkjente tilbud og lokal førmåling.

Norske produksjonsendringer for #106 er ferdige. Felles kontrakt og testkandidat er verifisert lokalt. En internasjonal prisledet pilot avventer nytt tilbudsgrunnlag, visuell markedskontroll og publiseringsmandat.

## #78 – kategoritekst om bytteintervall, 26.12.2026

PR #97 har allerede levert bytteintervall i produkt, søk, filtre, sammenligning og strukturerte data. En kontroll av den offentlige kategorisiden viste at oppsummeringen fremdeles kalte alle 29 produktene månedslinser. Dagskatalogen i `9d39d43` viser 24 månedslinser, to ukelinsepakninger og tre 14-dagerspakninger. Katalogen inneholdt prisobservasjoner fra 26.12 for alle fem kortere pakninger. Brukstid og kilder fra katalogen er uendret.

Kandidaten presiserer kategoriens blandede utvalg i introen og samme beskrivelse i HTML og Open Graph. Oppsummeringen bruker samlet antall produkter. Lokal før/etter-kontroll ga én endret side av 510 og identisk øvrig DOM på den endrede siden, inkludert alle lenker, canonical og schema. Katalogeksporten var identisk bortsett fra genereringstid. Byggvalidering, 48 søketester og 35 Python-tester besto. [Byggvalidering](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51947538961) og [348 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51947538953) besto for kandidat `fb14a55`. Seks faktiske kandidatbilder av intro, oppsummering og filter ved 390 og 1440 px er gjennomgått. PR- og produksjonsjobben hoppet over prishenting, prisarkivering og tilbakeskriving av dagsfeeden.

Publisert og offentlig verifisert 26.12.2026. [PR #109](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/109), merge `ff19528` og Pages `b5f4e1c`. [Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51948409512) og [Pages-utrullingen](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51948885440) besto. Automatisk commit endret bare `lastmod_state.json`. Ordinær kategoriadresse ga HTTP 200 med oppdatert intro, metabeskrivelse og Open Graph. Canonical, schema og øvrig DOM samsvarte med førmålingen etter normalisering av Cloudflares e-posthash. Offentlig katalog endret bare genereringstid. Acuvue Oasys 6-pack, Precision7 12-pack og everclear PLUS 6-pack beholdt korrekt intervall, strukturerte tilbud, canonical og affiliate-lenker.

Direkte Search Console for eksakt kategoriadresse, nettsøk 27.11–24.12.2026, alle land og enheter, viste 513 visninger, 3 klikk, 0,6 % CTR og posisjon 25,1. Første 28 hele dager for kategorien er 27.12.2026–23.01.2027. Mål sammenligningen når hele perioden er tilgjengelig. Måleperioden for tidligere produktpiloter er fortsatt 26.12.2026–22.01.2027. Neste kommersielle tiltak velges ut fra dokumentert behov og tilgjengelige norske søkedata.

## #74 – FreshLook ONE-DAY, kontroll etter ordinær import 26.12.2026

[PR #75](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/75), merge `220651e`, korrigerte den faktiske pakningen til 10 linser etter [Alcons modellspesifikasjon](https://www.myalcon.com/uk/professional/contact-lenses/daily/freshlook-one-day-color/) og tre bekreftede SKU-er. Historisk ID og URL med 30 er bevisst beholdt. [Ordinær dagsjobb 26.12](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51885231097) besto, inkludert prishenting, arkivering og publisering. Katalogen i `b6a954e` og de tre nye historikkradene har riktig 10-pakningsnavn og ferske tilbud (169/199/209 kr uten frakt). Offentlig side bekrefter H1, title, canonical, Product/Offer, illustrasjon på 10 og 74 esker per år (12 506 kr ved laveste eskepris). SKU 328 hos begge Tradedoubler-forhandlerne og CQ hos Shopping4net beholdes. Ingen endring av historiske observasjoner.

**Publisert og verifisert 26.12.2026.** [PR #110](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/110), kandidat `60d6974`, merge `7dd6006` og Pages `9091d91`. Illustrasjonsgeneratoren hadde fortsatt tallet 30. En ny generering kunne overskrive det korrekte bildet. Regresjonstesten krever at generatoren gjenskaper den eksisterende 10-pakningsillustrasjonen byteidentisk. 35 lokale tester, [GitHub-bygg](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51952570792) og [348 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51952570860) besto. Seks skjermbilder av toppfelt, illustrasjon og årskalkyle ble gjennomgått ved 390 og 1440 px.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51953700057) og [Pages-utrullingen](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51954184037) besto. Prishenting, prisarkivering og tilbakeskriving av dagsfeed ble hoppet over. Offentlig HTML før og etter hadde identisk innhold etter normalisering av Cloudflares e-postbeskyttelse. Tre tilbud, strukturert data, fire sponsede lenker og canonical samsvarte. Illustrasjonen var byteidentisk på både ordinær og versjonert bilde-URL. Katalogeksporten på 244 produkter samsvarte med Pages og endret bare genereringstid. Dette er en sikring av produktdata. GSC-periodene for de publiserte pilotene står ved lag.

Neste avgrensede steg er den offentlige avstemmingen av [#77](https://github.com/Hovedkvarter/Kontaktlinser-no/issues/77). Ved `7dd6006` hadde alle 68 pleie- og tilbehørsoppføringer samsvarende kilde- og spesifikasjonsfelt i produktregister og dagskatalog. Euphrasias norske pakningsbruksanvisning er fortsatt ubekreftet. Etter avstemmingen prioriteres et nytt norsk kommersielt tiltak med direkte GSC-data.

## #77 – sluttavstemming av pleie- og tilbehørskatalogen 26.12.2026

Gjennomført mot main `5be6bec` og offentlig Pages `9091d91` ([produksjonsjobb](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51953700057), [Pages](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51954184037)). Ingen aktiv norsk kandidat-PR. Tidligere implementering og visuell QA i dokumenterte batcher finnes i [Gullstandard-oversikten](gold-catalog-completion-2026-12-23.md), senest #96.

Alle 68 oppføringer (23 linsevæsker, 36 øyedråpe-/øyepleieoppføringer og 9 tilbehør) samsvarer mellom produktregister, dagskatalog og offentlig produktidentitet. Alle 68 URL-er returnerte 200 uten omdirigering med korrekt H1, canonical, synlig spesifikasjonstabell og samtlige dokumenterte kildelenker. Alle 66 sider med tilbud har Product-schema som samsvarer med synlige egenskaper og 171 kvalifiserte tilbud i offentlig katalog; alle disse tilbudene hadde prisobservasjon 26.12, korrekt NOK, butikk, pris uten frakt og identisk schema-URL. To sider uten kvalifiserte tilbud (ReNu Multi-Purpose 60 ml og Opti-Free Express 120 ml) viser produktfakta og BreadcrumbList uten Product-schema. Alle 171 tilbud har samsvarende sponsede lenker (136 direkte, 35 via eksisterende interne clickout-adresser). Ingen clickout er utløst.

Euphrasia beholder dokumenterte pakningsopplysninger og den synlige avgrensningen om ubekreftet bruk med kontaktlinser. Norsk pakningsbruksanvisning, regulatorisk kategori og juridisk produsent er fortsatt ubekreftet, jf. #96. Dette er et dokumentert kildeavvik, og kan avklares når entydig offisiell dokumentasjon foreligger. #77 kan avsluttes med 68 av 68 publiserte oppføringer. Dette er en produksjonsavstemming av tidligere gjennomført arbeid. Ingen ny kode, feed, pris eller nettsidepublisering er nødvendig. Neste runde prioriterer et nytt avgrenset norsk kommersielt tiltak fra egne GSC-data; eksisterende måleperioder beholdes.

## Produktpilot, runde 3 – kandidat 26.12.2026

Direkte Search Console, nettsøk 27.11–24.12.2026, alle enheter og land: 30 086 visninger og 354 klikk totalt. De ti tidligere pilotsidene er utelatt. De fem neste produktsidene uten klikk, sortert etter visninger, har 492 visninger og 0 klikk. Ferske tilbud fra uendret katalog 26.12; de ordinære offentlige adressene svarte 200 med korrekt H1, canonical og eksisterende pris i metabeskrivelsen.

| Produkt | Visninger | Klikk | Posisjon | Laveste varepris | Ferske tilbud |
| --- | ---: | ---: | ---: | ---: | ---: |
| everclear ULTIMATE1 30-pack | 105 | 0 | 7,9 | 229 kr | 2 |
| Acuvue Oasys MAX 1-Day for Astigmatism 30-pack | 102 | 0 | 11,6 | 399 kr | 3 |
| Dailies AquaComfort Plus Toric 90-pack | 101 | 0 | 13,3 | 839 kr | 4 |
| 1-Day Acuvue Moist Multifocal 90-pack | 101 | 0 | 20,3 | 799 kr | 5 |
| Dailies AquaComfort Plus Multifocal 90-pack | 83 | 0 | 11,9 | 959 kr | 2 |

Avgrenset kandidat: samme eksisterende metadatafunksjon, samme produkt- og pakningsidentitet; pris uten frakt og sikker fallback uten ferske tilbud. Ingen nye produkt-/helsepåstander, affiliateendringer, designendringer eller feedendringer. Forrige piloters målevindu beholdes. Etter faktisk publisering måles de første 28 hele dagene mot perioden over (CTR, klikk, visninger, posisjon); ikke trekk effektkonklusjon før hele perioden er tilgjengelig. Google velger selv treffutdrag. Prosjektinstruksjoner og ADR gjennomgått i Drive 26.12; ingen endret myndighet eller overføring av data mellom markeder. #50 og #108 er separate utkast og urørt.

**Publisert og offentlig verifisert 26.12.2026.** [PR #111](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/111), kandidat `4f12b2e`, merge `e7d56ef` og Pages `4e87592`. [Byggvalidering](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51959980533) og [358 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51959980534) besto. Ti faktiske kandidatbilder ved 390 og 1440 px bekreftet produktnavn, pakning og synlig varepris.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51961000640) og [Pages-utrullingen](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51961385914) besto. Prishenting, prisarkivering og tilbakeskriving av dagsfeed ble hoppet over. Automatisk commit `01d4b94` oppdaterte bare `lastmod_state.json`. Offentlig HTML på de fem ordinære URL-ene bekreftet ny søkemetadata, samsvarende Open Graph og korrekte varepriser uten frakt. Øvrig HTML samsvarte med førmålingen etter normalisering av Cloudflares e-postbeskyttelse. Dette omfatter canonical, synlige priser, 16 strukturerte tilbud, affiliate-lenker og sporing. Katalogeksporten på 244 produkter endret bare genereringstid. Ingen avvik i produksjonskontrollen.

Lokal regresjon: 18 produkt-SEO-tester bestått. Før/etter-render for alle 176 linseproduktsider med identisk katalog og klokke ga nøyaktig fem HTML-endringer, avgrenset til title/description og speilfeltene. 171 øvrige sider var byteidentiske.

Første 28 hele dager for denne gruppen er 27.12.2026–23.01.2027. Sammenlign de fem eksakte adressene med 27.11–24.12.2026 når perioden er komplett i Search Console. Måleperioden 26.12.2026–22.01.2027 for tidligere piloter beholdes. Neste prioritet er [eiergodkjent metadata for forsiden](https://github.com/Hovedkvarter/Kontaktlinser-no/issues/106#issuecomment-8095003984), som en separat endring fra utkast #50.

## Forsidemetadata – publisert 26.12.2026

Eiergodkjent i [#106, kommentar 8095003984](https://github.com/Hovedkvarter/Kontaktlinser-no/issues/106#issuecomment-8095003984). [PR #112](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/112), kandidat `621bbbf`, merge `f01361d` og Pages `a29463b`. Den aktive forsiden bruker følgende metadata:

- Tittel: «Kontaktlinser – Sammenlign priser og finn billige linser»
- Beskrivelse: «Finn billige kontaktlinser fra norske nettbutikker. Uavhengig prissammenligning med daglig oppdaterte priser. Først lansert i 2009.»

Lokal før/etter-generering med identisk klokke og katalog isolerte endringen til tittel, metabeskrivelse og de tilsvarende Open Graph-feltene. Lokal byggvalidering, [CI-bygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51967434747) og [360 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51967434674) besto. Gjennomgått faktiske forsideskjermbilder ved 390 og 1440 px. #50 beholdt sin separate gren.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51968384601) og [Pages-utrullingen](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51968790040) besto. Prishenting, prisarkivering og tilbakeskriving av dagsfeeden ble hoppet over. Automatisk commit `c781acf` endret bare `lastmod_state.json`. Offentlig forside ga HTTP 200 med godkjent metadata, samsvarende Open Graph, uendret WebSite-navn, canonical og robots. Øvrig HTML, inkludert sporing og lenker, samsvarte med førmålingen etter normalisering av Cloudflares e-postbeskyttelse. Offentlig katalog på 244 produkter endret bare genereringstid. Ingen produksjonsavvik i kontrollen.

Direkte Search Console, eksakt forside-URL, nettsøk for alle enheter og land 27.11–24.12.2026: 3 027 visninger, 35 klikk, 1,2 % CTR og posisjon 13,5. «kontaktlinser» ga 312 visninger og 1 klikk. «billige linser på nett» ga 56 visninger og 3 klikk. Første 28 hele dager etter publisering er 27.12.2026–23.01.2027. Mål når perioden er komplett, med samme filtre. Googles faktiske tittellenke er ikke verifisert etter publiseringen. Følg opp visningen etter ny crawl og fortsett med neste dokumenterte norske tiltak for kommersielle produktsider. De eksisterende produktpilotenes måleperioder beholdes.

## Produktpilot, runde 4 – publisert 26.12.2026

Direkte Search Console, 27.11–24.12.2026, nettsøk, alle land og enheter. Etter å ha utelatt de 15 sidene i tidligere produktpiloter ble de fem neste produktsidene med null klikk valgt etter visninger. De fem ordinære adressene ga 200 med forventet H1, pakning og selvrefererende canonical. Lagret dagskatalog og offentlig Product/Offer viste følgende:

| Produkt | Visninger | Klikk | Posisjon | Laveste pris uten frakt | Ferske tilbud |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dailies Total1 90-pack | 82 | 0 | 16,5 | 871 kr | 5 |
| Dailies Total1 180-pack | 82 | 0 | 17,9 | 1 679 kr | 2 |
| Dailies Total1 Multifocal 90-pack | 80 | 0 | 13,3 | 1 266 kr | 5 |
| 1-Day Acuvue Moist Multifocal 30-pack | 75 | 0 | 17,5 | 295 kr | 5 |
| Acuvue Oasys Multifocal 6-pack | 73 | 0 | 16,9 | 423 kr | 4 |

Samlet 392 visninger, 0 klikk og 21 ferske lagerførte tilbud. Eksisterende metadatafunksjon beholdes, også teksten uten pris når ferske tilbud mangler. Ingen nye produkt- eller helsefakta. Lokal før/etter-generering med identisk katalog og klokke ga bare metadataendringer på fem av 176 linseproduktsider. 19 produkt-SEO-regresjoner besto, inkludert bevart skille mellom alternativ stavemåte og produktidentitet for Dailies Total1 Multifocal. Ettermålingen bruker samme GSC-filtre.

**Publisert og offentlig verifisert 26.12.2026.** [PR #113](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/113), kandidat `e424d5b`, merge `b8d8259` og Pages `ea08861`. [GitHub-bygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51974621581) og [370 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51974621671) besto. Ti faktiske skjermbilder ble kontrollert ved 390 og 1440 px med riktig identitet, pakning og varepris.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51975544396) og [Pages](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51976010872) besto. Prishenting, prisarkivering og tilbakeskriving av dagsfeeden ble hoppet over. Offentlig HTML på alle fem adresser bekreftet tittel og beskrivelse med pris uten frakt, samme Open Graph, canonical, 21 strukturerte tilbud, priser, sporing og affiliate-lenker. Øvrig HTML samsvarte etter normalisering av Cloudflares e-postbeskyttelse. Offentlig katalog på 244 produkter endret bare genereringstid. Ingen produksjonsavvik i kontrollen.

Ettermålingen for de fem sidene er 27.12.2026–23.01.2027. Sammenlign med førmålingen over når hele perioden er tilgjengelig. Tidligere perioder beholdes. Neste prioritering vurderer et separat, dokumentert teknisk eller prisrelatert avvik mens metadatapilotene samler data. Den faktiske Google-tittelen for forsiden er fortsatt uavklart.

## Brødsmuler på linseproduktsider uten ferske tilbud – publisert 26.12.2026

Offentlig HTML og lagret katalog viste samme avvik på sju sider: Biofinity Toric Multifocal 3, Biofinity Multifocal 3, Biofinity Toric 3, Biofinity XR Toric 6, Focus Dailies 180, Proclear Multifocal Toric 3 og Proclear Toric XR 3. Alle har korrekt produktidentitet, pakning, canonical og synlig brødsmule. Ingen har ferske lagerførte tilbud. Felles linsemal utelot både Product og BreadcrumbList i denne tilstanden. Dailies Total1 90 har kvalifiserte tilbud og brukes som priset kontrollside.

Kandidaten leverer BreadcrumbList fra den eksisterende navigasjonen uavhengig av pris. Product med tilbud bruker samme kvalifisering og innhold som før. Ingen nye produkt-, pris- eller helsefakta. 20 lokale produkt-SEO-regresjoner besto. Teknisk innholdskontroll, uten ny GSC-effektmåling. Målevinduene for metadata beholdes.

**Publisert og offentlig verifisert 26.12.2026.** [PR #114](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/114), kandidat `9f096e6`, merge `744c5a6`, Pages `6679b2f`. Lokalt ga før/etter på 176 linseproduktsider nøyaktig sju endringer. Den eneste differansen var en BreadcrumbList-blokk på hver av de sju. 20 produkt-SEO-tester og 15 øvrige schema-/SEO-tester besto. [Kandidatbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51981918015) og [382 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51981917993) besto. 14 kandidatbilder ved 390 og 1440 px ble gjennomgått. Fire sider viser fortsatt eksisterende merkemonogram i bildefeltet.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51982944895) og [Pages](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51983313361) besto. Prishenting, prisarkivering og tilbakeskriving av dagsfeeden ble hoppet over. Offentlig HTML bekreftet korrekt BreadcrumbList på alle sju adresser. Øvrig HTML, inkludert historiske priser, lenker og sporing, samsvarte med førmålingen etter normalisering av Cloudflares e-postbeskyttelse. Den prisede kontrollsiden samsvarte også for Product, fem tilbud og pris uten frakt. Den offentlige katalogen på 244 produkter endret bare genereringstid.

Dette er en teknisk rettelse. Førmålingen er sju av sju sider uten BreadcrumbList. Etter publisering har sju av sju sider gyldige brødsmuler som følger synlig navigasjon og canonical. Følg opp GSCs brødsmulerapport etter ny crawl dersom den viser avvik. Behold måleperiodene for metadata og velg neste norske tiltak ut fra dokumentert pris-, produkt- eller søkeavvik.

## Enhetspris for to dokumenterte pleiepakninger – publisert 26.12.2026

Gullstandard-rapporten etter #98 dokumenterte at enkelte pakninger fortsatt mangler enhetspris. To offentlige sider har verifisert pakningsmengde og ferske tilbud, men ingen enhetspris. Drop-it Øyedråper har 20 × 5 ml (100 ml totalt), [nordisk bruksanvisning](https://imagecache.nomeco.dk/mud/221458#page=1), og to kvalifiserte tilbud med 52 kr som laveste varepris. Blephagel har 30 g, [Théa Nordic](https://thea-nordic.no/product/blephagel/), og ett kvalifisert tilbud på 159 kr. Begge ordinære sider ga HTTP 200 med selvrefererende canonical og Product-data som samsvarte med pakning og varepris. Hylo Night er uendret kontroll for eksisterende enhetspris i gram.

Gjenbruker eksisterende beregning uten frakt for de to verifiserte produkt-ID-ene. Resultatet skal være 52 kr per 100 ml og 530 kr per 100 g ved kontrollprisene. Vises i prisfeltet og eksisterende prissvar. Tomme eller utgåtte tilbud gir ingen enhetspris. For blandede pakninger og andre produkter med manglende mengde beholdes dagens visning. Ingen endring av produktfakta, tilbud eller dagskatalog.

21 produkt-SEO-tester besto lokalt. Målegrunnlaget er to av to sider uten enhetspris før endringen. GSC-effektperiodene for metadatapilotene beholdes.

**Publisert og offentlig verifisert 26.12.2026.** [PR #115](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/115), kandidat `1f8317c`, merge `e7dfa86`, Pages `2a97309`. Kontroll av alle 68 pleie- og tilbehørssider med samme katalog og klokke ga endring på bare to sider. Forskjellen var enhetspris og samme forklaring i det synlige prissvaret og eksisterende FAQ-merking. [Kandidatbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51989210825) og [382 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51989210805) besto. Fire sidebilder og fire utsnitt med enhetspris ved 390 og 1440 px er gjennomgått.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51990268703) og [Pages](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51990799093) besto. Prishenting, prisarkivering og tilbakeskriving av dagsfeeden ble hoppet over. Offentlig HTML viser [Drop-it 52 kr per 100 ml](https://kontaktlinser.no/oyedraper/drop-it/drop-it-oyedraper-20-x-5-ml/) og [Blephagel 530 kr per 100 g](https://kontaktlinser.no/tilbehor/blephagel/blephagel-30-g/), begge uten frakt. Kjøpsprisene forble 52 kr per pakke og 159 kr per tube. Product/Offer, tre kvalifiserte tilbud, canonical, sporing og affiliate-lenker samsvarer med førmålingen. Hylo Night var uendret. Den offentlige katalogen på 244 produkter endret bare genereringstid. Ingen produksjonsavvik.

To av to utvalgte sider har nå enhetspris mot null av to før. Andre produkter som mangler sikkert dokumentert målegrunnlag, får fortsatt ingen ny enhetspris. Neste norske tiltak velges fra et dokumentert avvik. #108 avventer separat mandat og et verifisert lokalt prisgrunnlag. Måleperiodene for metadatapilotene beholdes.

## Produktnavn i strukturerte data – publisert 26.12.2026

Offentlig førmåling på Pages `2a97309`: Air Optix Night & Day Aqua 6-pack, Queen's Trilogy 2-pack og SWATI Lens Case & Tweezers hadde synlige navn som ikke samsvarte med Product.name. JSON-LD inneholdt bokstavelige HTML-entiteter for ampersand eller apostrof. Laveste varepris uten frakt var henholdsvis 639, 223 og 71 kr, fordelt på 6, 2 og 2 kvalifiserte tilbud. Ingen nye produkt- eller helsefakta er lagt til.

[PR #116](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/116), kandidat `656c7c6`, merge `601b463` og Pages `05f38f3`. De to malene bruker JSON-serialisering i Product.name. Før/etter på 244 produktsider ga bare tre endringer, alle i navnefeltet. 22 lokale produkt-SEO-tester, [kandidatbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51996577248) og [384 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/51996577203) besto. Seks faktiske skjermbilder ved 390 og 1440 px ble gjennomgått. De tidligere nettverksfeilene hindret ikke sluttkontrollen.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52010427721) og [Pages](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52010830082) besto. Offentlig HTML bekreftet at Product.name samsvarer med synlig H1 på alle tre URL-er. Resten av HTML samsvarte etter normalisering av Cloudflares e-postbeskyttelse. Det omfatter canonical, pris uten frakt, ti strukturerte tilbud, affiliate og sporing. Dagsjobben for priser ble hoppet over. Den offentlige katalogen på 244 produkter endret bare genereringstid. Produksjonskontrollen fant ingen nye avvik.

Teknisk målegrunnlag: tre av tre navn avvek før rettelsen og samsvarer etter. De eksisterende Search Console-måleperiodene beholdes. Neste norske tiltak velges ved et nytt dokumentert avvik. #108 avventer eget publiseringsmandat og verifisert prisgrunnlag i de aktuelle markedene.

## Kommersiell landingsside – produksjonskontroll 26.12.2026

[Billige linser på nett](https://kontaktlinser.no/billige-linser-pa-nett/) ble kontrollert mot produksjon fra Pages `05f38f3`. Alle 12 produktkort samsvarer med navn, rekkefølge og nettadresser i sidens ItemList. Produktsidene ga HTTP 200 med selvrefererende canonical. Laveste pris uten frakt og antall butikker samsvarte på alle 12 kort med produktsidenes Offer-data og 80 lagerførte tilbud kontrollert de siste 24 timene i den offentlige katalogen. Alle 13 adresser var med i sitemap, med 508 unike adresser fordelt på sju delkart. Landingssiden og produktsidene var åpne for indeksering.

Tidligere direkte Search Console-måling for landingssiden 26.11–23.12.2026 ga 770 visninger, 5 klikk og snittposisjon 27,8. Denne runden fant ingen produksjonsavvik på de kontrollerte punktene. Dokumentasjonsendringen krever ingen publisering, og de avtalte måleperiodene for pilotene beholdes. Neste tiltak velges ut fra et nytt verifisert avvik eller et dokumentert søkepotensial.

## Googles validering av produktutdrag – bestått 27.12.2026

[Search Console](https://search.google.com/search-console/r/product/drilldown?resource_id=https%3A%2F%2Fkontaktlinser.no%2F&item_key=CiMIKRoGb2ZmZXJzGgZyZXZpZXcaD2FnZ3JlZ2F0ZVJhdGluZxADGBA) viste 64 gyldige produktutdrag og to ugyldige i rapporten oppdatert 25.12. Begge eksemplene var gjennomsøkt 24.12, før [PR #104](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/104) ble publisert. På Pages `05f38f3` svarte begge adresser med HTTP 200 og selvrefererende canonical. [Opti-Free Express 120 ml](https://kontaktlinser.no/linsevaeske/opti-free/opti-free-express-120-ml/) har ingen Product-merking uten et kvalifisert tilbud. [iWear Oxygen XR-serien](https://kontaktlinser.no/serie/iwear-oxygen-xr/) merker den toriske varianten uten kvalifisert tilbud som WebPage. Varianten med to tilbud beholder Product med AggregateOffer.

Search Console viste **«Validering Bestått» 27.12.2026** og **0 berørte elementer** for feilen «offers», «review» eller «aggregateRating» må angis. Detaljvisningen fører begge opprinnelige eksemplene under «Annet» med siste gjennomsøking 24.12. Ingen gjenstående, ventende eller mislykkede eksempler vises. Dette bekrefter at valideringen av feilen er bestått. Detaljene dokumenterer ingen ny gjennomsøkingsdato for de to adressene.

Offentlig kontroll 27.12 på siste verifiserte Pages `2a8d8e9` ga HTTP 200 og selvrefererende canonical på begge adresser. Opti-Free 120 ml har ingen Product-merking. iWear-serien beholder den toriske varianten som WebPage og den andre varianten som Product med to tilbud fra 676 kr. Kontrollene på den tilsvarende [private label-siden](https://kontaktlinser.no/private-label/iwear-oxygen-xr/) og [Opti-Free Express 355 ml](https://kontaktlinser.no/linsevaeske/opti-free/opti-free-express-355-ml/) bekreftet henholdsvis to og fire tilbud, og ingen ratings eller anmeldelser i Product-schema. Dette var en kontroll av den publiserte rettelsen i #104. Ingen ny kodeendring, publisering eller valideringsforespørsel var nødvendig. Neste kommersielle tiltak velges fra nye dokumenterte Search Console-data eller et verifisert avvik. Måleperiodene beholdes.

## Forsidemetadata – ny gjennomsøking bekreftet 27.12.2026

[Googles URL-inspeksjon for forsiden](https://search.google.com/search-console/inspect?resource_id=https%3A%2F%2Fkontaktlinser.no%2F&id=MQNhaNDtBadv-4t_oGfFXw) bekreftet at mobil-Googlebot hentet forsiden 26.12 kl. 20.12. Googles lagrede HTML inneholder den godkjente tittelen, metabeskrivelsen og den samsvarende OG-tittelen fra #112. Google valgte `https://kontaktlinser.no/` som canonical. URL-inspeksjonen viser `/index.html` som ikke indeksert. Begge offentlige adresser svarer 200 med canonical til roten. Bare roten står i sitemap. Kontrollen gir ingen grunn til å endre adresser eller be om ny indeksering.

Googles faktiske tittellenke i søkeresultatene er fremdeles ubekreftet. Forsidemålingen 27.12.2026–23.01.2027 og de avtalte produktperiodene beholdes. Ingen nettstedspublisering var nødvendig.

## Bekreftet frakt i totalprissammenligningen – publisert 27.12.2026

Offentlig [Hylo Night 5 g](https://kontaktlinser.no/oyedraper/hylo/hylo-night-5-g/) viste 127 kr som laveste totalpris når frakt ble slått på, selv om Apotekhjem oppga at frakten beregnes i kassen. For én tube var 185 kr hos Lenson laveste beregnbare totalpris. I det lagrede prisgrunnlaget kunne samme feil gi ukjent frakt førsteplass ved én pakning på 33 sider med antallsvelger.

[PR #117](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/117), kandidat `3b374d9`, merge `48b9ca2`, Pages `43d10d0`. Kalkulatoren og pakningseksemplene bruker bekreftet frakt ved totalpris. Tilbud med ukjent frakt vises med varepris og fraktbeskjed. Uten beregnbar totalpris viser kalkulatoren det uttrykkelig. Kontrollerte tilbud og ordinær visning uten frakt beholdes. Før/etter-bygget sammenlignet 510 HTML-filer fra samme katalog og klokke. 298 inneholdt den delte kalkulatoren og hadde endringer avgrenset til kalkulatoren, dens inndata eller pakningseksemplene. Den offentlige katalogeksporten var byteidentisk.

63 lokale regresjonstester samt [kandidatbygg](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52037990074) og [384 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52037990068) besto. Skjermbilder for Hylo Night ved 390 og 1440 px ble gjennomgått fra Actions. Begge bredder besto også bekreftet frakt for Dailies AquaComfort Plus 30 og iWear Oxygen, mengdebytte, og en lokal test der alle tilbud har ukjent frakt.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52038890448) og [Pages](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52039232554) besto. Prishenting, arkivering av butikkobservasjoner og tilbakeskriving av dagsfeed ble hoppet over. Ordinær byggjobb oppdaterte prishistorikk og sitemap-datoer i `74ea90c`. Den offentlige katalogen med 244 produkter endret bare genereringstid. På offentlig Hylo Night ble canonical, Product/Offer, fire tilbud, affiliate-lenker og sporing bekreftet. Ved begge bredder viste fraktbryteren 185 kr som laveste beregnbare totalpris, mens 127 kr fortsatt var laveste varepris uten frakt. De avtalte Search Console-måleperiodene beholdes.

**Første ordinære prisoppdatering etter #117, 27.12.2026.** [Dagsjobben](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52041093128) og [Pages-publiseringen](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52042235317) besto, med Pages `8255fb7` og hovedgren `0bbbe44`. Offentlig katalog, generert kl. 03.05, hadde de samme 244 produkt-ID-ene og 783 lagerførte tilbudene. Alle 783 tidspunkt for priskontroll var oppdatert. Varepris, fraktverdi, lagerstatus og tilbudsadresse samsvarte med før jobben. Seks nettleserkontroller av gjeldende offentlig HTML besto ved 390 og 1440 px for Hylo Night, Dailies AquaComfort Plus 30 og iWear Oxygen. Fraktbryteren, mengdebytte, canonical og tilbudslenker fungerte. Hylo Night beholdt 127 kr som varepris og 185 kr som laveste beregnbare totalpris for én tube. Ingen ytterligere utrulling var nødvendig.

## Fraktbryter ved ett tilbud – publisert 27.12.2026

Dagens prisgrunnlag hadde 24 produkter med ett lagerført tilbud. På de aktuelle sidene viste vi fraktbryteren uten skriptet som behandlet klikket. [Proclear Toric 3-pack](https://kontaktlinser.no/kontaktlinser/proclear/proclear-toric-3-pack/) og [Bevita Eye Pro Forte 10 ml](https://kontaktlinser.no/oyedraper/bevita/bevita-eye-pro-forte-10-ml/) bekreftet avviket i offentlig nettlesertest. [PR #118](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/118) legger inn eksisterende fraktberegning også for ett tilbud. Utgangstilstanden er fortsatt varepris uten frakt og én pakning. Vinnerlenken beholder eksisterende sporing.

Kandidat `ba5724a`, merge `23522f2`, Pages `7c0ba57`. Før/etter med samme klokke og katalog viste endring avgrenset til kalkulatorskriptet på 27 av 510 sider, inkludert tre private label-adresser. Katalogfilene var identiske. 63 lokale regresjonstester, [kandidatbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52050194650) og [386 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52050194519) besto. Mobil- og desktopbildene ved 390 og 1440 px av Proclear og Bevita er gjennomgått fra Actions. Lokale nettleserbilder kontrollerte også de tilsvarende private label-tilstandene.

[Produksjonsjobb](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52051111581) og [Pages](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52051549748) besto. Prishenting, butikkarkiv og tilbakeskriving av dagsfeed ble hoppet over. Katalogen på 244 produkter endret bare genereringstid. Åtte nettleserkontroller av gjeldende offentlig HTML besto. Proclear og iWear Hydro Astigmatism skifter fra 241 kr til 300 kr med frakt. iWear Slim Multifocal beholder 405 kr med bekreftet fri frakt. Bevita viser 141 kr i varepris og opplyser at totalprisen er utilgjengelig. Canonical, schema, tilbud, affiliate og sporing på de viste sidene er bekreftet. Search Console-måleperiodene beholdes.

## Produktpilot, runde 5 – publisert 27.12.2026

[Direkte Search Console](https://search.google.com/search-console/performance/search-analytics?resource_id=https%3A%2F%2Fkontaktlinser.no%2F&num_of_days=28&breakdown=page&metrics=CLICKS%2CIMPRESSIONS%2CPOSITION), nettsøk 28.11–25.12.2026, alle land og enheter. [Acuvue Oasys MAX 1-Day Multifocal for Astigmatism 30-pack](https://kontaktlinser.no/kontaktlinser/acuvue/acuvue-oasys-max-1-day-multifocal-for-astigmatism-30-pack/) hadde 63 visninger, 0 klikk og posisjon 16,5. Det offentlige prisgrunnlaget var seks ferske lagerførte tilbud og 439 kr som laveste varepris. [Biotrue ONEday for Presbyopia 90-pack](https://kontaktlinser.no/kontaktlinser/biotrue/biotrue-oneday-for-presbyopia-90-pack/) hadde 68 visninger, 0 klikk og posisjon 15,9. Den ble tatt ut da [første visuelle kontroll](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52056265547) stoppet på det eksisterende eksterne bildet. Neste steg for Biotrue er å verifisere en dokumentert bildekilde for den eksakte 90-pakningen som fungerer i visuell QA.

[PR #119](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/119), kandidat `5869a2c`, merge `e8d0e19` og Pages `1367bcc`. Den etablerte metadatafunksjonen presiserer varepris uten frakt, med fallback uten beløp ved manglende ferske tilbud. Før/etter-regresjon på 176 linseproduktsider ga endring avgrenset til metabeskrivelse og Open Graph-beskrivelse på én side. 23 lokale produkt-SEO-tester besto. [Bygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52056580782) og [388 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52056580750) besto. Faktiske kandidatbilder ved 390 og 1440 px ble gjennomgått.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52057501154) og [Pages](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52057965479) besto. Prishenting, butikkarkiv og tilbakeskriving av dagsfeed ble hoppet over. På offentlig Acuvue-side samsvarte ny beskrivelse med Open Graph. Øvrig HTML, inkludert title, canonical, seks tilbud i schema, synlige varepriser, affiliate-lenker og sporing, samsvarte med førkontrollen etter normalisering av Cloudflares e-postbeskyttelse. Biotrue-siden var uendret. Offentlig katalog på 244 produkter endret bare genereringstid.

Mål 28 hele dager, 28.12.2026–24.01.2027, når perioden er komplett i Search Console. Bruk den eksakte Acuvue-adressen og samme filtre som førmålingen. Tidligere pilotvinduer beholdes.

## Bildefeil på Biotrue ONEday for Presbyopia 90-pack – rettet 27.12.2026

[Pakningsbildet i Interoptik-feeden](https://www.interoptik.no/globalassets/from-pim/biotrue-oneday-presbyopia/40000573_20.jpg) svarte 404. [PR #120](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/120) utelater den eksakte bildeadressen i visningen. Et annet godkjent bilde i feeden kan fortsatt brukes. Den offentlige [produktsiden](https://kontaktlinser.no/kontaktlinser/biotrue/biotrue-oneday-for-presbyopia-90-pack/) viser nå «BI», bruker nettstedets bilde i Open Graph og utelater den døde lenken fra Product-schema. Før/etter-kontroll av 510 HTML-sider fant kun bilderelaterte endringer på seks sider og i søkeindeksen. Katalogfilene var identiske i lokal byggsammenligning.

Kandidat `2d71d60`, merge `1853476`, Pages `2efd499`. 33 lokale bilde- og produkt-SEO-tester, [kandidatbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52062302768) og [390 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52062302758) besto. Kandidatbilder fra Actions ble gjennomgått ved 390 og 1440 px. [Produksjonsjobben](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52063181698) og [Pages-publiseringen](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52063489427) besto. Prishenting, butikkarkiv og tilbakeskriving av dagsfeed ble hoppet over. Byggjobben oppdaterte kun `lastmod_state.json` i `6611bfe`.

Offentlig HTML og nettleserkontroll ved begge bredder bekreftet bildealternativet, samme canonical, tre lagerførte tilbud og 765 kr som laveste varepris uten frakt. Tilbud, affiliate-lenker og sporing samsvarte med førkontrollen. Katalogen med 244 produkter endret bare genereringstid. Det døde bildet var også borte fra de fire relevante produktlistene, forsidens søkedata og søkeindeksen.

Search Console-utgangspunkt for Biotrue er 68 visninger, 0 klikk og posisjon 15,9 for 28.11–25.12.2026. SEO-metatitler og beskrivelser ble ikke endret, så eksisterende 28-dagers målevinduer beholdes. For en egen Biotrue-metadataendring gjenstår et fungerende bilde med dokumentert bruksrett for 90-pakningen og ny visuell kontroll.

## Produktpilot, runde 6 – publisert 27.12.2026

[Focus Dailies All Day Comfort 90-pack](https://kontaktlinser.no/kontaktlinser/dailies/focus-dailies-90-pack/) hadde 96 visninger, 1 klikk, 1,0 % CTR og posisjon 14,7 i [direkte Search Console](https://search.google.com/search-console/performance/search-analytics?resource_id=https%3A%2F%2Fkontaktlinser.no%2F&num_of_days=28&breakdown=page&metrics=CLICKS%2CIMPRESSIONS%2CPOSITION), nettsøk 28.11–25.12.2026, alle land og enheter. [Alcons historiske produktkatalog](https://www.alcon-mail.fr/CATALOGUE_PRIX_2020_Opticiens_exe_PaP.pdf#page=7) dokumenterer modellen og 90-pakningen. Tilgjengelighet er kontrollert i dagens priskatalog. Fem lagerførte tilbud er kontrollert siste døgn, med 639 kr hos Lenson som laveste varepris ved publisering.

[PR #121](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/121), kandidat `d21e7cd`, merge `d7d8beb`, Pages `5bca69e`. Eksisterende metadatafunksjon presiserer «uten frakt» og gir en beskrivelse uten beløp ved manglende ferske tilbud. Før/etter av 510 HTML-filer og identisk katalog ga endring kun i sidens metabeskrivelse og Open Graph-beskrivelse. 24 produkt-SEO-tester og 10 bildetester besto lokalt. [Kandidatbygg](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52068579066) og [390 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52068578939) besto. Skjermbildene ved 390 og 1440 px ble gjennomgått.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52069522627) og [Pages](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52069889920) besto. Prishenting, butikkarkiv og tilbakeskriving av dagsfeed ble hoppet over. Byggets eneste tilbakeskriving var `lastmod_state.json` i `22ebe33`. Offentlig HTML bekreftet de to beskrivelsene, samme tittel, canonical, synlige priser, alle fem tilbud i schema, affiliate-lenker og sporing. Gjeldende HTML ble kontrollert i nettleser ved begge bredder. Offentlig katalog på 244 produkter endret bare genereringstid.

Mål de første hele 28 dagene, 28.12.2026–24.01.2027, mot samme førperiode og filtre når Search Console har hele perioden. Tidligere pilotvinduer beholdes. Biofinity Toric Multifocal 3-pack har 113 visninger og 2 klikk i samme førperiode, men mangler kvalifiserte tilbud i offentlig HTML. Den står utenfor prisledet metadata inntil tilbudsgrunnlaget er avklart.

## Forsidetittelen observert i Google 27.12.2026

I et direkte [Google-søk etter «kontaktlinser.no»](https://www.google.com/search?q=kontaktlinser.no&hl=nb&gl=no&pws=0) viste treffet for `https://kontaktlinser.no/` tittelen «Kontaktlinser – Sammenlign priser og finn billige linser» fra [PR #112](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/112). Google viste et utdrag fra forsiden om at nettstedet er en uavhengig prissammenligningstjeneste. Observasjonen gjelder denne forespørselen og verifiserer ikke visningen for generiske søk. Måleperioden 27.12.2026–23.01.2027 for forsiden og tidligere pilotperioder beholdes. Kontroll av søkeresultatet krevde ingen ny publisering.

## Produktpilot, runde 7 – publisert 27.12.2026

[Direkte Search Console](https://search.google.com/search-console/performance/search-analytics?resource_id=https%3A%2F%2Fkontaktlinser.no%2F&num_of_days=28&breakdown=page&metrics=CLICKS%2CIMPRESSIONS%2CPOSITION), nettsøk 28.11–25.12.2026, alle land og enheter. Tre kanoniske produktsider med totalt 220 visninger og 7 klikk.

| Pakning | Visninger | Klikk | Posisjon | Laveste varepris ved publisering |
| --- | ---: | ---: | ---: | ---: |
| [everclear ULTIMATE1 90-pack](https://kontaktlinser.no/kontaktlinser/everclear/everclear-ultimate1-90-pack/) | 74 | 3 | 6,5 | 559 kr |
| [everclear ULTIMATE1 for Astigmatism 30-pack](https://kontaktlinser.no/kontaktlinser/everclear/everclear-ultimate1-astigmatism-30-pack/) | 74 | 2 | 6,7 | 299 kr |
| [everclear ULTIMATE30 for Astigmatism 3-pack](https://kontaktlinser.no/kontaktlinser/everclear/everclear-ultimate30-astigmatism-3-pack/) | 72 | 2 | 6,0 | 175 kr |

Eksakte modeller og pakninger er avstemt mot katalogen, [norsk pakningsoversikt](https://www.lensway.no/oppgrader-til-everclear) og den eksisterende [merkevarekilden for trepakningen](https://everclear.se/products/everclear-ultimate30-toric). Alle tre hadde to ferske, lagerførte tilbud. Den eksisterende metadatafunksjonen presiserer pris uten frakt og har fallback uten beløp. Før/etter av 510 HTML-sider og identisk katalog ga kun endrede metabeskrivelser og samsvarende Open Graph-beskrivelser på de tre sidene, samt kortere tittel og samsvarende Open Graph-tittel på 90-pakningen.

[PR #122](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/122), kandidat `6996c81`, merge `7b1e95a`, Pages `79b1f50`. 25 lokale produkt-SEO-tester, 10 bildetester, [kandidatbygg](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52074664134) og [390 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52074664191) besto. Seks faktiske kandidatbilder ved 390 og 1440 px ble gjennomgått.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52075586261) og [Pages](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52075964195) besto. Prishenting, butikkarkiv og tilbakeskriving av dagsfeed ble hoppet over. Byggjobben skrev kun `lastmod_state.json` i `0bf2a6d`. Offentlig HTML og kontroll i nettleser ved begge bredder bekreftet nye metadata og identiske canonical-adresser, synlige varepriser, seks strukturerte tilbud, affiliate-lenker og sporing. Katalogens 244 produkter endret bare genereringstid.

Mål de første hele 28 dagene 28.12.2026–24.01.2027 mot førperioden med samme filtre når hele perioden er tilgjengelig. Neste kandidat for avstemming er ACUVUE OASYS MAX 1-Day Multifocal 90-pack med 84 visninger og ett klikk i førperioden. Avstem lokal pakningsidentitet før eventuell utrulling. Tidligere målevinduer beholdes.

## Produktpilot, runde 8 – publisert 27.12.2026

[Acuvue Oasys MAX 1-Day Multifocal 90-pack](https://kontaktlinser.no/kontaktlinser/acuvue/acuvue-oasys-max-1-day-multifocal-90-pack/) hadde 84 visninger, 1 klikk, 1,2 % CTR og posisjon 13,7 i [direkte Search Console](https://search.google.com/search-console/performance/search-analytics?resource_id=https%3A%2F%2Fkontaktlinser.no%2F&num_of_days=28&breakdown=page&metrics=CLICKS%2CIMPRESSIONS%2CPOSITION), nettsøk 28.11–25.12.2026, alle land og enheter. [ACUVUE Norge](https://www.acuvue.com/nb-no/products/acuvue-oasys-max-1-day-multifocal/) omtaler pakningen med 90 linser for aktuelle parametere. [Norsk produktside for den eksakte pakningen](https://www.synsam.no/acuvue-oasys-max-1-day-multifocal-90-stk-pk), katalog og eksisterende pakningsbilde samsvarer. Offentlig side hadde fire ferske lagerførte tilbud. Laveste kvalifiserte varepris var 1 279 kr hos Lenson. Butikkvalg og tilbudsregler ble ikke endret.

[PR #123](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/123), kandidat `27e1caa`, merge `1210b50`, Pages `c2de89a`. Eksisterende metadatafunksjon presiserer «uten frakt» og bruker tekst uten beløp ved manglende ferske tilbud. Før/etter av 510 HTML-filer viste endring kun i metabeskrivelsen og Open Graph-beskrivelsen for denne siden. Den lokale katalogeksporten var byteidentisk. 26 produkt-SEO-tester, 10 bildetester, [kandidatbygg](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52080827341) og [392 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52080827299) besto. Faktiske kandidatbilder ved 390 og 1440 px ble gjennomgått.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52081819696) og [Pages](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52082193568) besto. Prishenting, butikkarkiv og tilbakeskriving av dagsfeed ble hoppet over. Byggjobben skrev kun `lastmod_state.json` i `31c46c4`. Offentlig HTML og kontroll i nettleser ved begge bredder bekreftet nye beskrivelser, samme tittel, H1, canonical, priser, fire strukturerte tilbud, affiliate-lenker og sporing. Offentlig katalog for 244 produkter endret bare genereringstid.

Mål den eksakte adressen i første fulle periode 28.12.2026–24.01.2027 mot førperioden med samme filtre. Tidligere målevinduer beholdes. Neste kandidat for avstemming er everclear ADM 90-pack, med 41 visninger og 2 klikk i samme førperiode. Avstem eksakt pakning, ferske tilbud og offentlig metadata før eventuell endring.

## Produktpilot, runde 9 – publisert 27.12.2026

[everclear ADM 90-pack](https://kontaktlinser.no/kontaktlinser/everclear/everclear-adm-90-pack/) hadde 41 visninger, 2 klikk, 4,9 % CTR og posisjon 7,0 i [direkte Search Console](https://search.google.com/search-console/performance/search-analytics?resource_id=https%3A%2F%2Fkontaktlinser.no%2F&num_of_days=28&breakdown=page&metrics=CLICKS%2CIMPRESSIONS%2CPOSITION), nettsøk 28.11–25.12.2026, alle land og enheter. [Merkevareeierens norske produktside](https://www.lensway.no/everclear-adm-lens-6562) viser 90-pakningen, som samsvarer med katalogen og pakningsbildet. Den dokumenterte kildeuenigheten om produsentnavn og vanninnhold er fortsatt åpen. Ingen produkt- eller helseopplysninger ble lagt til. To ferske lagerførte tilbud ved publisering, fra 375 kr uten frakt hos Lensway.

[PR #124](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/124), kandidat `d3a4253`, merge `5e520bc`, Pages `2a8d8e9`. Eksisterende metadatafunksjon gir kortere tittel og presiserer varepris uten frakt, med tekst uten beløp ved manglende ferske tilbud. Før/etter av 510 HTML-sider fant kun endret tittel og beskrivelse med Open Graph på den ene siden. Lokal katalogeksport var byteidentisk. 27 produkt-SEO-tester, 10 bildetester, [kandidatbygg](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52087438063) og [392 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52087438034) besto. Faktiske kandidatbilder ved 390 og 1440 px ble gjennomgått.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52088450533) og [Pages](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52088757050) besto. Prishenting, butikkarkiv og tilbakeskriving av dagsfeed ble hoppet over. Byggjobben skrev kun `lastmod_state.json` i `dcdabd9`. Offentlig HTML og nettleserkontroll ved begge bredder bekreftet nye metadata og identiske canonical, synlige priser, begge strukturerte tilbud, affiliate-lenker og sporing. Offentlig katalog på 244 produkter endret bare genereringstid.

Mål den eksakte adressen i første fulle periode 28.12.2026–24.01.2027 med samme filtre. Tidligere pilotvinduer beholdes. Neste prioritering avstemmes mot dokumentert søkepotensial og fersk katalog. Search Console-valideringen av produktutdrag fra #104 er bestått og dokumentert ovenfor.

## Kommersielle søk fordelt på landingssider – 27.12.2026

[Direkte Search Console](https://search.google.com/search-console/performance/search-analytics?resource_id=https%3A%2F%2Fkontaktlinser.no%2F&num_of_days=28&metrics=CLICKS%2CIMPRESSIONS%2CPOSITION), nettsøk 28.11–25.12.2026, alle land og enheter. Tallene beskriver hvilke sider som vises for de eksakte søkene. Uttrekket er datert referanse for prioritering og brukes ikke som effektevaluering.

| Eksakt søk | Visninger | Klikk | Posisjon | Utvalgte landingssider |
| --- | ---: | ---: | ---: | --- |
| kontaktlinser | 354 | 1 | 19,5 | Forsiden 313 visninger / 1 klikk, posisjon 17,2. «Billige linser på nett» 20 / 0, posisjon 58,6. |
| billige kontaktlinser | 132 | 0 | 18,6 | «Billige linser på nett» 47 / 0, posisjon 21,9. Prisguiden 45 / 0, posisjon 14,4. Månedslinser 35 / 0, posisjon 19,5. Forsiden 32 / 0, posisjon 24,6. |
| billige linser på nett | 103 | 3 | 21,3 | «Billige linser på nett» 52 / 0, posisjon 24,8. Forsiden 56 / 3, posisjon 24,3. Prisguiden 32 / 0, posisjon 21,1. Månedslinser 19 / 1, posisjon 17,3. |

Sidevisninger og klikk er rapportert med sidegruppering. Flere adresser kan vises i samme søk, og sideradene skal ikke summeres som nettstedets søketotal. Den kommersielle landingssiden hadde 739 visninger og 5 klikk på tvers av alle søk, posisjon 27,6. At flere adresser vises, dokumenterer ingen årsak til plassering eller CTR.

Produksjonskontroll mot Pages `2a8d8e9`: forside, landingsside, månedslinsekategori og prisguide svarte HTTP 200 med selvrefererende canonical og uten `noindex` i HTML. Forsiden, kategorien og guiden har allerede hver sin lenke til [den løpende prissammenligningen](https://kontaktlinser.no/billige-linser-pa-nett/). Den daterte [prisguiden](https://kontaktlinser.no/guide/hvilken-nettbutikk-har-billigst-kontaktlinser/) har en egen hensikt. [Feedkontrollen](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52095099187) var grønn ved oppstart. Denne runden endrer bare statusdokumentet.

Behold måleperioden 26.12.2026–22.01.2027 for internlenken #105 og 27.12.2026–23.01.2027 for forside #112 og månedslinser #109. Gjenta eksakte søkeord × sider med de samme filtrene når hele perioden er tilgjengelig. Hvis landingssiden fortsatt har synlighet uten klikk på de generiske prissøkene, vurder en avgrenset test av metabeskrivelsen som tydeligere skiller løpende varepriser uten frakt fra prisguidens daterte undersøkelse. Før det kan norske enkeltproduktsider utenfor disse målevinduene fortsatt prioriteres ut fra verifiserte tilbud og direkte søkedata.

## Produktpilot, runde 10 – publisert 27.12.2026

[Eyexpert Natural 30-pack](https://kontaktlinser.no/kontaktlinser/eyexpert/eyexpert-natural-30-pack/) hadde 54 visninger, 1 klikk, 1,9 % CTR og posisjon 5,0 i [direkte Search Console](https://search.google.com/search-console/performance/search-analytics?resource_id=https%3A%2F%2Fkontaktlinser.no%2F&num_of_days=28&breakdown=page&metrics=CLICKS%2CIMPRESSIONS%2CPOSITION), nettsøk 28.11–25.12.2026, alle land og enheter. [Interoptik](https://www.interoptik.no/kontaktlinser/eyexpert-natural-30-pack/CVEQEQNS030) bekrefter modell og 30-pakning. Katalog, pakningsbilde og offentlig canonical samsvarer. Siden hadde ett ferskt lagerført tilbud, 213 kr uten frakt hos Interoptik. Opplysninger om produsent og materiale er uendret.

[PR #125](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/125), kandidat `563d029`, merge `0ff2f49`, Pages `12bb6b2`. For denne siden bruker metadata «Pris og tilgjengelighet» ved null eller ett kvalifisert tilbud og tekst uten beløp når tilbud mangler. Med flere kvalifiserte tilbud brukes den eksisterende sammenligningsteksten. Før/etter av 510 HTML-filer fant kun endringer i tittel, beskrivelse og tilsvarende Open Graph-felt på denne siden. Lokal katalogeksport var byteidentisk. 28 produkt-SEO-tester, 10 bildetester, [kandidatbygg](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52107866445) og [392 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52107866452) besto. Faktiske kandidatbilder ved 390 og 1440 px ble gjennomgått.

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52108830915) og [Pages-publiseringen](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52109224550) besto. Prishenting, butikkarkiv og tilbakeskriving av dagsfeed ble hoppet over. Bygget skrev kun `lastmod_state.json` i `931ee98`. Offentlig HTML og nettleserkontroll ved begge bredder bekreftet nye metadata og samme canonical, pakningsbilde, priser, strukturerte tilbud, affiliate-lenker og sporing. Den offentlige katalogen på 244 produkter endret bare genereringstid.

Mål eksakt URL i den første hele perioden 28.12.2026–24.01.2027 mot førperioden med samme filtre. Tidligere målevinduer beholdes. Focus Dailies 30-pack ble utelatt fra denne runden fordi den andre indekserbare 30-pakningsadressen for samme produkt har identiske tilbud. Avstem identitet og eksisterende adresser før et eventuelt SEO-tiltak for paret.

## Focus Dailies 30 – avstemming av produkt og adresser, 27.12.2026

[Alcons historiske produktkatalog](https://www.alcon-mail.fr/CATALOGUE_PRIX_2020_Opticiens_exe_PaP.pdf#page=7) viser Focus Dailies All Day Comfort og 30-pakningen. `product_matching.json` registrerer de to norske oppføringene som bekreftede aliaser for samme fysiske pakning. Begge har de samme produktkildene og samme eksisterende pakningsbilde. Feedmatching og interne ID-er er separate etter tidligere beslutning. Samlingen av 90-pakningen i [#58](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/58) holdt 30-pakningen eksplisitt utenfor omfanget.

| Offentlig adresse | Visninger | Klikk | Posisjon | Google-valgt canonical |
| --- | ---: | ---: | ---: | --- |
| [Focus Dailies 30-pack](https://kontaktlinser.no/kontaktlinser/dailies/focus-dailies-30-pack/) | 34 | 1 | 14,5 | Egen adresse, gjennomsøkt 21.12.2026. |
| [Dailies All Day Comfort 30-pack](https://kontaktlinser.no/kontaktlinser/dailies/dailies-all-day-comfort-30-pack/) | 37 | 0 | 21,5 | Egen adresse, gjennomsøkt 18.12.2026. |

Tall fra [direkte Search Console](https://search.google.com/search-console/performance/search-analytics?resource_id=https%3A%2F%2Fkontaktlinser.no%2F&num_of_days=28&breakdown=page&metrics=CLICKS%2CIMPRESSIONS%2CPOSITION), nettsøk 28.11–25.12.2026, alle land og enheter. URL-inspeksjon 27.12 viser at begge er indeksert. Om de konkurrerer på de samme søkene er ikke etablert av sideaggregatene.

Produksjonskontroll på [Pages `12bb6b2`](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52109224550) ga HTTP 200, selvrefererende canonical og sitemap-oppføring for begge. Den offentlige katalogen og Product-schema samsvarer på fem ferske lagerførte tilbud hver, fra 239 kr uten frakt, med samme frakt og tilbudslenker. Kontrollen fant ingen oppdiktede ratings eller anmeldelser. Dette var en lesende kontroll. Ingen ny PR, kodepublisering, prisinnhenting eller forespørsel om indeksering var nødvendig.

Før en eventuell konsolidering må omfanget for 30-pakningen fastsettes særskilt, inkludert betydningen for den andre indekserte adressen. Focus-adressen er en kandidat til hovedside fordi den hadde bedre snittposisjon og følger løsningen for 90-pakningen. Volumet er for lavt til å konkludere fra klikk alene. Bevar begge fungerende adresser, eksisterende ID-er og feed inntil videre. Neste avgrensede produktpilot kan bruke en annen dokumentert, entydig URL. Tidligere målevinduer beholdes.

## Air Optix Night & Day Aqua 6-pack – metadata, 27.12.2026

[PR #126](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/126), kandidat `c7c1fb1`, merge `9636352`, Pages `8e2e1ca`. Den [kanoniske 6-pakningen](https://kontaktlinser.no/kontaktlinser/air-optix/air-optix-night-day-aqua-6-pack/) hadde 60 visninger, 0 klikk, CTR 0 % og gjennomsnittlig posisjon 25,2 i [direkte Search Console](https://search.google.com/search-console/performance/search-analytics?resource_id=https%3A%2F%2Fkontaktlinser.no%2F&num_of_days=28&breakdown=page&metrics=CLICKS%2CIMPRESSIONS%2CPOSITION) 28.11–25.12.2026, eksakt side, nettsøk, alle land og enheter. Identiteten samsvarer med [Alcons produktside](https://www.myalcon.com/professional/contact-lenses/monthly/air-optix-night-day-aqua/), katalogens 6-pakning, tilbuds-ID-er og eksisterende pakningsbilde fra affiliate-feed. Kontrollen fant seks ferske lagerførte tilbud 27.12, fra 639 kr uten frakt hos Lenson.

Kun sidetittel og beskrivelse med tilsvarende Open Graph-felt ble endret. Eksisterende prisfunksjon velger ferske lagerførte tilbud og bruker tekst uten beløp når ingen kvalifiserer. 29 SEO- og 10 bildetester besto lokalt. Før/etter-bygget ga én endret HTML-side av 510 og identisk katalog. [CI-bygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52122384491) og [392 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52122384476) besto for samme head. Kandidatbildene ved 390 og 1440 px ble gjennomgått fra [Actions-artefaktet](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52122384476/artifacts/17981846633).

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52123411890) og [Pages-publiseringen](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52123782901) besto. Prishenting, butikkarkiv og tilbakeskriving av dagsfeed ble hoppet over i begge bygg. Produksjonsjobben skrev bare `lastmod_state.json` i `76fdd75`. Offentlig HTML bekreftet nye metadata og identisk øvrig innhold, inkludert canonical, pakningsbilde, priser og strukturerte tilbud, affiliate og sporing. Offentlig katalog på 244 produkter endret bare genereringstid. Nettleserkontroll ved 390 og 1440 px besto.

Sammenlign klikk, visninger, CTR og posisjon for eksakt URL i den første hele etterperioden 28.12.2026–24.01.2027 med førperioden når begge periodene er tilgjengelige. Tidligere målevinduer beholdes. Dailies AquaComfort Plus Multifocal 30-pack hadde 50 visninger, 0 klikk og posisjon 14,9 med samme filtre. Vurder denne som en egen kandidat etter ny kontroll av identitet, canonical og tilbud.

## Dailies AquaComfort Plus Multifocal 30-pack – metadata, 27.12.2026

[PR #127](https://github.com/Hovedkvarter/Kontaktlinser-no/pull/127), kandidat `764b59d`, merge `2368e82` og Pages `a3d344e`. Den [kanoniske 30-pakningen](https://kontaktlinser.no/kontaktlinser/dailies/dailies-aquacomfort-plus-multifocal-30-pack/) hadde 50 visninger, 0 klikk, CTR 0 % og gjennomsnittlig posisjon 14,9 i [direkte Search Console](https://search.google.com/search-console/performance/search-analytics?resource_id=https%3A%2F%2Fkontaktlinser.no%2F&num_of_days=28&breakdown=page&metrics=CLICKS%2CIMPRESSIONS%2CPOSITION) 28.11–25.12.2026. Grunnlaget er eksakt URL, nettsøk, alle land og enheter. [Alcons produsentside](https://www.myalcon.com/professional/contact-lenses/daily/dailies-aquacomfort-plus-multifocal/) bekrefter den multifokale modellen og 30-pakningen. Katalogen viser fem ferske lagerførte tilbud 27.12, fra 357 kr uten frakt hos Brilleland.

Beskrivelsene i HTML og Open Graph bruker eksisterende prisfunksjon med trygg tekst uten beløp når ingen tilbud kvalifiserer. Eksisterende tittel samsvarte allerede med funksjonen. 30 SEO-tester og 10 bildetester besto lokalt. Før/etter-bygget viste én endret HTML-side av 510 og identisk katalog. [CI-bygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52129462975) og [392 nettleserkontroller](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52129463138) besto for samme head. Reelle kandidatbilder ved 390 og 1440 px ble gjennomgått fra [Actions-artefaktet](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52129463138/artifacts/17984361511).

[Produksjonsbygget](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52130586613) og [Pages-publiseringen](https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/52131016353) besto. Begge bygg hoppet over prishenting, butikkarkiv og tilbakeskriving av dagsfeed. Produksjonsjobben skrev bare `lastmod_state.json` i `d71fae4`. Offentlig HTML bekreftet de to beskrivelsene og at canonical, bilde, varepris, schema, affiliate og sporing var uendret. Nettleserkontroll ved 390 og 1440 px besto. Offentlig katalog på 244 produkter endret bare genereringstid.

Mål eksakt URL i perioden 28.12.2026–24.01.2027 mot førperioden med samme filtre når perioden er komplett og data er tilgjengelige. Tidligere målevinduer beholdes. Neste kandidat til avgrenset vurdering er Acuvue Oasys 1-Day for Astigmatism 30-pack (59 visninger, 0 klikk, posisjon 18,5 med samme filtre), forutsatt verifisert pakningsbilde, canonical og ferske kvalifiserte tilbud.
