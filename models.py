from datetime import datetime, date
import storage
import validators

TARIH_FORMATI = validators.TARIH_FORMATI


def _tarih_ayristir(tarih_str):
    """Hem YYYY-AA-GG (Sena) hem GG.AA.YYYY (Elif) tarih formatlarını destekler."""
    metin = str(tarih_str).strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(metin, fmt).date()
        except ValueError:
            continue
    raise ValueError("Tarih formatı YYYY-AA-GG veya GG.AA.YYYY olmalıdır.")


class Oda:
    """Oteldeki bir odayı temsil eden OOP sınıfı."""

    def __init__(self, oda_no, tip, kapasite, gecelik_fiyat, durum="Aktif"):
        self.oda_no = str(oda_no).strip()
        self.tip = str(tip).strip()
        self.kapasite = int(kapasite)
        self.gecelik_fiyat = float(gecelik_fiyat)
        self.durum = str(durum).strip()

    def to_dict(self):
        return {
            "oda_no": self.oda_no,
            "tip": self.tip,
            "kapasite": self.kapasite,
            "gecelik_fiyat": self.gecelik_fiyat,
            "durum": self.durum,
        }

    @classmethod
    def from_dict(cls, veri):
        return cls(
            oda_no=veri["oda_no"],
            tip=veri.get("tip") or veri.get("oda_tipi", ""),
            kapasite=veri["kapasite"],
            gecelik_fiyat=veri["gecelik_fiyat"],
            durum=veri.get("durum", "Aktif"),
        )


class Musteri:
    """Müşteri bilgilerini temsil eden OOP sınıfı."""

    def __init__(self, ad, soyad, telefon):
        self.ad = str(ad).strip()
        self.soyad = str(soyad).strip()
        self.telefon = str(telefon).strip()

    @property
    def ad_soyad(self):
        return f"{self.ad} {self.soyad}".strip()


class Rezervasyon:
    """Bir oda rezervasyonunu temsil eden OOP sınıfı."""

    IPTAL_DURUMLARI = ("İptal", "İptal Edildi")

    def __init__(
        self,
        rez_no,
        oda_no,
        ad,
        soyad,
        telefon,
        giris_tarihi,
        cikis_tarihi,
        kisi_sayisi,
        toplam_tutar,
        durum="Aktif",
    ):
        self.rez_no = str(rez_no).strip()
        self.oda_no = str(oda_no).strip()
        self.ad = str(ad).strip()
        self.soyad = str(soyad).strip()
        self.telefon = str(telefon).strip()
        self.giris_tarihi = str(giris_tarihi).strip()
        self.cikis_tarihi = str(cikis_tarihi).strip()
        self.kisi_sayisi = int(kisi_sayisi)
        self.toplam_tutar = float(toplam_tutar)
        self.durum = str(durum).strip()

    @property
    def musteri_ad_soyad(self):
        return f"{self.ad} {self.soyad}".strip()

    def iptal_mi(self):
        return self.durum in self.IPTAL_DURUMLARI

    def gece_sayisi(self):
        return (_tarih_ayristir(self.cikis_tarihi) - _tarih_ayristir(self.giris_tarihi)).days

    def tarih_cakisiyor_mu(self, yeni_giris, yeni_cikis):
        """Çıkış gününde yeni girişe izin verir."""
        if self.iptal_mi():
            return False
        m_giris = _tarih_ayristir(self.giris_tarihi)
        m_cikis = _tarih_ayristir(self.cikis_tarihi)
        y_giris = _tarih_ayristir(yeni_giris)
        y_cikis = _tarih_ayristir(yeni_cikis)
        return y_giris < m_cikis and y_cikis > m_giris

    def secili_tarihte_dolu_mu(self, hedef_tarih):
        if self.durum != "Aktif":
            return False
        hedef = _tarih_ayristir(hedef_tarih)
        return _tarih_ayristir(self.giris_tarihi) <= hedef < _tarih_ayristir(self.cikis_tarihi)

    def to_dict(self):
        return {
            "rez_no": self.rez_no,
            "oda_no": self.oda_no,
            "ad": self.ad,
            "soyad": self.soyad,
            "telefon": self.telefon,
            "giris_tarihi": self.giris_tarihi,
            "cikis_tarihi": self.cikis_tarihi,
            "kisi_sayisi": self.kisi_sayisi,
            "toplam_tutar": self.toplam_tutar,
            "durum": self.durum,
        }

    @classmethod
    def from_dict(cls, veri):
        return cls(
            rez_no=veri["rez_no"],
            oda_no=veri["oda_no"],
            ad=veri.get("ad", ""),
            soyad=veri.get("soyad", ""),
            telefon=veri.get("telefon", ""),
            giris_tarihi=veri["giris_tarihi"],
            cikis_tarihi=veri["cikis_tarihi"],
            kisi_sayisi=veri["kisi_sayisi"],
            toplam_tutar=veri["toplam_tutar"],
            durum=veri.get("durum", "Aktif"),
        )


