# Forsidebilder – 4. desember 2026

Status: IMPLEMENTERT på arbeidsgren, ikke publisert. Sammenlignbar Lighthouse-labmåling er nå gjennomført i GitHub Actions (se datert tillegg nedenfor). Publisering avventer eiers godkjenning.

Grunnlag: `166fcfe3147786da1eda431774b35190d6fe8cc8`, gjeldende katalog fra samme commit. Oppgaven gjelder bare Kontaktlinser.no. Eier ba om lettere kortbilder, utsatt lasting og undersøkelse av /4pvl/, med like mobilmålinger før/etter og godkjenning før publisering.

Tidligere erfaringer: PR #2 (dimensjoner, ingen generell CDN-omskriving), #38 (WebP må finnes), `docs/bildekontroll-2026-10-13.md` (bevar korrekt motiv), CLAUDE.md 10. september (Google tag gateway). Gjeldende Project Instructions og Architecture Decision Log ble lest gjennom Drive. Ingen Chillout-integrasjon eller bildehosting er innført.

## OBSERVERT: filer, ikke Lighthouse

Fem originale Interoptik-referanser finnes i forsidens merkekort. Originalene er 2 000–3 850 px brede. Alle hadde allerede native `loading=lazy`, som kan starte henting flere skjermhøyder før bildet vises.

| Bilde | Original, byte | 240 px, byte | 480 px, byte | 720 px, byte |
|---|---:|---:|---:|---:|
| Biofinity | 260 457 | 3 945 | 9 891 | 17 053 |
| Dailies | 119 146 | 4 625 | 11 319 | 20 012 |
| MiSight | 257 398 | 5 361 | 14 147 | 25 894 |
| Precision1 | 99 571 | 5 031 | 13 370 | 23 916 |
| TOTAL30 | 1 215 744 | 6 513 | 18 320 | 37 060 |
| Sum | 1 952 316 | 25 475 | 67 047 | 123 935 |

480 px gir 96,6 % mindre filinnhold for disse fem filene. Dette er HTTP-responsenes bildepayload, ikke hele sidens overføring, Lighthouse-score eller målt lastetidsgevinst. Brukerens 59 % er ikke uavhengig reprodusert.

Samtlige 15 varianter svarte med JPEG og forventede dimensjoner. `width` alene gir feil proporsjoner (Dailies-test: 480 × 1688). Begge dimensjoner brukes, beregnet fra verifisert original. `format=webp` ga fortsatt JPEG og brukes derfor ikke. Manifest med originale URL-er, dimensjoner, filstørrelser og SHA-256: `data/home_card_images.json`. Disse fem verifiserte referansene er en avgrensning, ingen generell URL-regel for Interoptik eller andre forhandlere.

## IMPLEMENTERT

- Forsidens fem kort bruker 240/480/720 px `srcset`, `sizes`, eksplisitte dimensjoner og asynkron dekoding fra samme kildedomene. Produktbilder på produktsider og i schema er uendret.
- Fra tredje kort er bildesubtreet inaktivt i `template` inntil fotoområdet er innenfor 300 px av synsfeltet. `noscript` beholder bildet uten JS; manglende IntersectionObserver laster bildene direkte. De to første kortene beholder native lazy loading uten denne ekstra sperren.
- Bildets plass er reservert av eksisterende CSS. Tekst, lenker og illustrasjoner finnes fortsatt uten bildeinnlasting. Ingen endring av rangering, priser, URL-er, fonter, affiliateflyt, CSS eller samtykkekode.

## /4pvl/

Kontrollert mot faktisk script-innhold og live DOM, ikke bare historikken:

- `/4pvl/` leverer Google Tag Manager-beholderen `GTM-5RZFVNQM`. Konfigurasjonen refererer GA4 `G-ELJYYBLS6H`, retailer/affiliate-variabler, utgående klikk og Cartbooster-preload.
- Den obfuskerte underadressen observert i live DOM leverer Google-taggen/GA4 for `G-ELJYYBLS6H`.
- Begge eksterne script-elementene var async i den observerte nettlesersesjonen. Historikken identifiserer Cloudflare Google tag gateway; gateway er ikke implementert i repoet.
- Repoets `__loadGTM` er samtykkestyrt. Det er ikke gjennomført en ny full samtykke-/nettverksaudit; den observerte live-sesjonen var ikke dokumentert tom. Ingen påstand om trafikk før samtykke.
- Lastetidspunktet er ikke endret. Å utsette gateway blindt kan påvirke måling, klikk og GTM-avhengigheter.

