# Interoptik-bilder: oppfølging 10. desember 2026

## OBSERVERT
Første runde (PR #59) med 25 bilder er publisert; bygg 48644355555 og Pages 48644785690 bestått. Interoptiks nye produktsider bruker static-grandvision.imgix.net/no-interoptik. Den ferskt hentede Adtraction-feeden inneholder fortsatt gamle /globalassets/from-pim/-bilder og gamle produktadresser. Ingen prisimport ble kjørt.

## VEDTATT
Kai ba uttrykkelig om å hente bilder fra de nye Interoptik-URL-ene og lagre dem lokalt. Denne avgrensede anvisningen tillater manuell bildeinnhenting fra disse produktsidene. Kildene merkes ærlig retailer_asset, ikke affiliate_feed/manufacturer_kit. Det innføres ingen generell tillatelse for automatisk bildeskraping.

## IMPLEMENTERT – ikke publisert
11 originalfiler er hentet med HTTP 200 og visuelt kontrollert mot variant og pakning. Åtte Miru-produkter, Biofinity XR 6, MyDay MiSight 30 og MiSight 30. Originale filbytes, format og eventuell gjennomsiktighet bevares. Lokale manual_image-valg legges i både metadata og katalog. Originalkilde, side, checksum og dimensjoner dokumenteres i manifest.json. Tilbud/priser, kjøpslenker, sporing, URL-er og importer er uendret.

## ÅPENT
Biotrue ONEday for Presbyopia 90-pack: produsent-/Lensway-alternativer viser 30 linser. Interoptiks nye Biotrue-kategoriside viser 0 produkter ved kontroll. Ingen ukontrollert erstatning er brukt. Produsentmateriale og arkiv undersøkt uten et ytterligere ferdig verifisert bilde.

## Kontroll og neste steg
Fullt bygg og validate_build bestått (227/233 med priser; seks eksisterende uten tilbud). 15 bilde-/assettester bestått. 22 nettleserkontroller (11 produkter × 390/1440 px) bestått med eksterne forespørsler blokkert: alle bilder dekodes, ingen horisontal overflow eller JS-feil. Kun etter godkjenning publiseres denne runden. Pris-/affiliatefeeden er en separat oppfølging; dens gamle adresser er dokumentert, men ikke endret her.
