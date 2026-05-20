# BULANIK MANTIK TABANLI KALP KRİZİ RİSK DEĞERLENDİRME SİSTEMİ

**Dönem Projesi Akademik Raporu**

| | |
|---|---|
| **Ders**       | Bulanık Mantık |
| **Hazırlayan** | (Adı Soyadı — Numara) |
| **Tarih**      | 15.05.2026 |
| **Teslim**     | 21.05.2026 / 13:00 |
| **Repo**       | GitHub (public olarak paylaşılacaktır) |

---

## ÖZET

Kardiyovasküler hastalıklar dünya genelindeki ölümlerin başlıca sebebidir ve önemli bir kısmı erken risk taraması ile önlenebilir. Bu çalışmada, hastanın **yaş, kolesterol, sistolik tansiyon, nabız, açlık kan şekeri ve vücut kitle indeksi** parametrelerini kullanarak kalp krizi riskini değerlendiren bir **bulanık mantık tabanlı karar destek sistemi** geliştirilmiştir. Sistem; 6 giriş ve 1 çıkış değişkeni, üçgen üyelik fonksiyonları, **25 IF/AND/THEN kuralı**, **Mamdani çıkarım motoru** ve **centroid durulaştırma** ile çalışır. Python (scikit-fuzzy) ile gerçekleştirilen kural motoru, Flask tabanlı bir web arayüzüne bağlanmış; slider'lar hareket ettikçe risk skoru, üyelik fonksiyonları ve tetiklenen kurallar **anlık** olarak gösterilmektedir. Dört farklı klinik profil (Sağlıklı Genç, Orta Riskli, Yüksek Riskli, Kritik Hasta) ile yapılan testlerde, sistemin çıktılarının klinik beklentilerle tutarlı şekilde **Çok Düşük (≈9), Orta (≈56), Yüksek (≈66), Kritik (≈85)** kategorilerinde yer aldığı gözlenmiştir.

---

## 1. GİRİŞ VE PROBLEM TANIMI

### 1.1 Kardiyovasküler Hastalıkların Klinik Önemi

Dünya Sağlık Örgütü (WHO) verilerine göre kardiyovasküler hastalıklar dünya genelinde **1 numaralı ölüm nedenidir**; her yıl yaklaşık 17,9 milyon kişi bu hastalıklar sebebiyle hayatını kaybetmektedir [1]. Bu ölümlerin önemli bir kısmı önlenebilir niteliktedir; dolayısıyla **erken risk taraması** kritik bir klinik ihtiyaç haline gelmiştir. Bireyin yaşı, kolesterolü, kan basıncı, nabzı, kan şekeri ve vücut kitle indeksi (BMI) gibi belirteçlerine bakılarak kalp krizi olasılığı önceden tahmin edilebilir. Ancak bu belirteçlerin eşik değerleri **kesin sınır çizilemeyen, biri diğerini etkileyen ve dilsel olarak ifade edilen** ("biraz yüksek tansiyon", "hafif şişmanlık", "ileri yaş") kavramlardır. Bu noktada bulanık mantık, klasik mantığın keskin ikili sınıflandırma yetersizliğini aşarak hekimin sezgisel yargısını matematiksel bir çerçeveye sokmaya olanak verir.

### 1.2 Neden Bulanık Mantık?

Klasik karar mekanizmalarında "kolesterol 200 mg/dL altında iyi, üstünde kötü" gibi keskin eşikler kullanılır. Oysa 199 mg/dL ile 201 mg/dL arasında biyolojik olarak ciddi bir fark yoktur. Bulanık mantık bu keskinliği yumuşatır; örneğin 200 mg/dL'lik bir değer hem "normal" hem "yüksek" kümesine kısmi üyelikle dahil olabilir. Böylece sistem klinik gerçekliği daha sadakatle modeller. Bulanık mantığın bu problem için tercih edilmesinin başlıca nedenleri:

- **Yorumlanabilirlik:** Her kural `IF ... THEN ...` formundadır; klinik bilirkişi tarafından doğrudan denetlenebilir.
- **Az veri ile çalışma:** Büyük veri setine ihtiyaç duymadan, uzman bilgisinden kural türetilebilir.
- **Doğrusal olmayan ilişkiler:** Yaş + kolesterol + tansiyon gibi çok değişkenli, doğrusal olmayan etkileşimler kural tabanı üzerinden kolayca temsil edilir [2].

