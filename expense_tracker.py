"""Record validated expenses in CSV and total spending by category."""

import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS = ("date", "category", "amount")


def validate_expense(expense: dict[str, str]) -> dict[str, str]:
    """Validate and normalize an expense dictionary."""
    try:
        parsed_date = date.fromisoformat(expense["date"].strip())
    except (KeyError, ValueError, TypeError) as exc:
        raise ValueError("Date must be a real date in YYYY-MM-DD format.") from exc
    category = expense.get("category", "").strip()
    if not category:
        raise ValueError("Category cannot be empty.")
    try:
        amount = Decimal(expense.get("amount", "").strip())
    except (InvalidOperation, AttributeError) as exc:
        raise ValueError("Amount must be a valid number greater than zero.") from exc
    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be a valid number greater than zero.")
    return {"date": parsed_date.isoformat(), "category": category, "amount": str(amount.quantize(Decimal('0.01')))}


def load_expenses(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def save_expense(path: Path, expense: dict[str, str]) -> dict[str, str]:
    """Append one validated expense and return the normalized row."""
    row = validate_expense(expense)
    path.parent.mkdir(parents=True, exist_ok=True)
    needs_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        if needs_header:
            writer.writeheader()
        writer.writerow(row)
    return row


def totals_by_category(expenses: list[dict[str, str]]) -> dict[str, Decimal]:
    totals: dict[str, Decimal] = defaultdict(Decimal)
    for expense in expenses:
        totals[expense["category"]] += Decimal(expense["amount"])
    return dict(sorted(totals.items(), key=lambda item: item[0].casefold()))


def main() -> None:
    path = Path(input("CSV file [expenses.csv]: ").strip() or "expenses.csv")
    while True:
        print("\n1. Add expense  2. Show category totals  3. Quit")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            expense = {
                "date": input("Date (YYYY-MM-DD): "),
                "category": input("Category: "),
                "amount": input("Amount: "),
            }
            try:
                row = save_expense(path, expense)
            except ValueError as error:
                print(f"Not saved: {error}")
            else:
                print(f"Saved {row['category']} expense of {row['amount']} on {row['date']}.")
        elif choice == "2":
            totals = totals_by_category(load_expenses(path))
            if not totals:
                print("No expenses recorded yet.")
            for category, amount in totals.items():
                print(f"{category}: {amount:.2f}")
        elif choice == "3":
            break
        else:
            print("Choose 1, 2, or 3.")


if __name__ == "__main__":
    main()
