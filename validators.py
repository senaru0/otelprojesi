from datetime import datetime

TARIH_FORMATI = "%Y-%m-%d"


def bos_mu(deger):
    return not isinstance(deger, str) or len(deger.strip()) == 0


def pozitif_tam_sayi_dogrula(deger, alan_adi="Değer"):
    if isinstance(deger, bool):
        return False, f"{alan_adi} geçerli bir tam sayı olmalıdır."
    metin = str(deger).strip()
    if not metin:
        return False, f"{alan_adi} boş bırakılamaz."
    try:
        sayi = int(metin)
    except ValueError:
        return False, f"{alan_adi} sayısal bir tam değer olmalıdır."
    if sayi <= 0:
        return False, f"{alan_adi} sıfırdan büyük olmalıdır."
    return True, sayi


def pozitif_ucret_dogrula(deger, alan_adi="Gecelik fiyat"):
    if isinstance(deger, bool):
        return False, f"{alan_adi} geçerli bir sayı olmalıdır."
    metin = str(deger).strip().replace(",", ".")
    if not metin:
        return False, f"{alan_adi} boş bırakılamaz."
    try:
        tutar = float(metin)
    except ValueError:
        return False, f"{alan_adi} geçerli bir sayı olmalıdır."
    if tutar <= 0:
        return False, f"{alan_adi} sıfırdan büyük olmalıdır."
    return True, round(tutar, 2)


def tarih_araligi_dogrula(giris_str, cikis_str):
    if bos_mu(giris_str) or bos_mu(cikis_str):
        return False, "Giriş ve çıkış tarihleri boş bırakılamaz."
    try:
        giris_dt = datetime.strptime(giris_str.strip(), TARIH_FORMATI).date()
        cikis_dt = datetime.strptime(cikis_str.strip(), TARIH_FORMATI).date()
    except ValueError:
        return False, "Tarihler YYYY-AA-GG formatında geçerli bir tarih olmalıdır."
    if cikis_dt <= giris_dt:
        return False, "Çıkış tarihi giriş tarihinden sonra olmalıdır."
    return True, (giris_dt, cikis_dt)


def oda_bul(odalar, oda_no):
    aranan = str(oda_no).strip()
    for oda in odalar:
        if str(oda.get("oda_no", "")).strip() == aranan:
            return oda
    return None


def rezervasyon_bul(rezervasyonlar, rez_no):
    aranan = str(rez_no).strip()
    for rez in rezervasyonlar:
        if str(rez.get("rez_no", "")).strip() == aranan:
            return rez
    return None


def oda_ekleme_dogrula(odalar, oda_no, tip, kapasite, gecelik_fiyat):
    if bos_mu(oda_no):
        return False, "Oda numarası boş bırakılamaz."
    if oda_bul(odalar, oda_no) is not None:
        return False, "Bu oda numarasına sahip başka bir oda zaten mevcut."
    if bos_mu(tip):
        return False, "Oda tipi boş bırakılamaz."

    kap_ok, kap_sonuc = pozitif_tam_sayi_dogrula(kapasite, "Kişi kapasitesi")
    if not kap_ok:
        return False, kap_sonuc

    fiyat_ok, fiyat_sonuc = pozitif_ucret_dogrula(gecelik_fiyat, "Gecelik fiyat")
    if not fiyat_ok:
        return False, fiyat_sonuc

    return True, {
        "oda_no": str(oda_no).strip(),
        "tip": tip.strip(),
        "kapasite": kap_sonuc,
        "gecelik_fiyat": fiyat_sonuc,
    }


def rezervasyon_bilgisi_dogrula(odalar, ad, soyad, telefon, oda_no, giris_str, cikis_str, kisi_sayisi):
    if bos_mu(ad):
        return False, "Ad alanı boş bırakılamaz."
    if bos_mu(soyad):
        return False, "Soyad alanı boş bırakılamaz."
    if bos_mu(telefon):
        return False, "Telefon numarası boş bırakılamaz."

    oda = oda_bul(odalar, oda_no)
    if oda is None:
        return False, "Girilen oda numarası sistemde bulunamadı."

    tarih_ok, tarih_sonuc = tarih_araligi_dogrula(giris_str, cikis_str)
    if not tarih_ok:
        return False, tarih_sonuc

    kisi_ok, kisi_sonuc = pozitif_tam_sayi_dogrula(kisi_sayisi, "Kişi sayısı")
    if not kisi_ok:
        return False, kisi_sonuc

    if kisi_sonuc > int(oda["kapasite"]):
        return False, "Kişi sayısı oda kapasitesini aşamaz."

    giris_dt, cikis_dt = tarih_sonuc
    return True, {
        "ad": ad.strip(),
        "soyad": soyad.strip(),
        "telefon": str(telefon).strip(),
        "oda_no": str(oda["oda_no"]).strip(),
        "giris_tarihi": giris_dt.strftime(TARIH_FORMATI),
        "cikis_tarihi": cikis_dt.strftime(TARIH_FORMATI),
        "kisi_sayisi": kisi_sonuc,
    }


def yonetici_giris_dogrula(kullanici_adi, sifre, beklenen_kullanici, beklenen_sifre):
    if bos_mu(kullanici_adi) or bos_mu(sifre):
        return False, "Kullanıcı adı ve şifre boş bırakılamaz."
    if kullanici_adi.strip() == beklenen_kullanici and sifre == beklenen_sifre:
        return True, "Giriş başarılı."
    return False, "Hatalı kullanıcı adı veya şifre."