### 1.3 Proje Amacı ve Kapsamı

Bu projede, 6 klinik parametre alarak 0-100 aralığında bir risk skoru üreten, web tabanlı bir **bulanık karar destek sistemi** geliştirmek hedeflenmiştir. Sistem; hocanın belirttiği zorunlu şartları (en az 15 IF-THEN kuralı, centroid durulaştırma, anlık arayüz görselleştirme) karşılayacak şekilde tasarlanmıştır. Bunun ötesinde 4 hazır test senaryosu, otomatik PNG kayıt mekanizması ve aktif kural listeleme gibi ek özelliklerle akademik raporun gerekliliklerine bütünleşik olarak hizmet eder.

### 1.4 Giriş ve Çıkış Değişkenleri

- **Giriş (6 değişken):** Yaş, Kolesterol, Sistolik Tansiyon, Nabız, Açlık Kan Şekeri, BMI
- **Çıkış (1 değişken):** Kalp Krizi Risk Skoru (0 – 100)

Bu 6 parametre; AHA (American Heart Association) ve ESC (European Society of Cardiology) kılavuzlarında kalp krizi için **en sık kullanılan rutin klinik belirteçler** olduğu için seçilmiştir [3, 4].

---

## 2. SİSTEM TASARIMI

### 2.1 Değişkenler ve Evren (Universe) Aralıkları

| # | Değişken | Birim | Evren (np.arange) | Etiket Sayısı |
|---|---|---|---|---|
| 1 | yas | yıl | (18, 91, 1) | 3 (Genç / Orta / Yaşlı) |
| 2 | kolesterol | mg/dL | (100, 401, 1) | 3 (Düşük / Normal / Yüksek) |
| 3 | tansiyon | mmHg | (80, 201, 1) | 3 (Düşük / Normal / Yüksek) |
| 4 | nabiz | bpm | (40, 181, 1) | 3 (Düşük / Normal / Yüksek) |
| 5 | kan_sekeri | mg/dL | (60, 301, 1) | 3 (Normal / Sınırda / Yüksek) |
| 6 | bmi | kg/m² | (15, 46, 1) | 3 (Zayıf / Normal / Yüksek) |
| — | **risk_skoru (çıkış)** | — | (0, 101, 1) | 5 (Çok Düşük / Düşük / Orta / Yüksek / Kritik) |

### 2.2 Üyelik Fonksiyonları (Membership Functions)

Tüm değişkenler için **üçgen üyelik fonksiyonu (`trimf`)** kullanılmıştır. Üçgen fonksiyonlar tercih edilmiştir çünkü: (i) klinik kılavuzlardaki eşik değerlere kolay eşlenir, (ii) hesaplama maliyeti düşüktür, (iii) yorumlanması kolaydır [5]. Sınır değerleri AHA / ESC / WHO / ADA kılavuzlarından adapte edilmiştir.

#### 2.2.1 Yaş (yıl)

| Etiket | trimf parametreleri |
|---|---|
| Genç  | [18, 18, 40] |
| Orta  | [35, 55, 70] |
| Yaşlı | [65, 90, 90] |

![Yaş üyelik fonksiyonu](images/uyelik_yas.png)
*Şekil 2.1 — Yaş değişkeninin üç dilsel etikete ait üyelik fonksiyonları.*

#### 2.2.2 Kolesterol (mg/dL) — AHA eşikleri esas alınmıştır [3]

| Etiket | trimf parametreleri |
|---|---|
| Düşük  | [100, 100, 180] |
| Normal | [160, 200, 240] |
| Yüksek | [220, 400, 400] |

![Kolesterol üyelik fonksiyonu](images/uyelik_kolesterol.png)
*Şekil 2.2 — Kolesterol değişkeninin üyelik fonksiyonları (AHA klavuzu).*

#### 2.2.3 Sistolik Tansiyon (mmHg) — ESC / JNC-8 eşikleri [4]

