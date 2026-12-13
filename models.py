from __future__ import annotations
from datetime import datetime, date
from typing import Dict, List, Optional, Callable, Any


TARIH_FORMATI = "%Y-%m-%d"


def tarih_ayristir(tarih_str: str) -> date:
    """YYYY-MM-DD formatındaki metni date nesnesine çevirir."""
    return datetime.strptime(tarih_str.strip(), TARIH_FORMATI).date()


class Oda:
    """Oteldeki tek bir odayı temsil eden sınıf."""

    def __init__(
        self,
        oda_no: str,
        oda_tipi: str,
        kapasite: int,
        gecelik_fiyat: float,
        durum: str = "Aktif",
    ) -> None:
        self.oda_no = str(oda_no).strip()
        self.oda_tipi = oda_tipi.strip()
        self.kapasite = int(kapasite)
        self.gecelik_fiyat = float(gecelik_fiyat)
        self.durum = durum.strip()  # "Aktif" veya "Bakımda"

    def guncelle(
        self,
        oda_tipi: Optional[str] = None,
        kapasite: Optional[int] = None,
        gecelik_fiyat: Optional[float] = None,
        durum: Optional[str] = None,
    ) -> None:
        if oda_tipi is not None:
            self.oda_tipi = oda_tipi.strip()
        if kapasite is not None:
            if int(kapasite) <= 0:
                raise ValueError("Kapasite 0'dan büyük olmalıdır.")
            self.kapasite = int(kapasite)
        if gecelik_fiyat is not None:
            if float(gecelik_fiyat) <= 0:
                raise ValueError("Gecelik fiyat 0'dan büyük olmalıdır.")
            self.gecelik_fiyat = float(gecelik_fiyat)
        if durum is not None:
            self.durum = durum.strip()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "oda_no": self.oda_no,
            "oda_tipi": self.oda_tipi,
            "kapasite": self.kapasite,
            "gecelik_fiyat": self.gecelik_fiyat,
            "durum": self.durum,
        }

    @classmethod
    def from_dict(cls, veri: Dict[str, Any]) -> "Oda":
        return cls(
            oda_no=veri["oda_no"],
            oda_tipi=veri["oda_tipi"],
            kapasite=int(veri["kapasite"]),
            gecelik_fiyat=float(veri["gecelik_fiyat"]),
            durum=veri.get("durum", "Aktif"),
        )

    def __str__(self) -> str:
        return f"Oda {self.oda_no} ({self.oda_tipi}, {self.kapasite} Kişilik, {self.gecelik_fiyat:.2f} TL)"


class Musteri:
    """Otel müşterisini temsil eden sınıf."""

    def __init__(
        self,
        musteri_id: str,
        ad_soyad: str,
        telefon: str,
        eposta: str = "",
    ) -> None:
        self.musteri_id = str(musteri_id).strip()
        self.ad_soyad = ad_soyad.strip()
        self.telefon = telefon.strip()
        self.eposta = eposta.strip()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "musteri_id": self.musteri_id,
            "ad_soyad": self.ad_soyad,
            "telefon": self.telefon,
            "eposta": self.eposta,
        }

    @classmethod
    def from_dict(cls, veri: Dict[str, Any]) -> "Musteri":
        return cls(
            musteri_id=veri["musteri_id"],
            ad_soyad=veri["ad_soyad"],
            telefon=veri["telefon"],
            eposta=veri.get("eposta", ""),
        )

    def __str__(self) -> str:
        return f"{self.ad_soyad} ({self.telefon})"


