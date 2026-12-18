
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.account import Account
from app.services.csv_parser import CSVFormatError, parse_csv
from app.services.transaction_validator import validate_transactions
from app.services.transaction_service import save_transactions


router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


def get_or_create_import_account(db: Session) -> Account:
    """
    Find the default CSV import account.
    Create it if it does not already exist.
    """

    account = db.scalar(
        select(Account).where(Account.name == "CSV Imports")
    )

    if account is None:
        account = Account(
            name="CSV Imports",
            account_type="checking",
        )

        db.add(account)
        db.commit()
        db.refresh(account)

    return account


@router.post("/upload")
async def upload_transactions(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    # 1. Check the file extension.
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are supported.",
        )

    # 2. Read the uploaded file.
    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty.",
        )

    # 3. Check the file size.
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 5 MB limit.",
        )

    # 4. Decode the CSV content.
    try:
        decoded_content = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="The file must use UTF-8 encoding.",
        )

    # 5. Parse the CSV.
    try:
        rows = parse_csv(decoded_content)
    except CSVFormatError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        )

    # 6. Validate transactions.
    valid_transactions, errors = validate_transactions(rows)

    # 7. Find or create the default import account.
    account = get_or_create_import_account(db)

    # 8. Save valid transactions to PostgreSQL.
    try:
        import_result = save_transactions(
            db=db,
            account_id=account.id,
            transactions=valid_transactions,
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while saving transactions.",
        )

    # 9. Return the import summary.
    return {
        "filename": file.filename,
        "total_rows": len(rows),
        "valid_rows": len(valid_transactions),
        "invalid_rows": len(rows) - len(valid_transactions),
        "inserted_rows": import_result["inserted_rows"],
        "duplicate_rows": import_result["duplicate_rows"],
        "errors": errors,
    }
