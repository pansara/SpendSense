import hashlib
import re
from datetime import date
from decimal import Decimal


def normalize_description(description: str) -> str:
    normalized = description.strip().lower()
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def generate_import_key(
    account_id: int,
    transaction_date: date,
    description: str,
    amount: Decimal,
) -> str:
    normalized_description = normalize_description(description)

    fingerprint = (
        f"{account_id}|"
        f"{transaction_date.isoformat()}|"
        f"{normalized_description}|"
        f"{amount:.2f}"
    )

    return hashlib.sha256(
        fingerprint.encode("utf-8")
    ).hexdigest()