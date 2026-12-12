import tkinter as tk
from tkinter import messagebox, ttk


def sayfa_goster(frame):
    frame.tkraise()


def hata_goster(mesaj, baslik="Hata"):
    messagebox.showerror(baslik, mesaj)


def uyari_goster(mesaj, baslik="Uyarı"):
    messagebox.showwarning(baslik, mesaj)


def bilgi_goster(mesaj, baslik="Bilgi"):
    messagebox.showinfo(baslik, mesaj)


def tablo_olustur(parent, sutunlar, basliklar, genislikler):
    cerceve = tk.Frame(parent)
    cerceve.pack(fill="both", expand=True)

    dikey_scroll = ttk.Scrollbar(cerceve, orient="vertical")
    yatay_scroll = ttk.Scrollbar(cerceve, orient="horizontal")

    tablo = ttk.Treeview(
        cerceve,
        columns=sutunlar,
        show="headings",
        yscrollcommand=dikey_scroll.set,
        xscrollcommand=yatay_scroll.set,
    )
    dikey_scroll.config(command=tablo.yview)
    yatay_scroll.config(command=tablo.xview)

    for sutun, baslik, genislik in zip(sutunlar, basliklar, genislikler):
        tablo.heading(sutun, text=baslik)
        tablo.column(sutun, width=genislik, anchor="center")

    dikey_scroll.pack(side="right", fill="y")
    yatay_scroll.pack(side="bottom", fill="x")
    tablo.pack(side="left", fill="both", expand=True)
    return tablo


def tablo_doldur(tablo, satirlar):
    for kayit in tablo.get_children():
        tablo.delete(kayit)
    for satir in satirlar:
        tablo.insert("", "end", values=satir)
