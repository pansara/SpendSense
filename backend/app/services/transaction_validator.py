from datetime import date
from decimal import Decimal, InvalidOperation


def validate_transactions(
    rows: list[tuple[int, dict]]
) -> tuple[list[dict], list[dict]]:

    valid_transactions = []
    errors = []

    for row_number, row in rows:

        if "__error__" in row:
            errors.append({
                "row": row_number,
                "field": "CSV",
                "message": row["__error__"],
            })
            continue

        transaction_date = row.get("date", "").strip()
        description = row.get("description", "").strip()
        amount_value = row.get("amount", "").strip()

        row_errors = []

        # Validate date
        try:
            parsed_date = date.fromisoformat(transaction_date)
        except ValueError:
            parsed_date = None
            row_errors.append({
                "row": row_number,
                "field": "Date",
                "message": "Date must use YYYY-MM-DD format.",
            })

        # Validate description
        if not description:
            row_errors.append({
                "row": row_number,
                "field": "Description",
                "message": "Description cannot be empty.",
            })

        # Validate amount
        try:
            amount = Decimal(amount_value)

            if not amount.is_finite():
                raise InvalidOperation

            if amount == 0:
                raise InvalidOperation

        except (InvalidOperation, ValueError):
            amount = None
            row_errors.append({
                "row": row_number,
                "field": "Amount",
                "message": "Amount must be a non-zero valid decimal.",
            })

        if row_errors:
            errors.extend(row_errors)
            continue

        transaction_type = (
            "income" if amount > 0 else "expense"
        )

        valid_transactions.append({
            "transaction_date": parsed_date,
            "description": description,
            "amount": amount,
            "transaction_type": transaction_type,
        })

    return valid_transactions, errors