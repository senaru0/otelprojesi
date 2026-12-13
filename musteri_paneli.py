import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta

import storage
import ui_helpers
from rezervasyon_yoneticisi import RezervasyonYoneticisi


class MusteriPaneli(tk.Toplevel):
    """Müşteri tarafı işlemlerini yöneten Tkinter penceresi."""

    def __init__(self, master, sistem):
        super().__init__(master)
        self.sistem = sistem
        self.title("Müşteri Paneli - Mini Otel Rezervasyon Sistemi")
        self.geometry("920x620")
        self.minsize(820, 540)

        self._yonetici_hazirla()
        self._arayuz_olustur()
        self._tum_odalari_listele()

    def _yonetici_hazirla(self):
        """Sena'nın storage modülünden güncel oda ve rezervasyonları yükler."""
        odalar, rezervasyonlar = storage.verileri_baslat()
        self.rez_yoneticisi = RezervasyonYoneticisi(odalar, rezervasyonlar)

    def _kaydet_ve_senkronize_et(self):
        storage.rezervasyonlari_kaydet(self.rez_yoneticisi.rezervasyonlar)
        self.sistem.verileri_yukle()

    def _arayuz_olustur(self):
        ust = ttk.Frame(self, padding=(12, 8))
        ust.pack(fill="x")
        ttk.Label(ust, text="Müşteri Rezervasyon Paneli", font=("Segoe UI", 12, "bold")).pack(side="left")
        ttk.Button(ust, text="Ana Ekrana Dön", command=self.destroy).pack(side="right")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.tab_ara_olustur = ttk.Frame(notebook, padding=10)
        self.tab_sorgula_iptal = ttk.Frame(notebook, padding=10)

        notebook.add(self.tab_ara_olustur, text="Oda Ara & Rezervasyon Yap")
        notebook.add(self.tab_sorgula_iptal, text="Rezervasyon Sorgula & İptal")

        self._ara_olustur_sekmesi()
        self._sorgula_iptal_sekmesi()

    # =========================================================================
    # SEKME 1: ODA LİSTELEME, UYGUN ODA ARAMA & REZERVASYON OLUŞTURMA
    # =========================================================================
    def _ara_olustur_sekmesi(self):
        arama_frame = ttk.LabelFrame(self.tab_ara_olustur, text="1. Tarih ve Kişi Sayısına Göre Oda Ara", padding=10)
        arama_frame.pack(fill="x", pady=(0, 10))

        bugun = date.today().strftime("%Y-%m-%d")
        yarin = (date.today() + timedelta(days=1)).strftime("%Y-%m-%d")

        ttk.Label(arama_frame, text="Giriş (YYYY-AA-GG):").grid(row=0, column=0, padx=4, pady=4)
        self.ent_giris = ttk.Entry(arama_frame, width=13)
        self.ent_giris.insert(0, bugun)
        self.ent_giris.grid(row=0, column=1, padx=4, pady=4)

        ttk.Label(arama_frame, text="Çıkış (YYYY-AA-GG):").grid(row=0, column=2, padx=4, pady=4)
        self.ent_cikis = ttk.Entry(arama_frame, width=13)
        self.ent_cikis.insert(0, yarin)
        self.ent_cikis.grid(row=0, column=3, padx=4, pady=4)

        ttk.Label(arama_frame, text="Kişi Sayısı:").grid(row=0, column=4, padx=4, pady=4)
        self.ent_kisi = ttk.Entry(arama_frame, width=6)
        self.ent_kisi.insert(0, "1")
        self.ent_kisi.grid(row=0, column=5, padx=4, pady=4)

        ttk.Button(arama_frame, text="Uygun Odaları Ara", command=self._uygun_odalari_ara).grid(
            row=0, column=6, padx=8, pady=4
        )
        ttk.Button(arama_frame, text="Tüm Odaları Göster", command=self._tum_odalari_listele).grid(
            row=0, column=7, padx=4, pady=4
        )

        # Oda Tablosu
        self.tree_odalar = ui_helpers.tablo_olustur(
            self.tab_ara_olustur,
            sutunlar=("oda_no", "tip", "kapasite", "gecelik_fiyat", "toplam_tutar"),
            basliklar=("Oda No", "Oda Tipi", "Kapasite", "Gecelik Fiyat (TL)", "Tahmini Toplam (TL)"),
            genislikler=(90, 170, 90, 150, 160),
        )
        self.tree_odalar.bind("<<TreeviewSelect>>", self._oda_secildi)

        # Müşteri Bilgileri & Rezervasyon Oluşturma Formu
        form = ttk.LabelFrame(self.tab_ara_olustur, text="2. Seçili Oda İçin Rezervasyon Oluştur", padding=10)
        form.pack(fill="x", pady=(10, 0))

        ttk.Label(form, text="Seçili Oda No:").grid(row=0, column=0, padx=4, pady=4)
        self.ent_secili_oda = ttk.Entry(form, width=10, state="readonly")
        self.ent_secili_oda.grid(row=0, column=1, padx=4, pady=4)

        ttk.Label(form, text="Ad:").grid(row=0, column=2, padx=4, pady=4)
        self.ent_ad = ttk.Entry(form, width=14)
        self.ent_ad.grid(row=0, column=3, padx=4, pady=4)

        ttk.Label(form, text="Soyad:").grid(row=0, column=4, padx=4, pady=4)
        self.ent_soyad = ttk.Entry(form, width=14)
        self.ent_soyad.grid(row=0, column=5, padx=4, pady=4)

        ttk.Label(form, text="Telefon:").grid(row=0, column=6, padx=4, pady=4)
        self.ent_telefon = ttk.Entry(form, width=14)
        self.ent_telefon.grid(row=0, column=7, padx=4, pady=4)

        ttk.Button(form, text="Rezervasyon Oluştur", command=self._rezervasyon_olustur).grid(
            row=0, column=8, padx=8, pady=4
        )

    def _tum_odalari_listele(self):
        self._yonetici_hazirla()
        satirlar = []
        for o in self.rez_yoneticisi.odalar:
            if o.get("durum", "Aktif") != "Aktif":
                continue
            tip = o.get("tip") or o.get("oda_tipi", "")
            satirlar.append((o["oda_no"], tip, o["kapasite"], f"{float(o['gecelik_fiyat']):.2f}", "-"))
        ui_helpers.tablo_doldur(self.tree_odalar, satirlar)

    def _uygun_odalari_ara(self):
        self._yonetici_hazirla()
        try:
            kisi = int(self.ent_kisi.get())
            uygunlar, gece = self.rez_yoneticisi.uygun_odalari_bul(
                self.ent_giris.get(), self.ent_cikis.get(), kisi
            )
        except ValueError as err:
            ui_helpers.hata_goster(str(err), "Arama Hatası")
            return

        if not uygunlar:
            ui_helpers.tablo_doldur(self.tree_odalar, [])
            ui_helpers.uyari_goster("Seçilen tarih ve kişi sayısına uygun boş oda bulunamadı.")
            return

        satirlar = []
        for o in uygunlar:
            tip = o.get("tip") or o.get("oda_tipi", "")
            fiyat = float(o["gecelik_fiyat"])
            satirlar.append((o["oda_no"], tip, o["kapasite"], f"{fiyat:.2f}", f"{gece * fiyat:.2f} ({gece} gece)"))
        ui_helpers.tablo_doldur(self.tree_odalar, satirlar)

    def _oda_secildi(self, _e):
        secili = self.tree_odalar.selection()
        if not secili:
            return
        oda_no = self.tree_odalar.item(secili[0], "values")[0]
        self.ent_secili_oda.config(state="normal")
        self.ent_secili_oda.delete(0, tk.END)
        self.ent_secili_oda.insert(0, oda_no)
        self.ent_secili_oda.config(state="readonly")

    def _rezervasyon_olustur(self):
        oda_no = self.ent_secili_oda.get().strip()
        if not oda_no:
            ui_helpers.uyari_goster("Lütfen tablodan bir oda seçin.")
            return

        self._yonetici_hazirla()
        try:
            kisi = int(self.ent_kisi.get())
            giris, cikis, gece = self.rez_yoneticisi.tarih_dogrula(
                self.ent_giris.get(), self.ent_cikis.get()
            )
            oda = next((o for o in self.rez_yoneticisi.odalar if str(o["oda_no"]) == oda_no), None)
            if not oda:
                raise ValueError("Seçilen oda bulunamadı.")
            tutar = gece * float(oda["gecelik_fiyat"])

            onay = messagebox.askyesno(
                "Rezervasyon Onayı",
                f"Oda {oda_no} için {gece} gece konaklama\n"
                f"Tarih: {giris.strftime('%Y-%m-%d')} -> {cikis.strftime('%Y-%m-%d')}\n"
                f"Toplam Tutar: {tutar:,.2f} TL\n\nOnaylıyor musunuz?",
                parent=self,
            )
            if not onay:
                return

            yeni_rez = self.rez_yoneticisi.rezervasyon_olustur(
                ad=self.ent_ad.get(),
                soyad=self.ent_soyad.get(),
                telefon=self.ent_telefon.get(),
                oda_no=oda_no,
                giris_str=self.ent_giris.get(),
                cikis_str=self.ent_cikis.get(),
                kisi_sayisi=kisi,
                kaydet_callback=self._kaydet_ve_senkronize_et,
            )
            ui_helpers.bilgi_goster(
                f"Rezervasyonunuz oluşturuldu!\n\n"
                f"Rezervasyon No: {yeni_rez['rez_no']}\n"
                f"Toplam Tutar: {yeni_rez['toplam_tutar']:,.2f} TL",
                "Rezervasyon Başarılı",
            )
            self.ent_ad.delete(0, tk.END)
            self.ent_soyad.delete(0, tk.END)
            self.ent_telefon.delete(0, tk.END)
            self._uygun_odalari_ara()
        except ValueError as err:
            ui_helpers.hata_goster(str(err), "Rezervasyon Hatası")

    # =========================================================================
    # SEKME 2: REZERVASYON SORGULAMA & İPTAL
    # =========================================================================
    def _sorgula_iptal_sekmesi(self):
        ust = ttk.Frame(self.tab_sorgula_iptal)
        ust.pack(fill="x", pady=(0, 12))

        ttk.Label(ust, text="Rezervasyon No (Örn: REZ-8F3A1B):").pack(side="left")
        self.ent_sorgu_no = ttk.Entry(ust, width=20)
        self.ent_sorgu_no.pack(side="left", padx=8)
        ttk.Button(ust, text="Sorgula", command=self._rezervasyon_sorgula).pack(side="left", padx=4)
        ttk.Button(ust, text="Rezervasyonu İptal Et", command=self._rezervasyon_iptal).pack(
            side="left", padx=4
        )

        detay_frame = ttk.LabelFrame(self.tab_sorgula_iptal, text="Rezervasyon Detayları", padding=15)
        detay_frame.pack(fill="both", expand=True)

        self.lbl_sorgu_sonuc = ttk.Label(
            detay_frame,
            text="Sorgulamak için yukarıya rezervasyon numaranızı girin.",
            font=("Segoe UI", 10),
            justify="left",
        )
        self.lbl_sorgu_sonuc.pack(anchor="nw")

    def _rezervasyon_sorgula(self):
        self._yonetici_hazirla()
        try:
            rez = self.rez_yoneticisi.rezervasyon_sorgula(self.ent_sorgu_no.get())
        except ValueError as err:
            self.lbl_sorgu_sonuc.config(text="Kayıt bulunamadı.")
            ui_helpers.hata_goster(str(err), "Bulunamadı")
            return

        oda_tipi = rez.get("oda_tipi") or rez.get("tip", "-")
        self.lbl_sorgu_sonuc.config(
            text=(
                f"Rezervasyon No : {rez['rez_no']}\n"
                f"Durum          : {rez['durum']}\n"
                f"Müşteri        : {rez['ad']} {rez['soyad']} ({rez['telefon']})\n"
                f"Oda            : {rez['oda_no']} ({oda_tipi})\n"
                f"Giriş - Çıkış  : {rez['giris_tarihi']}  ->  {rez['cikis_tarihi']}\n"
                f"Kişi Sayısı    : {rez['kisi_sayisi']}\n"
                f"Toplam Tutar   : {float(rez['toplam_tutar']):,.2f} TL"
            )
        )

    def _rezervasyon_iptal(self):
        rez_no = self.ent_sorgu_no.get().strip()
        if not rez_no:
            ui_helpers.uyari_goster("Lütfen iptal edilecek rezervasyon numarasını girin.")
            return
        if not messagebox.askyesno("İptal Onayı", f"{rez_no} numaralı rezervasyon iptal edilsin mi?", parent=self):
            return
        self._yonetici_hazirla()
        try:
            self.rez_yoneticisi.rezervasyon_iptal_et(rez_no, kaydet_callback=self._kaydet_ve_senkronize_et)
            ui_helpers.bilgi_goster(f"{rez_no} iptal edildi.", "İptal Başarılı")
            self._rezervasyon_sorgula()
        except ValueError as err:
            ui_helpers.hata_goster(str(err), "İptal Hatası")
