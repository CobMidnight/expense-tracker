"""Harcama takipçisi için basit arayüz (tkinter).

Çalıştırmak için:  python gui.py
expense_tracker.py ile aynı klasörde olmalı.
"""

import tkinter as tk
from datetime import date
from tkinter import messagebox

from expense_tracker import add_expense, load_expenses, monthly_summary, save_expenses, delete_expense

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
         "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]

expenses = load_expenses()


def refresh_view():
    """Listeyi ve bu ayın özetini ekranda günceller."""
    listbox.delete(0, tk.END)
    for e in expenses:
        listbox.insert(
            tk.END, f"{e['date']}  {e['amount']:>9.2f} TL  {e['category']}  {e['note']}"
        )

    try:
        year = int(year_spin.get())
        month = int(month_spin.get())
    except ValueError:
        summary_label.config(text="Geçersiz ay/yıl")
        return

    if month < 1 or month > 12:
        summary_label.config(text="Geçersiz ay/yıl")
        return

    summary = monthly_summary(expenses, year, month)

    if summary:
        lines = [f"{cat}: {total:.2f} TL" for cat, total in summary.items()]
        summary_label.config(text="Bu ay:\n" + "\n".join(lines))
    else:
        today = date.today()
        secilen = (year, month)
        simdi = (today.year, today.month)

        if secilen < simdi:
            mesaj = f"{AYLAR[month - 1]} {year} için harcama yok."
        elif secilen > simdi:
            mesaj = f"{AYLAR[month - 1]} {year} için henüz harcama yok."
        else:
            mesaj = "Bu ay harcama yok."

        summary_label.config(text=mesaj)


def on_add():
    try:
        amount = float(amount_entry.get())
    except ValueError:
        messagebox.showerror("Hata", "Tutar rakamlardan oluşmalı.")
        return
    
    category = category_entry.get()
    note = note_entry.get()

    try:
        add_expense(expenses, amount, category, note)
    except ValueError as err:
        messagebox.showerror("Hata", str(err))
        return

    save_expenses(expenses)

    refresh_view()

    amount_entry.delete(0, tk.END)
    category_entry.delete(0, tk.END)
    note_entry.delete(0, tk.END)


def on_delete():
    selection = listbox.curselection()
    if not selection:
        messagebox.showwarning("Uyarı", "Önce bir harcama seç")
        return

    sira = selection[0]
    try:
        delete_expense(expenses, sira)
    except IndexError as err:
        messagebox.showerror("Hata", str(err))
        return

    save_expenses(expenses)
    refresh_view()
    

# ---- Pencere ve bileşenler (bu kısma dokunmana gerek yok) ----
root = tk.Tk()
root.title("Harcama Takipçisi")

tk.Label(root, text="Tutar (TL)").grid(row=0, column=0, padx=8, pady=4, sticky="e")
amount_entry = tk.Entry(root)
amount_entry.grid(row=0, column=1, padx=8, pady=4)

tk.Label(root, text="Kategori").grid(row=1, column=0, padx=8, pady=4, sticky="e")
category_entry = tk.Entry(root)
category_entry.grid(row=1, column=1, padx=8, pady=4)

tk.Label(root, text="Not").grid(row=2, column=0, padx=8, pady=4, sticky="e")
note_entry = tk.Entry(root)
note_entry.grid(row=2, column=1, padx=8, pady=4)

tk.Button(root, text="Ekle", command=on_add).grid(row=3, column=0, columnspan=2, pady=8)

listbox = tk.Listbox(root, width=60, height=10)
listbox.grid(row=4, column=0, columnspan=2, padx=8, pady=4)

summary_label = tk.Label(root, text="", justify="left")
summary_label.grid(row=5, column=0, columnspan=2, padx=8, pady=8, sticky="w")
tk.Button(root, text="Seçileni Sil", command=on_delete).grid(row=6, column=0, columnspan=2, pady=8)

tk.Label(root, text="Ay").grid(row=7, column=0, sticky="e", padx=8)
month_spin = tk.Spinbox(root, from_=1, to=12, width=6, command=refresh_view)
month_spin.grid(row=7, column=1, sticky="w")

tk.Label(root, text="Yıl").grid(row=8, column=0, sticky="e", padx=8)
year_spin = tk.Spinbox(root, from_=2000, to=2100, width=6, command=refresh_view)
year_spin.grid(row=8, column=1, sticky="w")

month_spin.delete(0, tk.END)
month_spin.insert(0, date.today().month)

year_spin.delete(0, tk.END)
year_spin.insert(0, date.today().year)

refresh_view()
root.mainloop()