class OtelSistemi:
    """Odaları, rezervasyonları, yönetici işlemlerini ve istatistikleri yöneten ana OOP sınıfı."""

    YONETICI_KULLANICI = "admin"
    YONETICI_SIFRE = "1234"

    def __init__(self, rooms_file=storage.ROOMS_FILE, reservations_file=storage.RESERVATIONS_FILE):
        self.rooms_file = rooms_file
        self.reservations_file = reservations_file
        self.odalar = []
        self.rezervasyonlar = []
        self.aktif_yonetici = None
        self.verileri_yukle()

    def verileri_yukle(self):
        oda_listesi = storage.odalari_yukle(self.rooms_file)
        rez_listesi = storage.rezervasyonlari_yukle(self.reservations_file)
        self.odalar = [Oda.from_dict(o) for o in oda_listesi]
        self.rezervasyonlar = [Rezervasyon.from_dict(r) for r in rez_listesi]

    def verileri_kaydet(self):
        storage.odalari_kaydet([o.to_dict() for o in self.odalar], self.rooms_file)
        storage.rezervasyonlari_kaydet([r.to_dict() for r in self.rezervasyonlar], self.reservations_file)

    # --- Yönetici Girişi ---
    def yonetici_giris(self, kullanici_adi, sifre):
        ok, mesaj = validators.yonetici_giris_dogrula(
            kullanici_adi, sifre, self.YONETICI_KULLANICI, self.YONETICI_SIFRE
        )
        if ok:
            self.aktif_yonetici = kullanici_adi.strip()
        return ok, mesaj

    # --- Oda İşlemleri ---
    def oda_bul(self, oda_no):
        aranan = str(oda_no).strip()
        return next((o for o in self.odalar if o.oda_no == aranan), None)

    def oda_ekle(self, oda_no, tip, kapasite, gecelik_fiyat, durum="Aktif"):
        oda_dictleri = [o.to_dict() for o in self.odalar]
        ok, sonuc = validators.oda_ekleme_dogrula(oda_dictleri, oda_no, tip, kapasite, gecelik_fiyat)
        if not ok:
            raise ValueError(sonuc)
        yeni_oda = Oda(
            sonuc["oda_no"], sonuc["tip"], sonuc["kapasite"], sonuc["gecelik_fiyat"], durum
        )
        self.odalar.append(yeni_oda)
        self.verileri_kaydet()
        return yeni_oda

    def oda_guncelle(self, oda_no, tip, kapasite, gecelik_fiyat, durum):
        oda = self.oda_bul(oda_no)
        if oda is None:
            raise ValueError(f"{oda_no} numaralı oda bulunamadı.")
        if validators.bos_mu(tip):
            raise ValueError("Oda tipi boş bırakılamaz.")
        kap_ok, kap = validators.pozitif_tam_sayi_dogrula(kapasite, "Kişi kapasitesi")
        if not kap_ok:
            raise ValueError(kap)
        fiyat_ok, fiyat = validators.pozitif_ucret_dogrula(gecelik_fiyat, "Gecelik fiyat")
        if not fiyat_ok:
            raise ValueError(fiyat)

        oda.tip = tip.strip()
        oda.kapasite = kap
        oda.gecelik_fiyat = fiyat
        oda.durum = durum.strip()
        self.verileri_kaydet()
        return oda

    def oda_sil(self, oda_no):
        oda = self.oda_bul(oda_no)
        if oda is None:
            raise ValueError(f"{oda_no} numaralı oda bulunamadı.")
        aktif_rezler = [
            r.rez_no for r in self.rezervasyonlar if r.oda_no == oda.oda_no and r.durum == "Aktif"
        ]
        if aktif_rezler:
            raise ValueError(
                f"Oda {oda.oda_no} silinemez! Aktif rezervasyon var: {', '.join(aktif_rezler)}"
            )
        self.odalar.remove(oda)
        self.verileri_kaydet()

    # --- Rezervasyon İşlemleri ---
    def rezervasyon_bul(self, rez_no):
        aranan = str(rez_no).strip()
        return next((r for r in self.rezervasyonlar if r.rez_no == aranan), None)

    def oda_musait_mi(self, oda_no, giris_str, cikis_str, haric_rez_no=None):
        oda = self.oda_bul(oda_no)
        if oda is None or oda.durum != "Aktif":
            return False
        for r in self.rezervasyonlar:
            if haric_rez_no and r.rez_no == haric_rez_no:
                continue
            if r.oda_no == oda.oda_no and r.tarih_cakisiyor_mu(giris_str, cikis_str):
                return False
        return True

    def rezervasyon_ara(self, arama="", durum="Tümü"):
        metin = arama.strip().lower()
        sonuc = []
        for r in self.rezervasyonlar:
            if durum == "İptal" and not r.iptal_mi():
                continue
            elif durum not in ("Tümü", "İptal") and r.durum != durum:
                continue
            if (
                not metin
                or metin in r.rez_no.lower()
                or metin in r.oda_no.lower()
                or metin in r.musteri_ad_soyad.lower()
                or metin in r.telefon.lower()
            ):
                sonuc.append(r)
        return sonuc

    def rezervasyon_guncelle(self, rez_no, yeni_oda_no, yeni_giris, yeni_cikis, yeni_kisi):
        rez = self.rezervasyon_bul(rez_no)
        if rez is None:
            raise ValueError(f"{rez_no} numaralı rezervasyon bulunamadı.")
        if rez.iptal_mi():
            raise ValueError("İptal edilmiş rezervasyon güncellenemez.")

        oda = self.oda_bul(yeni_oda_no)
        if oda is None:
            raise ValueError(f"{yeni_oda_no} numaralı oda bulunamadı.")

        giris_dt = _tarih_ayristir(yeni_giris)
        cikis_dt = _tarih_ayristir(yeni_cikis)
        gece = (cikis_dt - giris_dt).days
        if gece <= 0:
            raise ValueError("Çıkış tarihi giriş tarihinden sonra olmalıdır.")

        kisi_ok, kisi = validators.pozitif_tam_sayi_dogrula(yeni_kisi, "Kişi sayısı")
        if not kisi_ok:
            raise ValueError(kisi)
        if kisi > oda.kapasite:
            raise ValueError(f"Kişi sayısı ({kisi}), Oda {oda.oda_no} kapasitesini ({oda.kapasite}) aşamaz.")

        if not self.oda_musait_mi(oda.oda_no, yeni_giris, yeni_cikis, haric_rez_no=rez.rez_no):
            raise ValueError(f"Oda {oda.oda_no} seçilen tarihlerde başka bir rezervasyonla çakışıyor.")

        rez.oda_no = oda.oda_no
        rez.giris_tarihi = giris_dt.strftime(TARIH_FORMATI)
        rez.cikis_tarihi = cikis_dt.strftime(TARIH_FORMATI)
        rez.kisi_sayisi = kisi
        rez.toplam_tutar = round(gece * oda.gecelik_fiyat, 2)
        self.verileri_kaydet()
        return rez

    def rezervasyon_iptal(self, rez_no):
        rez = self.rezervasyon_bul(rez_no)
        if rez is None:
            raise ValueError(f"{rez_no} numaralı rezervasyon bulunamadı.")
        if rez.iptal_mi():
            raise ValueError("Bu rezervasyon zaten iptal edilmiş.")
        rez.durum = "İptal Edildi"
        self.verileri_kaydet()
        return rez

    # --- Müşteri Listeleme ---
    def musterileri_getir(self, arama=""):
        """Rezervasyonlardan benzersiz müşteri listesi ve rezervasyon sayılarını çıkarır."""
        metin = arama.strip().lower()
        gruplar = {}
        for r in self.rezervasyonlar:
            anahtar = (r.ad.lower(), r.soyad.lower(), r.telefon)
            if anahtar not in gruplar:
                gruplar[anahtar] = {"musteri": Musteri(r.ad, r.soyad, r.telefon), "sayi": 0}
            gruplar[anahtar]["sayi"] += 1

        sonuc = []
        for veri in gruplar.values():
            m = veri["musteri"]
            if not metin or metin in m.ad_soyad.lower() or metin in m.telefon.lower():
                sonuc.append((m, veri["sayi"]))
        return sonuc

    # --- İstatistik & Doluluk ---
    def istatistikleri_hesapla(self, hedef_tarih=None):
        tarih_str = hedef_tarih.strip() if hedef_tarih else date.today().strftime(TARIH_FORMATI)
        _tarih_ayristir(tarih_str)

        toplam_oda = len(self.odalar)
        dolu_oda_nolar = {
            r.oda_no
            for r in self.rezervasyonlar
            if self.oda_bul(r.oda_no) and r.secili_tarihte_dolu_mu(tarih_str)
        }
        dolu_oda = len(dolu_oda_nolar)
        bos_oda = max(0, toplam_oda - dolu_oda)
        doluluk_orani = round((dolu_oda / toplam_oda) * 100, 2) if toplam_oda > 0 else 0.0

        aktif_rez = sum(1 for r in self.rezervasyonlar if not r.iptal_mi())
        iptal_rez = sum(1 for r in self.rezervasyonlar if r.iptal_mi())
        toplam_gelir = round(sum(r.toplam_tutar for r in self.rezervasyonlar if not r.iptal_mi()), 2)

        oda_durumlari = []
        for o in sorted(self.odalar, key=lambda x: x.oda_no):
            durum_metni = o.durum if o.durum != "Aktif" else ("Dolu" if o.oda_no in dolu_oda_nolar else "Boş")
            oda_durumlari.append((o, durum_metni))

        return {
            "tarih": tarih_str,
            "toplam_oda": toplam_oda,
            "dolu_oda": dolu_oda,
            "bos_oda": bos_oda,
            "doluluk_orani": doluluk_orani,
            "aktif_rez": aktif_rez,
            "iptal_rez": iptal_rez,
            "toplam_gelir": toplam_gelir,
            "oda_durumlari": oda_durumlari,
        }