class Rezervasyon:
    """Bir oda ve müşteri arasındaki konaklama rezervasyonunu temsil eden sınıf."""

    def __init__(
        self,
        rezervasyon_no: str,
        oda_no: str,
        musteri_id: str,
        giris_tarihi: str,
        cikis_tarihi: str,
        kisi_sayisi: int,
        toplam_tutar: float,
        durum: str = "Aktif",
        olusturma_tarihi: Optional[str] = None,
    ) -> None:
        self.rezervasyon_no = str(rezervasyon_no).strip()
        self.oda_no = str(oda_no).strip()
        self.musteri_id = str(musteri_id).strip()
        self.giris_tarihi = giris_tarihi.strip()
        self.cikis_tarihi = cikis_tarihi.strip()
        self.kisi_sayisi = int(kisi_sayisi)
        self.toplam_tutar = float(toplam_tutar)
        self.durum = durum.strip()  # "Aktif" veya "İptal"
        self.olusturma_tarihi = olusturma_tarihi or datetime.now().strftime("%Y-%m-%d %H:%M")

    def gece_sayisi(self) -> int:
        giris = tarih_ayristir(self.giris_tarihi)
        cikis = tarih_ayristir(self.cikis_tarihi)
        fark = (cikis - giris).days
        if fark <= 0:
            raise ValueError("Çıkış tarihi giriş tarihinden sonra olmalıdır.")
        return fark

    def tarih_cakisiyor_mu(self, yeni_giris_str: str, yeni_cikis_str: str) -> bool:
        """
        Tarih çakışması kontrolü.
        Not: Çıkış günü yeni girişe izin verilir (giris < mevcut_cikis and cikis > mevcut_giris).
        """
        if self.durum == "İptal":
            return False

        mevcut_giris = tarih_ayristir(self.giris_tarihi)
        mevcut_cikis = tarih_ayristir(self.cikis_tarihi)
        yeni_giris = tarih_ayristir(yeni_giris_str)
        yeni_cikis = tarih_ayristir(yeni_cikis_str)

        return yeni_giris < mevcut_cikis and yeni_cikis > mevcut_giris

    def secili_tarihte_dolu_mu(self, hedef_tarih_str: str) -> bool:
        """Seçilen tek bir günde (gece konaklamasında) odanın dolu olup olmadığını döner."""
        if self.durum != "Aktif":
            return False
        hedef = tarih_ayristir(hedef_tarih_str)
        giris = tarih_ayristir(self.giris_tarihi)
        cikis = tarih_ayristir(self.cikis_tarihi)
        return giris <= hedef < cikis

    def iptal_et(self) -> None:
        self.durum = "İptal"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "rezervasyon_no": self.rezervasyon_no,
            "oda_no": self.oda_no,
            "musteri_id": self.musteri_id,
            "giris_tarihi": self.giris_tarihi,
            "cikis_tarihi": self.cikis_tarihi,
            "kisi_sayisi": self.kisi_sayisi,
            "toplam_tutar": self.toplam_tutar,
            "durum": self.durum,
            "olusturma_tarihi": self.olusturma_tarihi,
        }

    @classmethod
    def from_dict(cls, veri: Dict[str, Any]) -> "Rezervasyon":
        return cls(
            rezervasyon_no=veri["rezervasyon_no"],
            oda_no=veri["oda_no"],
            musteri_id=veri["musteri_id"],
            giris_tarihi=veri["giris_tarihi"],
            cikis_tarihi=veri["cikis_tarihi"],
            kisi_sayisi=int(veri["kisi_sayisi"]),
            toplam_tutar=float(veri["toplam_tutar"]),
            durum=veri.get("durum", "Aktif"),
            olusturma_tarihi=veri.get("olusturma_tarihi"),
        )


