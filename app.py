import sys
import os
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

print("[1/4] Kutuphaneler yukleniyor (scipy/skfuzzy ilk yuklemede 5-15 sn surebilir)...", flush=True)

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
from flask import Flask, render_template, request, jsonify
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64

# Tum grafik ciktilarinin PNG olarak kaydedilecegi klasor
IMAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'images')
os.makedirs(IMAGES_DIR, exist_ok=True)

print("[2/4] Bulanik kontrolcu kuruluyor...", flush=True)

app = Flask(__name__)

# =======================================================================
# 1. GIRIS / CIKIS DEGISKENLERI (Antecedent / Consequent)
# =======================================================================
# 6 giris (klinik kalp krizi risk faktorleri) + 1 cikis (risk skoru)

yas         = ctrl.Antecedent(np.arange(18, 91, 1), 'yas')
kolesterol  = ctrl.Antecedent(np.arange(100, 401, 1), 'kolesterol')
tansiyon    = ctrl.Antecedent(np.arange(80, 201, 1), 'tansiyon')
nabiz       = ctrl.Antecedent(np.arange(40, 181, 1), 'nabiz')
kan_sekeri  = ctrl.Antecedent(np.arange(60, 301, 1), 'kan_sekeri')
bmi         = ctrl.Antecedent(np.arange(15, 46, 1), 'bmi')

risk_skoru  = ctrl.Consequent(np.arange(0, 101, 1), 'risk_skoru')

# =======================================================================
# 2. UYELIK FONKSIYONLARI (trimf - ucgen)
# Sinir degerleri klinik kilavuzlardan (AHA / ESC / WHO) uyarlanmistir.
# =======================================================================

yas['genc']   = fuzz.trimf(yas.universe, [18, 18, 40])
yas['orta']   = fuzz.trimf(yas.universe, [35, 55, 70])
yas['yasli']  = fuzz.trimf(yas.universe, [65, 90, 90])

kolesterol['dusuk']  = fuzz.trimf(kolesterol.universe, [100, 100, 180])
kolesterol['normal'] = fuzz.trimf(kolesterol.universe, [160, 200, 240])
kolesterol['yuksek'] = fuzz.trimf(kolesterol.universe, [220, 400, 400])

tansiyon['dusuk']  = fuzz.trimf(tansiyon.universe, [80, 80, 110])
tansiyon['normal'] = fuzz.trimf(tansiyon.universe, [105, 120, 140])
tansiyon['yuksek'] = fuzz.trimf(tansiyon.universe, [135, 200, 200])

nabiz['dusuk']  = fuzz.trimf(nabiz.universe, [40, 40, 60])
nabiz['normal'] = fuzz.trimf(nabiz.universe, [55, 75, 100])
nabiz['yuksek'] = fuzz.trimf(nabiz.universe, [95, 180, 180])

kan_sekeri['normal']  = fuzz.trimf(kan_sekeri.universe, [60, 90, 110])
kan_sekeri['sinirda'] = fuzz.trimf(kan_sekeri.universe, [105, 125, 145])
kan_sekeri['yuksek']  = fuzz.trimf(kan_sekeri.universe, [140, 300, 300])

bmi['zayif']  = fuzz.trimf(bmi.universe, [15, 15, 19])
bmi['normal'] = fuzz.trimf(bmi.universe, [18, 22, 28])
bmi['yuksek'] = fuzz.trimf(bmi.universe, [25, 35, 45])

risk_skoru['cok_dusuk'] = fuzz.trimf(risk_skoru.universe, [0, 0, 25])
risk_skoru['dusuk']     = fuzz.trimf(risk_skoru.universe, [15, 30, 45])
risk_skoru['orta']      = fuzz.trimf(risk_skoru.universe, [35, 50, 65])
risk_skoru['yuksek']    = fuzz.trimf(risk_skoru.universe, [55, 75, 90])
risk_skoru['kritik']    = fuzz.trimf(risk_skoru.universe, [80, 100, 100])

