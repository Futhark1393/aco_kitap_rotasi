import numpy as np

def cekicilik_matrisi(mesafe: np.ndarray) -> np.ndarray:
    """
    Çekicilik matrisini hesaplar: η_ij = 1 / d_ij
    Eğer mesafe sonsuz (inf) ise çekicilik değeri 0 olarak ayarlanır
    """
    mesafe = np.array(mesafe, dtype=float)
    eta = np.zeros_like(mesafe, dtype=float)

    with np.errstate(divide="ignore"):
        eta = 1.0 / mesafe
        eta[np.isinf(mesafe)] = 0.0

    return eta
