##  Öğrenci Bilgileri

- **Ad:** Kemal
- **Soyad:** Sebzeci
- **Okul Numarası:** 2312729009
- **GitHub:** https://github.com/Futhark1393/YZS_Proje_2.git

---

# Karınca Kolonisi Algoritması ile Yol Optimizasyonu 
### (Google Maps API + Streamlit)

---

##  Proje Özeti

Bu proje, Yapay Zeka Sistemleri dersinde yer alan Senaryo 9'a göre tasarlanmıştır.
Proje kapsamında, Balıkesir İl Milli Eğitim Müdürlüğü deposu başlangıç noktası olarak alınarak, Balıkesir ilindeki 15 okula müfredat kitaplarının dağıtımı için en optimal rota belirlenmektedir.

Temel hedef, tüm okullara ulaşım sağlanırken toplam yol mesafesinin en düşük seviyede tutulmasıdır.

Projede gerçek sürüş mesafeleri Google Maps Distance Matrix API üzerinden alınmış, rota optimizasyon problemi ise Karınca Kolonisi Algoritması (ACO) ile çözülmüştür.
Sonuçlar, Streamlit ile geliştirilen interaktif bir arayüzde harita, tablo ve grafik formatında sunulmaktadır.

---

##  Senaryo Tanımı (Senaryo 9)

* **Depo (Başlangıç/Bitiş Noktası):**
  Balıkesir İl Milli Eğitim Müdürlüğü (Altıeylül / Balıkesir)

* **Hedef Noktalar:**
  Balıkesir il sınırları içerisinde konumlanmış 15 resmi okul

* **Amaç:**
  Tüm okulları ziyaret edip başlangıç noktasına geri dönen,
  toplam sürüş mesafesi minimum olan rotanın tespit edilmesi

---

##  Kullanılan Yöntem: Karınca Kolonisi Optimizasyonu

Problem, klasik Gezgin Satıcı Problemi (TSP) modeline göre yapılandırılmıştır.
Çözüm yaklaşımı olarak Karınca Kolonisi Optimizasyonu (ACO) algoritması seçilmiştir.

Algoritmanın çalışmasında rol oynayan ana parametreler şunlardır:

* **Feromon izi (τ)** - Karıncaların bıraktığı iz
* **Çekicilik (η = 1 / mesafe)** - Mesafeye ters orantılı çekim gücü
* **α (feromon etkisi)** - Feromonun karar vermedeki ağırlığı
* **β (çekicilik etkisi)** - Çekiciliğin karar vermedeki ağırlığı
* **ρ (buharlaşma oranı)** - Feromonun zamanla azalma oranı
* **Q (feromon katkı katsayısı)** - Feromon güncelleme katsayısı

Karınca Kolonisi Optimizasyonu stokastik (rastgelelik içeren) bir algoritmadır; iterasyon sayısı arttıkça daha kaliteli çözümlere ulaşır.
Bu sebepten dolayı bulunan rota, yaklaşık optimal çözüm olarak değerlendirilir.

---

##  Veri Hazırlığı ve Google Maps API Kullanımı

###  Koordinat ve Mesafe Hesaplama

* Depo ve okul adresleri Google Maps Geocoding API aracılığıyla enlem-boylam koordinatlarına çevrilmiştir.
* Her iki nokta arasındaki mesafeler Google Maps Distance Matrix API üzerinden hesaplanmaktadır.
* Mesafe hesaplamasında araç sürüş mesafesi (driving) modu tercih edilmiştir.

###  API Limit Yönetimi

Google Distance Matrix API'nin element limiti (maksimum 100) sınırlaması göz önünde bulundurularak mesafe matrisi:

* Küçük gruplar (batch) halinde çekilmiştir.
* Bu yaklaşım sayesinde 16×16 boyutundaki mesafe matrisi limit aşılmadan oluşturulabilmiştir.

---

##  Streamlit Arayüzü Özellikleri

