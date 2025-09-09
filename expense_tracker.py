#!/usr/bin/env python3
"""
Expense Tracker (Python CLI)
Author: Hewad Rustom

Features:
- Add income / expense with date, category, note
- List recent entries or filter by month
- Monthly summary: income, expense, balance
- Delete entry by ID
- Persist data to expenses.json
- Optional: export to CSV
"""

import os
import json
import csv
from datetime import datetime
from typing import List, Dict, Optional

DB_FILE = "expenses.json"


# ----------------------- storage -----------------------
def load_db() -> Dict:
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"entries": [], "next_id": 1}


def save_db(db: Dict) -> None:
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2)


# ----------------------- helpers -----------------------
def parse_date(s: str) -> str:
    """
    Accept 'YYYY-MM-DD' or blank for today.
    Return normalized YYYY-MM-DD (string).
    """
    s = s.strip()
    if not s:
        return datetime.now().strftime("%Y-%m-%d")
    try:
        dt = datetime.strptime(s, "%Y-%m-%d")
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError("Date must be YYYY-MM-DD (e.g., 2025-09-08).")


def prompt_float(label: str) -> float:
    while True:
        raw = input(label).strip()
        try:
            val = float(raw)
            return val
        except ValueError:
            print("Please enter a valid number.")


def prompt_type() -> str:
    while True:
        t = input("Type (income/expense): ").strip().lower()
        if t in ("income", "expense"):
            return t
        print("Please type 'income' or 'expense'.")


def fmt_money(n: float) -> str:
    return f"£{n:,.2f}"


def month_key(date_str: str) -> str:
    # yyyy-mm
    return date_str[:7]


# ----------------------- actions -----------------------
def add_entry(db: Dict) -> None:
    print("\n--- Add Entry ---")
    t = prompt_type()
    date = parse_date(input("Date (YYYY-MM-DD) [today]: "))
    category = input("Category (e.g., salary, food, rent): ").strip() or "misc"
    amount = prompt_float("Amount: ")
    note = input("Note (optional): ").strip()

    entry = {
        "id": db["next_id"],
        "date": date,
        "type": t,
        "category": category,
        "amount": amount,
        "note": note,
    }
    db["entries"].append(entry)
    db["next_id"] += 1
    save_db(db)
    print(f"✅ Added {t} {fmt_money(amount)} on {date} ({category}).")


def list_entries(db: Dict, month: Optional[str] = None, limit: int = 20) -> List[Dict]:
    items = db["entries"]
    items = sorted(items, key=lambda r: r["date"], reverse=True)  # newest first
    if month:
        items = [r for r in items if month_key(r["date"]) == month]
    return items[:limit]


def show_entries(db: Dict) -> None:
    print("\n--- List Entries ---")
    month = input("Filter by month YYYY-MM (optional): ").strip() or None
    items = list_entries(db, month=month, limit=100)
    if not items:
        print("(No entries)")
        return
    print(f"\nID   Date        Type      Category        Amount      Note")
    print("-"*70)
    for r in items:
        print(f"{r['id']:>3}  {r['date']}  {r['type']:<8}  {r['category']:<14}  {fmt_money(r['amount']):>9}  {r['note']}")
    print("-"*70)
    print(f"Total listed: {len(items)}")


def monthly_summary(db: Dict) -> None:
    print("\n--- Monthly Summary ---")
    month = input("Month (YYYY-MM) [this month]: ").strip() or datetime.now().strftime("%Y-%m")
    inc, exp = 0.0, 0.0
    for r in db["entries"]:
        if month_key(r["date"]) == month:
            if r["type"] == "income":
                inc += r["amount"]
            else:
                exp += r["amount"]
    bal = inc - exp
    print(f"\n📅 {month}")
    print(f"   Income : {fmt_money(inc)}")
    print(f"   Expense: {fmt_money(exp)}")
    print(f"   Balance: {fmt_money(bal)}")


def delete_entry(db: Dict) -> None:
    print("\n--- Delete Entry ---")
    try:
        entry_id = int(input("ID to delete: ").strip())
    except ValueError:
        print("Please enter a valid numeric ID.")
        return
    before = len(db["entries"])
    db["entries"] = [r for r in db["entries"] if r["id"] != entry_id]
    if len(db["entries"]) < before:
        save_db(db)
        print("🗑️  Deleted.")
    else:
        print("ID not found.")


def export_csv(db: Dict) -> None:
    print("\n--- Export CSV ---")
    fname = input("Output file name [expenses.csv]: ").strip() or "expenses.csv"
    with open(fname, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "date", "type", "category", "amount", "note"])
        w.writeheader()
        for r in sorted(db["entries"], key=lambda x: x["date"]):
            w.writerow(r)
    print(f"📄 Exported to {fname}")


# ----------------------- cli -----------------------
def menu() -> str:
    print("\n=== Expense Tracker CLI ===")
    print("1) Add income/expense")
    print("2) List entries")
    print("3) Monthly summary")
    print("4) Delete entry")
    print("5) Export CSV")
    print("0) Exit")
    return input("Choose: ").strip()


def main():
    print("Welcome to Expense Tracker CLI")
    db = load_db()

    while True:
        choice = menu()
        if choice == "1":
            add_entry(db)
        elif choice == "2":
            show_entries(db)
        elif choice == "3":
            monthly_summary(db)
        elif choice == "4":
            delete_entry(db)
        elif choice == "5":
            export_csv(db)
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