# =======================================================================
# 3. KURAL TABANI - 25 IF/AND/THEN kurali
# (Hocanin min. 15 kural sarti rahatca asiliyor)
# =======================================================================
kurallar = [
    ctrl.Rule(yas['yasli'] & kolesterol['yuksek'] & tansiyon['yuksek'],
              risk_skoru['kritik'], label='Kural 1'),
    ctrl.Rule(yas['yasli'] & kan_sekeri['yuksek'] & bmi['yuksek'],
              risk_skoru['kritik'], label='Kural 2'),
    ctrl.Rule(tansiyon['yuksek'] & kolesterol['yuksek'] & bmi['yuksek'],
              risk_skoru['kritik'], label='Kural 3'),
    ctrl.Rule(yas['orta'] & kolesterol['yuksek'] & tansiyon['yuksek'],
              risk_skoru['yuksek'], label='Kural 4'),
    ctrl.Rule(yas['yasli'] & nabiz['yuksek'] & bmi['yuksek'],
              risk_skoru['yuksek'], label='Kural 5'),
    ctrl.Rule(yas['yasli'] & kolesterol['normal'] & tansiyon['normal'],
              risk_skoru['orta'], label='Kural 6'),
    ctrl.Rule(yas['orta'] & kan_sekeri['sinirda'] & bmi['yuksek'],
              risk_skoru['orta'], label='Kural 7'),
    ctrl.Rule(yas['orta'] & tansiyon['normal'] & kolesterol['normal'],
              risk_skoru['dusuk'], label='Kural 8'),
    ctrl.Rule(yas['genc'] & kolesterol['dusuk'] & tansiyon['normal'],
              risk_skoru['cok_dusuk'], label='Kural 9'),
    ctrl.Rule(yas['genc'] & bmi['normal'] & nabiz['normal'],
              risk_skoru['cok_dusuk'], label='Kural 10'),
    ctrl.Rule(tansiyon['yuksek'] & nabiz['yuksek'] & yas['yasli'],
              risk_skoru['kritik'], label='Kural 11'),
    ctrl.Rule(kan_sekeri['yuksek'] & tansiyon['yuksek'] & yas['yasli'],
              risk_skoru['kritik'], label='Kural 12'),
    ctrl.Rule(kolesterol['yuksek'] & yas['yasli'] & kan_sekeri['sinirda'],
              risk_skoru['yuksek'], label='Kural 13'),
    ctrl.Rule(yas['genc'] & kolesterol['normal'] & bmi['normal'],
              risk_skoru['cok_dusuk'], label='Kural 14'),
    ctrl.Rule(tansiyon['yuksek'] & bmi['yuksek'] & yas['orta'],
              risk_skoru['yuksek'], label='Kural 15'),
    ctrl.Rule(nabiz['yuksek'] & kan_sekeri['yuksek'] & bmi['yuksek'],
              risk_skoru['yuksek'], label='Kural 16'),
    ctrl.Rule(kolesterol['yuksek'] & bmi['normal'] & tansiyon['normal'],
              risk_skoru['orta'], label='Kural 17'),
    ctrl.Rule(yas['orta'] & nabiz['normal'] & tansiyon['normal'],
              risk_skoru['dusuk'], label='Kural 18'),
    ctrl.Rule(yas['yasli'] & kolesterol['yuksek'] & bmi['normal'],
              risk_skoru['yuksek'], label='Kural 19'),
    ctrl.Rule(yas['genc'] & tansiyon['yuksek'] & kolesterol['yuksek'],
              risk_skoru['orta'], label='Kural 20'),
    # Ek orta-risk kurallari (kapsama icin 2-3 antecedent)
    ctrl.Rule(yas['orta'] & kolesterol['yuksek'],
              risk_skoru['orta'], label='Kural 21'),
    ctrl.Rule(yas['orta'] & tansiyon['yuksek'],
              risk_skoru['orta'], label='Kural 22'),
    ctrl.Rule(kan_sekeri['sinirda'] & bmi['yuksek'],
              risk_skoru['orta'], label='Kural 23'),
    ctrl.Rule(yas['orta'] & kan_sekeri['sinirda'] & nabiz['normal'],
              risk_skoru['orta'], label='Kural 24'),
    ctrl.Rule(yas['yasli'] & bmi['normal'] & kolesterol['normal'],
              risk_skoru['orta'], label='Kural 25'),
]

# =======================================================================
# 4. KONTROL SISTEMI (Mamdani + Centroid)
# =======================================================================
risk_ctrl = ctrl.ControlSystem(kurallar)
risk_sim  = ctrl.ControlSystemSimulation(risk_ctrl)

print(f"[3/4] {len(kurallar)} kural yuklendi. Flask baslatiliyor...", flush=True)

# Kategori esikleri (frontend renk gecisleri icin)
RISK_ESIKLERI = [
    {"max": 25, "etiket": "COK DUSUK RISK",   "renk": "#22c55e"},
    {"max": 40, "etiket": "DUSUK RISK",       "renk": "#84cc16"},
    {"max": 60, "etiket": "ORTA RISK",        "renk": "#f59e0b"},
    {"max": 80, "etiket": "YUKSEK RISK",      "renk": "#ef4444"},
    {"max": 101,"etiket": "KRITIK RISK!",     "renk": "#b91c1c"},
]


