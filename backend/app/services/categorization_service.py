
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.category import Category


CATEGORY_RULES = {
    "Groceries": [
        "metro grocery",
        "no frills",
        "food basics",
        "zehrs",
        "grocery",
    ],
    "Restaurants": [
        "tim hortons",
        "mcdonalds",
        "starbucks",
        "subway",
        "restaurant",
    ],
    "Transportation": [
        "petro-canada",
        "petro canada",
        "shell",
        "esso",
        "uber",
        "lyft",
    ],
    "Shopping": [
        "amazon",
        "best buy",
        "canadian tire",
        "walmart",
    ],
    "Subscriptions": [
        "netflix",
        "spotify",
        "disney plus",
    ],
    "Utilities": [
        "enbridge",
        "hydro",
        "rogers",
        "bell",
    ],
    "Entertainment": [
        "cineplex",
        "playstation",
        "steam",
    ],
}


def get_category_name(
    description: str,
    transaction_type: str,
) -> str:
    """
    Determine a category name using predefined merchant rules.
    """

    normalized_description = description.strip().lower()

    if transaction_type == "income":
        return "Income"

    for category_name, keywords in CATEGORY_RULES.items():
        if any(
            keyword in normalized_description
            for keyword in keywords
        ):
            return category_name

    return "Other"


def categorize_transaction(
    description: str,
    transaction_type: str,
    db: Session,
) -> Category:
    """
    Determine the category and retrieve its database record.
    """

    category_name = get_category_name(
        description=description,
        transaction_type=transaction_type,
    )

    category = db.scalar(
        select(Category).where(Category.name == category_name)
    )

    if category is None:
        raise ValueError(
            f"Category '{category_name}' does not exist. "
            "Run the category seed script first."
        )

    return category
