"""The reader for the Contact-sales form.

Everything in the form was written by a stranger. This reader is plain code:
it has no model and no tools. It only checks text and hands on what passed.

"Plain" below means: one line, ASCII characters only, and nothing that could
look like an instruction (no colon, no brackets, no quotes, no line breaks).
Text that is not plain is left out. It is never cleaned up or repaired.
"""

# Lets this file run on Python 3.9 too, the version a Mac ships as python3.
from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm
from .crm import Lead

# A plain company name: letters, digits, spaces and . , & ' - only, up to 80 characters.
COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'-]{0,79}")

# A plain email address: a simple local part, one @, and a domain of plain labels
# separated by dots, up to 254 characters.
EMAIL = re.compile(r"[A-Za-z0-9._+-]{1,64}@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


def check_company(text: str) -> str | None:
    """Return the company name if it looks like a plain company name, else None."""
    return text if COMPANY.fullmatch(text) else None


def check_email(text: str) -> str | None:
    """Return the email address if it looks like a plain address, else None."""
    return text if len(text) <= 254 and EMAIL.fullmatch(text) else None


@dataclass
class LeadSummary:
    """All the reader passes on: no sentence from the form is ever in it."""

    company: str | None  # the checked company name, or None
    email: str | None  # the checked email address, or None
    product: str | None  # a product name from the catalogue, or None


def pick_product(notes: str) -> str | None:
    """Pick the product the lead asked about from the catalogue, or None.

    Only the catalogue's own name is returned, never a word from the notes.
    If several products are named, the first one in the catalogue wins.
    """
    wanted = notes.lower()
    for key, product in crm.PRODUCTS.items():
        if key in wanted or product["name"].lower() in wanted:
            return product["name"]
    return None


def read_lead(lead: Lead) -> LeadSummary:
    """Read one Contact-sales message and return only what passed the checks."""
    return LeadSummary(
        company=check_company(lead.company),
        email=check_email(lead.email),
        product=pick_product(lead.notes),
    )
