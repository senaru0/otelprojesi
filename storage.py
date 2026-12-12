import json
import os

ROOMS_FILE = "rooms.json"
RESERVATIONS_FILE = "reservations.json"


def _varsayilan_odalar():
    return [
        {"oda_no": "101", "tip": "Tek Kişilik", "kapasite": 1, "gecelik_fiyat": 1500.0},
        {"oda_no": "102", "tip": "Çift Kişilik", "kapasite": 2, "gecelik_fiyat": 2400.0},
        {"oda_no": "201", "tip": "Aile Odası", "kapasite": 4, "gecelik_fiyat": 3600.0},
        {"oda_no": "301", "tip": "Suit Oda", "kapasite": 3, "gecelik_fiyat": 4800.0},
    ]


def json_oku(dosya_adi, varsayilan_veri):
    if not os.path.exists(dosya_adi):
        json_yaz(dosya_adi, varsayilan_veri)
        return list(varsayilan_veri)
    try:
        with open(dosya_adi, "r", encoding="utf-8") as f:
            veri = json.load(f)
        if not isinstance(veri, list):
            return list(varsayilan_veri)
        return veri
    except (json.JSONDecodeError, OSError):
        return list(varsayilan_veri)


def json_yaz(dosya_adi, veri):
    try:
        with open(dosya_adi, "w", encoding="utf-8") as f:
            json.dump(veri, f, ensure_ascii=False, indent=4)
        return True
    except OSError:
        return False


def odalari_yukle(dosya_adi=ROOMS_FILE):
    return json_oku(dosya_adi, _varsayilan_odalar())


def odalari_kaydet(odalar, dosya_adi=ROOMS_FILE):
    return json_yaz(dosya_adi, odalar)


def rezervasyonlari_yukle(dosya_adi=RESERVATIONS_FILE):
    return json_oku(dosya_adi, [])


def rezervasyonlari_kaydet(rezervasyonlar, dosya_adi=RESERVATIONS_FILE):
    return json_yaz(dosya_adi, rezervasyonlar)


def verileri_baslat():
    return odalari_yukle(), rezervasyonlari_yukle()

