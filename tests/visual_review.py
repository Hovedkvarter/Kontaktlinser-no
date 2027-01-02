"""Read-only mobile/desktop browser review of candidate pages."""
import json
import os
from datetime import date, datetime
from zoneinfo import ZoneInfo
from xml.etree import ElementTree
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from urllib.parse import urlsplit
from outbound_navigation import review_outbound_navigation

root = Path('site_generator/build').resolve()
out = Path('visual-review')
out.mkdir(exist_ok=True)
# Laveste kvalifiserte varepris i katalogen fra 17.11.2026 (6e13fbc).
november_17_prices = {
    'history-purevision2-6pk': (359.0, 'Shopping4net'),
    'bl-ultra-6pk': (396.0, 'Lenson'),
    'bl-purevision2-presbyopia-6pk': (669.0, 'Lenson'),
    'bl-biotrue-oneday-astigmatism-30pk': (329.0, 'Lenson'),
    'history-biotrue-oneday-presbyopia-30pk': (349.0, 'Shopping4net'),
    'bl-ultra-astigmatism-6pk': (569.0, 'Lenson'),
    'bl-ultra-presbyopia-6pk': (697.0, 'Lensit'),
    'image-biotrue-presbyopia-90': (1129.0, 'Coptikk'),
    'gsc-myday-90': (849.0, 'Lenson'),
    'history-myday-misight-1day-90pk': None,
}
# Konkret lagerført tilbud observert 12.10.2026 (8c081d5).
october_12_prices = {
    'gold-clearlii-daily-30pk': (239.0, 'Vitusapotek'),
    'gold-clearlii-daily-90pk': (629.0, 'Vitusapotek'),
    'gold-clearlii-monthly-6pk': (289.0, 'Vitusapotek'),
    'gold-clearlii-vitamin-30pk': (299.0, 'Vitusapotek'),
}
# Laveste kvalifiserte varepris 11.10.2026 (6d603d8).
october_11_air_optix_prices = {
    'history-air-optix-hydraglyde-multifocal': (629.0, 'Lensway'),
    'history-air-optix-hydraglyde-astigmatism': (575.0, 'Lensway'),
}
pages = {
 'gsc-acuvue-brand-intent': 'merke/acuvue/',
 'gsc-biofinity-brand-intent': 'merke/biofinity/',
 'gsc-proclear-brand-intent': 'merke/proclear/',
 'gsc-clearlii-brand-intent': 'merke/clearlii/',
 'gsc-biotrue-brand-intent': 'merke/biotrue/',
 'gsc-biomedics-brand-intent': 'merke/biomedics/',
 'gsc-hydraluxe-series-intent': 'serie/acuvue-oasys-1day-hydraluxe/',
 'gsc-colored-category-intent': 'kontaktlinser/fargede-linser/',
 'gsc-iwear-brand-intent': 'merke/iwear/',
 'gsc-eyeq-brand-intent': 'merke/eyeq/',
 'gsc-purchase-guide-intent': 'guide/hvordan-kjope-kontaktlinser-pa-nett/',
 'gsc-cost-guide-examples': 'guide/hva-koster-kontaktlinser/',
 'gsc-everclear-elite-pack-links': 'merke/everclear/',
 'gsc-easyvision-brand-intent': 'merke/easyvision/',
 'gsc-eyexpert-brand-intent': 'merke/eyexpert/',
 'gsc-jan1-cooper-biofinity-multifocal-6': 'kontaktlinser/biofinity/biofinity-multifocal-6-pack/',
 'gsc-jan1-cooper-clariti-1day-90': 'kontaktlinser/clariti/clariti-1-day-90-pack/',
 'gsc-jan1-dailies-multifocal-30': 'kontaktlinser/dailies/dailies-total1-multifocal-30-pack/',
 'gsc-jan1-dailies-astigmatism-90': 'kontaktlinser/dailies/dailies-total1-for-astigmatism-90-pack/',
 'history-air-optix-hydraglyde-multifocal': 'kontaktlinser/air-optix/air-optix-plus-hydraglyde-multifocal-6-pack/',
 'history-air-optix-hydraglyde-astigmatism': 'kontaktlinser/air-optix/air-optix-hydraglyde-for-astigmatism-6-pack/',
 'history-purevision2-6pk': 'kontaktlinser/purevision/purevision2-6-pack/',
 'history-biotrue-oneday-presbyopia-30pk': 'kontaktlinser/biotrue/biotrue-oneday-for-presbyopia-30-pack/',
 'history-myday-misight-1day-90pk': 'kontaktlinser/myday/myday-misight-1-day-90-pack/',
 'gsc-myday-multifocal-30': 'kontaktlinser/myday/myday-multifocal-30-pack/',
 'gsc-biofinity-toric-6': 'kontaktlinser/biofinity/biofinity-toric-6-pack/',
 'gsc-proclear-sphere-6': 'kontaktlinser/proclear/proclear-sphere-6-pack/',
 'gsc-biotrue-oneday-90': 'kontaktlinser/biotrue/biotrue-oneday-90-pack/',
 'gsc-acuvue-moist-30': 'kontaktlinser/acuvue/1-day-acuvue-moist-30-pack/',
 'gsc-biofinity-6': 'kontaktlinser/biofinity/biofinity-6-pack/',
 'gsc-biofinity-xr-6': 'kontaktlinser/biofinity/biofinity-xr-6-pack/',
 'schema-air-optix-night-day': 'kontaktlinser/air-optix/air-optix-night-day-aqua-6-pack/',
 'lens-breadcrumb-biofinity-multifocal-toric-3-pack': 'kontaktlinser/biofinity/biofinity-multifocal-toric-3-pack/',
 'lens-breadcrumb-proclear-multifocal-toric-3-pack': 'kontaktlinser/proclear/proclear-multifocal-toric-3-pack/',
 'lens-breadcrumb-proclear-toric-xr-3-pack': 'kontaktlinser/proclear/proclear-toric-xr-3-pack/',
 'lens-breadcrumb-biofinity-toric-3-pack': 'kontaktlinser/biofinity/biofinity-toric-3-pack/',
 'lens-breadcrumb-biofinity-multifocal-3-pack': 'kontaktlinser/biofinity/biofinity-multifocal-3-pack/',
 'lens-breadcrumb-biofinity-xr-toric-6-pack': 'kontaktlinser/biofinity/biofinity-xr-toric-6-pack/',
 'gsc-pilot-round-4-dailies-total1-90-pack': 'kontaktlinser/dailies/dailies-total1-90-pack/',
 'gsc-pilot-round-4-dailies-total1-180-pack': 'kontaktlinser/dailies/dailies-total1-180-pack/',
 'gsc-pilot-round-4-dailies-total1-multifocal-90-pack': 'kontaktlinser/dailies/dailies-total1-multifocal-90-pack/',
 'gsc-pilot-round-4-1-day-acuvue-moist-multifocal-30-pack': 'kontaktlinser/acuvue/1-day-acuvue-moist-multifocal-30-pack/',
 'gsc-pilot-round-4-acuvue-oasys-multifocal-6-pack': 'kontaktlinser/acuvue/acuvue-oasys-multifocal-6-pack/',
 'image-biotrue-presbyopia-90': 'kontaktlinser/biotrue/biotrue-oneday-for-presbyopia-90-pack/',
 'gsc-pilot-round-5-acuvue-max': 'kontaktlinser/acuvue/acuvue-oasys-max-1-day-multifocal-for-astigmatism-30-pack/',
 'gsc-pilot-round-8-acuvue-max-multifocal-90pk': 'kontaktlinser/acuvue/acuvue-oasys-max-1-day-multifocal-90-pack/',
 'home-metadata': '',
 'gsc-pilot-round-3-everclear-ultimate1-30-pack': 'kontaktlinser/everclear/everclear-ultimate1-30-pack/',
 'gsc-pilot-round-3-acuvue-oasys-max-1-day-for-astigmatism-30-pack': 'kontaktlinser/acuvue/acuvue-oasys-max-1-day-for-astigmatism-30-pack/',
 'gsc-pilot-round-3-dailies-aquacomfort-plus-toric-90-pack': 'kontaktlinser/dailies/dailies-aquacomfort-plus-toric-90-pack/',
 'gsc-pilot-round-3-1-day-acuvue-moist-multifocal-90-pack': 'kontaktlinser/acuvue/1-day-acuvue-moist-multifocal-90-pack/',
 'gsc-pilot-round-3-dailies-aquacomfort-plus-multifocal-90-pack': 'kontaktlinser/dailies/dailies-aquacomfort-plus-multifocal-90-pack/',
 'gsc-pilot-oasys-hydraluxe-90': 'kontaktlinser/acuvue/acuvue-oasys-1-day-with-hydraluxe-90-pack/',
 'schema-iwear-oxygen-xr': 'serie/iwear-oxygen-xr/',
 'gsc-pilot-moist-astigmatism-90': 'kontaktlinser/acuvue/1-day-acuvue-moist-for-astigmatism-90-pack/',
 'gsc-pilot-aquacomfort-90': 'kontaktlinser/dailies/dailies-aquacomfort-plus-90-pack/',
 'gsc-pilot-oasys-hydraluxe-30': 'kontaktlinser/acuvue/acuvue-oasys-1-day-with-hydraluxe-30-pack/',
 'gsc-pilot-oasys-hydraluxe-180': 'kontaktlinser/acuvue/acuvue-oasys-1-day-with-hydraluxe-180-pack/',
 'gsc-pilot-round-2-moist-90': 'kontaktlinser/acuvue/1-day-acuvue-moist-90-pack/',
 'gsc-pilot-round-2-total1-30': 'kontaktlinser/dailies/dailies-total1-30-pack/',
 'gsc-pilot-round-2-moist-astigmatism-30': 'kontaktlinser/acuvue/1-day-acuvue-moist-for-astigmatism-30-pack/',
 'gsc-pilot-round-2-oasys-6': 'kontaktlinser/acuvue/acuvue-oasys-6-pack/',
 'gold-final-everclear-adm-30pk': 'kontaktlinser/everclear/everclear-adm-30-pack/',
 'gold-final-everclear-adm-90pk': 'kontaktlinser/everclear/everclear-adm-90-pack/',
 'gold-final-everclear-air-6pk': 'kontaktlinser/everclear/everclear-air-6-pack/',
 'gold-final-everclear-elite-30pk': 'kontaktlinser/everclear/everclear-elite-30-pack/',
 'gold-final-everclear-elite-90pk': 'kontaktlinser/everclear/everclear-elite-90-pack/',
 'gold-final-everclear-plus-6pk': 'kontaktlinser/everclear/everclear-plus-6-pack/',
 'gold-final-clear-1-day-30pk': 'kontaktlinser/clearlab/clear-1-day-30-pack/',
 'gold-final-queens-trilogy-2pk': 'kontaktlinser/queens-trilogy/queen-s-trilogy-2-pack/',
 'gold-final-swati-coloured-lenses-1month-2pk': 'kontaktlinser/swati/swati-coloured-lenses-1-month-2-pack/',
 'gold-final-swati-coloured-lenses-6months-2pk': 'kontaktlinser/swati/swati-coloured-lenses-6-months-2-pack/',
 'gsc-myday-90': 'kontaktlinser/myday/myday-90-pack/',
 'gsc-dailies-aquacomfort-180': 'kontaktlinser/dailies/dailies-aquacomfort-plus-180-pack/',
 'gold-final-everclear-elite-180pk': 'kontaktlinser/everclear/everclear-elite-180-pack/',
 'gold-final-everclear-adm-5pk': 'kontaktlinser/everclear/everclear-adm-5-pack/',
 'gold-final-everclear-air-3pk': 'kontaktlinser/everclear/everclear-air-3-pack/',
 'gold-final-everclear-air-1pk': 'kontaktlinser/everclear/everclear-air-1-pack/',
 'gold-final-everclear-elite-5pk': 'kontaktlinser/everclear/everclear-elite-5-pack/',
 'gold-final-everclear-plus-1pk': 'kontaktlinser/everclear/everclear-plus-1-pack/',
 'gold-final-clearcolor-1-day-phantom-2pk': 'kontaktlinser/clearlab/clearcolor-1-day-phantom-2-pack/',
 'gold-final-eyexpert-natural-30pk': 'kontaktlinser/eyexpert/eyexpert-natural-30-pack/',
 'gold-final-everclear-prime-30pk': 'kontaktlinser/everclear/everclear-prime-30-pack/',
 'gold-final-everclear-prime-astigmatism-30pk': 'kontaktlinser/everclear/everclear-prime-astigmatism-30-pack/',
 'gold-final-everclear-ultimate1-astigmatism-30pk': 'kontaktlinser/everclear/everclear-ultimate1-astigmatism-30-pack/',
 'gold-final-everclear-ultimate30-astigmatism-3pk': 'kontaktlinser/everclear/everclear-ultimate30-astigmatism-3-pack/',
 'gold-final-everclear-ultimate1-90pk': 'kontaktlinser/everclear/everclear-ultimate1-90-pack/',
 'gold-final-everclear-ultimate30-3pk': 'kontaktlinser/everclear/everclear-ultimate30-3-pack/',
 'gold-final-everclear-prime-90pk': 'kontaktlinser/everclear/everclear-prime-90-pack/',
 'gold-final-everclear-prime-astigmatism-90pk': 'kontaktlinser/everclear/everclear-prime-astigmatism-90-pack/',
 'gold-final-everclear-ultimate1-180pk': 'kontaktlinser/everclear/everclear-ultimate1-180-pack/',
 'gold-final-everclear-ultimate1-astigmatism-90pk': 'kontaktlinser/everclear/everclear-ultimate1-astigmatism-90-pack/',
 'gold-final-everclear-ultimate30-6pk': 'kontaktlinser/everclear/everclear-ultimate30-6-pack/',
 'gold-final-everclear-ultimate30-astigmatism-6pk': 'kontaktlinser/everclear/everclear-ultimate30-astigmatism-6-pack/',
 'gold-final-freshlook-colorblends-2pk': 'kontaktlinser/freshlook/freshlook-colorblends-2-pack/',
 'gold-final-supra-55-uv-tint-1pk': 'kontaktlinser/starlens/supra-55-uv-tint-1-pack/',
 'gold-final-swati-coloured-lenses-1day-10pk': 'kontaktlinser/swati/swati-coloured-lenses-1-day-10-pack/',
 'precision1-toric': 'kontaktlinser/precision1/precision1-for-astigmatism-30-pack/',
 'avaira': 'kontaktlinser/avaira/avaira-vitality-6-pack/',
 'myday-toric': 'kontaktlinser/myday/myday-toric-30-pack/',
 'proclear-xr': 'kontaktlinser/proclear/proclear-multifocal-xr-3-pack/',
 'single-offer-proclear-toric': 'kontaktlinser/proclear/proclear-toric-3-pack/',
 'aquacomfort-sphere': 'kontaktlinser/dailies/dailies-aquacomfort-plus-30-pack/',
 'aquacomfort-toric': 'kontaktlinser/dailies/dailies-aquacomfort-plus-toric-30-pack/',
 'aquacomfort-mf': 'kontaktlinser/dailies/dailies-aquacomfort-plus-multifocal-30-pack/',
 'total30-sphere': 'kontaktlinser/total30/total30-6-pack/',
 'total30-toric': 'kontaktlinser/total30/total30-for-astigmatism-6-pack/',
 'total30-mf': 'kontaktlinser/total30/total30-multifocal-6-pack/',
 'bl-ultra-6pk': 'kontaktlinser/ultra/ultra-6-pack/',
 'bl-ultra-oneday-30pk': 'kontaktlinser/ultra/ultra-one-day-30-pack/',
 'bl-ultra-astigmatism-6pk': 'kontaktlinser/ultra/ultra-for-astigmatism-6-pack/',
 'bl-ultra-presbyopia-6pk': 'kontaktlinser/ultra/ultra-for-presbyopia-6-pack/',
 'bl-purevision2-presbyopia-6pk': 'kontaktlinser/purevision/purevision2-for-presbyopia-6-pack/',
 'bl-purevision2-astigmatism-6pk': 'kontaktlinser/purevision/purevision2-for-astigmatism-6-pack/',
 'bl-soflens-toric-6pk': 'kontaktlinser/soflens/soflens-toric-6-pack/',
 'bl-soflens-multifocal-6pk': 'kontaktlinser/soflens/soflens-multifocal-6-pack/',
 'bl-biotrue-oneday-astigmatism-30pk': 'kontaktlinser/biotrue/biotrue-oneday-for-astigmatism-30-pack/',
 'spec-biomedics-55-evolution-6pk': 'kontaktlinser/biomedics/biomedics-55-evolution-6-pack/',
 'spec-biomedics-1day-xtra-30pk': 'kontaktlinser/biomedics/biomedics-1day-extra-30-pack/',
 'spec-biomedics-1day-xtra-toric-30pk': 'kontaktlinser/biomedics/biomedics-1day-extra-toric-30-pack/',
 'spec-biomedics-toric-6pk': 'kontaktlinser/biomedics/biomedics-toric-6-pack/',
 'spec-precision7-12pk': 'kontaktlinser/precision7/precision7-12-pack/',
 'spec-precision7-27pk': 'kontaktlinser/precision7/precision7-27-pack/',
 'spec-precision7-astigmatism-12pk': 'kontaktlinser/precision7/precision7-for-astigmatism-12-pack/',
 'spec-precision7-astigmatism-27pk': 'kontaktlinser/precision7/precision7-for-astigmatism-27-pack/',
 'spec-biomedics-1day-xtra-90pk': 'kontaktlinser/biomedics/biomedics-1day-extra-90-pack/',
 'gold-focus-dailies-30pk': 'kontaktlinser/dailies/focus-dailies-30-pack/',
 'gold-focus-dailies-180pk': 'kontaktlinser/dailies/focus-dailies-180-pack/',
 'gold-dailies-all-day-comfort-30pk': 'kontaktlinser/dailies/dailies-all-day-comfort-30-pack/',
 'gold-focus-dailies-90pk': 'kontaktlinser/dailies/focus-dailies-90-pack/',
 'gold-miru-1day-upside-30pk': 'kontaktlinser/miru/miru-1day-upside-30-pack/',
 'gold-miru-1day-upside-astigmatism-30pk': 'kontaktlinser/miru/miru-1day-upside-astigmatism-30-pack/',
 'gold-miru-1day-upside-multifocal-30pk': 'kontaktlinser/miru/miru-1day-upside-multifocal-30-pack/',
 'gold-miru-1day-flatpack-astigmatism-30pk': 'kontaktlinser/miru/miru-1day-flatpack-astigmatism-30-pack/',
 'gold-miru-1day-flatpack-multifocal-30pk': 'kontaktlinser/miru/miru-1day-flatpack-multifocal-30-pack/',
 'gold-miru-1month-6pk': 'kontaktlinser/miru/miru-1month-6-pack/',
 'gold-miru-1month-toric-6pk': 'kontaktlinser/miru/miru-1month-toric-6-pack/',
 'gold-freshlook-oneday-30pk': 'kontaktlinser/freshlook/freshlook-oneday-30-pack/',
 'gold-adore-bi-tone-2pk': 'kontaktlinser/adore/adore-bi-tone-2-pack/',
 'gold-adore-dare-2pk': 'kontaktlinser/adore/adore-dare-2-pack/',
 'gold-daysoft-silk-32pk': 'kontaktlinser/daysoft/daysoft-silk-32-pack/',
 'gold-daysoft-silk-96pk': 'kontaktlinser/daysoft/daysoft-silk-96-pack/',
 'gold-clearlii-daily-30pk': 'kontaktlinser/clearlii/clearlii-daily-30-pack/',
 'gold-clearlii-daily-90pk': 'kontaktlinser/clearlii/clearlii-daily-90-pack/',
 'gold-clearlii-vitamin-30pk': 'kontaktlinser/clearlii/clearlii-vitamin-30-pack/',
 'gold-clearlii-monthly-6pk': 'kontaktlinser/clearlii/clearlii-hydrogel-manedslinser-6-pack/',
 'gold-miru-1month-multifocal-6pk': 'kontaktlinser/miru/miru-1month-multifocal-6-pack/',
 'gold-miru-1day-flatpack-30pk': 'kontaktlinser/miru/miru-1day-flatpack-30-pack/',
 'unknown-shipping': 'kontaktlinser/clearlii/clearlii-daily-30-pack/',
 'gold-care-renu-flight': 'linsevaeske/renu/renu-flight-pack-100-ml/',
 'gold-care-biotrue-300': 'linsevaeske/biotrue-solution/biotrue-300-ml/',
 'gold-care-biotrue-flight': 'linsevaeske/biotrue-solution/biotrue-flight-pack-100-ml/',
 'gold-care-optifree-puremoist-90ml': 'linsevaeske/opti-free/opti-free-puremoist-90-ml/',
 'gold-care-optifree-puremoist-300ml': 'linsevaeske/opti-free/opti-free-puremoist-300-ml/',
 'gold-care-optifree-express-355ml': 'linsevaeske/opti-free/opti-free-express-355-ml/',
 'gold-care-optifree-express-120ml': 'linsevaeske/opti-free/opti-free-express-120-ml/',
 'gold-care-peroxide-easysept-120ml': 'linsevaeske/easysept/easysept-120-ml/',
 'gold-care-peroxide-easysept-360ml': 'linsevaeske/easysept/easysept-360-ml/',
 'gold-care-peroxide-aosept-plus-360ml': 'linsevaeske/aosept/aosept-plus-360-ml/',
 'gold-care-peroxide-oxysept-1step-300ml': 'linsevaeske/oxysept/oxysept-1-step-300-ml/',
 'gold-care-solocare-aqua-360ml': 'linsevaeske/solocare/solocare-aqua-360-ml/',
 'gold-care-acuvue-revitalens-100ml': 'linsevaeske/acuvue-revitalens/acuvue-revitalens-100-ml/',
 'gold-care-acuvue-revitalens-300ml': 'linsevaeske/acuvue-revitalens/acuvue-revitalens-300-ml/',
 'gold-care-swati-lens-solution-100ml': 'linsevaeske/swati/swati-lens-solution-100-ml/',
 'gold-care-everclear-refresh-250ml': 'linsevaeske/everclear/everclear-refresh-250-ml/',
 'gold-care-clearlii-multipurpose-100ml': 'linsevaeske/clearlii/clearlii-multi-purpose-100-ml/',
 'gold-care-extend-355ml': 'linsevaeske/extend/extend-355-ml/',
 'gold-care-extend-100ml': 'linsevaeske/extend/extend-100-ml/',
 'gold-care-everclear-refresh-x3-750ml': 'linsevaeske/everclear/everclear-refresh-3-pack-750-ml/',
 'gold-care-systane-ultra-10ml': 'oyedraper/systane/systane-ultra-10-ml/',
 'gold-care-systane-complete-10ml': 'oyedraper/systane/systane-complete-10-ml/',
 'gold-care-systane-hydration-10ml': 'oyedraper/systane/systane-hydration-10-ml/',
 'gold-care-hylo-care-10ml': 'oyedraper/hylo/hylo-care-10-ml/',
 'gold-care-hylo-gel-10ml': 'oyedraper/hylo/hylo-gel-10-ml/',
 'gold-care-hylo-fresh-10ml': 'oyedraper/hylo/hylo-fresh-10-ml/',
 'gold-care-hylo-comod-10ml': 'oyedraper/hylo/hylo-comod-10-ml/',
 'gold-care-hylo-dual-10ml': 'oyedraper/hylo/hylo-dual-10-ml/',
 'gold-care-hylo-dual-intense-10ml': 'oyedraper/hylo/hylo-dual-intense-10-ml/',
 'gold-care-hylo-night-5g': 'oyedraper/hylo/hylo-night-5-g/',
 'gold-care-oxyal-trehalos-duo-action-10ml': 'oyedraper/oxyal/oxyal-trehalos-duo-action-10-ml/',
 'gold-care-oxyal-trehalos-triple-action-10ml': 'oyedraper/oxyal/oxyal-trehalos-triple-action-10-ml/',
 'gold-care-oxyal-triple-action-10ml': 'oyedraper/oxyal/oxyal-triple-action-10-ml/',
 'gold-care-oxyal-care-gel-10g': 'oyedraper/oxyal/oxyal-care-gel-10-g/',
 'gold-care-oxyal-total-care-spray-17ml': 'oyedraper/oxyal/oxyal-total-care-spray-17-ml/',
 'gold-care-thealoz-duo-10ml': 'oyedraper/thealoz/thealoz-duo-10-ml/',
 'gold-care-evotears-3ml': 'oyedraper/evotears/evotears-3-ml/',
 'gold-care-thealoz-duo-gel-30x04g': 'oyedraper/thealoz/thealoz-duo-gel-30x0-4-g/',
 'gold-care-evotears-omega-3ml': 'oyedraper/evotears/evotears-omega-3-ml/',
 'gold-care-tearsagain-10ml': 'oyedraper/tearsagain/tearsagain-10-ml/',
 'gold-care-tearsagain-spray-10ml': 'oyedraper/tearsagain/tearsagain-spray-10-ml/',
 'gold-care-tearsagain-sensitive-spray-10ml': 'oyedraper/tearsagain/tearsagain-sensitive-spray-10-ml/',
 'gold-care-eyz-plus-10ml': 'oyedraper/eyz/eyz-plus-10-ml/',
 'gold-care-eyz-protect-10ml': 'oyedraper/eyz/eyz-protect-10-ml/',
 'gold-care-eyz-night-5g': 'oyedraper/eyz/eyz-night-5-g/',
 'gold-care-eyz-clean-20pk': 'oyedraper/eyz/eyz-clean-20-stk/',
 'gold-care-artelac-10ml': 'oyedraper/artelac/artelac-oyedraper-10-ml/',
 'gold-care-viscotears-10ml': 'oyedraper/viscotears/viscotears-oyegel-10-g/',
 'gold-care-hyprosan-10ml': 'oyedraper/hyprosan/hyprosan-oyedraper-10-ml/',
 'gold-care-add1-10ml': 'oyedraper/add1/add1-10-ml/',
 'gold-care-bevita-eye-pro-forte-10ml': 'oyedraper/bevita/bevita-eye-pro-forte-10-ml/',
 'gold-care-posiforlid-eye-spray-15ml': 'oyedraper/posiforlid/posiforlid-eye-spray-15-ml/',
 'gold-care-desodrop-8ml': 'oyedraper/desodrop/desodrop-oyedraper-8-ml/',
 'gold-care-cleye-10ml': 'oyedraper/cleye/cleye-oyedraper-10-ml/',
 'gold-care-drop-it-20x5ml': 'oyedraper/drop-it/drop-it-oyedraper-20-x-5-ml/',
 'gold-care-euphrasia-10ml': 'oyedraper/euphrasia-pollendraper/euphrasia-pollendraper-10-ml/',
 'gold-care-blephaclean-20stk': 'tilbehor/blephaclean/blephaclean-20-stk/',
 'gold-care-blephasol-duo': 'tilbehor/blephasol/blephasol-duo-100-ml-100-pads/',
 'gold-care-blephagel-30g': 'tilbehor/blephagel/blephagel-30-g/',
 'gold-care-desosept-15g': 'tilbehor/desosept/desosept-oyelokksalve-15-g/',
 'gold-care-posiforlid-eye-wipes': 'tilbehor/posiforlid/posiforlid-eye-wipes-20-stk/',
 'gold-care-posiforlid-eye-mask': 'tilbehor/posiforlid/posiforlid-oyemaske-1-stk/',
 'gold-care-swati-case': 'tilbehor/swati/swati-lens-case-tweezers/',
 'gold-care-ezy-drop': 'tilbehor/ezy-drop/ezy-drop-eye-drop-guide/',
 'gold-care-medipearl-mask': 'tilbehor/medipearl/medipearl-oyemaske-1-stk/',
 'gold-care-blephacura-70ml': 'tilbehor/blephacura/blephacura-70-ml/',
 'gold-care-renu-60': 'linsevaeske/renu/renu-multi-purpose-60-ml/',
 'gold-care-renu-240': 'linsevaeske/renu/renu-multi-purpose-240-ml/',
 'gold-care-renu-360': 'linsevaeske/renu/renu-multi-purpose-360-ml/',
 'interval-category': 'kontaktlinser/manedslinser/',
 'daily-category-intent': 'kontaktlinser/dagslinser/',
 'daily-category-guide': 'guide/manedslinser-vs-dagslinser/',
 'solution-category-intent': 'linsevaeske/',
 'interval-comparison': 'billige-linser-pa-nett/',
 'commercial-price-study': 'guide/hvilken-nettbutikk-har-billigst-kontaktlinser/',
 'interval-family': 'serie/precision7/',
 'biofinity-historical-family-price': 'serie/biofinity/',
 'acuvue-series-price-source': 'serie/acuvue-oasys-max-1day/',
 'price-answers-private-label': 'private-label/iwear-oxygen/',
 'interval-oasys': 'kontaktlinser/acuvue/acuvue-oasys-6-pack/',
 'editorial-acuvue-oasys-toric-90': 'kontaktlinser/acuvue/acuvue-oasys-1-day-for-astigmatism-90-pack/',
 'gsc-acuvue-oasys-1day-toric-30': 'kontaktlinser/acuvue/acuvue-oasys-1-day-for-astigmatism-30-pack/',
 'interval-oasys-toric': 'kontaktlinser/acuvue/acuvue-oasys-for-astigmatism-6-pack/',
 'interval-oasys-multifocal': 'kontaktlinser/acuvue/acuvue-oasys-multifocal-6-pack/',
 'news': 'nyheter/myday-toric-multifocal/',
 'index-news': 'nyheter/kontaktlinseindeksen-desember-2026/',
 'news-overview': 'nyheter/',
 'news-guide': 'guide/dailies-total1-vs-precision1/',
}
server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(root)))
Thread(target=server.serve_forever, daemon=True).start()
origin = f'http://127.0.0.1:{server.server_port}'
report = []
with sync_playwright() as pw:
    review_outbound_navigation(pw, root, out)
    browser = pw.chromium.launch()
    for width, height in [(390, 844), (1440, 1000)]:
        for name, path in pages.items():
            page = browser.new_page(viewport={'width':width,'height':height}, device_scale_factor=1)
            # Allow existing product image CDN only; never send affiliate/analytics requests.
            unexpected_purchase_requests = []
            def route_review(route):
                request = route.request
                url = urlsplit(request.url)
                product_image = (
                    request.resource_type == 'image' and request.method == 'GET'
                    and url.scheme == 'https' and url.netloc == 'lwg-res.cloudinary.com'
                    and '/product/' in url.path and not url.query
                )
                if url.path.startswith('/go/') or (request.resource_type == 'document' and not request.url.startswith(origin + '/')):
                    unexpected_purchase_requests.append(request.resource_type)
                    route.abort()
                    return
                if request.url.startswith(origin + '/') or product_image:
                    route.continue_()
                else:
                    route.abort()
            page.context.route('**/*', route_review)
            response = page.goto(origin+'/' + path, wait_until='networkidle')
            assert response.status == 200, path
            page.evaluate('document.fonts.ready')
            reject = page.locator('#consent-reject')
            if reject.is_visible():
                if name == 'precision1-toric':
                    page.screenshot(path=str(out / f'consent-{width}.png'))
                reject.click()
                assert not page.locator('#consent-overlay').is_visible()
            page.evaluate("""Promise.all(Array.from(document.images).filter(i => {
                const r = i.getBoundingClientRect();
                return r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0
                    && r.left < innerWidth && r.right > 0;
            }).map(i => i.decode().catch(() => {})))""")
            initial = page.evaluate("() => Array.from(document.images).filter(i=>{let r=i.getBoundingClientRect();return r.width>0&&r.height>0&&r.top<innerHeight&&r.bottom>0&&i.complete&&i.naturalWidth===0}).map(i=>i.src)")
            assert not initial, (name, width, initial)
            assert page.locator('h1').count() == 1, name
            assert page.locator('h1').is_visible(), name
            if name in {'schema-air-optix-night-day', 'gold-care-swati-case'}:
                nodes = [
                    node for block in page.locator('script[type="application/ld+json"]').all_text_contents()
                    for data in [json.loads(block)] for node in data.get('@graph', [data])
                ]
                for node in nodes:
                    if node.get('@type') == 'Product':
                        assert node['name'] == page.locator('h1').inner_text()
            if name in {'gold-care-drop-it-20x5ml', 'gold-care-blephagel-30g'}:
                price = page.locator('p.price-per-unit')
                if price.count():
                    unit = 'ml' if name == 'gold-care-drop-it-20x5ml' else 'g'
                    assert f'kr per 100 {unit}, ved laveste pris (uten frakt)' in price.inner_text()
                    price.scroll_into_view_if_needed()
                    price.screenshot(path=str(out / f'{name}-{width}-unit-price.png'))
                    page.evaluate('window.scrollTo(0, 0)')
            if name.startswith('lens-breadcrumb-') or name == 'gold-focus-dailies-180pk':
                nodes = [
                    node for block in page.locator('script[type="application/ld+json"]').all_text_contents()
                    for data in [json.loads(block)] for node in data.get('@graph', [data])
                ]
                crumbs, = [node for node in nodes if node.get('@type') == 'BreadcrumbList']
                items = crumbs['itemListElement']
                visible = page.locator('p.breadcrumb').inner_text()
                assert [item['name'] for item in items] == [part.strip() for part in visible.split('›')]
                assert items[-1]['item'] == page.locator('link[rel="canonical"]').get_attribute('href')
            if name == 'biofinity-historical-family-price':
                panel = page.locator('.price-insight-panel[data-pack="3"]')
                assert panel.is_visible()
                archived_label = panel.locator('.price-insight-label').inner_text()
                if 'Snitt av laveste varepriser' in archived_label:
                    assert ' av ' in archived_label and panel.locator('.price-insight-trend').count() == 0
                else:
                    assert 'Snitt laveste pris nå' in archived_label
                panel.screenshot(path=str(out / f'{name}-{width}-archived.png'), animations='disabled')
                page.locator('button.insight-tab[data-pack="6"]').click()
                fresh = page.locator('.price-insight-panel[data-pack="6"]')
                assert fresh.is_visible()
                assert fresh.locator('.price-insight-label').is_visible()
                fresh.screenshot(path=str(out / f'{name}-{width}-current.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'image-biotrue-presbyopia-90':
                canonical = page.locator('link[rel="canonical"]').get_attribute('href')
                assert canonical == 'https://kontaktlinser.no/' + path
                assert page.locator('h1').inner_text() == 'Biotrue ONEday for Presbyopia 90-pack'
                assert '40000573_20.jpg' not in page.content()
                image = page.locator('.hero-product-image')
                assert image.is_visible()
                assert image.locator('img').count() or image.inner_text() == 'BI'
            if name.startswith(('gsc-pilot-round-5-', 'gsc-pilot-round-8-', 'gsc-jan1-dailies-', 'gsc-jan1-cooper-')) or name in (
                'gold-focus-dailies-90pk',
                'schema-air-optix-night-day',
                'gsc-biofinity-6',
                'gsc-biofinity-xr-6',
                'gold-final-everclear-elite-5pk',
                'bl-ultra-6pk',
                'gsc-acuvue-moist-30',
                'gsc-biotrue-oneday-90',
                'interval-oasys-toric',
                'gsc-proclear-sphere-6',
                'gsc-myday-90',
                'gsc-dailies-aquacomfort-180',
                'gold-final-everclear-elite-180pk',
                'image-biotrue-presbyopia-90',
                'gsc-myday-multifocal-30',
                'gsc-biofinity-toric-6',
                'aquacomfort-mf',
                'gsc-acuvue-oasys-1day-toric-30',
                'gold-final-eyexpert-natural-30pk',
                'gold-final-everclear-adm-90pk',
                'gold-final-everclear-ultimate1-90pk',
                'gold-final-everclear-ultimate1-astigmatism-30pk',
                'gold-final-everclear-ultimate30-astigmatism-3pk',
            ):
                canonical = page.locator('link[rel="canonical"]').get_attribute('href')
                assert canonical == 'https://kontaktlinser.no/' + path
                h1 = page.locator('h1').inner_text()
                description = page.locator('meta[name="description"]').get_attribute('content')
                assert h1 in page.title() and description.startswith(h1)
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == description
                if 'Ingen ferske priser' not in description:
                    assert 'uten frakt' in description
                    if 'Pris og tilgjengelighet' not in page.title():
                        assert 'Laveste pris' in description
            if name in {'gsc-acuvue-oasys-1day-toric-30', 'editorial-acuvue-oasys-toric-90'}:
                description = page.locator('.kz > h2 + p').first
                assert description.inner_text() == (
                    'Acuvue Oasys 1-Day for Astigmatism er en torisk dagslinse. '
                    'Acuvue Oasys 2-Week for Astigmatism er en egen gjenbrukslinse '
                    'med 14 dagers bytteintervall ved dagbruk.'
                )
                assert 'vanlige (månedlige)' not in page.content()
                description.screenshot(path=str(out / f'{name}-{width}-description.png'))
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'home-metadata':
                title = 'Kontaktlinser – Sammenlign priser og finn billige linser'
                description = (
                    'Finn billige kontaktlinser fra norske nettbutikker. '
                    'Uavhengig prissammenligning med daglig oppdaterte priser. Først lansert i 2009.'
                )
                assert page.title() == title
                assert page.locator('meta[name="description"]').get_attribute('content') == description
                assert page.locator('meta[property="og:title"]').get_attribute('content') == title
                assert page.locator('meta[property="og:description"]').get_attribute('content') == description
                assert page.locator('meta[property="og:site_name"]').get_attribute('content') == 'Kontaktlinser.no'
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
            page.screenshot(path=str(out / f'{name}-{width}-top.png'), animations='disabled')
            if name == 'gold-freshlook-oneday-30pk':
                assert page.locator('h1').inner_text() == 'FreshLook ONE-DAY 10-pack'
                image = page.locator('.own-illustration-visual img')
                assert image.count() == 1 and image.is_visible()
                image.scroll_into_view_if_needed()
                image.evaluate('(img) => img.decode()')
                image.screenshot(path=str(out / f'{name}-{width}-illustration.png'), animations='disabled')
                annual = page.locator('[data-annual-cost]')
                annual.locator('details > summary').click()
                assert '74 esker à 10 linser' in annual.inner_text()
                annual.screenshot(path=str(out / f'{name}-{width}-annual.png'), animations='disabled')
                annual.locator('details > summary').click()
            if name == 'commercial-price-study':
                comparison = page.get_by_role('link', name='Sammenlign dagens priser på kontaktlinser', exact=True)
                assert comparison.count() == 1 and comparison.is_visible()
                href = comparison.get_attribute('href')
                assert href == '/billige-linser-pa-nett/'
                assert page.request.get(origin + href).status == 200
                comparison.locator('..').screenshot(path=str(out / f'{name}-{width}-link.png'), animations='disabled')
            if name == 'gsc-cost-guide-examples':
                import re
                assert page.title() == 'Hva koster kontaktlinser? | Kontaktlinser.no'
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/guide/hva-koster-kontaktlinser/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                examples = page.locator('.guide-price-examples')
                count = 0
                for pid, href, product_name in (
                    ('biofinity-6pk', '/kontaktlinser/biofinity/biofinity-6-pack/', 'Biofinity 6-pack'),
                    ('acuvue-moist-30pk', '/kontaktlinser/acuvue/1-day-acuvue-moist-30-pack/', '1-Day Acuvue Moist 30-pack'),
                ):
                    target = page.request.get(origin + href)
                    assert target.status == 200
                    summary = re.search(r'<section class="product-ai-summary".*?</section>', target.text(), re.S)
                    row = examples.locator(f'[data-guide-price-product="{pid}"]')
                    if not summary:
                        assert row.count() == 0
                        continue
                    price = re.search(r'<strong>([^<]+ kr uten frakt)</strong>', summary[0])
                    assert price and row.count() == 1 and row.is_visible()
                    assert row.get_by_role('link', name=product_name, exact=True).get_attribute('href') == href
                    assert row.locator('.guide-example-price').inner_text() == 'Fra ' + price[1]
                    stamp = re.search(r'<time datetime="([^"]+)">', summary[0])
                    assert stamp and row.locator('time').get_attribute('datetime') == stamp[1]
                    count += 1
                assert examples.count() == (1 if count else 0)
                if count:
                    assert examples.locator('[data-guide-price-product]').count() == count
                    assert 'Sammenlign alltid samme produkt og pakning.' in examples.inner_text()
                    examples.scroll_into_view_if_needed()
                    examples.screenshot(path=str(out / f'{name}-{width}-examples.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'gsc-purchase-guide-intent':
                assert page.title() == "Bestille linser på nett – Slik går du frem | Kontaktlinser.no"
                description = page.locator('meta[name="description"]').get_attribute('content')
                assert description == "Skal du bestille kontaktlinser på nett? Finn riktig produkt og pakning, sammenlign varepriser uten frakt og fullfør kjøpet hos nettbutikken du velger."
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == description
                assert page.locator('h1').inner_text() == 'Hvordan kjøpe kontaktlinser på nett'
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/guide/hvordan-kjope-kontaktlinser-pa-nett/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                link = page.get_by_role('link', name='Sammenlign varepriser uten frakt', exact=True)
                assert link.count() == 1 and link.is_visible()
                href = link.get_attribute('href')
                assert href == '/billige-linser-pa-nett/'
                target = page.request.get(origin + href)
                assert target.status == 200 and '<h1>Billige linser på nett' in target.text()
                step = link.locator('..')
                assert 'samme produkt og pakning' in step.inner_text()
                assert 'Sjekk frakt og totalbeløp før du bestiller.' in step.inner_text()
                step.scroll_into_view_if_needed()
                step.locator('..').screenshot(path=str(out / f'{name}-{width}-steps.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'gsc-everclear-elite-pack-links':
                assert page.locator('h1').inner_text() == 'everclear'
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/merke/everclear/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                hero = page.locator('.hero-copy')
                assert 'Velg everclear ELITE:' in hero.inner_text()
                for n in (5, 30, 90, 180):
                    href = f'/kontaktlinser/everclear/everclear-elite-{n}-pack/'
                    link = hero.locator(f'a[href="{href}"]')
                    assert link.count() == 1 and link.is_visible()
                    assert link.inner_text() == f'{n}-pakning'
                    target = page.request.get(origin + href)
                    assert target.status == 200 and f'<h1>everclear ELITE {n}-pack</h1>' in target.text()
                card = page.locator('#product-list .product-tile').filter(has=page.locator('a[href="/kontaktlinser/everclear/everclear-elite-90-pack/"]'))
                assert card.count() == 1
                card.scroll_into_view_if_needed()
                assert 'everclear ELITE 90-pack' in card.inner_text()
                image = card.locator('.product-tile-image img')
                assert image.count() == 1 and image.is_visible()
                image.scroll_into_view_if_needed()
                # Offscreen cards are lazy; require the actual image to finish loading before capture.
                image.evaluate("(img) => { img.loading = 'eager'; }")
                source = image.get_attribute('src')
                assert source and source.startswith('/static/immutable/')
                image_response = page.request.get(origin + source)
                assert image_response.status == 200 and image_response.headers.get('content-type', '').startswith('image/')
                page.wait_for_function("(src) => Array.from(document.images).some(i => i.getAttribute('src') === src && i.complete && i.naturalWidth > 0)", arg=source, timeout=15000)
                assert image.evaluate('(img) => img.complete && img.naturalWidth > 0')
                image.evaluate('(img) => img.decode()')
                card.screenshot(path=str(out / f'{name}-{width}-product-card.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')

            if name == 'gsc-eyeq-brand-intent':
                import re
                assert page.title() == "EyeQ linser – Produktoversikt og priser | Kontaktlinser.no"
                description = page.locator('meta[name="description"]').get_attribute('content')
                assert description == "Finn EyeQ-navnet ditt og se tilknyttede linser. Sammenlign varepriser uten frakt for den oppgitte pakningen når tilbud finnes."
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == description
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/merke/eyeq/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                assert page.locator('h1').inner_text() == 'EyeQ kontaktlinser'
                assert page.locator('.hero-copy > p:not(.brand-hero-subtitle)').first.inner_text() == "Velg EyeQ-navnet ditt i oversikten. Vareprisene uten frakt gjelder produktene og pakningene som er oppgitt, ikke direkte tilbud på EyeQ-pakninger."
                cards = page.locator('#product-list .product-tile')
                assert cards.count() > 0
                for slug, product_href, product_name, suffix in (
                    ('eyeq-24-xr', '/kontaktlinser/biofinity/biofinity-xr-3-pack/', 'Biofinity XR 3-pack', 'xr-3-card'),
                    ('eyeq-24', '/kontaktlinser/biofinity/biofinity-6-pack/', 'Biofinity 6-pack', 'monthly-6-card'),
                    ('eyeq-one-day-classic', '/kontaktlinser/biomedics/biomedics-1day-extra-30-pack/', 'Biomedics 1 day Extra 30-pack', 'daily-30-card'),
                ):
                    href = f'/private-label/{slug}/'
                    card = cards.filter(has=page.locator(f'a.product-tile-name-link[href="{href}"]'))
                    assert card.count() == 1
                    mapped = card.locator(f'a.product-tile-manufacturer[href="{product_href}"]')
                    assert mapped.count() == 1 and mapped.inner_text() == '= ' + product_name
                    alias = page.request.get(origin + href)
                    product = page.request.get(origin + product_href)
                    assert alias.status == product.status == 200
                    assert f'<link rel="canonical" href="https://kontaktlinser.no{href}">' in alias.text()
                    assert f'<link rel="canonical" href="https://kontaktlinser.no{product_href}">' in product.text()
                    summary = re.search(r'<section class="product-ai-summary(?: fallback)?".*?</section>', product.text(), re.S)
                    assert summary
                    price = re.search(r'<strong>([^<]+ kr uten frakt)</strong>', summary[0])
                    if price:
                        assert 'ekskl. frakt' in card.locator('.product-tile-price-label-default').text_content()
                        assert card.locator('.product-tile-price-number').inner_text().strip() == price[1].removesuffix(' kr uten frakt').strip()
                    else:
                        assert 'product-ai-summary fallback' in summary[0] and 'ingen ferske priser' in summary[0]
                        assert 'Ingen tilbud tilgjengelig' in card.inner_text()
                        assert card.locator('.product-tile-price-number').count() == 0
                    card.scroll_into_view_if_needed()
                    image = card.locator('.product-tile-image img')
                    if image.count():
                        image.scroll_into_view_if_needed()
                        image.evaluate("(img) => { img.loading = 'eager'; }")
                        source = image.get_attribute('src')
                        assert source
                        page.wait_for_function("(src) => Array.from(document.images).some(i => i.getAttribute('src') === src && i.complete && i.naturalWidth > 0)", arg=source, timeout=15000)
                        image.evaluate('(img) => img.decode()')
                    card.screenshot(path=str(out / f'{name}-{width}-{suffix}.png'), animations='disabled')
                explainer = page.locator('.private-label-explainer')
                assert "EyeQ-navn vises her med tilknyttet produktnavn og pakningsstørrelse." in explainer.inner_text()
                explainer.scroll_into_view_if_needed()
                explainer.screenshot(path=str(out / f'{name}-{width}-explainer.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'gsc-iwear-brand-intent':
                assert page.title() == "iWear linser – Produktoversikt og priser | Kontaktlinser.no"
                description = page.locator('meta[name="description"]').get_attribute('content')
                assert description == "Finn iWear-navnet ditt og se tilknyttede produkter. Når tilbud finnes, sammenlign varepriser uten frakt fra norske nettbutikker."
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == description
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/merke/iwear/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                assert page.locator('h1').inner_text() == 'iWear kontaktlinser'
                assert "Velg iWear-navnet ditt i oversikten. Vareprisene uten frakt gjelder de tilknyttede produktene når tilbud finnes." in page.locator('.hero-copy').inner_text()
                cards = page.locator('#product-list .product-tile')
                assert cards.count() > 0
                for slug, product_href, suffix in (
                    ('iwear-fresh', '/kontaktlinser/proclear/proclear-1-day-30-pack/', 'fresh-card'),
                    ('iwear-oxygen-astigmatism-xr-6-pack', '/kontaktlinser/biofinity/biofinity-xr-toric-6-pack/', 'xr-card'),
                ):
                    href = f'/private-label/{slug}/'
                    card = cards.filter(has=page.locator(f'a.product-tile-name-link[href="{href}"]'))
                    assert card.count() == 1
                    assert card.locator(f'a.product-tile-manufacturer[href="{product_href}"]').count() == 1
                    card.scroll_into_view_if_needed()
                    image = card.locator('.product-tile-image img')
                    if image.count():
                        image.scroll_into_view_if_needed()
                        image.evaluate("(img) => { img.loading = 'eager'; }")
                        source = image.get_attribute('src')
                        assert source
                        page.wait_for_function("(src) => Array.from(document.images).some(i => i.getAttribute('src') === src && i.complete && i.naturalWidth > 0)", arg=source, timeout=15000)
                        image.evaluate('(img) => img.decode()')
                    assert page.request.get(origin + href).status == 200
                    assert page.request.get(origin + product_href).status == 200
                    card.screenshot(path=str(out / f'{name}-{width}-{suffix}.png'), animations='disabled')
                explainer = page.locator('.private-label-explainer')
                assert "iWear-navn koblet til eksisterende katalogprodukter" in explainer.inner_text()
                explainer.scroll_into_view_if_needed()
                explainer.screenshot(path=str(out / f'{name}-{width}-explainer.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'gsc-easyvision-brand-intent':
                assert page.title() == "Easyvision linser – Produktoversikt og priser | Kontaktlinser.no"
                description = page.locator('meta[name="description"]').get_attribute('content')
                assert description == "Finn Easyvision-navnet ditt og se tilknyttede katalogprodukter. Når tilbud finnes, gjelder vareprisene disse produktene, uten frakt."
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == description
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/merke/easyvision/'
                assert page.locator('h1').inner_text() == 'Easyvision kontaktlinser'
                assert "Velg Easyvision-navnet ditt i oversikten. Vareprisene uten frakt gjelder de tilknyttede katalogproduktene, ikke direkte tilbud på Easyvision-pakninger." in page.locator('.hero-copy').inner_text()
                card = page.locator('#product-list .product-tile').first
                assert card.count() == 1
                card.scroll_into_view_if_needed()
                assert 'Easyvision' in card.inner_text()
                assert card.locator('a[href^="/private-label/"]').count() >= 1
                assert card.locator('a[href^="/kontaktlinser/"]').count() >= 1
                card.screenshot(path=str(out / f'{name}-{width}-product-card.png'), animations='disabled')
                explainer = page.locator('.private-label-explainer')
                assert "Easyvision-navn koblet til eksisterende katalogprodukter" in explainer.inner_text()
                explainer.scroll_into_view_if_needed()
                explainer.screenshot(path=str(out / f'{name}-{width}-explainer.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'gsc-eyexpert-brand-intent':
                assert page.title() == "Eyexpert linser – Pris og produktoversikt | Kontaktlinser.no"
                description = page.locator('meta[name="description"]').get_attribute('content')
                assert description == "Se Eyexpert Natural 30-pack med produktinformasjon, pakningsstørrelse og varepris uten frakt når tilbud er tilgjengelige."
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == description
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/merke/eyexpert/'
                assert page.locator('h1').inner_text() == 'Eyexpert'
                link = page.locator('.hero-copy p a[href="/kontaktlinser/eyexpert/eyexpert-natural-30-pack/"]')
                assert link.count() == 1 and link.is_visible()
                assert link.inner_text() == 'Eyexpert Natural 30-pack'
                card = page.locator('#product-list .product-tile')
                assert card.count() == 1
                card.scroll_into_view_if_needed()
                assert 'Eyexpert Natural 30-pack' in card.inner_text()
                card.screenshot(path=str(out / f'{name}-{width}-product-card.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'gsc-acuvue-brand-intent':
                assert page.title() == "Acuvue linser – Sammenlign priser | Kontaktlinser.no"
                intro = page.locator('.hero-copy > p:not(.brand-hero-subtitle)').first.inner_text()
                assert intro == "Finn Acuvue-linser i produktoversikten. Sammenlign varepriser uten frakt for samme produkt og pakning hos norske nettbutikker når tilbud finnes."
                assert page.locator('meta[name="description"]').get_attribute('content') == intro
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == intro
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/merke/acuvue/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                assert page.locator('h1').inner_text() == 'Acuvue'
                cards = page.locator('#product-list .product-tile')
                assert cards.count() > 0
                for href, expected_name, suffix in (
                    ('/kontaktlinser/acuvue/acuvue-oasys-6-pack/', 'Acuvue Oasys 6-pack', 'oasys-6-card'),
                    ('/kontaktlinser/acuvue/1-day-acuvue-moist-30-pack/', '1-Day Acuvue Moist 30-pack', 'moist-30-card'),
                ):
                    card = cards.filter(has=page.locator(f'a.product-tile-name-link[href="{href}"]'))
                    assert card.count() == 1 and expected_name in card.inner_text()
                    assert 'ekskl. frakt' in card.locator('.product-tile-price-label-default').text_content()
                    assert card.locator('.product-tile-price-number').is_visible()
                    card.scroll_into_view_if_needed()
                    image = card.locator('.product-tile-image img')
                    if image.count():
                        image.scroll_into_view_if_needed()
                        image.evaluate("(img) => { img.loading = 'eager'; }")
                        source = image.get_attribute('src')
                        assert source
                        page.wait_for_function("(src) => Array.from(document.images).some(i => i.getAttribute('src') === src && i.complete && i.naturalWidth > 0)", arg=source, timeout=15000)
                        image.evaluate('(img) => img.decode()')
                    assert page.request.get(origin + href).status == 200
                    card.screenshot(path=str(out / f'{name}-{width}-{suffix}.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'gsc-biofinity-brand-intent':
                import re
                assert page.title() == "Biofinity linser – Sammenlign priser | Kontaktlinser.no"
                intro = page.locator('.hero-copy > p:not(.brand-hero-subtitle)').first.inner_text()
                assert intro == "Finn Biofinity-linser i produktoversikten. Sammenlign varepriser uten frakt for samme produkt og pakning hos norske nettbutikker når tilbud finnes."
                assert page.locator('meta[name="description"]').get_attribute('content') == intro
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == intro
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/merke/biofinity/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                assert page.locator('h1').inner_text() == 'Biofinity'
                assert page.locator('a.brand-serie-card[href="/serie/biofinity/"]').count() == 1
                assert page.locator('a.brand-serie-card[href="/serie/biofinity-xr/"]').count() == 1
                cards = page.locator('#product-list .product-tile')
                assert cards.count() > 0
                for href, expected_name, suffix in (
                    ('/kontaktlinser/biofinity/biofinity-6-pack/', 'Biofinity 6-pack', 'sphere-6-card'),
                    ('/kontaktlinser/biofinity/biofinity-xr-3-pack/', 'Biofinity XR 3-pack', 'xr-3-card'),
                    ('/kontaktlinser/biofinity/biofinity-multifocal-toric-3-pack/', 'Biofinity Toric Multifocal 3-pack', 'toric-multifocal-3-card'),
                ):
                    card = cards.filter(has=page.locator(f'a.product-tile-name-link[href="{href}"]'))
                    assert card.count() == 1 and expected_name in card.inner_text()
                    product = page.request.get(origin + href)
                    assert product.status == 200
                    summary = re.search(r'<section class="product-ai-summary(?: fallback)?".*?</section>', product.text(), re.S)
                    assert summary
                    price = re.search(r'<strong>([^<]+ kr uten frakt)</strong>', summary[0])
                    if price:
                        assert 'ekskl. frakt' in card.locator('.product-tile-price-label-default').text_content()
                        assert card.locator('.product-tile-price-number').is_visible()
                        assert card.locator('.product-tile-price-number').inner_text().strip() == price[1].removesuffix(' kr uten frakt').strip()
                    else:
                        assert 'product-ai-summary fallback' in summary[0] and 'ingen ferske priser' in summary[0]
                        assert 'Ingen tilbud tilgjengelig' in card.inner_text()
                        assert card.locator('.product-tile-price-number').count() == 0
                    card.scroll_into_view_if_needed()
                    image = card.locator('.product-tile-image img')
                    if image.count():
                        image.scroll_into_view_if_needed()
                        image.evaluate("(img) => { img.loading = 'eager'; }")
                        source = image.get_attribute('src')
                        assert source
                        page.wait_for_function("(src) => Array.from(document.images).some(i => i.getAttribute('src') === src && i.complete && i.naturalWidth > 0)", arg=source, timeout=15000)
                        image.evaluate('(img) => img.decode()')
                    card.screenshot(path=str(out / f'{name}-{width}-{suffix}.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'gsc-proclear-brand-intent':
                import re
                assert page.title() == "Proclear linser – Sammenlign priser | Kontaktlinser.no"
                intro = page.locator('.hero-copy > p:not(.brand-hero-subtitle)').first.inner_text()
                assert intro == "Finn Proclear-linser i produktoversikten. Sammenlign varepriser uten frakt for samme produkt og pakning hos norske nettbutikker når tilbud finnes."
                assert page.locator('meta[name="description"]').get_attribute('content') == intro
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == intro
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/merke/proclear/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                assert page.locator('h1').inner_text() == 'Proclear'
                assert page.locator('a.brand-serie-card[href="/serie/proclear/"]').count() == 1
                assert page.locator('a.brand-serie-card[href="/serie/proclear-1day/"]').count() == 1
                assert page.locator('a.brand-serie-card[href="/serie/proclear-xr/"]').count() == 1
                cards = page.locator('#product-list .product-tile')
                assert cards.count() > 0
                for href, expected_name, suffix in (
                    ('/kontaktlinser/proclear/proclear-sphere-6-pack/', 'Proclear Sphere 6-pack', 'sphere-6-card'),
                    ('/kontaktlinser/proclear/proclear-1-day-90-pack/', 'Proclear 1 day 90-pack', 'daily-90-card'),
                    ('/kontaktlinser/proclear/proclear-multifocal-toric-3-pack/', 'Proclear Multifocal Toric 3-pack', 'toric-multifocal-3-card'),
                ):
                    card = cards.filter(has=page.locator(f'a.product-tile-name-link[href="{href}"]'))
                    assert card.count() == 1 and expected_name in card.inner_text()
                    product = page.request.get(origin + href)
                    assert product.status == 200
                    assert f'<link rel="canonical" href="https://kontaktlinser.no{href}">' in product.text()
                    summary = re.search(r'<section class="product-ai-summary(?: fallback)?".*?</section>', product.text(), re.S)
                    assert summary
                    price = re.search(r'<strong>([^<]+ kr uten frakt)</strong>', summary[0])
                    if price:
                        assert 'ekskl. frakt' in card.locator('.product-tile-price-label-default').text_content()
                        assert card.locator('.product-tile-price-number').is_visible()
                        assert card.locator('.product-tile-price-number').inner_text().strip() == price[1].removesuffix(' kr uten frakt').strip()
                    else:
                        assert 'product-ai-summary fallback' in summary[0] and 'ingen ferske priser' in summary[0]
                        assert 'Ingen tilbud tilgjengelig' in card.inner_text()
                        assert card.locator('.product-tile-price-number').count() == 0
                    card.scroll_into_view_if_needed()
                    image = card.locator('.product-tile-image img')
                    if image.count():
                        image.scroll_into_view_if_needed()
                        image.evaluate("(img) => { img.loading = 'eager'; }")
                        source = image.get_attribute('src')
                        assert source
                        page.wait_for_function("(src) => Array.from(document.images).some(i => i.getAttribute('src') === src && i.complete && i.naturalWidth > 0)", arg=source, timeout=15000)
                        image.evaluate('(img) => img.decode()')
                    card.screenshot(path=str(out / f'{name}-{width}-{suffix}.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'gsc-clearlii-brand-intent':
                import re
                assert page.title() == "Clearlii linser – Sammenlign priser | Kontaktlinser.no"
                intro = page.locator('.hero-copy > p:not(.brand-hero-subtitle)').first.inner_text()
                assert intro == "Se Clearlii-linser og pakningsstørrelser. Sammenlign varepriser uten frakt hos norske nettbutikker for samme produkt og pakning når tilbud finnes."
                assert page.locator('meta[name="description"]').get_attribute('content') == intro
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == intro
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/merke/clearlii/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                assert page.locator('h1').inner_text() == 'Clearlii'
                cards = page.locator('#product-list .product-tile')
                assert cards.count() > 0
                for href, expected_name, suffix in (
                    ('/kontaktlinser/clearlii/clearlii-daily-30-pack/', 'Clearlii Daily 30-pack', 'daily-30-card'),
                    ('/kontaktlinser/clearlii/clearlii-daily-90-pack/', 'Clearlii Daily 90-pack', 'daily-90-card'),
                    ('/kontaktlinser/clearlii/clearlii-hydrogel-manedslinser-6-pack/', 'Clearlii Hydrogel Månedslinser 6-pack', 'monthly-6-card'),
                    ('/kontaktlinser/clearlii/clearlii-vitamin-30-pack/', 'Clearlii Vitamin 30-pack', 'vitamin-30-card'),
                ):
                    card = cards.filter(has=page.locator(f'a.product-tile-name-link[href="{href}"]'))
                    assert card.count() == 1 and expected_name in card.inner_text()
                    product = page.request.get(origin + href)
                    assert product.status == 200
                    assert f'<link rel="canonical" href="https://kontaktlinser.no{href}">' in product.text()
                    summary = re.search(r'<section class="product-ai-summary(?: fallback)?".*?</section>', product.text(), re.S)
                    assert summary
                    price = re.search(r'<strong>([^<]+ kr uten frakt)</strong>', summary[0])
                    if price:
                        assert 'ekskl. frakt' in card.locator('.product-tile-price-label-default').text_content()
                        assert card.locator('.product-tile-price-number').is_visible()
                        assert card.locator('.product-tile-price-number').inner_text().strip() == price[1].removesuffix(' kr uten frakt').strip()
                    else:
                        assert 'product-ai-summary fallback' in summary[0] and 'ingen ferske priser' in summary[0]
                        assert 'Ingen tilbud tilgjengelig' in card.inner_text()
                        assert card.locator('.product-tile-price-number').count() == 0
                    card.scroll_into_view_if_needed()
                    image = card.locator('.product-tile-image img')
                    if image.count():
                        image.scroll_into_view_if_needed()
                        image.evaluate("(img) => { img.loading = 'eager'; }")
                        source = image.get_attribute('src')
                        assert source
                        page.wait_for_function("(src) => Array.from(document.images).some(i => i.getAttribute('src') === src && i.complete && i.naturalWidth > 0)", arg=source, timeout=15000)
                        image.evaluate('(img) => img.decode()')
                    card.screenshot(path=str(out / f'{name}-{width}-{suffix}.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'gsc-biotrue-brand-intent':
                import re
                assert page.title() == "Biotrue linser – Sammenlign priser | Kontaktlinser.no"
                intro = page.locator('.hero-copy > p:not(.brand-hero-subtitle)').first.inner_text()
                assert intro == "Se Biotrue ONEday-linser og pakningsstørrelser. Sammenlign varepriser uten frakt for samme produkt og pakning hos norske nettbutikker når tilbud finnes."
                assert page.locator('meta[name="description"]').get_attribute('content') == intro
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == intro
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/merke/biotrue/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                assert page.locator('h1').inner_text() == 'Biotrue'
                cards = page.locator('#product-list .product-tile')
                assert page.locator('a.brand-serie-card[href="/serie/biotrue-oneday/"]').count() == 1
                assert cards.count() >= 5
                for href, expected_name, suffix in (
                    ('/kontaktlinser/biotrue/biotrue-oneday-30-pack/', 'Biotrue ONEday 30-pack', '30pk-card'),
                    ('/kontaktlinser/biotrue/biotrue-oneday-for-astigmatism-30-pack/', 'Biotrue ONEday for Astigmatism 30-pack', 'astigmatism-30pk-card'),
                    ('/kontaktlinser/biotrue/biotrue-oneday-for-presbyopia-30-pack/', 'Biotrue ONEday for Presbyopia 30-pack', 'presbyopia-30pk-card'),
                    ('/kontaktlinser/biotrue/biotrue-oneday-90-pack/', 'Biotrue ONEday 90-pack', '90pk-card'),
                    ('/kontaktlinser/biotrue/biotrue-oneday-for-presbyopia-90-pack/', 'Biotrue ONEday for Presbyopia 90-pack', 'presbyopia-90pk-card'),
                ):
                    card = cards.filter(has=page.locator(f'a.product-tile-name-link[href="{href}"]'))
                    assert card.count() == 1 and expected_name in card.inner_text()
                    product = page.request.get(origin + href)
                    assert product.status == 200
                    assert f'<link rel="canonical" href="https://kontaktlinser.no{href}">' in product.text()
                    summary = re.search(r'<section class="product-ai-summary(?: fallback)?".*?</section>', product.text(), re.S)
                    assert summary
                    price = re.search(r'<strong>([^<]+ kr uten frakt)</strong>', summary[0])
                    if price:
                        assert 'ekskl. frakt' in card.locator('.product-tile-price-label-default').text_content()
                        assert card.locator('.product-tile-price-number').is_visible()
                        assert card.locator('.product-tile-price-number').inner_text().strip() == price[1].removesuffix(' kr uten frakt').strip()
                    else:
                        assert 'product-ai-summary fallback' in summary[0] and 'ingen ferske priser' in summary[0]
                        assert 'Ingen tilbud tilgjengelig' in card.inner_text()
                        assert card.locator('.product-tile-price-number').count() == 0
                    card.scroll_into_view_if_needed()
                    image = card.locator('.product-tile-image img')
                    if image.count():
                        image.scroll_into_view_if_needed()
                        image.evaluate("(img) => { img.loading = 'eager'; }")
                        source = image.get_attribute('src')
                        assert source
                        page.wait_for_function("(src) => Array.from(document.images).some(i => i.getAttribute('src') === src && i.complete && i.naturalWidth > 0)", arg=source, timeout=15000)
                        image.evaluate('(img) => img.decode()')
                    card.screenshot(path=str(out / f'{name}-{width}-{suffix}.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')

            if name == 'gsc-biomedics-brand-intent':
                import re
                assert page.title() == "Biomedics linser – Sammenlign priser | Kontaktlinser.no"
                intro = page.locator('.hero-copy > p:not(.brand-hero-subtitle)').first.inner_text()
                assert intro == "Se Biomedics 1 day Extra, 1 day Extra Toric, 55 Evolution og Toric. Sammenlign varepriser uten frakt for samme produkt og pakning når tilbud finnes."
                assert page.locator('meta[name="description"]').get_attribute('content') == intro
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == intro
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/merke/biomedics/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                assert page.locator('h1').inner_text() == 'Biomedics'
                cards = page.locator('#product-list .product-tile')
                assert page.locator('a.brand-serie-card[href="/serie/biomedics-1day-xtra/"]').count() == 1
                assert page.locator('a.brand-serie-card[href="/serie/biomedics/"]').count() == 1
                assert cards.count() == 5
                for href, expected_name, suffix in (
                    ('/kontaktlinser/biomedics/biomedics-55-evolution-6-pack/', 'Biomedics 55 Evolution 6-pack', 'evolution-6-card'),
                    ('/kontaktlinser/biomedics/biomedics-1day-extra-30-pack/', 'Biomedics 1 day Extra 30-pack', 'extra-30-card'),
                    ('/kontaktlinser/biomedics/biomedics-1day-extra-90-pack/', 'Biomedics 1 day Extra 90-pack', 'extra-90-card'),
                    ('/kontaktlinser/biomedics/biomedics-1day-extra-toric-30-pack/', 'Biomedics 1 day Extra Toric 30-pack', 'extra-toric-30-card'),
                    ('/kontaktlinser/biomedics/biomedics-toric-6-pack/', 'Biomedics Toric 6-pack', 'toric-6-card'),
                ):
                    card = cards.filter(has=page.locator(f'a.product-tile-name-link[href="{href}"]'))
                    assert card.count() == 1 and expected_name in card.inner_text()
                    product = page.request.get(origin + href)
                    assert product.status == 200
                    assert f'<link rel="canonical" href="https://kontaktlinser.no{href}">' in product.text()
                    summary = re.search(r'<section class="product-ai-summary(?: fallback)?".*?</section>', product.text(), re.S)
                    assert summary
                    price = re.search(r'<strong>([^<]+ kr uten frakt)</strong>', summary[0])
                    if price:
                        assert 'ekskl. frakt' in card.locator('.product-tile-price-label-default').text_content()
                        assert card.locator('.product-tile-price-number').is_visible()
                        assert card.locator('.product-tile-price-number').inner_text().strip() == price[1].removesuffix(' kr uten frakt').strip()
                    else:
                        assert 'product-ai-summary fallback' in summary[0] and 'ingen ferske priser' in summary[0]
                        assert 'Ingen tilbud tilgjengelig' in card.inner_text()
                        assert card.locator('.product-tile-price-number').count() == 0
                    card.scroll_into_view_if_needed()
                    image = card.locator('.product-tile-image img')
                    if image.count():
                        image.scroll_into_view_if_needed()
                        image.evaluate("(img) => { img.loading = 'eager'; }")
                        source = image.get_attribute('src')
                        assert source
                        page.wait_for_function("(src) => Array.from(document.images).some(i => i.getAttribute('src') === src && i.complete && i.naturalWidth > 0)", arg=source, timeout=15000)
                        image.evaluate('(img) => img.decode()')
                    card.screenshot(path=str(out / f'{name}-{width}-{suffix}.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')

            if name == 'gsc-hydraluxe-series-intent':
                import re
                assert page.title() == "Acuvue Oasys 1-Day with HydraLuxe – Sammenlign priser"
                assert page.locator('.serie-hero-content > p').inner_text() == "I oversikten finner du Acuvue Oasys 1-Day with HydraLuxe i 30-, 90- og 180-pakninger og Acuvue Oasys 1-Day for Astigmatism i 30- og 90-pakninger. Sammenlign varepriser uten frakt for samme produkt og pakning når tilbud finnes."
                desc = "Acuvue Oasys 1-Day with HydraLuxe (30, 90, 180 linser) og for Astigmatism (30, 90). Sammenlign varepriser uten frakt for samme pakning."
                assert page.locator('meta[name="description"]').get_attribute('content') == desc
                assert page.locator('meta[property="og:description"]').get_attribute('content') == desc
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/serie/acuvue-oasys-1day-hydraluxe/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                assert page.locator('h1').inner_text() == 'Acuvue Oasys 1-Day with HydraLuxe-serien'
                cards = page.locator('.product-tile')
                assert cards.count() == 5
                for slug, pack in (
                    ('acuvue-oasys-1-day-with-hydraluxe-30-pack', 'sphere-30'),
                    ('acuvue-oasys-1-day-with-hydraluxe-90-pack', 'sphere-90'),
                    ('acuvue-oasys-1-day-with-hydraluxe-180-pack', 'sphere-180'),
                    ('acuvue-oasys-1-day-for-astigmatism-30-pack', 'toric-30'),
                    ('acuvue-oasys-1-day-for-astigmatism-90-pack', 'toric-90'),
                ):
                    href = '/kontaktlinser/acuvue/' + slug + '/'
                    card = cards.filter(has=page.locator(f'a.product-tile-name-link[href="{href}"]'))
                    assert card.count() == 1
                    assert card.locator(f'a.product-tile-cta[href="{href}"]').count() == 1
                    product = page.request.get(origin + href)
                    assert product.status == 200
                    assert f'<link rel="canonical" href="https://kontaktlinser.no{href}">' in product.text()
                    summary = re.search(r'<section class="product-ai-summary(?: fallback)?".*?</section>', product.text(), re.S)
                    assert summary
                    price = re.search(r'<strong>([^<]+ kr uten frakt)</strong>', summary[0])
                    if price:
                        assert 'ekskl. frakt' in card.locator('.product-tile-price-label-default').text_content()
                        assert card.locator('.product-tile-price-number').is_visible()
                        assert card.locator('.product-tile-price-number').inner_text().strip() == price[1].removesuffix(' kr uten frakt').strip()
                    else:
                        assert 'product-ai-summary fallback' in summary[0] and 'ingen ferske priser' in summary[0]
                        assert 'Ingen tilbud tilgjengelig' in card.inner_text()
                        assert card.locator('.product-tile-price-number').count() == 0
                    card.scroll_into_view_if_needed()
                    image = card.locator('.product-tile-image img')
                    if image.count():
                        image.evaluate("(img) => { img.loading = 'eager'; }")
                        image.evaluate('(img) => img.decode()')
                        assert image.evaluate('(img) => img.naturalWidth > 0')
                    card.screenshot(path=str(out / f'{name}-{width}-{pack}.png'), animations='disabled')
                table = page.locator('table.spec-table').filter(has_text='Fra pris (uten frakt)')
                assert table.is_visible() and table.locator('tbody tr').count() == 2
                table.scroll_into_view_if_needed()
                page.screenshot(path=str(out / f'{name}-{width}-table.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'gsc-colored-category-intent':
                assert page.title() == "Fargelinser – Sammenlign priser på fargede linser"
                intro = page.locator('.hero-copy > p').first.inner_text()
                assert intro == "Finn fargede linser (fargelinser) i oversikten. Sammenlign varepriser uten frakt hos norske nettbutikker for samme produkt og pakning når tilbud finnes."
                assert page.locator('meta[name="description"]').get_attribute('content') == intro
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('meta[property="og:description"]').get_attribute('content') == intro
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/kontaktlinser/fargede-linser/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                assert page.locator('h1').inner_text() == 'Fargede linser'
                cards = page.locator('#product-list .product-tile')
                assert cards.count() > 0
                for href, expected_name, suffix in (
                    ('/kontaktlinser/clearlab/clearcolor-1-day-phantom-2-pack/', 'clearcolor 1-day Phantom 2-pack', 'priced-card'),
                    ('/kontaktlinser/freshlook/freshlook-oneday-30-pack/', 'FreshLook ONE-DAY 10-pack', 'freshlook-card'),
                ):
                    card = cards.filter(has=page.locator(f'a.product-tile-name-link[href="{href}"]'))
                    assert card.count() == 1 and expected_name in card.inner_text()
                    assert 'ekskl. frakt' in card.locator('.product-tile-price-label-default').text_content()
                    assert card.locator('.product-tile-price-number').is_visible()
                    card.scroll_into_view_if_needed()
                    image = card.locator('.product-tile-image img')
                    if image.count():
                        image.scroll_into_view_if_needed()
                        image.evaluate("(img) => { img.loading = 'eager'; }")
                        source = image.get_attribute('src')
                        assert source
                        page.wait_for_function("(src) => Array.from(document.images).some(i => i.getAttribute('src') === src && i.complete && i.naturalWidth > 0)", arg=source, timeout=15000)
                        image.evaluate('(img) => img.decode()')
                    assert page.request.get(origin + href).status == 200
                    card.screenshot(path=str(out / f'{name}-{width}-{suffix}.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'daily-category-intent':
                assert page.locator('h1').inner_text() == 'Dagslinser'
                assert page.title() == 'Dagslinser (endagslinser) – Sammenlign priser'
                intro = page.locator('.hero-copy > p').first.inner_text()
                assert intro == 'Sammenlign priser på dagslinser (endagslinser) fra norske nettbutikker. Finn din linse og pakningsstørrelse, og se tilgjengelige varepriser uten frakt.'
                assert page.locator('meta[name="description"]').get_attribute('content') == intro
                assert page.locator('meta[property="og:description"]').get_attribute('content') == intro
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/kontaktlinser/dagslinser/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                cards = page.locator('#product-list .product-tile')
                assert cards.count() > 0
                cards.first.scroll_into_view_if_needed()
                cards.first.locator('img').first.evaluate('(img) => img.decode()')
                cards.first.screenshot(path=str(out / f'{name}-{width}-card.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'daily-category-guide':
                link = page.get_by_role('link', name='sammenligne priser på dagslinser', exact=True)
                assert link.count() == 1 and link.is_visible()
                assert link.get_attribute('href') == '/kontaktlinser/dagslinser/'
                assert page.request.get(origin + link.get_attribute('href')).status == 200
                link.locator('..').screenshot(path=str(out / f'{name}-{width}-link.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'solution-category-intent':
                assert page.locator('h1').inner_text() == 'Linsevæske'
                assert page.title() == 'Billig linsevæske på nett – Sammenlign priser | Kontaktlinser.no'
                intro = page.locator('.hero-copy > p').first.inner_text()
                assert intro == 'Sammenlign priser på linsevæsker og reisepakker fra norske nettbutikker. Se varepriser uten frakt og pris per 100 ml på produktsidene der det er relevant.'
                assert page.locator('meta[name="description"]').get_attribute('content') == intro
                assert page.locator('meta[property="og:description"]').get_attribute('content') == intro
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                assert page.locator('link[rel="canonical"]').get_attribute('href') == 'https://kontaktlinser.no/linsevaeske/'
                assert page.locator('meta[name="robots"][content*="noindex" i]').count() == 0
                link = page.locator('.hero-copy').get_by_role('link', name='Vedlikehold av kontaktlinser', exact=True)
                assert link.count() == 1 and link.is_visible()
                assert link.get_attribute('href') == '/guide/vedlikehold-av-kontaktlinser/'
                assert page.request.get(origin + link.get_attribute('href')).status == 200
                link.locator('..').screenshot(path=str(out / f'{name}-{width}-link.png'), animations='disabled')
                cards = page.locator('#product-list .product-tile')
                assert cards.count() > 0
                cards.first.scroll_into_view_if_needed()
                cards.first.locator('img').first.evaluate('(img) => img.decode()')
                cards.first.screenshot(path=str(out / f'{name}-{width}-card.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
            if name == 'interval-category':
                cards = page.locator('#product-list .product-tile')
                initial_count = cards.count()
                fortnightly_count = page.locator('#product-list .product-tile[data-replacement=fortnightly]').count()
                assert fortnightly_count >= 3
                intro = page.locator('.hero-copy > p').first.inner_text()
                assert intro == 'Sammenlign varepriser uten frakt på månedslinser og linser med kortere bytteintervall, for samme produkt og pakning når tilbud finnes.'
                assert page.title() == 'Billige månedslinser – Sammenlign priser | Kontaktlinser.no'
                assert page.locator('meta[property="og:title"]').get_attribute('content') == page.title()
                for slug, interval, label in (
                    ('acuvue-oasys-6-pack', 'fortnightly', 'Bytte: 14 dager'),
                    ('biofinity-6-pack', 'monthly', 'Bytte: månedlig'),
                ):
                    card = cards.filter(has=page.locator(f'.product-tile-name-link[href$="/{slug}/"]'))
                    assert card.count() == 1, slug
                    assert card.get_attribute('data-replacement') == interval, slug
                    # The existing responsive card can hide this text; verify its
                    # unchanged DOM value and inspect both real screenshots.
                    assert card.locator('.product-tile-category').text_content() == label, slug
                    assert card.locator('.product-tile-price-label-default').text_content() == 'Fra (ekskl. frakt)', slug
                    assert card.locator('.product-tile-price-number').count() == 1, slug
                    card.locator('img').first.evaluate('img => img.decode()')
                    card.screenshot(path=str(out / f'{name}-{width}-{slug}-card.png'), animations='disabled')
                page.evaluate('window.scrollTo(0, 0)')
                assert page.locator('meta[name="description"]').get_attribute('content') == intro
                assert page.locator('meta[property="og:description"]').get_attribute('content') == intro
                summary = page.locator('[aria-label="Om utvalget"]')
                assert f'{initial_count} produkter fra' in summary.inner_text()
                summary.screenshot(path=str(out / f'{name}-{width}-summary.png'), animations='disabled')
                if width == 390:
                    page.locator('#filter-trigger').click()
                dropdown = page.locator('[data-filter-dd="replacement"]')
                dropdown.locator('summary').click()
                dropdown.locator('[data-value="fortnightly"]').click()
                page.screenshot(path=str(out / f'{name}-{width}-filter.png'), animations='disabled')
                if width == 390:
                    page.locator('#sheet-show-count').click()
                else:
                    dropdown.locator('summary').click()
                visible = page.locator('#product-list .product-tile:visible')
                assert visible.count() == fortnightly_count
                assert visible.locator('text=Bytte: 14 dager').count() == fortnightly_count
                page.locator('.active-filter-chip[data-remove-group="replacement"]').click()
                assert visible.count() == initial_count
                assert visible.locator('text=Bytte: 7 dager').count() >= 2
            if name == 'interval-comparison':
                category_filters = page.locator('.budget-filters')
                assert category_filters.evaluate('el => el.scrollWidth <= el.clientWidth'), width
                category_filters.screenshot(path=str(out / f'{name}-{width}-category-filters.png'), animations='disabled')
                selector = page.locator('#budget-replacement')
                selector.select_option('daily')
                results = page.locator('#budget-products .product-tile:visible')
                assert results.count() > 0
                assert results.count() == results.locator('text=Bytte: daglig').count()
                page.screenshot(path=str(out / f'{name}-{width}-filter.png'), animations='disabled')
                selector.select_option('')
                search = page.locator('.budget-hero .search-input')
                search.fill('everclear plus 14 dager')
                suggestions = page.locator('.budget-hero .search-suggestion:visible')
                suggestions.first.wait_for()
                assert suggestions.count() == 2
                assert suggestions.locator('text=Bytte: 14 dager').count() == 2
                page.screenshot(path=str(out / f'{name}-{width}-search.png'), animations='disabled')
                search.press('Escape')
            if name in ('biofinity-historical-family-price', 'acuvue-series-price-source'):
                table = page.locator('table.spec-table').filter(has_text='Fra pris (uten frakt)')
                assert table.is_visible()
                for price in table.locator('a.series-price-source').all():
                    assert price.get_attribute('href').startswith('/kontaktlinser/')
                    assert price.locator('small').inner_text()
                table.locator('tbody tr').last.locator('td').last.scroll_into_view_if_needed()
                page.screenshot(path=str(out / f'{name}-{width}-price-table.png'), animations='disabled')
            if name == 'interval-family':
                table = page.locator('table.spec-table').filter(has_text='Bytteintervall')
                assert table.locator('td', has_text='7 dager').count() == 2
                assert 'Månedslinser' not in page.locator('.serie-facts').inner_text()
                table.scroll_into_view_if_needed()
                page.screenshot(path=str(out / f'{name}-{width}-table.png'), animations='disabled')
            if name.startswith('interval-oasys'):
                assert page.locator('.product-stage .hero-badge', has_text='Bytteintervall: 14 dager').is_visible()
            if name.startswith('gold-care-peroxide-'):
                notice = page.locator('.safety-notice')
                assert notice.is_visible(), (name, width, 'missing peroxide warning')
                notice.screenshot(path=str(out / f'{name}-{width}-safety.png'), animations='disabled')
                assert notice.evaluate('(e) => e.scrollWidth <= e.clientWidth + 1'), (name, width, 'warning overflow')
            details = page.locator('details.kz-accordion').filter(has=page.get_by_text('Produktspesifikasjoner', exact=True))
            if name.startswith('gold-care-'):
                assert details.count() == 1, (name, 'missing care specs accordion')
            if details.count():
                details.locator('summary').click()
                assert details.locator('.specs-table').is_visible()
                details.screenshot(path=str(out / f'{name}-{width}-specs.png'), animations='disabled')
                assert details.evaluate('(e) => e.scrollWidth <= e.clientWidth + 1'), (name, width, 'specs overflow')
                sources = page.locator('details.kz-accordion').filter(has=page.get_by_text('Kilder og dokumentasjon',exact=True))
                if name.startswith('gold-'):
                    assert sources.count() == 1, (name, 'missing source accordion')
                if sources.count():
                    sources.locator('summary').click()
                    assert sources.locator('a').count() > 0
                    sources.screenshot(path=str(out / f'{name}-{width}-sources.png'), animations='disabled')
                    assert sources.evaluate('(e) => e.scrollWidth <= e.clientWidth + 1'), (name,width,'sources overflow')
            if name in (
                'gold-care-hylo-night-5g', 'gold-care-oxyal-trehalos-duo-action-10ml',
                'gold-care-euphrasia-10ml', 'gold-final-everclear-plus-6pk',
                'price-answers-private-label',
            ):
                prices = page.locator('.product-ai-summary')
                assert prices.count() == 1, (name, width)
                if 'fallback' not in (prices.get_attribute('class') or ''):
                    assert 'uten frakt' in prices.inner_text(), (name, width)
                    faq = page.locator('.faq-section').filter(has_text='Hva koster')
                    if not faq.is_visible():
                        page.locator('details.kz-accordion').filter(has=faq).locator('summary').first.click()
                    first = faq.locator('.faq-item').filter(has_text='Hvor er')
                    if first.count():
                        first.screenshot(path=str(out / f'{name}-{width}-price-faq.png'), animations='disabled')
                    else:
                        disclosure = faq.locator('details').filter(has_text='Hvor er')
                        disclosure.locator('summary').click()
                        disclosure.screenshot(path=str(out / f'{name}-{width}-price-faq.png'), animations='disabled')
                    assert 'uten frakt' in faq.inner_text(), (name, width)
                prices.screenshot(path=str(out / f'{name}-{width}-price-summary.png'), animations='disabled')
            if name in ('single-offer-proclear-toric', 'gold-care-bevita-eye-pro-forte-10ml'):
                data = page.locator('#qty-offers-data')
                cards = page.locator('.offer-card')
                if cards.count() == 1 and page.locator('#winner-band-link').count():
                    offer, = json.loads(data.text_content())
                    toggle = page.locator('#ship-chip')
                    winner = page.locator('#winner-band-link')
                    price = page.locator('#winner-price-line')
                    original_price = price.inner_text()
                    original_link = winner.get_attribute('href')
                    assert page.locator('#qty-pills').count() == 0
                    assert toggle.get_attribute('aria-pressed') == 'false'
                    toggle.click()
                    assert toggle.get_attribute('aria-pressed') == 'true'
                    shipping = offer['shipping_policy']
                    if shipping is not None and not offer['is_stale']:
                        assert price.inner_text().endswith('inkl. frakt')
                    else:
                        assert page.locator('#winner-label').text_content().strip() == 'Totalpris utilgjengelig'
                    price_basis = 'inkl. frakt' if shipping is not None else 'uten frakt'
                    assert cards.get_attribute('aria-label').endswith(price_basis)
                    assert winner.get_attribute('href') == original_link
                    page.locator('.winner-band').screenshot(path=str(out / f'{name}-{width}-single-frakt.png'))
                    toggle.click()
                    assert price.inner_text() == original_price
            if name in ('gold-care-hylo-night-5g', 'gold-care-posiforlid-eye-spray-15ml') and page.locator('#qty-offers-data').count():
                offers = json.loads(page.locator('#qty-offers-data').text_content())
                current = [offer for offer in offers if offer['in_stock'] and not offer['is_stale']]
                known = [offer for offer in current if offer['shipping_policy'] is not None]
                unknown = [offer for offer in current if offer['shipping_policy'] is None]
                if unknown:
                    toggle = page.locator('#ship-chip')
                    winner = page.locator('#winner-band-link')
                    assert toggle.get_attribute('aria-pressed') == 'false'
                    original_seller = winner.get_attribute('data-retailer')
                    toggle.click()
                    for offer in unknown:
                        card = page.locator('.offer-card').filter(has=page.get_by_text(offer['retailer'], exact=True)).first
                        assert card.get_attribute('aria-label').endswith('uten frakt')
                        assert 'Frakt beregnes i kassen' in card.inner_text()
                        assert 'is-lowest' not in (card.get_attribute('class') or '').split()
                    if known:
                        assert winner.get_attribute('data-retailer') in {offer['retailer'] for offer in known}
                        assert page.locator('#winner-price-line').inner_text().endswith('inkl. frakt')
                    else:
                        assert page.locator('#winner-label').text_content().strip() == 'Totalpris utilgjengelig'
                        assert page.locator('.offer-card.is-lowest').count() == 0
                    page.locator('.winner-band').screenshot(path=str(out / f'{name}-{width}-shipping-winner.png'))
                    page.locator('.offers-list').screenshot(path=str(out / f'{name}-{width}-shipping-offers.png'))
                    toggle.click()
                    assert winner.get_attribute('data-retailer') == original_seller
            if name in ('precision1-toric', 'gold-final-everclear-plus-6pk'):
                annual = page.locator('[data-annual-cost]')
                if annual.count():
                    data = json.loads(annual.locator('[data-annual-data]').text_content())
                    price = annual.locator('[data-annual-field="price"]')
                    basis = annual.locator('[data-annual-field="basis"]')
                    assert price.inner_text() == data['different-7-0']['price']
                    assert basis.inner_text() == data['different-7-0']['basis']
                    annual.locator('details > summary').click()
                    annual.locator('[data-annual-mode]').select_option('one')
                    assert price.inner_text() == data['one-7-0']['price']
                    assert basis.inner_text() == data['one-7-0']['basis']
                    annual.locator('[data-annual-shipping]').select_option('1')
                    assert price.inner_text() == data['one-7-1']['price']
                    assert basis.inner_text() == data['one-7-1']['basis']
                    annual.screenshot(path=str(out / f'{name}-{width}-annual.png'), animations='disabled')
            if name in ('gsc-myday-multifocal-30', 'price-answers-private-label', 'gold-care-systane-ultra-10ml'):
                footer = page.locator('.price-intel-footer')
                assert footer.is_visible(), (name, width)
                dated_nodes = [
                    node for raw in page.locator('script[type="application/ld+json"]').all_text_contents()
                    for data in (json.loads(raw),) for node in data.get('@graph', [data])
                    if node.get('@type') in ('Product', 'WebPage') and node.get('dateModified')
                ]
                stamp = footer.locator('time')
                if stamp.count():
                    latest = datetime.fromisoformat(dated_nodes[0]['dateModified']).astimezone(ZoneInfo('Europe/Oslo'))
                    assert date.fromisoformat(stamp.get_attribute('datetime')) <= latest.date()
                    assert 'Siste tilbudskontroll:' in footer.inner_text()
                else:
                    assert 'Siste dato i prishistorikken:' in footer.inner_text()
                footer.screenshot(path=str(out / f'{name}-{width}-price-date.png'), animations='disabled')
            if name in ('gsc-biotrue-oneday-90', 'gsc-pilot-round-4-dailies-total1-multifocal-90-pack'):
                page.locator('.price-intel button[data-period="all"]').click()
                svg = page.locator('.price-intel-chart-panel[data-period="all"] svg.price-history-chart:visible')
                svg.locator('.store-chart-y-label').first.wait_for()
                left_edges = svg.locator('.store-chart-y-label').evaluate_all('(labels) => labels.map(label => label.getBBox().x)')
                assert left_edges and min(left_edges) >= 2, (name, width, left_edges)
                svg.screenshot(path=str(out / f'{name}-{width}-price-axis.png'), animations='disabled')
            if name in ('gold-final-everclear-plus-6pk', 'gold-care-systane-ultra-10ml'):
                history = page.locator('.price-intel')
                periods = ['30d', '90d', 'all'] if name == 'gold-final-everclear-plus-6pk' else ['all']
                for period in periods:
                    history.locator(f'button[data-period="{period}"]').click()
                    chart = history.locator(f'.price-intel-chart-panel[data-period="{period}"]')
                    assert chart.is_visible(), (name, width, period)
                    chart.locator('.store-chart-endpoints:visible').wait_for()
                    raw = chart.locator('.store-chart-data').text_content()
                    rows = json.loads(raw)['lowest']
                    start = date.fromisoformat(rows[0]['date'])
                    end = date.fromisoformat(rows[-1]['date'])
                    span = (end - start).days + 1
                    assert f'{len(rows)} av {span} dager' in chart.inner_text()
                    if period != 'all':
                        assert len(rows) == span == int(period[:-1])
                    chart.screenshot(path=str(out / f'{name}-{width}-history-{period}.png'), animations='disabled')
            if name in november_17_prices or name in october_12_prices or name in october_11_air_optix_prices:
                history = page.locator('.price-intel')
                history.locator('button[data-period="all"]').click()
                chart = history.locator('.price-intel-chart-panel[data-period="all"]')
                rows = json.loads(chart.locator('.store-chart-data').text_content())['lowest']
                if name in november_17_prices:
                    corrected = [row for row in rows if row['date'] == '2026-11-17']
                    expected = november_17_prices[name]
                    if expected is None:
                        assert not corrected and any(row['date'] < '2026-11-17' for row in rows)
                        assert any(row['date'] > '2026-11-17' for row in rows)
                    else:
                        assert [(row['price'], row['store']) for row in corrected] == [expected]
                if name in october_12_prices:
                    by_date = {row['date']: (row['price'], row['store']) for row in rows}
                    # 11.10-katalogen (6d603d8) manglet kvalifiserte tilbud observert samme dag.
                    assert '2026-10-10' in by_date and '2026-10-11' not in by_date
                    assert by_date['2026-10-12'] == october_12_prices[name]
                if name in october_11_air_optix_prices:
                    corrected = [row for row in rows if row['date'] == '2026-10-11']
                    assert [(row['price'], row['store']) for row in corrected] == [october_11_air_optix_prices[name]]
                chart.screenshot(path=str(out / f'{name}-{width}-history-correction.png'), animations='disabled')
            if name in ('news', 'index-news', 'news-guide', 'news-overview'):
                namespace = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
                sitemap = ElementTree.parse('sitemap-statiske.xml')
                lastmods = {row.findtext('s:loc', namespaces=namespace): row.findtext('s:lastmod', namespaces=namespace)
                            for row in sitemap.findall('s:url', namespace)}
                expected_publication = '2026-12-20'
                if name == 'news-overview':
                    cards = page.locator('.news-list a.card time')
                    assert cards.first.is_visible()
                    for tag in cards.all():
                        date.fromisoformat(tag.get_attribute('datetime'))
                    cards.first.locator('..').screenshot(path=str(out / f'{name}-{width}-dates.png'), animations='disabled')
                else:
                    article_schema = next(
                        data for raw in page.locator('script[type="application/ld+json"]').all_text_contents()
                        if (data := json.loads(raw)).get('@type') == 'Article'
                    )
                    times = page.locator('.news-story > small > time')
                    published_date = times.first
                    assert published_date.is_visible() and published_date.get_attribute('datetime') == expected_publication
                    assert article_schema['datePublished'] == expected_publication
                    if modified_date := article_schema.get('dateModified'):
                        assert times.count() == 2
                        assert times.nth(1).get_attribute('datetime') == modified_date
                    else:
                        assert times.count() == 1
                    assert lastmods[article_schema['url']] == article_schema.get('dateModified', expected_publication)
                    published_date.locator('..').screenshot(path=str(out / f'{name}-{width}-dates.png'), animations='disabled')
            # Confirm no missing images rendered in the initial viewport, and no horizontal page scroll.
            stats=page.evaluate("""() => ({width: document.documentElement.clientWidth, scrollWidth: document.documentElement.scrollWidth,
             brokenVisibleImages: Array.from(document.images).filter(i => {let r=i.getBoundingClientRect();return r.width>0&&r.height>0&&r.top<innerHeight&&r.bottom>0&&i.complete&&i.naturalWidth===0}).map(i=>i.src)})""")
            assert stats['scrollWidth'] <= width+1, (name,width,stats)
            assert not stats['brokenVisibleImages'], (name,width,stats)
            assert not unexpected_purchase_requests, (name, width, 'unexpected outbound navigation')
            report.append({'page':name,'viewport':width,'status':'pass','metrics':stats})
            page.close()
    browser.close()
(out / 'metrics.json').write_text(json.dumps(report, indent=2))
print(json.dumps(report))
