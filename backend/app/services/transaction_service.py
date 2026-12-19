
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.account import Account
from app.models.transaction import Transaction

from app.services.categorization_service import categorize_transaction

def save_transactions(
    db: Session,
    account_id: int,
    transactions: list[dict],
) -> dict:
    """
    Save validated transactions to the database.

    Existing transactions are skipped using their unique
    account_id and import_key combination.
    """

    # Step 1: Verify that the account exists.
    account = db.get(Account, account_id)

    if account is None:
        raise ValueError(f"Account with ID {account_id} does not exist.")

    # Step 2: Nothing to save.
    if not transactions:
        return {
            "inserted_rows": 0,
            "duplicate_rows": 0,
        }

    # Step 3: Prepare transaction records for insertion.
    records = []

    for transaction in transactions:
        amount = Decimal(str(transaction["amount"]))

        import_key = generate_import_key(
            account_id=account_id,
            transaction_date=transaction["transaction_date"],
            description=transaction["description"],
            amount=amount,
        )

        category = categorize_transaction(
            description=transaction["description"],
            transaction_type=transaction["transaction_type"],
            db=db,
        )

        records.append(
            {
                "account_id": account_id,
                "category_id": category.id,
                "transaction_date": transaction["transaction_date"],
                "description": transaction["description"],
                "amount": amount,
                "transaction_type": transaction["transaction_type"],
                "import_key": import_key,
            }
        )

    # Step 4: Insert records while skipping duplicates.
    statement = (
        insert(Transaction)
        .values(records)
        .on_conflict_do_nothing(
            index_elements=[
                Transaction.account_id,
                Transaction.import_key,
            ]
        )
        .returning(Transaction.id)
    )

    try:
        inserted_ids = db.execute(statement).scalars().all()

        # Step 5: Commit the successful inserts.
        db.commit()

    except Exception:
        db.rollback()
        raise

    # Step 6: Calculate import results.
    inserted_count = len(inserted_ids)
    duplicate_count = len(records) - inserted_count

    return {
        "inserted_rows": inserted_count,
        "duplicate_rows": duplicate_count,
    }


def generate_import_key(
    account_id: int,
    transaction_date,
    description: str,
    amount: Decimal,
) -> str:
    """
    Generate a consistent SHA-256 fingerprint for a transaction.
    """

    from app.services.transaction_normalizer import generate_import_key as generate_key

    return generate_key(
        account_id=account_id,
        transaction_date=transaction_date,
        description=description,
        amount=amount,
    )
