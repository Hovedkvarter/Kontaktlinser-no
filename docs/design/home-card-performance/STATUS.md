# Forsidebilder – 4. desember 2026

Status: IMPLEMENTERT på arbeidsgren, ikke publisert. Full Lighthouse-sammenligning er ÅPEN og blokkerer publisering.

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

## ÅPENT: obligatorisk før publisering

Lighthouse 13.7.0 ble tilgjengelig, men lokal `/usr/bin/chromium` peker på en manglende `/usr/lib/chromium/chromium`. Kjøringen stoppet før audit med «waiting for dynamic debugging port». Playwrights vanlige Chromium-installasjon feilet med 403/400 fra nedlastingsrutene. Den tilgjengelige cloud-nettleseren tilbyr ikke Lighthouse, profilering eller tømming av cache gjennom sitt dokumenterte grensesnitt. Ingen gyldig Lighthouse-før/etter-rapport finnes fra denne økten.

Neste steg, ansvar nettstedutvikler: kjør begge versjoner på samme forside/origin i et fungerende Lighthouse-miljø med identisk katalog, Chrome-/Lighthouse-versjon, mobilprofil, nettverks-/CPU-throttling og samtykketilstand. Tøm cache og lagring før hver kjøring; kjør minst tre målinger per versjon og rapporter median og spredning for ytelsesscore, LCP, FCP, TBT, CLS, total overføring og bilder. Bevar samme gateway/trackere i begge versjoner; lokal preview uten Cloudflare er ikke lik live-forhold. Dokumenter den eksakte profilen og legg ved rå JSON/HTML. Hvis originalrapportens profil er ukjent, oppgi hvilken standardprofil begge nye målinger bruker. Vis resultatet til Kai før publiseringsgodkjenning.

Lærdom: verifiser dimensjoner og faktiske bytes før CDN-omskriving; native lazy loading er ikke en garanti mot tidlig nedlasting. Metoden kan gjenbrukes, men kildeadresser, rettigheter og transformasjonsregler må undersøkes per Property. Den nye manifestavgrensningen og testene hindrer blind generalisering. Åpent: faktisk ytelsesgevinst, ekstremt rask rulling og sammenlignbar Lighthouse-måling.
