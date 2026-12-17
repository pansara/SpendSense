from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.csv_parser import CSVFormatError, parse_csv
from app.services.transaction_validator import validate_transactions


router = APIRouter(prefix="/transactions", tags=["Transactions"])

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


@router.post("/upload")
async def upload_transactions(file: UploadFile = File(...)):

    # Validate file extension
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are supported.",
        )

    # Read file contents
    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty.",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 5 MB limit.",
        )

    # Decode CSV content
    try:
        decoded_content = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="The file must use UTF-8 encoding.",
        )

    # Parse CSV
    try:
        rows = parse_csv(decoded_content)
    except CSVFormatError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        )

    # Validate individual transactions
    valid_transactions, errors = validate_transactions(rows)

    return {
        "filename": file.filename,
        "total_rows": len(rows),
        "valid_rows": len(valid_transactions),
        "invalid_rows": len(rows) - len(valid_transactions),
        "transactions": valid_transactions,
        "errors": errors,
    }