class OtelSistemi:
    """
    Tüm otel verilerini (Odalar, Müşteriler, Rezervasyonlar) ve yönetici iş kurallarını
    yöneten merkezi OOP sınıfı.
    Sena'nın veri kalıcılığı modülüyle uyumlu çalışması için `kaydet_callback` destekler.
    """

    VARSAYILAN_YONETICILER = {
        "admin": "1234",
        "melis": "otel2026",
    }

    def __init__(
        self,
        kaydet_callback: Optional[Callable[["OtelSistemi"], None]] = None,
        yoneticiler: Optional[Dict[str, str]] = None,
    ) -> None:
        self.odalar: Dict[str, Oda] = {}
        self.musteriler: Dict[str, Musteri] = {}
        self.rezervasyonlar: Dict[str, Rezervasyon] = {}
        self.kaydet_callback = kaydet_callback
        self.yoneticiler = yoneticiler or dict(self.VARSAYILAN_YONETICILER)
        self.aktif_yonetici: Optional[str] = None

    def _degisiklik_kaydet(self) -> None:
        """Kritik işlemlerden sonra Sena'nın JSON/CSV kaydetme fonksiyonunu tetikler."""
        if self.kaydet_callback is not None:
            self.kaydet_callback(self)

    # --- Yönetici Doğrulama ---
    def yonetici_giris(self, kullanici_adi: str, sifre: str) -> bool:
        k_adi = kullanici_adi.strip()
        if k_adi in self.yoneticiler and self.yoneticiler[k_adi] == sifre:
            self.aktif_yonetici = k_adi
            return True
        return False

    def yonetici_cikis(self) -> None:
        self.aktif_yonetici = None

    # --- Oda Yönetimi ---
    def oda_ekle(
        self,
        oda_no: str,
        oda_tipi: str,
        kapasite: int,
        gecelik_fiyat: float,
        durum: str = "Aktif",
    ) -> Oda:
        oda_no = str(oda_no).strip()
        if not oda_no:
            raise ValueError("Oda numarası boş bırakılamaz.")
        if oda_no in self.odalar:
            raise ValueError(f"{oda_no} numaralı oda zaten sistemde kayıtlı.")
        if int(kapasite) <= 0:
            raise ValueError("Oda kapasitesi 0'dan büyük olmalıdır.")
        if float(gecelik_fiyat) <= 0:
            raise ValueError("Gecelik fiyat 0'dan büyük olmalıdır.")

        yeni_oda = Oda(oda_no, oda_tipi, int(kapasite), float(gecelik_fiyat), durum)
        self.odalar[oda_no] = yeni_oda
        self._degisiklik_kaydet()
        return yeni_oda

    def oda_guncelle(
        self,
        oda_no: str,
        oda_tipi: str,
        kapasite: int,
        gecelik_fiyat: float,
        durum: str,
    ) -> Oda:
        oda_no = str(oda_no).strip()
        if oda_no not in self.odalar:
            raise KeyError(f"{oda_no} numaralı oda bulunamadı.")
        oda = self.odalar[oda_no]
        oda.guncelle(
            oda_tipi=oda_tipi,
            kapasite=kapasite,
            gecelik_fiyat=gecelik_fiyat,
            durum=durum,
        )
        self._degisiklik_kaydet()
        return oda

    def oda_sil(self, oda_no: str) -> None:
        oda_no = str(oda_no).strip()
        if oda_no not in self.odalar:
            raise KeyError(f"{oda_no} numaralı oda bulunamadı.")

        aktif_rezler = [
            r.rezervasyon_no
            for r in self.rezervasyonlar.values()
            if r.oda_no == oda_no and r.durum == "Aktif"
        ]
        if aktif_rezler:
            raise ValueError(
                f"Oda {oda_no} silinemez! Bu odaya ait aktif rezervasyon(lar) var: {', '.join(aktif_rezler)}"
            )

        del self.odalar[oda_no]
        self._degisiklik_kaydet()

    # --- Rezervasyon Yönetimi ---
    def oda_musait_mi(
        self,
        oda_no: str,
        giris_tarihi: str,
        cikis_tarihi: str,
        haric_rezervasyon_no: Optional[str] = None,
    ) -> bool:
        """Odanın verilen tarih aralığında çakışan aktif rezervasyonu olup olmadığını kontrol eder."""
        if oda_no not in self.odalar:
            return False
        if self.odalar[oda_no].durum != "Aktif":
            return False

        giris = tarih_ayristir(giris_tarihi)
        cikis = tarih_ayristir(cikis_tarihi)
        if cikis <= giris:
            raise ValueError("Çıkış tarihi giriş tarihinden sonra olmalıdır.")

        for rez in self.rezervasyonlar.values():
            if haric_rezervasyon_no and rez.rezervasyon_no == haric_rezervasyon_no:
                continue
            if rez.oda_no == oda_no and rez.tarih_cakisiyor_mu(giris_tarihi, cikis_tarihi):
                return False
        return True

    def rezervasyon_ara(self, arama_metni: str = "", durum_filtre: str = "Tümü") -> List[Rezervasyon]:
        metin = arama_metni.strip().lower()
        sonuclar: List[Rezervasyon] = []
        for rez in self.rezervasyonlar.values():
            if durum_filtre != "Tümü" and rez.durum != durum_filtre:
                continue
            musteri = self.musteriler.get(rez.musteri_id)
            musteri_ad = musteri.ad_soyad.lower() if musteri else ""
            if (
                not metin
                or metin in rez.rezervasyon_no.lower()
                or metin in rez.oda_no.lower()
                or metin in rez.musteri_id.lower()
                or metin in musteri_ad
            ):
                sonuclar.append(rez)
        return sonuclar

    def rezervasyon_guncelle(
        self,
        rezervasyon_no: str,
        yeni_oda_no: str,
        yeni_giris: str,
        yeni_cikis: str,
        yeni_kisi_sayisi: int,
    ) -> Rezervasyon:
        if rezervasyon_no not in self.rezervasyonlar:
            raise KeyError(f"{rezervasyon_no} numaralı rezervasyon bulunamadı.")
        rez = self.rezervasyonlar[rezervasyon_no]
        if rez.durum == "İptal":
            raise ValueError("İptal edilmiş bir rezervasyon güncellenemez.")

        yeni_oda_no = str(yeni_oda_no).strip()
        if yeni_oda_no not in self.odalar:
            raise KeyError(f"{yeni_oda_no} numaralı oda bulunamadı.")

        oda = self.odalar[yeni_oda_no]
        if int(yeni_kisi_sayisi) <= 0:
            raise ValueError("Kişi sayısı 0'dan büyük olmalıdır.")
        if int(yeni_kisi_sayisi) > oda.kapasite:
            raise ValueError(
                f"Kişi sayısı ({yeni_kisi_sayisi}), Oda {yeni_oda_no} kapasitesini ({oda.kapasite}) aşıyor."
            )

        giris_d = tarih_ayristir(yeni_giris)
        cikis_d = tarih_ayristir(yeni_cikis)
        gece = (cikis_d - giris_d).days
        if gece <= 0:
            raise ValueError("Çıkış tarihi giriş tarihinden en az 1 gün sonra olmalıdır.")

        if not self.oda_musait_mi(
            yeni_oda_no, yeni_giris, yeni_cikis, haric_rezervasyon_no=rezervasyon_no
        ):
            raise ValueError(
                f"Oda {yeni_oda_no}, {yeni_giris} - {yeni_cikis} tarihleri arasında başka bir rezervasyonla çakışıyor."
            )

        rez.oda_no = yeni_oda_no
        rez.giris_tarihi = yeni_giris.strip()
        rez.cikis_tarihi = yeni_cikis.strip()
        rez.kisi_sayisi = int(yeni_kisi_sayisi)
        rez.toplam_tutar = gece * oda.gecelik_fiyat
        self._degisiklik_kaydet()
        return rez

    def rezervasyon_iptal(self, rezervasyon_no: str) -> Rezervasyon:
        if rezervasyon_no not in self.rezervasyonlar:
            raise KeyError(f"{rezervasyon_no} numaralı rezervasyon bulunamadı.")
        rez = self.rezervasyonlar[rezervasyon_no]
        if rez.durum == "İptal":
            raise ValueError("Bu rezervasyon zaten iptal edilmiş.")
        rez.iptal_et()
        self._degisiklik_kaydet()
        return rez

    # --- Müşteri Listeleme ---
    def musteri_ara(self, arama_metni: str = "") -> List[Musteri]:
        metin = arama_metni.strip().lower()
        if not metin:
            return list(self.musteriler.values())
        return [
            m
            for m in self.musteriler.values()
            if metin in m.musteri_id.lower()
            or metin in m.ad_soyad.lower()
            or metin in m.telefon.lower()
            or metin in m.eposta.lower()
        ]

    def musteri_rezervasyon_sayisi(self, musteri_id: str) -> int:
        return sum(1 for r in self.rezervasyonlar.values() if r.musteri_id == musteri_id)

    # --- İstatistik & Doluluk Hesaplamaları ---
    def istatistikleri_hesapla(self, hedef_tarih_str: Optional[str] = None) -> Dict[str, Any]:
        """
        Seçilen tarihe göre dolu/boş oda, doluluk oranı (%),
        aktif/iptal rezervasyon sayısı ve iptaller hariç toplam geliri hesaplar.
        """
        hedef = hedef_tarih_str.strip() if hedef_tarih_str else date.today().strftime(TARIH_FORMATI)
        # Tarih formatını doğrula
        tarih_ayristir(hedef)

        toplam_oda = len(self.odalar)
        dolu_odalar: set[str] = set()

        for rez in self.rezervasyonlar.values():
            if rez.oda_no in self.odalar and rez.secili_tarihte_dolu_mu(hedef):
                dolu_odalar.add(rez.oda_no)

        dolu_oda_sayisi = len(dolu_odalar)
        bos_oda_sayisi = max(0, toplam_oda - dolu_oda_sayisi)
        doluluk_orani = (dolu_oda_sayisi / toplam_oda * 100.0) if toplam_oda > 0 else 0.0

        aktif_rez_sayisi = sum(1 for r in self.rezervasyonlar.values() if r.durum == "Aktif")
        iptal_rez_sayisi = sum(1 for r in self.rezervasyonlar.values() if r.durum == "İptal")
        toplam_gelir = sum(
            r.toplam_tutar for r in self.rezervasyonlar.values() if r.durum != "İptal"
        )

        oda_durum_listesi = []
        for oda_no in sorted(self.odalar.keys()):
            oda = self.odalar[oda_no]
            if oda.durum != "Aktif":
                tarih_durumu = oda.durum
            elif oda_no in dolu_odalar:
                tarih_durumu = "Dolu"
            else:
                tarih_durumu = "Boş"
            oda_durum_listesi.append((oda, tarih_durumu))

        return {
            "hedef_tarih": hedef,
            "toplam_oda": toplam_oda,
            "dolu_oda": dolu_oda_sayisi,
            "bos_oda": bos_oda_sayisi,
            "doluluk_orani": round(doluluk_orani, 2),
            "aktif_rezervasyon": aktif_rez_sayisi,
            "iptal_rezervasyon": iptal_rez_sayisi,
            "toplam_gelir": round(toplam_gelir, 2),
            "oda_durum_listesi": oda_durum_listesi,
        }