## Verifisert

- 34 tester i workflowens seks testmoduler består, inkludert to nye tester for varianter, proporsjoner, ukjente URL-er, produktbilder, template og noscript.
- `python test_seo_schema.py`: 15 kontroller består.
- Full generering og `validate_build.py`: OK, 227/233 produkter har priser. Seks mangler tilbud; dataene er ikke endret av denne oppgaven. Bygggenererte endringer i prishistorikk og lastmod ble tilbakeført og er ikke med i endringen.
- Sammenligning av generert før/etter-HTML: alle 195 lenker med tekst, canonical, to JSON-LD-blokker, to søkedata-blokker og begge stilblokker er identiske.
- Nettleserforhåndsvisning ved 390 × 844 CSS-piksler (iframe, ikke mobil CPU/nettverk-emulering): alle 33 kort har identiske bredder/høyder. Alle fem Interoptik-bilder ble sett lastet etter rulling; denne nettleseren valgte 240 px. Bilder utenfor området forble i template. Biofinity-søk ga 13 treff.
- Desktopvisning kontrollert; de synlige Interoptik-bildene valgte 480 px. Samme design og proporsjoner.

## Historikk: lokal måleblokkering, løst gjennom GitHub Actions

Lighthouse 13.7.0 ble tilgjengelig, men lokal `/usr/bin/chromium` peker på en manglende `/usr/lib/chromium/chromium`. Kjøringen stoppet før audit med «waiting for dynamic debugging port». Playwrights vanlige Chromium-installasjon feilet med 403/400 fra nedlastingsrutene. Den tilgjengelige cloud-nettleseren tilbyr ikke Lighthouse, profilering eller tømming av cache gjennom sitt dokumenterte grensesnitt. Ingen gyldig Lighthouse-før/etter-rapport finnes fra denne økten.

Neste steg, ansvar nettstedutvikler: kjør begge versjoner på samme forside/origin i et fungerende Lighthouse-miljø med identisk katalog, Chrome-/Lighthouse-versjon, mobilprofil, nettverks-/CPU-throttling og samtykketilstand. Tøm cache og lagring før hver kjøring; kjør minst tre målinger per versjon og rapporter median og spredning for ytelsesscore, LCP, FCP, TBT, CLS, total overføring og bilder. Bevar samme gateway/trackere i begge versjoner; lokal preview uten Cloudflare er ikke lik live-forhold. Dokumenter den eksakte profilen og legg ved rå JSON/HTML. Hvis originalrapportens profil er ukjent, oppgi hvilken standardprofil begge nye målinger bruker. Vis resultatet til Kai før publiseringsgodkjenning.

Lærdom: verifiser dimensjoner og faktiske bytes før CDN-omskriving; native lazy loading er ikke en garanti mot tidlig nedlasting. Metoden kan gjenbrukes, men kildeadresser, rettigheter og transformasjonsregler må undersøkes per Property. Den nye manifestavgrensningen og testene hindrer blind generalisering. Åpent: faktisk ytelsesgevinst, ekstremt rask rulling og sammenlignbar Lighthouse-måling.


## OBSERVERT: Lighthouse før/etter, 4. desember 2026 kl. 12:40 norsk tid

Den lokale blokkeringen ovenfor er løst med en isolert, lesende GitHub Actions-jobb. Ingen endring på aktivt nettsted. PR #55, målt kode `350c264d81961b240fbb1e01340bbef3f96c7635`, kjøring https://github.com/Hovedkvarter/Kontaktlinser-no/actions/runs/47327140267 . Rå sammendrag med alle kjøringer, profil, skript, bilder og feilkontroll ligger i `lighthouse-summary.json`. Full HTML/JSON for alle seks kjøringer ligger i workflow-artefakten `homepage-lighthouse-before-after` (14 dagers retensjon) og i levert rapportpakke.

