# Kontaktlinser template quality — 4 December 2026

## Scope and decisions
Owner approved improving remaining local card/guide images, accessibility and static caching. Owner clarified that BestPriceLenses is separate; this change applies only to Kontaktlinser's shared templates. Publication still requires review and approval. Prior round: PR #55, published after approval, five Interoptik image variants and deferred homepage photos. Their delivery and `/4pvl/` loading remain unchanged.

Current source baseline: `35faec5d85fb184bb8a1cdd01718b2fa2e6e391c`. User-supplied Google desktop report, 4 December 12:54 CET: performance 99, accessibility 96; estimated image saving 308 KiB, including 214 KiB for iWear. This is not a mobile baseline.

## Implemented in working branch
- Shared `template_assets.py` creates proportional WebP variants from existing local originals, with truthful dimensions and responsive sizes. No upscaling, cropping, new image sources or remote downloads. Original files and SEO image references retained.
- Homepage brand/package cards and shared guide tiles consume these variants. TrueLens uses native nonempty alt text instead of conflicting empty alt/role/aria-label.
- Shared muted text and footer colors have stronger contrast. Easyvision text is dark on the existing background; Ascend text has an opaque backing where decoration could overlap.
- Build-stage resource URLs receive content hashes under `/static/immutable/`. Changes produce new URLs; originals remain accessible. Only resource attributes and CSS URLs are rewritten, not links, structured data or script data.
- Deploy retains only previous content-addressed assets, not stale HTML, so cached old pages do not lose resources.

## Caching: prepared, not active
Cloudflare dashboard required sign-in. `cloudflare-cache-rule.json` is the concrete rule to set browser TTL to one year ONLY for `/static/immutable/`. It must be applied after the files are published and verified. No long caching of HTML, prices, feeds, JSON data or tracking scripts. GitHub Pages does not gain custom headers from a pretend `_headers` file. No such file is added.
Cloudflare setting reference: https://developers.cloudflare.com/cache/how-to/cache-rules/settings/ . Preserve existing rules and review precedence before applying. Verify the actual `Cache-Control` response after activation, then test that a changed file has a new URL.

## Verification
15 asset/image/accessibility regression tests pass locally, plus 15 workflow-gate tests. Build validation passes: 227/233 products have prices; six existing missing offers remain. New tests cover actual decoded variant dimensions, no upscaling, content changes producing new names, old file retention, unknown/external source fallback and preservation of links/schema/script data.
CI audit builds base and candidate with the same catalog and measures the same localhost URL with three fresh profiles per variant on both mobile and desktop. It measures templates without Cloudflare edge injection, not production tracking performance. Both variants retain four-hour cache headers: the unactivated rule is not credited with savings. Raw reports and screenshots are retained as CI artifacts.

SEO comparison also records two pre-existing catalog-dependent test expectation failures (Everclear now has a 5-pack). Baseline and candidate outputs match exactly; these are not presented as passing tests. Latest measured evidence and publication status are maintained in PR #56: https://github.com/Hovedkvarter/Kontaktlinser-no/pull/56 .

## Open / next step
Review Lighthouse and visual evidence; fix findings, then present the result for publication approval. Cloudflare login and cache rule activation remain separate deployment tasks. No other websites or shared platform systems changed. Source files, cached output and audit runner are reusable within this template; merchant-specific Interoptik transforms remain explicitly scoped to their verified manifest.
