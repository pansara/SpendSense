
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.transaction import Transaction
from app.models.category import Category

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
)


@router.get("")
def get_transactions(
    limit: int = Query(default=500, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    statement = (
        select(Transaction, Category.name)
        .outerjoin(
            Category,
            Transaction.category_id == Category.id,
        )
        .order_by(Transaction.transaction_date.desc())
        .limit(limit)
    )

    results = db.execute(statement).all()

    transactions = []

    for transaction, category_name in results:
        transactions.append(
            {
                "id": transaction.id,
                "transaction_date": (
                    transaction.transaction_date.isoformat()
                ),
                "description": transaction.description,
                "amount": float(transaction.amount),
                "transaction_type": transaction.transaction_type,
                "category": category_name or "Other",
            }
        )

    return {
        "total": len(transactions),
        "transactions": transactions,
    }