**Metode og begrensning:** Begge varianter navigerer til nøyaktig `https://kontaktlinser.no/`. Forsidens faktiske HTML hentes én gang og fryses. Før-versjonen bruker uendret HTML; etter-versjonen endrer bare bildekortene med de samme renderer-funksjonene som implementeringen. HTML-responsen erstattes kun i testnettleseren. Stiler, innhold, priser, katalog, Cloudflare-injeksjon og andre skript beholdes. Alle underressurser hentes fra sine virkelige URL-er. Dette er en kontrollert forhåndstest: dokumentets nettverkslatens/komprimering gjenskapes ikke, så absolutte lastetider og totalbyte er ikke en garanti for produksjon. Lik overstyring i begge varianter isolerer bildeendringen. Kort-markup fra testtransformasjonen ble kontrollert identisk med byggets etter-versjon; scriptet kjøres umiddelbart etter kortene.

**Profil:** Lighthouse 13.7.0, Chrome 158.0.8127.88, mobil 412 × 823 CSS px, DPR 1,75; simulert slow 4G (150 ms RTT, 1638,4 Kbit/s), 4× CPU. Alle seks `configSettings` er identiske. Hver kjøring bruker ny Chrome-profil, eksplisitt tømming av nettleserbuffer, cookies og origin-lagring; Lighthouse storage reset aktivert. Ingen samtykkevalg klikkes. Rekkefølge før/etter/etter/før/før/etter. Ingen rapporterte mislykkede nettverkskall eller Lighthouse-advarsler.

| Mål | Før, median | Etter, median | Spredning før | Spredning etter |
|---|---:|---:|---:|---:|
| Ytelsesscore | 92 | 92 | 88–92 | 90–93 |
| Overført data | 3 703 642 byte | 1 169 275 byte | 3 703 623–3 703 644 | 1 169 115–1 169 642 |
| Overførte bilder | 2 873 409 byte | 326 606 byte | 2 873 393–2 873 455 | 326 590–327 164 |
| LCP | 2,333 s | 2,315 s | 2,315–2,357 s | 2,313–2,322 s |
| FCP | 2,333 s | 2,315 s | 2,315–2,357 s | 2,313–2,322 s |
| TBT | 221 ms | 212 ms | 204,5–331 ms | 173–258 ms |
| CLS | 0,00683 | 0,00683 | konstant | konstant |

**Tolkning:** 68,4 % mindre total overføring og 88,6 % mindre bildeoverføring ved første lasting. Score-medianen er uendret. Tidsintervallene overlapper, så vi hevder ingen sikker forbedring i LCP/FCP/TBT. Før-testene hentet alle fem Interoptik-originalene. Etter-testene hentet bare Dailies og Biofinity i 480 px; Precision1, TOTAL30 og MiSight var utsatt. Dette kommer i tillegg til de mindre filene når brukeren faktisk ruller ned.

Fem originaler utgjorde rundt 52,8 % av totalen i denne målemetoden, ikke brukerens tidligere 59 %. Rapportene er forskjellige kjøringer/oppsett; vi blander ikke prosentgrunnlagene. Samme fem kilder er likevel den dokumenterte store belastningen.

`/4pvl/`, Google-taggen, GTM-health-kallet og Cloudflare-beacon ble observert i alle seks kjøringer, uten endring av innlastingskode. Én kjøring fikk en annen obfuskert Google-tag-underadresse. De ble ikke blokkert for å forbedre score. Kallene ble observert i en ny profil uten samtykkeklikk; dette bekrefter nedlasting, ikke hvilke opplysninger som eventuelt sendes eller full samtykkeetterlevelse. En slik kontroll er utenfor bildeendringen.

**Neste steg:** Kai vurderer resultat og forhåndsvisning og godkjenner eventuell publisering. Ingen merge eller deploy er utført. Etter en eventuell godkjent publisering kontrolleres den faktiske siden på nytt, uten HTML-overstyring.
