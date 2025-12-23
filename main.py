import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

from streamlit_folium import st_folium

from config import ACO_DEFAULTS
from data.locations import DEPOT, SCHOOLS
from core.gmaps_utils import gmaps_client, geocode_addresses, driving_distance_matrix_km
from core.ant_algorithm import aco_coz
from visual.plotting import rota_haritasi

if "aco_result" not in st.session_state:
    st.session_state.aco_result = None

if "aco_history" not in st.session_state:
    st.session_state.aco_history = None

if "aco_route" not in st.session_state:
    st.session_state.aco_route = None


st.set_page_config(page_title="ACO Kitap Dağıtım Rotası - İzmir", layout="wide")
st.title("İzmir: Karınca Kolonisi ile Yol Optimizasyonu (Google Maps + Streamlit)")

# API anahtarı kontrolü yapılıyor
api_key = st.secrets.get("GOOGLE_MAPS_API_KEY", None)
if not api_key:
    st.error("GOOGLE_MAPS_API_KEY bulunamadı. .streamlit/secrets.toml dosyasını kontrol edin.")
    st.stop()

if len(SCHOOLS) != 15:
    st.warning(f"Şu an {len(SCHOOLS)} okul var. Ödev isterine göre SCHOOLS listesi 15 okul olmalı.")

gmaps = gmaps_client(api_key)

st.sidebar.header(" ACO Parametreleri")
karinca_sayisi = st.sidebar.slider("Karınca sayısı", 5, 100, ACO_DEFAULTS["karinca_sayisi"], 1)
iterasyon = st.sidebar.slider("İterasyon sayısı", 5, 300, ACO_DEFAULTS["iterasyon"], 5)
alpha = st.sidebar.slider("α (feromon etkisi)", 0.1, 5.0, float(ACO_DEFAULTS["alpha"]), 0.1)
beta  = st.sidebar.slider("β (çekicilik etkisi)", 0.1, 10.0, float(ACO_DEFAULTS["beta"]), 0.1)
rho   = st.sidebar.slider("ρ (buharlaşma)", 0.0, 0.95, float(ACO_DEFAULTS["rho"]), 0.05)
Q     = st.sidebar.slider("Q (feromon katkısı)", 0.1, 10.0, float(ACO_DEFAULTS["Q"]), 0.1)
seed  = st.sidebar.number_input("Seed", value=int(ACO_DEFAULTS["seed"]), step=1)
mode  = st.sidebar.selectbox("Mesafe türü", ["driving", "walking"], index=0)

st.subheader(" Senaryo 9: İzmir İl MEM deposundan 15 okula yeni müfredat kitaplarının dağıtımı")
st.write(f"**Depo:** {DEPOT}")
st.write(f"**Okul sayısı:** {len(SCHOOLS)}")

addresses = [DEPOT] + list(SCHOOLS)
labels = ["DEPOT"] + [f"OKUL {i+1}" for i in range(len(SCHOOLS))]

@st.cache_data(show_spinner=False)
def veri_hazirla(addresses, mode):
    coords = geocode_addresses(gmaps, addresses)
    dist = driving_distance_matrix_km(gmaps, addresses, mode=mode)
    return coords, np.array(dist, dtype=float)

with st.spinner("Google Maps'ten koordinat ve mesafe matrisi alınıyor..."):
    try:
        coords, mesafe = veri_hazirla(addresses, mode)
    except Exception as e:
        st.error(f"Veri çekme sırasında hata: {e}")
        st.stop()

st.success(" Mesafe matrisi hazır")

# Geocode sonuçlarını tablo halinde göster
st.subheader(" Geocode Kontrolü (Adres → Koordinat)")
geo_table = []
for i, addr in enumerate(addresses):
    lat, lng = coords[i]
    geo_table.append({"Etiket": labels[i], "Adres": addr, "Lat": lat, "Lng": lng})
st.dataframe(geo_table, use_container_width=True)

st.markdown("---")
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader(" Mesafe Matrisi (km) - örnek görünüm")
    st.dataframe(np.round(mesafe, 2), use_container_width=True)

with col2:
    st.subheader(" Noktalar Haritası (marker)")
    dummy = list(range(len(coords))) + [0]
    m0 = rota_haritasi(coords, dummy, popup_isimleri=labels)
    st_folium(m0, height=420, width=None)

st.markdown("---")
if st.button(" ACO'yu Çalıştır"):
    st.session_state.aco_result = None
    st.session_state.aco_history = None
    st.session_state.aco_route = None

    with st.spinner("ACO çalışıyor... Lütfen bekleyin"):
        # ACO algoritması çağrılıyor
        # Optimizasyon sonucunda rota, en iyi maliyet ve iterasyon geçmişi döndürülüyor
        route, best_cost, history = aco_coz(
            mesafe=mesafe,
            karinca_sayisi=karinca_sayisi,
            iterasyon_sayisi=iterasyon,
            alpha=alpha,
            beta=beta,
            rho=rho,
            Q=Q,
            baslangic=0,
            seed=int(seed)
        )

    st.session_state.aco_route = route
    st.session_state.aco_result = float(best_cost)
    st.session_state.aco_history = history

    st.success(" ACO tamamlandı! Sonuçlar aşağıda kalıcı olarak gösterilecek.")

if st.session_state.aco_route is not None:
    st.subheader(" En iyi sonuç")
    st.write(f"**En kısa toplam mesafe:** `{st.session_state.aco_result:.2f} km`")

    st.subheader(" Rota")
    rota_yazi = " → ".join([labels[i] for i in st.session_state.aco_route])
    st.code(rota_yazi)

    st.subheader(" Yakınsama Grafiği")
    import matplotlib.pyplot as plt
    fig = plt.figure()
    plt.plot(st.session_state.aco_history, marker="o", linewidth=1)
    plt.xlabel("İterasyon")
    plt.ylabel("En iyi mesafe (km)")
    plt.grid(True)
    st.pyplot(fig)

    st.subheader(" En iyi rota haritası")
    m_best = rota_haritasi(coords, st.session_state.aco_route, popup_isimleri=labels)
    st_folium(m_best, height=560, width=None)

    if st.button("🧹 Sonucu temizle"):
        st.session_state.aco_route = None
        st.session_state.aco_result = None
        st.session_state.aco_history = None
        st.rerun()


