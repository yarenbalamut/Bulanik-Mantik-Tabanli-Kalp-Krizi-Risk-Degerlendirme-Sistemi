# Kalp Krizi Risk Analizörü — Bulanık Mantık Dönem Projesi

> Python (Flask + scikit-fuzzy) ile geliştirilmiş, **6 klinik parametre** girişli, web tabanlı **kalp krizi risk değerlendirme** uygulaması. Slider'lar hareket ettikçe risk skoru, üyelik fonksiyonları ve tetiklenen kurallar **anlık** olarak güncellenir.

---

## Proje Hakkında

Bu çalışma, Bulanık Mantık (Fuzzy Logic) dersi dönem projesi kapsamında hazırlanmıştır. Kullanıcı; yaş, kolesterol, sistolik tansiyon, nabız, açlık kan şekeri ve vücut kitle indeksi (BMI) değerlerini arayüz üzerinden girer; sistem **Mamdani çıkarım motoru** ve **centroid (ağırlık merkezi) durulaştırma** yöntemiyle 0-100 arasında bir risk skoru ve buna karşılık gelen kategori (Çok Düşük / Düşük / Orta / Yüksek / Kritik) üretir.

- **Ders:** Bulanık Mantık
- **Teslim:** 21.05.2026 / 13:00
- **Repo:** GitHub üzerinden public olarak paylaşılacaktır

---

## Öne Çıkan Özellikler

- **6 klinik girişli risk skoru** (0-100, 5 dilsel kategori)
- **25 IF/AND/THEN kuralı** — dersin minimum 15 kural şartını fazlasıyla karşılar
- **Mamdani** çıkarım + **Centroid** durulaştırma (hocanın şartı)
- **Anlık hesaplama:** slider hareketi → 250 ms debounce → otomatik yeniden hesaplama
- **4 hazır test senaryosu:** tek tıkla Sağlıklı Genç / Orta Riskli / Yüksek Riskli / Kritik Hasta
- **Aktif kural listesi:** her hesaplamada hangi kuralların hangi ateş gücüyle (firing strength) çalıştığı
- **Otomatik PNG üretimi:** rapor/sunum için tüm üyelik fonksiyonu ve senaryo grafikleri sunucu açılışında `images/` klasörüne kaydedilir
- **Modern UI:** Glassmorphism tasarım, koyu tema, kırmızı vurgu paleti

---

## Giriş Parametreleri

| # | Değişken | Birim | Aralık | Dilsel Etiketler |
|---|---|---|---|---|
| 1 | Yaş | yıl | 18 – 90 | Genç / Orta / Yaşlı |
| 2 | Kolesterol | mg/dL | 100 – 400 | Düşük / Normal / Yüksek |
| 3 | Sistolik Tansiyon | mmHg | 80 – 200 | Düşük / Normal / Yüksek |
| 4 | Nabız | bpm | 40 – 180 | Düşük / Normal / Yüksek |
| 5 | Açlık Kan Şekeri | mg/dL | 60 – 300 | Normal / Sınırda / Yüksek |
| 6 | BMI | kg/m² | 15 – 45 | Zayıf / Normal / Yüksek |

## Çıkış Kategorileri

| Risk Skoru | Kategori | Renk |
|---|---|---|
| 0 – 25  | Çok Düşük Risk | Yeşil |
| 25 – 40 | Düşük Risk | Açık yeşil |
| 40 – 60 | Orta Risk | Turuncu |
| 60 – 80 | Yüksek Risk | Kırmızı |
| 80 – 100 | Kritik Risk | Koyu kırmızı |

---

## Kurulum ve Çalıştırma

### Gereksinimler

- **Python 3.9+** (test edilen: Python 3.11)
- **pip** (paket yöneticisi)
- Modern bir tarayıcı (Chrome, Firefox, Edge)
- İşletim sistemi: Windows / Linux / macOS

### Windows (PowerShell)

```powershell
# 1) Proje klasörüne gir
cd C:\Users\karak\Desktop\simulasyon

# 2) Sanal ortam oluştur ve etkinleştir (önerilen)
python -m venv .venv
.venv\Scripts\Activate.ps1

# 3) Gerekli kütüphaneleri yükle
pip install -r requirements.txt

# 4) Sunucuyu başlat
python app.py
```

> İlk açılışta `scipy` / `scikit-fuzzy` derlemesi nedeniyle **5-15 saniye** bekleme olabilir. Başlangıçta tüm üyelik fonksiyonu ve senaryo PNG'leri `images/` klasörüne otomatik kaydedilir.

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

### Tarayıcıdan Erişim

