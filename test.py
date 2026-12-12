import os
import tkinter as tk

import storage  # pyright: ignore[reportMissingImports]
import ui_helpers  # pyright: ignore[reportMissingImports]
import validators  # pyright: ignore[reportMissingImports]

TEST_ROOMS = "test_rooms.json"
TEST_REZ = "test_rez.json"


def storage_testi():
    odalar = storage.odalari_yukle(TEST_ROOMS)
    assert len(odalar) >= 1, "Varsayılan odalar yüklenemedi."
    assert storage.odalari_kaydet(odalar, TEST_ROOMS) is True

    rez = storage.rezervasyonlari_yukle(TEST_REZ)
    assert rez == [], "Başlangıç rezervasyon listesi boş olmalıdır."
    assert storage.rezervasyonlari_kaydet([], TEST_REZ) is True
    print("storage.py testi geçti.")


def validators_testi():
    odalar = storage.odalari_yukle(TEST_ROOMS)

    ok, _ = validators.oda_ekleme_dogrula(odalar, "101", "Suit Oda", "2", "3000")
    assert ok is False, "Mevcut oda numarası engellenmeliydi."

    ok, _ = validators.oda_ekleme_dogrula(odalar, "401", "Çift Kişilik", "-1", "2000")
    assert ok is False, "Negatif kapasite engellenmeliydi."

    ok, _ = validators.rezervasyon_bilgisi_dogrula(
        odalar, "Ali", "Veli", "05551112233", "101", "2026-12-25", "2026-12-23", "1"
    )
    assert ok is False, "Çıkış tarihi girişten önce olamazdı."

    ok, _ = validators.rezervasyon_bilgisi_dogrula(
        odalar, "Ali", "Veli", "05551112233", "101", "2026-12-23", "2026-12-25", "5"
    )
    assert ok is False, "Kapasite aşımı engellenmeliydi."

    ok, _ = validators.yonetici_giris_dogrula("admin", "yanlis", "admin", "1234")
    assert ok is False, "Hatalı yönetici şifresi engellenmeliydi."

    ok, _ = validators.yonetici_giris_dogrula("admin", "1234", "admin", "1234")
    assert ok is True, "Doğru yönetici girişi kabul edilmeliydi."

    print("validators.py testi geçti.")


def ui_helpers_testi():
    pencere = tk.Tk()
    pencere.title("UI Helpers Test")
    pencere.geometry("600x300")

    sayfa1 = tk.Frame(pencere)
    sayfa2 = tk.Frame(pencere)
    for sayfa in (sayfa1, sayfa2):
        sayfa.place(relwidth=1, relheight=1)

    tablo = ui_helpers.tablo_olustur(
        sayfa1,
        sutunlar=("oda_no", "tip", "kapasite", "gecelik_fiyat"),
        basliklar=("Oda No", "Oda Tipi", "Kapasite", "Gecelik Fiyat"),
        genislikler=(100, 150, 100, 150),
    )
    odalar = storage.odalari_yukle(TEST_ROOMS)
    satirlar = [
        (o["oda_no"], o["tip"], o["kapasite"], o["gecelik_fiyat"]) for o in odalar
    ]
    ui_helpers.tablo_doldur(tablo, satirlar)

    tk.Button(sayfa1, text="Sayfa 2'ye Geç", command=lambda: ui_helpers.sayfa_goster(sayfa2)).pack(pady=5)
    tk.Button(sayfa1, text="Bilgi", command=lambda: ui_helpers.bilgi_goster("Bilgi mesajı")).pack(pady=2)
    tk.Button(sayfa1, text="Uyarı", command=lambda: ui_helpers.uyari_goster("Uyarı mesajı")).pack(pady=2)
    tk.Button(sayfa1, text="Hata", command=lambda: ui_helpers.hata_goster("Hata mesajı")).pack(pady=2)
    tk.Button(sayfa2, text="Sayfa 1'e Dön", command=lambda: ui_helpers.sayfa_goster(sayfa1)).pack(pady=20)

    ui_helpers.sayfa_goster(sayfa1)
    pencere.mainloop()


def temizlik():
    for dosya in (TEST_ROOMS, TEST_REZ):
        if os.path.exists(dosya):
            os.remove(dosya)


if __name__ == "__main__":
    try:
        storage_testi()
        validators_testi()
        ui_helpers_testi()
    finally:
        temizlik()