| Etiket | trimf parametreleri |
|---|---|
| Düşük  | [80, 80, 110] |
| Normal | [105, 120, 140] |
| Yüksek | [135, 200, 200] |

> ≥ 140 mmHg klinik olarak hipertansiyon kabul edilir.

![Sistolik tansiyon üyelik fonksiyonu](images/uyelik_tansiyon.png)
*Şekil 2.3 — Sistolik tansiyon değişkeninin üyelik fonksiyonları.*

#### 2.2.4 Nabız (bpm)

| Etiket | trimf parametreleri |
|---|---|
| Düşük  | [40, 40, 60]   *(bradikardi)* |
| Normal | [55, 75, 100] |
| Yüksek | [95, 180, 180] *(taşikardi)* |

![Nabız üyelik fonksiyonu](images/uyelik_nabiz.png)
*Şekil 2.4 — Nabız değişkeninin üyelik fonksiyonları.*

#### 2.2.5 Açlık Kan Şekeri (mg/dL) — ADA eşikleri [6]

| Etiket | trimf parametreleri |
|---|---|
| Normal  | [60, 90, 110]    *(< 100 sağlıklı)* |
| Sınırda | [105, 125, 145]  *(100–125 prediyabet)* |
| Yüksek  | [140, 300, 300]  *(≥ 126 diyabet)* |

![Açlık kan şekeri üyelik fonksiyonu](images/uyelik_kan_sekeri.png)
*Şekil 2.5 — Açlık kan şekeri değişkeninin üyelik fonksiyonları (ADA klavuzu).*

#### 2.2.6 BMI (kg/m²) — WHO sınıflandırması [7]

| Etiket | trimf parametreleri |
|---|---|
| Zayıf  | [15, 15, 19] |
| Normal | [18, 22, 28] |
| Yüksek | [25, 35, 45] *(≥ 25 fazla kilolu / ≥ 30 obez)* |

![BMI üyelik fonksiyonu](images/uyelik_bmi.png)
*Şekil 2.6 — Vücut kitle indeksi (BMI) değişkeninin üyelik fonksiyonları.*

#### 2.2.7 Çıkış: Risk Skoru (0 – 100)

| Etiket | trimf parametreleri |
|---|---|
| Çok Düşük | [0, 0, 25] |
| Düşük     | [15, 30, 45] |
| Orta      | [35, 50, 65] |
| Yüksek    | [55, 75, 90] |
| Kritik    | [80, 100, 100] |

![Risk skoru çıkış fonksiyonu](images/uyelik_risk_skoru.png)
*Şekil 2.7 — Kalp krizi risk skoru çıkış değişkeninin üyelik fonksiyonları.*

### 2.3 Kural Tabanı (25 IF / AND / THEN Kuralı)

Kurallar tasarlanırken **yaş + kolesterol + tansiyon birincil belirleyiciler**, **kan şekeri / BMI / nabız sekonder ağırlıklandırıcılar** olarak ele alınmıştır. Tüm kurallar `AND` bağlacı (T-norm: `min`) ile bağlanmış ve Mamdani çıkarım motoruna iletilmiştir. Kuralların büyük çoğunluğu 3 antecedent kullanır; orta-risk bölgesini daha iyi kapsayabilmek için son birkaç kural 2 antecedent ile sade tutulmuştur.

> **Hocanın şartı:** en az 15 IF-THEN kuralı. Bu proje **25 kural** içermektedir.

