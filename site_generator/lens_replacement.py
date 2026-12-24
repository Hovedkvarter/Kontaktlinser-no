"""Replacement intervals from the catalogue's documented Brukstid field."""

REPLACEMENTS = {
    "Dagslinse": "daily",
    "Ukelinse": "weekly",
    "Ukelinse (7 dager)": "weekly",
    "14-dagerslinse": "fortnightly",
    "Månedslinse": "monthly",
    "Månedslinse (godkjent for kontinuerlig bruk)": "monthly",
    "3 måneder": "quarterly",
    "6-månederslinse": "half_yearly",
}
REPLACEMENT_LABELS = {
    "daily": "Daglig",
    "weekly": "7 dager",
    "fortnightly": "14 dager",
    "monthly": "Månedlig",
    "quarterly": "3 måneder",
    "half_yearly": "6 måneder",
}


def replacement_key(specs):
    return REPLACEMENTS.get(dict(specs).get("Brukstid"))