def ornek_veri_yukle(sistem: OtelSistemi) -> None:
    """Sunum ve tekil testler için örnek başlangıç verisi yükler."""
    ornek_odalar = [
        Oda("101", "Tek Kişilik", 1, 1500.0, "Aktif"),
        Oda("102", "Çift Kişilik", 2, 2400.0, "Aktif"),
        Oda("103", "Çift Kişilik", 2, 2600.0, "Aktif"),
        Oda("201", "Aile Odası", 4, 3800.0, "Aktif"),
        Oda("202", "Süit", 3, 5200.0, "Aktif"),
    ]
    for o in ornek_odalar:
        sistem.odalar[o.oda_no] = o

    ornek_musteriler = [
        Musteri("M001", "Ahmet Yılmaz", "0532 111 22 33", "ahmet@example.com"),
        Musteri("M002", "Zeynep Kaya", "0542 444 55 66", "zeynep@example.com"),
        Musteri("M003", "Can Demir", "0555 777 88 99", "can@example.com"),
    ]
    for m in ornek_musteriler:
        sistem.musteriler[m.musteri_id] = m

    bugun = date.today().strftime(TARIH_FORMATI)
    yarin = date.fromordinal(date.today().toordinal() + 1).strftime(TARIH_FORMATI)
    uc_gun = date.fromordinal(date.today().toordinal() + 3).strftime(TARIH_FORMATI)

    ornek_rezler = [
        Rezervasyon("REZ-1001", "101", "M001", bugun, uc_gun, 1, 4500.0, "Aktif"),
        Rezervasyon("REZ-1002", "202", "M002", bugun, yarin, 2, 5200.0, "Aktif"),
        Rezervasyon("REZ-1003", "102", "M003", yarin, uc_gun, 2, 4800.0, "İptal"),
    ]
    for r in ornek_rezler:
        sistem.rezervasyonlar[r.rezervasyon_no] = r