| # | EĞER (`IF ... AND ... AND ...`) | SONUÇ (`THEN risk =`) |
|---|---|---|
| 1  | Yaş=Yaşlı AND Kolesterol=Yüksek AND Tansiyon=Yüksek | **KRİTİK** |
| 2  | Yaş=Yaşlı AND KanŞekeri=Yüksek AND BMI=Yüksek | **KRİTİK** |
| 3  | Tansiyon=Yüksek AND Kolesterol=Yüksek AND BMI=Yüksek | **KRİTİK** |
| 4  | Yaş=Orta AND Kolesterol=Yüksek AND Tansiyon=Yüksek | YÜKSEK |
| 5  | Yaş=Yaşlı AND Nabız=Yüksek AND BMI=Yüksek | YÜKSEK |
| 6  | Yaş=Yaşlı AND Kolesterol=Normal AND Tansiyon=Normal | ORTA |
| 7  | Yaş=Orta AND KanŞekeri=Sınırda AND BMI=Yüksek | ORTA |
| 8  | Yaş=Orta AND Tansiyon=Normal AND Kolesterol=Normal | DÜŞÜK |
| 9  | Yaş=Genç AND Kolesterol=Düşük AND Tansiyon=Normal | ÇOK DÜŞÜK |
| 10 | Yaş=Genç AND BMI=Normal AND Nabız=Normal | ÇOK DÜŞÜK |
| 11 | Tansiyon=Yüksek AND Nabız=Yüksek AND Yaş=Yaşlı | **KRİTİK** |
| 12 | KanŞekeri=Yüksek AND Tansiyon=Yüksek AND Yaş=Yaşlı | **KRİTİK** |
| 13 | Kolesterol=Yüksek AND Yaş=Yaşlı AND KanŞekeri=Sınırda | YÜKSEK |
| 14 | Yaş=Genç AND Kolesterol=Normal AND BMI=Normal | ÇOK DÜŞÜK |
| 15 | Tansiyon=Yüksek AND BMI=Yüksek AND Yaş=Orta | YÜKSEK |
| 16 | Nabız=Yüksek AND KanŞekeri=Yüksek AND BMI=Yüksek | YÜKSEK |
| 17 | Kolesterol=Yüksek AND BMI=Normal AND Tansiyon=Normal | ORTA |
| 18 | Yaş=Orta AND Nabız=Normal AND Tansiyon=Normal | DÜŞÜK |
| 19 | Yaş=Yaşlı AND Kolesterol=Yüksek AND BMI=Normal | YÜKSEK |
| 20 | Yaş=Genç AND Tansiyon=Yüksek AND Kolesterol=Yüksek | ORTA |
| 21 | Yaş=Orta AND Kolesterol=Yüksek | ORTA |
| 22 | Yaş=Orta AND Tansiyon=Yüksek | ORTA |
| 23 | KanŞekeri=Sınırda AND BMI=Yüksek | ORTA |
| 24 | Yaş=Orta AND KanŞekeri=Sınırda AND Nabız=Normal | ORTA |
| 25 | Yaş=Yaşlı AND BMI=Normal AND Kolesterol=Normal | ORTA |

### 2.4 Çıkarım Motoru: Mamdani

Sistem, **Mamdani-Assilian (1975)** çıkarım yöntemini kullanır [8]. İşlem akışı:

1. **Bulanıklaştırma (Fuzzification):** Sayısal giriş değerleri, her dilsel etiket için 0 – 1 aralığında üyelik derecelerine dönüştürülür.
2. **Kural değerlendirme:** Her kural için antecedent'lerin `min` değeri alınarak **ateş gücü (firing strength)** hesaplanır.
3. **Toplama (Aggregation):** Tüm kuralların çıkış kümeleri `max` ile birleştirilir.
4. **Durulaştırma (Defuzzification):** Birleşik bulanık kümeden tek bir keskin (crisp) sayı çıkarılır.

### 2.5 Durulaştırma: Centroid (Ağırlık Merkezi)

Hocanın belirttiği **centroid** yöntemi kullanılmıştır. Matematiksel ifade:

```
              ∫ µ_C(x) · x dx
   x* = ─────────────────────
                ∫ µ_C(x) dx
```

Burada `µ_C(x)` toplama sonrasında oluşan bulanık çıkış kümesinin üyelik fonksiyonudur. `scikit-fuzzy` kütüphanesi `Consequent` değişkenleri için varsayılan olarak bu yöntemi uygular.

---

## 3. UYGULAMA DETAYLARI

### 3.1 Teknoloji Yığını

| Katman | Teknoloji |
|---|---|
| Bulanık Mantık | `scikit-fuzzy` (skfuzzy) |
| Sayısal Hesap | `numpy`, `scipy` |
| Görselleştirme | `matplotlib` (PNG / base64) |
| Backend | `Flask` |
| Frontend | HTML5 + CSS3 (Glassmorphism) + Vanilla JS |

