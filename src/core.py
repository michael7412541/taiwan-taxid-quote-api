"""Taiwan Uniform Business Number (統一編號) validator & 5% VAT quotation engine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

WEIGHTS = (1, 2, 1, 2, 1, 2, 4, 1)


def is_valid_tw_tax_id(tax_id: str) -> bool:
    """Validate an 8-digit Taiwan Uniform Business Number (統一編號).

    Follows the Ministry of Finance (財政部) updated logic rule (effective 2023),
    checking divisibility by 5 (which includes legacy mod-10 numbers) and handling
    the special case where the 7th digit is 7.
    """
    code = str(tax_id or "").strip()
    if len(code) != 8 or not code.isdigit():
        return False

    digits = [int(ch) for ch in code]
    total = 0
    for d, w in zip(digits, WEIGHTS):
        prod = d * w
        total += (prod // 10) + (prod % 10)

    if total % 5 == 0:
        return True
    if digits[6] == 7 and (total + 1) % 5 == 0:
        return True
    return False


@dataclass(frozen=True)
class QuoteItem:
    name: str
    qty: int
    unit_price: int


def calculate_quote(
    items: Sequence[QuoteItem],
    include_vat: bool = True,
    vat_rate: float = 0.05,
) -> dict[str, object]:
    """Compute itemized subtotal, 5% Taiwan business VAT, and grand total."""
    if not items:
        raise ValueError("Quote must contain at least one item.")

    lines = []
    subtotal = 0
    for item in items:
        if item.qty <= 0 or item.unit_price < 0:
            raise ValueError(f"Invalid quantity or price for item: {item.name}")
        line_total = item.qty * item.unit_price
        subtotal += line_total
        lines.append(
            {
                "name": item.name,
                "qty": item.qty,
                "unit_price": item.unit_price,
                "line_total": line_total,
            }
        )

    vat_amount = int(round(subtotal * vat_rate)) if include_vat else 0
    return {
        "items": lines,
        "subtotal": subtotal,
        "vat_rate": vat_rate if include_vat else 0.0,
        "vat_amount": vat_amount,
        "grand_total": subtotal + vat_amount,
    }
