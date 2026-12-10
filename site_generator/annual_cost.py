"""Portable annual lens-cost arithmetic; money is integer minor units.

No catalogue, retailer, locale, network or DOM dependencies. Callers supply one
product/pack and one currency/tax basis, with their own eligibility policy.
"""
from dataclasses import dataclass
from math import ceil


@dataclass(frozen=True)
class LensPlan:
    pack_size: int
    replacement: str  # daily, weekly, fortnightly, monthly, quarterly, half_yearly


@dataclass(frozen=True)
class AnnualOffer:
    retailer: str
    price_minor: int
    currency: str
    fee_minor: int | None = None
    free_over_minor: int | None = None


def annual_quantity(plan: LensPlan, eyes: int = 2, shared: bool = False,
                    days_per_week: int = 7) -> dict:
    if type(plan.pack_size) is not int or plan.pack_size < 1:
        raise ValueError('Positive integer pack size required')
    if eyes not in (1, 2) or type(eyes) is not int:
        raise ValueError('One or two eyes required')
    if type(days_per_week) is not int or not 1 <= days_per_week <= 7:
        raise ValueError('Days per week must be 1–7')
    if plan.replacement == 'daily':
        per_eye = ceil(365 * days_per_week / 7)
    elif plan.replacement == 'weekly':
        per_eye = ceil(365 / 7)
    elif plan.replacement == 'quarterly':
        per_eye = 4
    elif plan.replacement == 'half_yearly':
        per_eye = 2
    elif plan.replacement == 'monthly':
        per_eye = 12
    elif plan.replacement == 'fortnightly':
        per_eye = ceil(365 / 14)
    else:
        raise ValueError('Unsupported replacement interval')
    # Opened reusable lenses age by calendar time, not wear days.
    used = per_eye * eyes
    packs = ceil(used / plan.pack_size) if shared else eyes * ceil(per_eye / plan.pack_size)
    return {'packs': packs, 'used': used, 'purchased': packs * plan.pack_size,
            'leftover': packs * plan.pack_size - used}


def annual_cost(plan: LensPlan, offers: list[AnnualOffer], *, currency: str,
                eyes: int = 2, shared: bool = False, days_per_week: int = 7,
                include_shipping: bool = False) -> dict:
    quantity = annual_quantity(plan, eyes, shared, days_per_week)
    by_store = {}
    for offer in offers:
        if offer.currency != currency:
            raise ValueError('Mixed currencies are not comparable')
        if type(offer.price_minor) is not int or offer.price_minor <= 0:
            raise ValueError('Positive integer price required')
        for amount in (offer.fee_minor, offer.free_over_minor):
            if amount is not None and (type(amount) is not int or amount < 0):
                raise ValueError('Invalid shipping amount')
        subtotal = offer.price_minor * quantity['packs']
        shipping = 0
        if include_shipping:
            if offer.free_over_minor is not None and subtotal >= offer.free_over_minor:
                shipping = 0
            elif offer.fee_minor is not None:
                shipping = offer.fee_minor
            else:
                continue  # Unknown shipping is never free shipping.
        total = subtotal + shipping
        row = {'retailer': offer.retailer, 'total': total, 'subtotal': subtotal, 'shipping': shipping}
        if offer.retailer not in by_store or total < by_store[offer.retailer]['total']:
            by_store[offer.retailer] = row
    rows = sorted(by_store.values(), key=lambda row: (row['total'], row['retailer']))
    return {**quantity, 'currency': currency, 'include_shipping': include_shipping,
            'rows': rows, 'stores': len(rows),
            'lowest': rows[0]['total'] if rows else None,
            'highest': rows[-1]['total'] if rows else None,
            'saving': rows[-1]['total'] - rows[0]['total'] if len(rows) >= 2 else None}