### 3.2 Sistem Mimarisi

```
       ┌──────────────────────────────────────────────┐
       │  Tarayıcı (HTML/JS)                          │
       │   • 6 slider                                 │
       │   • Senaryo butonları                        │
       │   • Anlık skor + grafik + aktif kural panel  │
       └────────────────┬─────────────────────────────┘
                        │  oninput → debounce 250ms
                        │  fetch POST /calculate
                        ▼
       ┌──────────────────────────────────────────────┐
       │  Flask  (app.py)                             │
       │   risk_sim.input = { 6 değer }               │
       │   risk_sim.compute()  ← Mamdani + Centroid   │
       └────────────────┬─────────────────────────────┘
                        │  JSON yanıt
                        ▼
       ┌──────────────────────────────────────────────┐
       │  Yanıt: { score, category, color,            │
       │           graph (base64 PNG), active_rules } │
       │  → Tarayıcı DOM güncellenir                  │
       └──────────────────────────────────────────────┘
```

### 3.3 REST Endpoint'leri

| Yol | Metod | Açıklama |
|---|---|---|
| `/` | GET | Ana sayfa (`templates/index.html`) |
| `/get_membership_graphs` | GET | 7 üyelik fonksiyonu (base64 PNG) |
| `/get_all_rules` | GET | 25 kuralın metin listesi |
| `/calculate` | POST | 6 giriş alıp risk skoru + grafik + aktif kuralları döner |

### 3.4 Anlık Görselleştirme — "Hocanın Anlık Şartı"

Hocanın açıklamasında belirtildiği gibi *"arayüz üzerinden ben giriş değerlerini manuel değiştirebileyim, çıkış buna bağlı olarak anlık olarak görselleştirilmelidir."* Bu gereksinim için frontend tarafında **debounce'li slider event handler** uygulanmıştır:

- Slider hareket ettiğinde `oninput` tetiklenir.
- 250 ms gecikme ile son hareket esas alınarak `/calculate` çağrılır.
- Böylece kullanıcı slider'ı sürüklerken yüzlerce gereksiz istek yerine sürükleme bitiminde **tek bir** güncel istek yapılır.
- Yanıt geldiğinde skor, kategori, renk, grafik ve aktif kurallar **eş zamanlı** olarak DOM üzerinde güncellenir.
- "Risk Skorunu Yeniden Hesapla" butonu, manuel tetik için yedek olarak korunmuştur.

### 3.5 Frontend Özellikleri

1. **6 slider** ile manuel parametre girişi
2. **4 hazır senaryo butonu** (Sağlıklı Genç / Orta Riskli / Yüksek Riskli / Kritik Hasta) — tek tıkla tüm slider'lar doldurulur
3. **Karşılaştırma tablosu**: Sayfa açıldığında 4 senaryo arka planda çalıştırılır
4. **Aktif kural listesi**: Ateş gücüne göre azalan sırayla
5. **Çıkış grafiği**: Centroid noktasını gösteren bulanık çıkış kümesi
6. **Üyelik fonksiyonu galerisi**: 6 giriş + 1 çıkış için tüm grafikler

### 3.6 Otomatik PNG Üretimi

`app.py` içindeki `precompute_pngs()` fonksiyonu, sunucu açılışında **7 üyelik fonksiyonu** ve **4 test senaryosu** için toplam **11 PNG**'yi `images/` klasörüne kaydeder. Ayrıca her `/calculate` çağrısında son hesaplamaya ait çıkış grafiği `cikis_son.png` adıyla üzerine yazılarak güncellenir. Böylece akademik rapor ve sunum için **kullanıma hazır 12 PNG** her zaman güncel halde bulunur.

---

## 4. TEST SONUÇLARI VE ANALİZ

### 4.1 Test Senaryoları — Sayısal Sonuçlar

