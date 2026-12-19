
import pytest

from app.services.categorization_service import get_category_name


@pytest.mark.parametrize(
    "description, transaction_type, expected",
    [
        ("Metro Grocery", "expense", "Groceries"),
        ("TIM HORTONS", "expense", "Restaurants"),
        ("Shell Gas Station", "expense", "Transportation"),
        ("Netflix Subscription", "expense", "Subscriptions"),
        ("Amazon Purchase", "expense", "Shopping"),
        ("Rogers Wireless", "expense", "Utilities"),
        ("Cineplex", "expense", "Entertainment"),
        ("Monthly Salary", "income", "Income"),
        ("Unknown Merchant", "expense", "Other"),
    ],
)
def test_get_category_name(
    description,
    transaction_type,
    expected,
):
    result = get_category_name(
        description=description,
        transaction_type=transaction_type,
    )

    assert result == expected


def test_matching_is_case_insensitive():
    assert get_category_name(
        "NETFLIX",
        "expense",
    ) == "Subscriptions"


def test_unknown_merchant_defaults_to_other():
    assert get_category_name(
        "Some Unknown Store",
        "expense",
    ) == "Other"
