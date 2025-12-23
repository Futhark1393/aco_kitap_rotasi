import folium

def rota_haritasi(koordinatlar, rota, popup_isimleri=None, zoom_start=9):
    """
    Koordinat listesi ve rota bilgisi ile harita oluşturur
    koordinatlar: [(lat, lng), ...] formatında koordinat listesi
    rota: [0, 3, 5, ..., 0] formatında düğüm sırası
    """
    start = koordinatlar[rota[0]]
    m = folium.Map(location=start, zoom_start=zoom_start)

    # Tüm noktalar haritaya marker olarak ekleniyor
    for i, (lat, lng) in enumerate(koordinatlar):
        label = popup_isimleri[i] if popup_isimleri else f"Nokta {i}"
        folium.Marker([lat, lng], popup=label).add_to(m)

    # Rota çizgisi oluşturuluyor
    line = [koordinatlar[i] for i in rota]
    folium.PolyLine(line, weight=4).add_to(m)

    return m
