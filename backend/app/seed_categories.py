
from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.category import Category


DEFAULT_CATEGORIES = [
    {"name": "Groceries", "category_type": "expense"},
    {"name": "Restaurants", "category_type": "expense"},
    {"name": "Transportation", "category_type": "expense"},
    {"name": "Shopping", "category_type": "expense"},
    {"name": "Subscriptions", "category_type": "expense"},
    {"name": "Utilities", "category_type": "expense"},
    {"name": "Entertainment", "category_type": "expense"},
    {"name": "Income", "category_type": "income"},
    {"name": "Other", "category_type": "expense"},
]


def seed_categories():
    db = SessionLocal()

    try:
        for category_data in DEFAULT_CATEGORIES:
            existing = db.scalar(
                select(Category).where(
                    Category.name == category_data["name"]
                )
            )

            if existing is None:
                db.add(Category(**category_data))

        db.commit()
        print("Default categories seeded successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_categories()