Sunucu başlatıldıktan sonra:

```
http://localhost:5001
```

adresinden uygulamaya erişebilirsiniz. Kapatmak için terminalde **CTRL+C** kullanın.

> **Not:** 5000 portu sık kullanılan bir port olduğu için (örn. başka bir Flask projesi) bu uygulama çakışmayı engellemek amacıyla **5001** portunda çalışır.

---

## Otomatik Üretilen Görseller (`images/`)

Sunucu açıldığında ve her hesaplamada aşağıdaki PNG dosyaları otomatik olarak diske kaydedilir. Bu görseller doğrudan akademik rapor ve sunumda kullanılabilir.

| Dosya | Açıklama |
|---|---|
| `uyelik_yas.png` | Yaş üyelik fonksiyonu (Genç / Orta / Yaşlı) |
| `uyelik_kolesterol.png` | Kolesterol üyelik fonksiyonu |
| `uyelik_tansiyon.png` | Sistolik tansiyon üyelik fonksiyonu |
| `uyelik_nabiz.png` | Nabız üyelik fonksiyonu |
| `uyelik_kan_sekeri.png` | Açlık kan şekeri üyelik fonksiyonu |
| `uyelik_bmi.png` | BMI üyelik fonksiyonu |
| `uyelik_risk_skoru.png` | Çıkış (risk skoru) üyelik fonksiyonu |
| `senaryo_saglikli_genc.png` | Sağlıklı Genç senaryosu — bulanık çıkış grafiği |
| `senaryo_orta_riskli.png` | Orta Riskli senaryosu — bulanık çıkış grafiği |
| `senaryo_yuksek_riskli.png` | Yüksek Riskli senaryosu — bulanık çıkış grafiği |
| `senaryo_kritik_hasta.png` | Kritik Hasta senaryosu — bulanık çıkış grafiği |
| `cikis_son.png` | Her `/calculate` çağrısında üretilen son hesaplama çıktısı (üzerine yazılır) |

---

## Test Senaryoları

Uygulama açıldığında 4 senaryo arka planda otomatik çalıştırılır ve "Senaryo Karşılaştırma Tablosu" bölümüne işlenir.

| Senaryo | Yaş | Kol. | Tans. | Nab. | Şek. | BMI | Beklenen Kategori |
|---|---|---|---|---|---|---|---|
| Sağlıklı Genç | 25 | 150 | 110 | 70 | 90 | 22 | Çok Düşük |
| Orta Riskli | 55 | 240 | 140 | 85 | 130 | 28 | Orta |
| Yüksek Riskli | 65 | 280 | 150 | 95 | 140 | 30 | Yüksek |
| Kritik Hasta | 80 | 350 | 180 | 110 | 220 | 35 | Kritik |

---

## Teknoloji Yığını

| Katman | Teknoloji |
|---|---|
| Bulanık Mantık | `scikit-fuzzy` |
| Sayısal Hesaplama | `numpy`, `scipy` |
| Görselleştirme | `matplotlib` (PNG / base64) |
| Backend | `Flask` |
| Frontend | HTML5 + CSS3 (Glassmorphism) + Vanilla JS |

---

## Proje Yapısı

```
simulasyon/
├── app.py                    # Flask + scikit-fuzzy backend
├── requirements.txt          # Python bağımlılıkları
├── README.md                 # Bu dosya
├── Proje_Raporu.md           # Akademik rapor
├── templates/
│   └── index.html            # Web arayüzü
└── images/                   # Otomatik üretilen PNG'ler (12 adet)
```

---

## REST Endpoint'leri

| Yol | Metod | Açıklama |
|---|---|---|
| `/` | GET | Ana sayfa (`index.html`) |
| `/get_membership_graphs` | GET | 7 üyelik fonksiyonunu base64 PNG olarak döner |
| `/get_all_rules` | GET | 25 kuralın tamamını metin listesi olarak döner |
| `/calculate` | POST | 6 giriş alır; risk skoru, kategori, çıkış grafiği ve aktif kuralları döner |

---

## Akademik Rapor

Projenin problem tanımı, sistem tasarımı, test sonuçları, güçlü/zayıf yönleri, modern yaklaşımlarla karşılaştırması ve kaynakçası ayrıntılı olarak **[`Proje_Raporu.md`](Proje_Raporu.md)** dosyasındadır.

---

## Lisans ve Teslim Bilgisi

- Proje **public** olarak GitHub'a yüklenecektir.
- Teslim tarihi: **21.05.2026 — 13:00**
- Eğitim/öğrenim amaçlıdır; klinik karar destek aracı olarak doğrudan kullanılamaz.