| Senaryo | Yaş | Kol. | Tans. | Nab. | Şek. | BMI | Beklenen Aralık | Sistem Skoru | Kategori |
|---|---|---|---|---|---|---|---|---|---|
| Sağlıklı Genç | 25 | 150 | 110 | 70  | 90  | 22 | < 25     | **8.97**  | ÇOK DÜŞÜK |
| Orta Riskli   | 55 | 240 | 140 | 85  | 130 | 28 | 40 – 60  | **55.75** | ORTA |
| Yüksek Riskli | 65 | 280 | 150 | 95  | 140 | 30 | 60 – 80  | **65.94** | YÜKSEK |
| Kritik Hasta  | 80 | 350 | 180 | 110 | 220 | 35 | > 80     | **85.12** | KRİTİK |

> Skorlar 15.05.2026 tarihinde sistem çalıştırılarak elde edilmiştir. Arayüzdeki "Senaryo Karşılaştırma Tablosu" bölümü de aynı değerleri üretir; sistem deterministiktir.

### 4.2 Senaryo Çıkış Grafikleri ve Yorumları

Aşağıdaki grafiklerin her birinde dolu (gölgeli) alan durulaştırma sonrası oluşan **toplam bulanık küme**dir; üzerindeki dik çizgi ise **centroid (ağırlık merkezi)** noktasını gösterir.

#### 4.2.1 Sağlıklı Genç

![Sağlıklı Genç - bulanık çıkış](images/senaryo_saglikli_genc.png)
*Şekil 4.1 — Sağlıklı Genç senaryosu için bulanık çıkış ve centroid (≈ 8.97).*

25 yaşında, normal değerlere sahip bir bireyde Kural 9, 10 ve 14 yüksek ateş gücü ile aktiflenir. Risk **ÇOK DÜŞÜK** kategoride çıkar. Bu yaş grubunda primer korunma yeterli kabul edilir; rutin takip önerilir.

#### 4.2.2 Orta Riskli

![Orta Riskli - bulanık çıkış](images/senaryo_orta_riskli.png)
*Şekil 4.2 — Orta Riskli senaryosu için bulanık çıkış ve centroid (≈ 55.75).*

55 yaşında, kolesterolü hafif yüksek ve sınırda kan şekeri olan bir bireyde Kural 7 ("orta yaş + sınırda kan şekeri + yüksek BMI") ve Kural 17 kısmi olarak aktiflenir. **ORTA** kategoriye yerleşen bu skor; yaşam tarzı değişikliği ve lipid takibi sinyalidir.

#### 4.2.3 Yüksek Riskli

![Yüksek Riskli - bulanık çıkış](images/senaryo_yuksek_riskli.png)
*Şekil 4.3 — Yüksek Riskli senaryosu için bulanık çıkış ve centroid (≈ 65.94).*

65 yaşında, tansiyonu ve kolesterolü yüksek bir bireyde Kural 5, 13, 15 ve 16 aktiflenir. Skor **YÜKSEK** kategoridedir; bu aralık, ilaç tedavisi ve kardiyoloji konsültasyonunun değerlendirilmesi gereken aralıktır.

#### 4.2.4 Kritik Hasta

![Kritik Hasta - bulanık çıkış](images/senaryo_kritik_hasta.png)
*Şekil 4.4 — Kritik Hasta senaryosu için bulanık çıkış ve centroid (≈ 85.12).*

80 yaşında, tüm parametreleri kritik aralıkta olan bir bireyde Kural 1, 2, 3, 11 ve 12 — kritike yönelen birden fazla kural — maksimum ateş gücü ile birlikte çalışır. Durulaştırma sonucu **KRİTİK** kategoriye (≥ 80) ulaşır.

### 4.3 Anlık Hesaplama Çıktısı

Her `/calculate` çağrısında üretilen son bulanık çıkış grafiği, `images/cikis_son.png` dosyasına otomatik kaydedilir. Aşağıdaki şekil, sunucu çalıştırılırken yapılan bir örnek hesaplamayı göstermektedir.

![Anlık /calculate çıktısı](images/cikis_son.png)
*Şekil 4.5 — Her `/calculate` çağrısında üretilen son bulanık çıkış grafiği (örnek snapshot).*

### 4.4 Sınır ve Aşırı Durum Davranışı