def plot_to_base64(fig, save_path=None):
    """Figure'u base64 PNG'ye cevirir. save_path verilirse ayni anda diske de yazar."""
    if save_path is not None:
        try:
            # Diske kaydetme (koyu arka plan ile, sunum icin)
            fig.savefig(save_path, format='png', bbox_inches='tight',
                        facecolor='#0f111a', edgecolor='none', dpi=110)
        except Exception as e:
            print(f"  [PNG KAYIT HATASI] {save_path}: {e}", flush=True)
    img = io.BytesIO()
    fig.savefig(img, format='png', bbox_inches='tight', transparent=True)
    img.seek(0)
    plot_url = base64.b64encode(img.getvalue()).decode()
    plt.close(fig)
    return f"data:image/png;base64,{plot_url}"


def render_membership(var, title, save_filename=None):
    """Bir antecedent/consequent icin uyelik fonksiyonu grafigi cizer.
    save_filename verilirse images/<save_filename> dosyasina PNG olarak da kaydeder."""
    plt.close('all')
    var.view()
    fig = plt.gcf()
    fig.set_size_inches(5, 3)
    ax = fig.gca()
    ax.set_title(title, color="white")
    ax.tick_params(colors='white')
    for spine in ax.spines.values():
        spine.set_edgecolor('white')

    for text in ax.texts:
        text.set_color('white')
    legend = ax.get_legend()
    if legend:
        for text in legend.get_texts():
            text.set_color('white')
        legend.get_frame().set_facecolor('#0f111a')
        legend.get_frame().set_edgecolor('white')

    save_path = os.path.join(IMAGES_DIR, save_filename) if save_filename else None
    return plot_to_base64(fig, save_path=save_path)


def render_output(sim, sonuc, save_filename=None):
    """Bulanik cikis (durulastirma) grafigini cizer. Opsiyonel PNG kayit."""
    plt.close('all')
    risk_skoru.view(sim=sim)
    fig = plt.gcf()
    fig.set_size_inches(8, 4)
    ax = fig.gca()
    ax.set_title(f"Kalp Krizi Risk Skoru (Centroid): {round(sonuc, 2)}", color="white")
    ax.tick_params(colors='white')
    for spine in ax.spines.values():
        spine.set_edgecolor('white')
    for text in ax.texts:
        text.set_color('white')
    legend = ax.get_legend()
    if legend:
        for text in legend.get_texts():
            text.set_color('white')
        legend.get_frame().set_facecolor('#0f111a')
        legend.get_frame().set_edgecolor('white')

    save_path = os.path.join(IMAGES_DIR, save_filename) if save_filename else None
    return plot_to_base64(fig, save_path=save_path)


# Etiket -> dosya adi eslemesi
MEMBERSHIP_FILES = {
    'yas':        ('Yas (yil) - Uyelik Fonksiyonu',                  'uyelik_yas.png'),
    'kolesterol': ('Kolesterol (mg/dL) - Uyelik Fonksiyonu',         'uyelik_kolesterol.png'),
    'tansiyon':   ('Sistolik Tansiyon (mmHg) - Uyelik Fonksiyonu',   'uyelik_tansiyon.png'),
    'nabiz':      ('Nabiz (bpm) - Uyelik Fonksiyonu',                'uyelik_nabiz.png'),
    'kan_sekeri': ('Kan Sekeri (mg/dL) - Uyelik Fonksiyonu',         'uyelik_kan_sekeri.png'),
    'bmi':        ('BMI (kg/m^2) - Uyelik Fonksiyonu',               'uyelik_bmi.png'),
    'risk_skoru': ('Kalp Krizi Risk Skoru - Cikis Fonksiyonu',       'uyelik_risk_skoru.png'),
}

VAR_OBJECTS = {
    'yas': yas, 'kolesterol': kolesterol, 'tansiyon': tansiyon,
    'nabiz': nabiz, 'kan_sekeri': kan_sekeri, 'bmi': bmi, 'risk_skoru': risk_skoru,
}

