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
