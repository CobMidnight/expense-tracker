from datetime import date

import pytest

from expense_tracker import add_expense, delete_expense, monthly_summary, export_csv


def make_data():
    expenses = []
    add_expense(expenses, 200, "Market", day=date(2026, 11, 3))
    add_expense(expenses, 250.5, "market", day=date(2026, 11, 20))
    add_expense(expenses, 120, "ulasim", day=date(2026, 11, 5))
    add_expense(expenses, 999, "market", day=date(2026, 10, 30))  # başka ay
    add_expense(expenses, 50, "market", day=date(2025, 11, 10))   # başka yıl
    return expenses


def test_sums_by_category_for_given_month():
    result = monthly_summary(make_data(), 2026, 11)
    assert result == {"market": 450.5, "ulasim": 120.0}


def test_sorted_by_total_descending():
    result = monthly_summary(make_data(), 2026, 11)
    assert list(result.keys()) == ["market", "ulasim"]


def test_empty_month_returns_empty_dict():
    assert monthly_summary(make_data(), 2026, 1) == {}


def test_rounding():
    expenses = []
    add_expense(expenses, 0.1, "x", day=date(2026, 11, 1))
    add_expense(expenses, 0.2, "x", day=date(2026, 11, 2))
    assert monthly_summary(expenses, 2026, 11) == {"x": 0.3}

def test_delete_removes_and_returns():
    expenses = make_data()
    silinen = delete_expense(expenses, 0)
    assert silinen["amount"] == 200
    assert len(expenses) == 4


def test_delete_invalid_index():
    with pytest.raises(IndexError):
        delete_expense(make_data(), 99)


def test_delete_negative_index():
    with pytest.raises(IndexError):
        delete_expense(make_data(), -1)

def test_export_csv(tmp_path):
    dosya = tmp_path / "out.csv"
    export_csv(make_data(), dosya)
    satirlar = dosya.read_text(encoding="utf-8").splitlines()
    assert satirlar[0] == "date,category,amount,note"
    assert len(satirlar) == 6  # 1 başlık + 5 harcama