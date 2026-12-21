
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.category import Category
from app.services.ai_categorization_service import suggest_category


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


def get_rule_based_category_name(
    description: str,
    transaction_type: str,
) -> str | None:
    """
    Return a matching rule-based category.
    Return None when no expense rule matches.
    """

    if transaction_type == "income":
        return "Income"

    normalized_description = description.strip().lower()

    for category_name, keywords in CATEGORY_RULES.items():
        if any(
            keyword in normalized_description
            for keyword in keywords
        ):
            return category_name

    return None


def get_category_name(
    description: str,
    transaction_type: str,
) -> str:
    """
    Preserve the original Day 5 behavior for existing tests
    and callers that expect a default category.
    """

    category_name = get_rule_based_category_name(
        description,
        transaction_type,
    )

    return category_name or "Other"


def categorize_transaction(
    description: str,
    transaction_type: str,
    db: Session,
) -> Category:
    """
    Categorize using rules first, then AI as a fallback.
    """

    category_name = get_rule_based_category_name(
        description,
        transaction_type,
    )

    # Use AI only when no deterministic rule matches.
    if category_name is None:
        suggestion = suggest_category(
            description=description,
            transaction_type=transaction_type,
        )

        if suggestion is not None:
            category_name = suggestion.category

        else:
            category_name = "Other"

    category = db.scalar(
        select(Category).where(
            Category.name == category_name
        )
    )

    if category is None:
        raise ValueError(
            f"Category '{category_name}' does not exist. "
            "Run the category seed script first."
        )

    return category
