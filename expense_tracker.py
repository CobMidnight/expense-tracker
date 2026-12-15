"""Basit komut satırı harcama takipçisi.

Kullanım:
    python expense_tracker.py add 150 market --note "haftalık alışveriş"
    python expense_tracker.py list
    python expense_tracker.py summary --year 2026 --month 11
"""

import argparse
import json
from datetime import date
from pathlib import Path
import csv

DATA_FILE = Path("expenses.json")


def load_expenses(path=DATA_FILE):
    """Harcamaları JSON dosyasından okur. Dosya yoksa boş liste döner."""
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def save_expenses(expenses, path=DATA_FILE):
    """Harcamaları JSON dosyasına yazar."""
    with path.open("w", encoding="utf-8") as f:
        json.dump(expenses, f, ensure_ascii=False, indent=2)


def add_expense(expenses, amount, category, note="", day=None):
    """Listeye yeni bir harcama ekler ve eklenen kaydı döner."""
    if amount <= 0:
        raise ValueError("Tutar sıfırdan büyük olmalı.")
    expense = {
        "amount": round(amount, 2),
        "category": category.lower().strip(),
        "note": note,
        "date": (day or date.today()).isoformat(),  # "YYYY-MM-DD"
    }
    expenses.append(expense)
    return expense

def delete_expense(expenses, index):

    if index < 0 or index >= len(expenses):
        raise IndexError("Geçersiz sıra.")
    return expenses.pop(index)

def export_csv(expenses, path):
    
    with open(path, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["date", "category", "amount", "note"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(expenses)

def monthly_summary(expenses, year, month):
    totals = {}
    for e in expenses:
        parcalar = e["date"].split("-")
        yil = int(parcalar[0])
        ay = int(parcalar[1])
        if year != yil or month != ay:
            continue
        kategori = e["category"]
        tutar = e["amount"]
        totals[kategori] = totals.get(kategori, 0) + tutar
    yuvarlanmis = {k: round(v, 2) for k, v in totals.items()}
    siralanmis = sorted(yuvarlanmis.items(), key=lambda x: x[1], reverse=True)
    return dict(siralanmis)

    


def print_expenses(expenses):
    if not expenses:
        print("Henüz harcama yok.")
        return
    toplam = 0
    for e in expenses:
        print(f"{e['date']}  {e['amount']:>9.2f} TL  {e['category']:<12} {e['note']}")
        toplam = toplam + e['amount']
    print(f"TOPLAM      {toplam:>9.2f} TL")

def build_parser():
    parser = argparse.ArgumentParser(description="Harcama takipçisi")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Harcama ekle")
    p_add.add_argument("amount", type=float)
    p_add.add_argument("category")
    p_add.add_argument("--note", default="")

    sub.add_parser("list", help="Tüm harcamaları listele")

    today = date.today()
    p_sum = sub.add_parser("summary", help="Aylık kategori özeti")
    p_exp = sub.add_parser("export", help="Harcamaları CSV'ye aktar")
    p_exp.add_argument("--path", default="expenses.csv")
    p_sum.add_argument("--year", type=int, default=today.year)
    p_sum.add_argument("--month", type=int, default=today.month)

    return parser


def main():
    args = build_parser().parse_args()
    expenses = load_expenses()

    if args.command == "add":
        e = add_expense(expenses, args.amount, args.category, args.note)
        save_expenses(expenses)
        print(f"Eklendi: {e['amount']} TL ({e['category']})")

    elif args.command == "list":
        print_expenses(expenses)

    elif args.command == "summary":
        result = monthly_summary(expenses, args.year, args.month)
        if not result:
            print(f"{args.month:02d}/{args.year} için harcama yok.")
            return
        print(f"--- {args.month:02d}/{args.year} özeti ---")
        for category, total in result.items():
            print(f"{category:<12} {total:>9.2f} TL")
    elif args.command == "export":
        export_csv(expenses, args.path)
        print(f"Aktarıldı: {args.path}")

if __name__ == "__main__":
    main()