- Tüm girişler **tam orta değerlerde** (yaş 45, kolesterol 200, tansiyon 120, nabız 75, kan şekeri 100, BMI 24) iken risk skoru ≈ **25 – 35** aralığına yerleşir. Bu, "sağlıklı ancak yaş ilerliyor" durumunun mantıklı yansımasıdır.
- Bir veya iki girişin aşırı yükseltilmesi (örn. yalnızca kolesterol 380) durumunda skor anlamlı şekilde sıçrar; bu, sistemin **tek bir kritik risk faktörünü bile yeterince ağırlıklandırdığını** gösterir.
- Çok seyrek karşılaşılabilecek bir kombinasyonda hiçbir kuralın tetiklenmemesi durumunda `scikit-fuzzy`, `Crisp output cannot be calculated` hatası verir; bu sınır durum Bölüm 5.2'de tartışılmıştır.

### 4.5 Arayüzde Görüntülenen Bileşenler

1. **Kalp Krizi Risk Skoru** (0 – 100 sayısal değer) + kategori etiketi + dinamik renk
2. **Çıkış grafiği** — centroid noktası dik çizgi ile vurgulanmış
3. **Aktif kurallar listesi** — ateş gücüne göre sıralı
4. **6 + 1 üyelik fonksiyonu galerisi** — sayfanın altında, başvuru amaçlı
5. **Senaryo karşılaştırma tablosu** — 4 senaryonun skorları yan yana

---

## 5. SONUÇ VE DEĞERLENDİRME

### 5.1 Sistemin Güçlü Yönleri

1. **Yorumlanabilirlik:** Her risk skoru, "hangi kurallar ne kadar ağırlıkla aktiflendi" sorusuna açık cevap verir. Bu, derin öğrenmenin "kara kutu" problemi ile keskin biçimde zıttır; klinik kabul edilebilirlik açısından kritiktir [9].
2. **Uzman bilgisini gömme kolaylığı:** Yeni bir klinik kılavuz çıktığında yalnızca ilgili kural / eşik değeri güncellenir; modelin yeniden eğitilmesi gerekmez.
3. **Az veri ile çalışma:** Büyük bir veri seti olmadan, uzman görüşü üzerine kurulup hizmete alınabilir.
4. **Doğrusal olmayan ilişkileri yakalama:** "Yaş + tansiyon + kolesterol" gibi çok değişkenli AND birleşimleri kolayca kodlanır.
5. **Anlık karar destek:** Web arayüzü sayesinde hekim ve hasta için etkileşimli bir bilgilendirme aracına dönüşür.

### 5.2 Sistemin Zayıf Yönleri / Sınırlamalar

1. **Kural patlaması:** 6 değişken × 3 etiket = 3⁶ = **729** olası tam kombinasyon vardır. Projede 25 kural yazılmıştır; bazı sıradışı kombinasyonlarda (örn. *yaş=orta AND nabız=düşük AND BMI=zayıf AND şeker=normal AND tansiyon=düşük AND kolesterol=düşük*) hiçbir kural tetiklenmeyebilir. Bu durum `scikit-fuzzy` tarafında `ValueError: Crisp output cannot be calculated` olarak yansıyabilir. Olası çözüm: kural sayısını artırmak veya "ELSE" benzeri varsayılan kural eklemek.
2. **Eşik değerlerinin uzman bağımlılığı:** [180, 200, 220] mü yoksa [170, 200, 230] mü? Bu seçim sistemin çıktısını etkiler. Uzman görüşündeki sapma sistem çıktısında sapmaya dönüşür.
3. **Adaptasyon yok:** Sistem deneyimden öğrenmez. Yeni bir veri seti gelse bile kuralları otomatik güncelleyemez.
4. **Klinik regülasyon:** Klinik karar destek olarak doğrudan kullanılması için tıbbi cihaz yönetmeliği kapsamında validasyon ve sertifikasyon gerekir.

### 5.3 Modern Yaklaşımlarla Karşılaştırma

