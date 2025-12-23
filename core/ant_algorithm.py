import numpy as np
import random
from core.matrix_utils import cekicilik_matrisi

def _olasiliklar(mevcut, adaylar, feromon, cekicilik, alpha, beta):
    """
    Geçiş olasılıklarını hesaplar: P(i->j) ∝ (tau_ij^alpha) * (eta_ij^beta)
    """
    skorlar = {}
    toplam = 0.0
    for j in adaylar:
        s = (feromon[mevcut, j] ** alpha) * (cekicilik[mevcut, j] ** beta)
        skorlar[j] = s
        toplam += s

    if toplam <= 0:
        # Tüm skorlar sıfırsa eşit olasılık dağılımı uygulanır
        p = 1.0 / len(adaylar)
        return {j: p for j in adaylar}

    for j in skorlar:
        skorlar[j] /= toplam
    return skorlar

def _rulet_sec(olasilik_dict):
    r = random.random()
    k = 0.0
    for node, p in olasilik_dict.items():
        k += p
        if r <= k:
            return node
    return list(olasilik_dict.keys())[-1]

def _karinca_turu(baslangic, mesafe, feromon, cekicilik, alpha, beta):
    """
    Tek bir karıncanın tam turunu oluşturur: başlangıç noktasından başlayıp
    tüm düğümleri ziyaret ederek tekrar başlangıca döner (TSP turu)
    """
    n = mesafe.shape[0]
    yol = [baslangic]
    toplam = 0.0

    while len(yol) < n:
        mevcut = yol[-1]
        adaylar = list(set(range(n)) - set(yol))
        olasilik = _olasiliklar(mevcut, adaylar, feromon, cekicilik, alpha, beta)
        secilen = _rulet_sec(olasilik)
        yol.append(secilen)
        toplam += mesafe[mevcut, secilen]

    # Son düğümden başlangıç noktasına geri dönüş mesafesi ekleniyor
    toplam += mesafe[yol[-1], yol[0]]
    yol.append(yol[0])
    return yol, toplam

def _feromon_guncelle(feromon, yollar, rho, Q):
    """
    Feromon matrisini günceller: Tau <- (1-rho)*Tau + sum(Q/Lk)
    Simetrik güncelleme yapılır (her kenar için çift yönlü)
    """
    yeni = (1.0 - rho) * feromon

    for yol, uzunluk in yollar:
        katkı = Q / (uzunluk + 1e-12)
        for i in range(len(yol) - 1):
            a, b = yol[i], yol[i + 1]
            yeni[a, b] += katkı
            yeni[b, a] += katkı
    return yeni

def aco_coz(
    mesafe,
    karinca_sayisi=20,
    iterasyon_sayisi=60,
    alpha=1.0,
    beta=2.0,
    rho=0.5,
    Q=1.0,
    baslangic=0,
    seed=42
):
    """
    Karınca Kolonisi Optimizasyonu ana fonksiyonu
    Belirtilen iterasyon sayısı boyunca en optimal rotayı bulmaya çalışır
    Her iterasyonda bulunan en iyi mesafe kayıt altına alınır
    """
    random.seed(seed)
    np.random.seed(seed)

    mesafe = np.array(mesafe, dtype=float)
    n = mesafe.shape[0]

    cekicilik = cekicilik_matrisi(mesafe)
    feromon = np.ones((n, n), dtype=float) * 0.1

    en_iyi_yol = None
    en_iyi_uzunluk = float("inf")
    tarihce = []

    for _it in range(iterasyon_sayisi):
        yollar = []
        for _k in range(karinca_sayisi):
            yol, uzunluk = _karinca_turu(baslangic, mesafe, feromon, cekicilik, alpha, beta)
            yollar.append((yol, uzunluk))
            if uzunluk < en_iyi_uzunluk:
                en_iyi_uzunluk = uzunluk
                en_iyi_yol = yol

        feromon = _feromon_guncelle(feromon, yollar, rho, Q)
        tarihce.append(en_iyi_uzunluk)

    return en_iyi_yol, en_iyi_uzunluk, tarihce
