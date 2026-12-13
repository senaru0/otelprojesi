"""
Mini Otel Rezervasyon Sistemi - Ana Giriş Ekranı
Tüm modülleri (Müşteri Paneli ve Yönetici Paneli) tek merkezden başlatır.
"""

import tkinter as tk
from tkinter import ttk

import ui_helpers
from models import OtelSistemi
from admin_panel import YoneticiGirisEkrani

try:
    from musteri_paneli import MusteriPaneli
except ImportError:
    MusteriPaneli = None


class AnaGirisEkrani(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mini Otel Rezervasyon Sistemi")
        self.geometry("420x280")
        self.resizable(False, False)

        self.sistem = OtelSistemi()
        self._arayuz_olustur()

    def _arayuz_olustur(self):
        cerceve = ttk.Frame(self, padding=25)
        cerceve.pack(fill="both", expand=True)

        ttk.Label(
            cerceve,
            text="Mini Otel Rezervasyon Sistemi",
            font=("Segoe UI", 15, "bold"),
        ).pack(pady=(0, 8))

        ttk.Label(
            cerceve,
            text="Lütfen devam etmek için panel seçiniz:",
            font=("Segoe UI", 10),
        ).pack(pady=(0, 24))

        ttk.Button(
            cerceve,
            text="Müşteri Paneli",
            width=26,
            command=self._musteri_panelini_ac,
        ).pack(pady=8, ipady=6)

        ttk.Button(
            cerceve,
            text="Yönetici Girişi",
            width=26,
            command=self._yonetici_girisi_ac,
        ).pack(pady=8, ipady=6)

        ttk.Label(
            cerceve,
            text="Sena  •  Melis  •  Elif",
            font=("Segoe UI", 9),
            foreground="#666666",
        ).pack(side="bottom")

    def _musteri_panelini_ac(self):
        if MusteriPaneli is None:
            ui_helpers.bilgi_goster(
                "Müşteri Paneli (musteri_paneli.py) henüz eklenmedi.",
                "Bilgi",
            )
            return
        MusteriPaneli(self, self.sistem)

    def _yonetici_girisi_ac(self):
        self.sistem.verileri_yukle()
        YoneticiGirisEkrani(self, self.sistem)


if __name__ == "__main__":
    uygulama = AnaGirisEkrani()
    uygulama.mainloop()