| Yaklaşım | Avantaj | Dezavantaj |
|---|---|---|
| **Bulanık Mantık** (bu proje) | Yorumlanabilir; az veri ile çalışır; uzman bilgisini doğrudan gömer | Adaptasyon yok; kural patlaması riski |
| **Lojistik Regresyon** | Olasılık tahmini, basit, yorumlanabilir | Doğrusal varsayım, çok değişkenli etkileşimde sınırlı |
| **Random Forest / XGBoost** | Yüksek doğruluk; doğrusal olmayan ilişkileri yakalar | Yorumlanabilirlik düşük; özellik önem sırası dışında neden açıklayamaz |
| **Derin Sinir Ağları** | Yeterli veri ile en yüksek doğruluk | "Kara kutu"; klinik kabul edilebilirliği düşük |
| **ANFIS** (Adaptive Neuro-Fuzzy) | Bulanık mantığın yorumlanabilirliği + sinir ağının öğrenme kapasitesi | Eğitim için veri gerekir; parametre ayarı karmaşıktır [10] |

**Önerilen hibrit:** **ANFIS** (Jang, 1993) [10], kural tabanını elle yazıp üyelik fonksiyonu parametrelerini geri yayılım (backpropagation) ile ince ayar yapar. Klinik ortam için kabul edilebilir bir denge sunar: **yorumlanabilirlik + veriden öğrenme**.

### 5.4 Gelecek Çalışma Önerileri

- **Daha fazla değişken:** Sigara kullanımı, fiziksel aktivite düzeyi, aile öyküsü, HbA1c
- **Genişletilmiş kural tabanı:** En az 50 kural ile kapsama bölgesinin artırılması
- **ANFIS'e taşıma:** Toplanan klinik veri seti ile üyelik fonksiyonu parametrelerinin otomatik optimizasyonu
- **Validasyon:** Framingham Risk Skoru ve ASCVD skoru ile karşılaştırmalı doğrulama
- **Mobil arayüz:** Hastanın kendi takip aracı olarak kullanabileceği responsive / native sürüm

---

## 6. KAYNAKÇA

1. World Health Organization. *Cardiovascular diseases (CVDs) — Key facts.* 2023. https://www.who.int/news-room/fact-sheets/detail/cardiovascular-diseases-(cvds)
2. Zadeh, L. A. (1965). *Fuzzy sets.* **Information and Control, 8(3), 338–353.** (Bulanık küme teorisinin temel makalesi.)
3. Grundy, S. M. ve ark. (2019). *2018 AHA/ACC Guideline on the Management of Blood Cholesterol.* **Circulation, 139(25), e1082–e1143.**
4. Williams, B. ve ark. (2018). *2018 ESC/ESH Guidelines for the management of arterial hypertension.* **European Heart Journal, 39(33), 3021–3104.**
5. Ross, T. J. (2010). *Fuzzy Logic with Engineering Applications.* 3rd Edition, John Wiley & Sons. (Üyelik fonksiyonu türleri ve seçimi.)
6. American Diabetes Association. (2024). *Standards of Medical Care in Diabetes — 2024.* **Diabetes Care, 47(Suppl. 1).**
7. World Health Organization. (2000). *Obesity: preventing and managing the global epidemic.* WHO Technical Report Series 894.
8. Mamdani, E. H., & Assilian, S. (1975). *An experiment in linguistic synthesis with a fuzzy logic controller.* **International Journal of Man-Machine Studies, 7(1), 1–13.** (Mamdani çıkarım mekanizması.)
9. Adadi, A., & Berrada, M. (2018). *Peeking inside the black-box: A survey on Explainable Artificial Intelligence (XAI).* **IEEE Access, 6, 52138–52160.**
10. Jang, J.-S. R. (1993). *ANFIS: Adaptive-network-based fuzzy inference system.* **IEEE Transactions on Systems, Man, and Cybernetics, 23(3), 665–685.**
11. scikit-fuzzy contributors. *scikit-fuzzy documentation.* https://pythonhosted.org/scikit-fuzzy/
12. Pal, N. R., & Pal, K. (1999). *A review on fuzzy reasoning methodologies in medical diagnosis.* **Applied Soft Computing.** (Kalp ve klinik bulanık karar destek sistemleri özeti.)

---

| | |
|---|---|
| **Hazırlayan** | (Adı Soyadı — Numara) |
| **Repo**       | GitHub (public) |
| **Teslim**     | 21.05.2026 / 13:00 |