Uygulama, kullanıcıların parametreleri ayarlayabileceği interaktif bir arayüz içermektedir:

* Karınca sayısı ayarı
* İterasyon sayısı ayarı
* ACO algoritma parametreleri (α, β, ρ, Q)
* Tekrarlanabilirlik için seed değeri
* Mesafe hesaplama türü seçimi

### Arayüzde Gösterilen Sonuçlar:

*  Tüm noktaların harita üzerinde işaretlenmesi
*  Mesafe matrisi tablosu
*  Bulunan en iyi rotanın harita üzerinde görselleştirilmesi
*  İterasyonlar boyunca en iyi mesafenin değişim grafiği 

---

##  Proje Dosya Yapısı

```
aco_kitap_rotasi/
│
├── main.py                # Streamlit ile geliştirilmiş ana uygulama dosyası
├── config.py              # ACO algoritması için varsayılan parametreler
├── requirements.txt       # Proje bağımlılıkları
├── .gitignore             # Git tarafından yok sayılacak dosyalar

│
├── data/
│   └── locations.py       # Depo ve okul lokasyon bilgileri
│
├── core/
│   ├── gmaps_utils.py     # Google Maps API ile ilgili yardımcı fonksiyonlar
│   ├── ant_algorithm.py  # Karınca Kolonisi Optimizasyon algoritması implementasyonu
│   └── matrix_utils.py   # Mesafe matrisi üzerinde işlem yapan yardımcı fonksiyonlar
│
├── visual/
│   └── plotting.py        # Harita ve grafik görselleştirme fonksiyonları
│
├── .streamlit/
│   └── secrets.toml       # Google Maps API anahtarı için gizli dosya
│
└── README.md
```
---
## API Güvenliği
**Google Maps API Anahtarı:** Güvenlik gereksinimleri nedeniyle Google Maps API anahtarı repository'ye dahil edilmemiştir.

API anahtarı, Streamlit'in önerdiği yöntemle `.streamlit/secrets.toml` dosyasında saklanmaktadır. Bu dosya `.gitignore` listesinde yer aldığı için GitHub'a yüklenmemektedir.

---

##  Kurulum ve Çalıştırma

###  Gerekli kütüphanelerin kurulması

Proje bağımlılıklarını yüklemek için aşağıdaki komutu çalıştırın:

```bash
pip install -r requirements.txt
```

###  API anahtarının eklenmesi

Proje kök dizininde `.streamlit` klasörü oluşturup içine `secrets.toml` dosyası ekleyin:

```toml
GOOGLE_MAPS_API_KEY = "API_KEYINIZ"
```

###  Uygulamanın çalıştırılması

Uygulamayı başlatmak için terminalde şu komutu kullanın:

```bash
streamlit run main.py
```

---

##  Sonuç ve Değerlendirme

Projede, Karınca Kolonisi Algoritması kullanılarak gerçek sürüş mesafelerine dayanan bir yol optimizasyonu uygulanmıştır. Google Maps Distance Matrix API'den alınan 
mesafe bilgileri sayesinde problem, gerçek dünya koşullarına yakın bir şekilde modellenebilmiştir.

İterasyon–mesafe grafiği incelendiğinde, algoritmanın feromon birikimi mekanizması sayesinde ilerleyen iterasyonlarda daha kısa rotalara doğru yakınsadığı görülmektedir. Bu gözlem, ACO algoritmasının lojistik ve 
dağıtım problemlerinde başarılı bir çözüm yaklaşımı olduğunu kanıtlamaktadır.

Streamlit ile hazırlanan interaktif arayüz sayesinde, kullanıcı tarafından belirlenen parametreler (karınca sayısı, iterasyon sayısı, α, β, ρ, Q) üzerinden algoritmanın performansı canlı olarak gözlemlenebilmekte 
ve çeşitli senaryolar pratik bir şekilde test edilebilmektedir.

---