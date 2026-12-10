# Fire produktsider – SEO og pakningsvalg

10. desember 2026. Utgangspunkt: main 2943b33. Arbeidsgren, ikke publisert.

## VEDTATT
Brukeren godkjente opprydding av Focus Dailies 90, AquaComfort Plus 90,
Total1 180 og everclear ULTIMATE1 30 etter den lesende SEO-revisjonen.
Forhåndsvisning før publisering. Ingen ny prisimport eller affiliate-endring.

## OBSERVERT
- Focus 90 / All Day Comfort 90 er samme produkt ifølge eksisterende
  duplicate_products i product_matching.json. De hadde to selvkanoniske sider.
- Pakningssammenligningen brukte totalpris, hovedpris uten frakt.
- Gamle søsken-tester tok ikke høyde for den senere publiserte ELITE 5-pakningen.
- Interoptik-bilder og kjøpslenker sviktet hos bruker under arbeidet. Prøvet
  bilde-URL svarte HTTP 403 / error code 1010. Bildemarkup på produktsiden
  Dailies Total1 for Astigmatism 90 og Dailies-merkesiden er identisk i
  gh-pages e18a3949f5 og a596dc8deb (før/etter årskostnad). Ingen bildefiler
  slettet av den deployen. Interoptiks nye produktsuffiks er observert av
  bruker; migrering eller midlertidig feil er ikke endelig avklart.
  Ingen Interoptik-lenker eller bilder endret i denne grenen.

## IMPLEMENTERT I ARBEIDSGREN
- Focus 90 beholder eksisterende URL og får fullt navn. All Day Comfort 90
  utelates fra visningslister, søk og sitemap. Gammel adresse har canonical,
  umiddelbar HTML-videresending og vanlig lenke til hovedproduktet.
- 301-rad er klargjort i eksisterende Cloudflare-CSV. CSV er IKKE aktivert:
  GitHub Pages-fallback er ikke en HTTP 301. Server-301 må aktiveres og
  verifiseres separat ved godkjent utrulling.
- Begge interne ID-er, offerdata, feedmatching og offentlig data-kontrakt
  bevares. Private-label-presentasjon peker mot hovedproduktet.
- De fire sidene får tydelig pakningsvalg før årskostnad/prishistorikk:
  samme modell/variant, én pakning, uten frakt, ferske lagerførte tilbud.
  Ingen fersk pris gir ingen besparelsespåstand. Øvrige produktsider beholder
  eksisterende pakningsvisning. Fokus 30-aliaset er utenfor denne 90-runden.
- Spesifikasjoner og original modelltekst er forbedret. Kildelenker vises
  under Kilder og dokumentasjon. ULTIMATE1 30: midafilcon A, 56 %, BC 8,4,
  DIA 14,2 dokumentert hos Vision Direct; ingen styrkeomfang eller påstander
  om likhet med andre Menicon-modeller er lagt til.

## KILDER
- https://www.myalcon.com/professional/contact-lenses/daily/dailies-aquacomfort-plus/
- https://www.visiondirect.ie/everclear-ultimate-1
- https://www.brilleland.no/kontaktlinser/dailies/dailies-all-day-comfort-90-pack/
- CLAUDE.md: Product SEO Growth Round 1, 07.10.2026; lokale ID-konvensjoner
  gjelder bare Kontaktlinser.no. Gjeldende Project Instructions og Architecture
  Decision Log ble hentet fra godkjent Drive-tilgang før endringene.

## KONTROLL
- 5 nye regresjonstester: enhetspris uten frakt, ferskhet/lager, riktig variant,
  aliasfallback og spesifikasjoner/plassering. PASS.
- 14 produkt-SEO-tester, 12 årskostnadstester og 15 schema-tester: PASS.
- Fullt lokalt bygg og validate_build: PASS, 227/233 kilderegistreringer med
  tilbud. Alias-ID inngår fortsatt i kildekatalogen; én mindre produktside i
  ordinær presentasjon. Ingen tilbudspriser eller tidsstempler er endret.
- Sitemap/søk uten alias-90; ingen interne HTML-href til alias-90; offentlig
  katalog beholder alias-ID: PASS.
- Chromium: fire sider × mobil 390 og desktop 1440, ingen horisontal overflow
  eller JS-sidefeil. Skjermbilder av pakningsmodulen er vedlagt. Samtykke
  satt til Kun nødvendige i testnettleseren, ingen produksjonsendring.
- Eldre test_clickout_rendering har 6 feil både på urørt main 2943b33 og
  arbeidsgrenen (utdatert forventning til vinner-widgetens returverdi/markup).
  Ikke forårsaket av denne endringen; ikke rettet som del av SEO-arbeidet.
- Visuelle kontroller brukte lokale filer; eksterne requests ble blokkert i
  testnettleseren. Dette er ikke en test av Interoptiks eller andre butikkers
  aktuelle tilgjengelighet.

## UTRULLING OG ÅPENT
Brukeren godkjente videreføring og publisering med «gjør SEO greia».
Arbeidsgrenen er kombinert med main etter bilde-rettingene i PR #59 og #60.
Alle 36 lokale produktbilder og eksisterende tilbud er bevart. 32 målrettede
tester på kombinasjonen består. Publiseringsresultat dokumenteres i PR #58.

Cloudflare-301 er fortsatt ikke aktivert: ingen Cloudflare-tilgang i denne
økten. HTML-videresending og canonical er klargjort som fallback. Aktiver
CSV-regelen separat og verifiser HTTP-status. Google-valgt canonical kunne
ikke hentes på grunn av GSC Wizard-abonnementet; følg opp i Search Console.
Ingen automatisk utrulling av pakningsmodulen til andre land i denne runden.