# Test senaryolari (raporda da kullaniliyor, baslangicta PNG'leri uretilir)
TEST_SCENARIOS = {
    'saglikli_genc': {'yas':25, 'kolesterol':150, 'tansiyon':110, 'nabiz':70,  'kan_sekeri':90,  'bmi':22},
    'orta_riskli':   {'yas':55, 'kolesterol':240, 'tansiyon':140, 'nabiz':85,  'kan_sekeri':130, 'bmi':28},
    'yuksek_riskli': {'yas':65, 'kolesterol':280, 'tansiyon':150, 'nabiz':95,  'kan_sekeri':140, 'bmi':30},
    'kritik_hasta':  {'yas':80, 'kolesterol':350, 'tansiyon':180, 'nabiz':110, 'kan_sekeri':220, 'bmi':35},
}


def precompute_pngs():
    """Sunucu acilirken 7 uyelik fonksiyonu + 4 senaryo cikis grafigini diske yazar."""
    print(f"  -> Uyelik fonksiyonu PNG'leri olusturuluyor (images/)...", flush=True)
    for key, (title, fname) in MEMBERSHIP_FILES.items():
        render_membership(VAR_OBJECTS[key], title, save_filename=fname)

    print(f"  -> 4 test senaryosu cikis PNG'leri olusturuluyor...", flush=True)
    for scen_key, vals in TEST_SCENARIOS.items():
        for k, v in vals.items():
            risk_sim.input[k] = v
        risk_sim.compute()
        sonuc = float(risk_sim.output['risk_skoru'])
        render_output(risk_sim, sonuc, save_filename=f'senaryo_{scen_key}.png')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/get_membership_graphs', methods=['GET'])
def get_membership_graphs():
    # Disk PNG'leri zaten precompute_pngs() ile baslangicta olusturuldu;
    # burada base64 string'lerini frontend'e dondururuz.
    graphs = {}
    for key, (title, fname) in MEMBERSHIP_FILES.items():
        graphs[key] = render_membership(VAR_OBJECTS[key], title, save_filename=fname)
    return jsonify(graphs)


@app.route('/get_all_rules', methods=['GET'])
def get_all_rules():
    tum_kurallar = []
    for r in risk_sim.ctrl.rules:
        kural_metni = str(r).split('\n')[0].replace('IF ', '').replace(' THEN', ' =>')
        tum_kurallar.append(kural_metni)
    return jsonify(tum_kurallar)


@app.route('/calculate', methods=['POST'])
def calculate():
    data = request.json

    try:
        risk_sim.input['yas']        = float(data['yas'])
        risk_sim.input['kolesterol'] = float(data['kolesterol'])
        risk_sim.input['tansiyon']   = float(data['tansiyon'])
        risk_sim.input['nabiz']      = float(data['nabiz'])
        risk_sim.input['kan_sekeri'] = float(data['kan_sekeri'])
        risk_sim.input['bmi']        = float(data['bmi'])

        # Durulastirma centroid (agirlik merkezi) ile otomatik
        risk_sim.compute()

        sonuc = float(risk_sim.output['risk_skoru'])

        # Aktif kurallari bul
        aktif_kurallar = []
        for r in risk_sim.ctrl.rules:
            firing_strength = r.aggregate_firing[risk_sim]
            if firing_strength > 0:
                aktif_kurallar.append({
                    'kural': str(r).split('\n')[0].replace('IF ', '').replace(' THEN', ' =>'),
                    'aktivasyon': round(float(firing_strength), 3),
                })
        aktif_kurallar = sorted(aktif_kurallar, key=lambda x: x['aktivasyon'], reverse=True)

        # Kategori
        kategori = next(e for e in RISK_ESIKLERI if sonuc < e["max"])

        # Cikti grafigi (her hesaplamada cikis_son.png olarak diske kaydedilir)
        graph_url = render_output(risk_sim, sonuc, save_filename='cikis_son.png')

        return jsonify({
            'success': True,
            'score': round(sonuc, 2),
            'category': kategori["etiket"],
            'color': kategori["renk"],
            'graph': graph_url,
            'active_rules': aktif_kurallar,
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})


if __name__ == '__main__':
    # Tum grafikler bir kez baslangicta diske kaydedilir
    precompute_pngs()
    print(f"  -> Toplam {len(os.listdir(IMAGES_DIR))} PNG dosyasi 'images/' klasorunde.", flush=True)

    print("[4/4] HAZIR -> http://localhost:5001  (kapatmak icin CTRL+C)\n", flush=True)
    # debug=True + reloader skfuzzy/scipy'yi 2 kez yukleyip basta yavaslamaya yol acar.
    # use_reloader=False ile bu engellenir.
    app.run(debug=False, host="127.0.0.1", port=5001, use_reloader=False, threaded=True)
