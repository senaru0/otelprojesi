from datetime import datetime
import uuid
import storage


def _tarih_ayristir(tarih_str):
    """Hem YYYY-AA-GG (Sena/Melis) hem GG.AA.YYYY (Elif) formatlarını kabul eder."""
    metin = str(tarih_str).strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(metin, fmt).date()
        except ValueError:
            continue
    raise ValueError("Tarih formatı YYYY-AA-GG (ör. 2026-12-15) veya GG.AA.YYYY (ör. 15.12.2026) olmalıdır.")


class RezervasyonYoneticisi:
    IPTAL_DURUMLARI = ("İptal", "İptal Edildi")

    def __init__(self, odalar=None, rezervasyonlar=None):
        if odalar is None or rezervasyonlar is None:
            yuklenen_odalar, yuklenen_rez = storage.verileri_baslat()
            self.odalar = yuklenen_odalar if odalar is None else odalar
            self.rezervasyonlar = yuklenen_rez if rezervasyonlar is None else rezervasyonlar
        else:
            self.odalar = odalar
            self.rezervasyonlar = rezervasyonlar

    def _kaydet(self, kaydet_callback=None):
        if kaydet_callback:
            kaydet_callback()
        else:
            storage.rezervasyonlari_kaydet(self.rezervasyonlar)

    @staticmethod
    def tarih_dogrula(giris_str, cikis_str):
        """Tarihleri kontrol eder ve (giris_date, cikis_date, gece_sayisi) döner."""
        giris = _tarih_ayristir(giris_str)
        cikis = _tarih_ayristir(cikis_str)

        if giris < datetime.now().date():
            raise ValueError("Geçmiş bir tarihe rezervasyon yapılamaz.")
        if cikis <= giris:
            raise ValueError("Çıkış tarihi, giriş tarihinden en az 1 gün sonra olmalıdır.")

        gece_sayisi = (cikis - giris).days
        return giris, cikis, gece_sayisi

    def tarih_cakisiyor_mu(self, oda_no, yeni_giris, yeni_cikis):
        """Belirtilen oda için aktif rezervasyonlarla tarih çakışması olup olmadığını kontrol eder."""
        for rez in self.rezervasyonlar:
            if str(rez.get("oda_no", "")).strip() == str(oda_no).strip() and rez.get("durum") not in self.IPTAL_DURUMLARI:
                mevcut_giris = _tarih_ayristir(rez["giris_tarihi"])
                mevcut_cikis = _tarih_ayristir(rez["cikis_tarihi"])

                # Çıkış günü yeni girişe izin veren çakışma kontrolü
                if yeni_giris < mevcut_cikis and yeni_cikis > mevcut_giris:
                    return True
        return False

    def uygun_odalari_bul(self, giris_str, cikis_str, kisi_sayisi):
        """Kapasite, oda durumu ve tarih uygunluğuna göre müsait odaları listeler."""
        giris, cikis, gece_sayisi = self.tarih_dogrula(giris_str, cikis_str)

        if int(kisi_sayisi) <= 0:
            raise ValueError("Kişi sayısı en az 1 olmalıdır.")

        uygun_odalar = []
        for oda in self.odalar:
            if oda.get("durum", "Aktif") != "Aktif":
                continue
            if int(oda["kapasite"]) >= int(kisi_sayisi):
                if not self.tarih_cakisiyor_mu(oda["oda_no"], giris, cikis):
                    uygun_odalar.append(oda)
        return uygun_odalar, gece_sayisi

    def benzersiz_rez_no_uret(self):
        """Örn: REZ-8F3A1B formatında benzersiz kod üretir."""
        mevcut_kodlar = {r["rez_no"] for r in self.rezervasyonlar}
        while True:
            yeni_kod = f"REZ-{uuid.uuid4().hex[:6].upper()}"
            if yeni_kod not in mevcut_kodlar:
                return yeni_kod

    def rezervasyon_olustur(self, ad, soyad, telefon, oda_no, giris_str, cikis_str, kisi_sayisi, kaydet_callback=None):
        """Tüm kontrolleri yapar, rezervasyonu oluşturur ve dosyaya kaydeder."""
        if not str(ad).strip() or not str(soyad).strip() or not str(telefon).strip():
            raise ValueError("Ad, soyad ve telefon alanları boş bırakılamaz.")

        giris, cikis, gece_sayisi = self.tarih_dogrula(giris_str, cikis_str)
        kisi_sayisi = int(kisi_sayisi)
        if kisi_sayisi <= 0:
            raise ValueError("Kişi sayısı en az 1 olmalıdır.")

        secilen_oda = next((o for o in self.odalar if str(o["oda_no"]).strip() == str(oda_no).strip()), None)
        if not secilen_oda:
            raise ValueError("Seçilen oda sistemde bulunamadı.")
        if secilen_oda.get("durum", "Aktif") != "Aktif":
            raise ValueError("Seçilen oda şu anda bakımda olduğu için rezervasyon yapılamaz.")
        if kisi_sayisi > int(secilen_oda["kapasite"]):
            raise ValueError(f"Bu oda en fazla {secilen_oda['kapasite']} kişiliktir.")
        if self.tarih_cakisiyor_mu(secilen_oda["oda_no"], giris, cikis):
            raise ValueError("Seçilen oda bu tarihler arasında doludur.")

        toplam_tutar = round(gece_sayisi * float(secilen_oda["gecelik_fiyat"]), 2)
        rez_no = self.benzersiz_rez_no_uret()
        oda_tipi = secilen_oda.get("tip") or secilen_oda.get("oda_tipi", "")

        yeni_rezervasyon = {
            "rez_no": rez_no,
            "ad": ad.strip(),
            "soyad": soyad.strip(),
            "telefon": str(telefon).strip(),
            "oda_no": str(secilen_oda["oda_no"]).strip(),
            "oda_tipi": oda_tipi,
            "giris_tarihi": giris.strftime("%Y-%m-%d"),
            "cikis_tarihi": cikis.strftime("%Y-%m-%d"),
            "kisi_sayisi": kisi_sayisi,
            "gece_sayisi": gece_sayisi,
            "toplam_tutar": toplam_tutar,
            "durum": "Aktif",
        }

        self.rezervasyonlar.append(yeni_rezervasyon)
        self._kaydet(kaydet_callback)
        return yeni_rezervasyon

    def rezervasyon_sorgula(self, rez_no):
        """Rezervasyon numarasına göre kaydı bulur."""
        aranan = str(rez_no).strip().upper()
        for rez in self.rezervasyonlar:
            if str(rez.get("rez_no", "")).upper() == aranan:
                return rez
        raise ValueError("Girilen numaraya ait rezervasyon bulunamadı.")

    def rezervasyon_iptal_et(self, rez_no, kaydet_callback=None):
        """Aktif rezervasyonu iptal eder ve odayı tekrar müsait hale getirir."""
        rez = self.rezervasyon_sorgula(rez_no)
        if rez.get("durum") in self.IPTAL_DURUMLARI:
            raise ValueError("Bu rezervasyon zaten iptal edilmiş.")
        rez["durum"] = "İptal Edildi"
        self._kaydet(kaydet_callback)
        return rez


