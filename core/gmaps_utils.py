import time
from typing import List, Tuple
import googlemaps

def gmaps_client(api_key: str) -> googlemaps.Client:
    return googlemaps.Client(key=api_key)

def geocode_addresses(
    gmaps: googlemaps.Client,
    addresses: List[str],
    sleep_s: float = 0.1
) -> List[Tuple[float, float]]:
    """
    Verilen adres listesini koordinatlara dönüştürür (lat, lng)
    Eğer herhangi bir adres bulunamazsa ValueError hatası fırlatılır
    """
    coords = []
    for addr in addresses:
        res = gmaps.geocode(addr)
        if not res:
            raise ValueError(f"Geocode bulunamadı: {addr}")
        loc = res[0]["geometry"]["location"]
        coords.append((loc["lat"], loc["lng"]))
        time.sleep(sleep_s)
    return coords

def driving_distance_matrix_km(
    gmaps,
    addresses,
    mode="driving",
    units="metric",
    batch_size=5,
    sleep_s=0.2
):
    """
    Google Distance Matrix API'nin element limitini aşmamak amacıyla
    mesafe matrisi küçük gruplar (batch) halinde çekilir
    """
    n = len(addresses)
    matrix = [[float("inf")] * n for _ in range(n)]

    for i in range(0, n, batch_size):
        origins = addresses[i:i + batch_size]

        for j in range(0, n, batch_size):
            destinations = addresses[j:j + batch_size]

            resp = gmaps.distance_matrix(
                origins=origins,
                destinations=destinations,
                mode=mode,
                units=units
            )

            for oi, row in enumerate(resp["rows"]):
                for dj, elem in enumerate(row["elements"]):
                    if elem.get("status") == "OK":
                        dist_km = elem["distance"]["value"] / 1000.0
                        matrix[i + oi][j + dj] = dist_km

    return matrix

