import csv
import io


REQUIRED_COLUMNS = {"date", "description", "amount"}


class CSVFormatError(Exception):
    """Raised when a CSV file has an unsupported structure."""


def parse_csv(content: str) -> list[tuple[int, dict]]:
    reader = csv.DictReader(io.StringIO(content))

    if not reader.fieldnames:
        raise CSVFormatError("The CSV file is empty or has no header row.")

    # Normalize headers: " Date " becomes "date"
    headers = [
        header.strip().lower() if header else ""
        for header in reader.fieldnames
    ]

    if len(headers) != len(set(headers)):
        raise CSVFormatError("The CSV file contains duplicate column names.")

    missing_columns = REQUIRED_COLUMNS - set(headers)

    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise CSVFormatError(
            f"Missing required columns: {missing}"
        )

    rows = []

    for row_number, row in enumerate(reader, start=2):
        if None in row:
            rows.append((row_number, {"__error__": "Too many values in row"}))
            continue

        normalized_row = {
            (key.strip().lower() if key else ""): value
            for key, value in row.items()
        }

        rows.append((row_number, normalized_row))

    return rows