if __name__ == "__main__":
    ornek_odalar = [
        {"oda_no": "101", "tip": "Tek Kişilik", "kapasite": 1, "gecelik_fiyat": 1500},
        {"oda_no": "201", "tip": "Çift Kişilik", "kapasite": 2, "gecelik_fiyat": 2500},
    ]
    ornek_rezervasyonlar = []

    def sahte_kaydet():
        print("-> Veriler dosyaya kaydedildi.")

    sistem = RezervasyonYoneticisi(ornek_odalar, ornek_rezervasyonlar)

    rez = sistem.rezervasyon_olustur(
        ad="Ela", soyad="Güneş", telefon="05550000000",
        oda_no="201", giris_str="15.12.2026", cikis_str="18.12.2026",
        kisi_sayisi=2, kaydet_callback=sahte_kaydet
    )
    print("Oluşturulan:", rez["rez_no"], "| Tutar:", rez["toplam_tutar"], "TL")

    uygunlar, gece = sistem.uygun_odalari_bul("2026-12-18", "2026-12-20", 2)
    print(f"18-20 Aralık uygun oda sayısı ({gece} gece):", len(uygunlar))

    bulunan = sistem.rezervasyon_sorgula(rez["rez_no"])
    print("Sorgulanan durum:", bulunan["durum"])

    sistem.rezervasyon_iptal_et(rez["rez_no"], kaydet_callback=sahte_kaydet)
    print("İptal sonrası durum:", bulunan["durum"])
