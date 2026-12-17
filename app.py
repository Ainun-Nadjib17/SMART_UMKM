from flask import Flask, render_template, jsonify, request, Response
import pandas as pd
import numpy as np
import joblib
import io
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from google import genai

# Load variabel dari file .env
load_dotenv()

app = Flask(__name__)

# Konfigurasi Gemini AI Business Advisor dari .env
gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 1. Load Model AI (22 Fitur)
artifact = joblib.load("smartumkm_forecaster(2).pkl")
model = artifact["model"]
features = artifact["features"]
cat_cols = artifact["cat_cols"]

# 2. Load Data Historis UMKM
df_seed = pd.read_csv("seed_data_umkm.csv")
df_seed['Date'] = pd.to_datetime(df_seed['Date'])

# State in-memory untuk simulasi stok terkini & log keputusan manusia (Human-in-the-Loop)
produk_state = {}
decision_logs = []

def init_state():
    global produk_state
    produk_state = {}
    for pid, group in df_seed.groupby('Product ID'):
        last_row = group.sort_values('Date').iloc[-1]
        produk_state[pid] = {
            "product_id": pid,
            "nama_produk": last_row['Nama_Produk'],
            "kategori": last_row['Kategori_UMKM'],
            "harga_idr": int(last_row['Harga_IDR']),
            "stok_saat_ini": int(last_row['Inventory Level']),
            "lead_time_hari": 2,
            "status_keputusan": "MENUNGGU KEPUTUSAN",
            "jumlah_disetujui": None
        }

init_state()

def hitung_prediksi_dan_rekomendasi(pid):
    group = df_seed[df_seed['Product ID'] == pid].sort_values('Date').copy()
    state = produk_state[pid]
    
    # Ambil 14 hari historis terakhir untuk grafik masa lalu
    hist_14 = group.tail(14)
    hist_dates = hist_14['Date'].dt.strftime('%d %b').tolist()
    hist_sales = hist_14['Units Sold'].astype(int).tolist()
    
    # Simulasi Prediksi 7 Hari ke Depan menggunakan Model 22 Fitur
    last_row = group.iloc[-1].copy()
    recent_sales = group['Units Sold'].tolist()
    sim_stok = state['stok_saat_ini']
    
    pred_dates = []
    pred_sales = []
    current_date = last_row['Date']
    
    for day_idx in range(1, 8):
        next_date = current_date + timedelta(days=day_idx)
        pred_dates.append(next_date.strftime('%d %b'))
        
        lag_1 = recent_sales[-1]
        lag_7 = recent_sales[-7] if len(recent_sales) >= 7 else np.mean(recent_sales)
        roll_7 = np.mean(recent_sales[-7:])
        
        price = float(last_row['Price'])
        comp_price = float(last_row['Competitor Pricing'])
        discount = float(last_row['Discount'])
        
        row_dict = {
            'Store_ID': last_row['Store ID'],
            'Product_ID': pid,
            'Category': last_row['Category'],
            'Region': last_row['Region'],
            'Inventory_Level': max(0, sim_stok),
            'Units_Ordered': float(last_row['Units Ordered']),
            'Price': price,
            'Discount': discount,
            'Weather_Condition': last_row['Weather Condition'],
            'Holiday_Promotion': int(next_date.dayofweek >= 5),
            'Competitor_Pricing': comp_price,
            'Seasonality': last_row['Seasonality'],
            'DayOfWeek': next_date.dayofweek,
            'Month': next_date.month,
            'Day': next_date.day,
            'IsWeekend': int(next_date.dayofweek >= 5),
            'Lag_1_Sold': lag_1,
            'Lag_7_Sold': lag_7,
            'Rolling_7_Mean': roll_7,
            'Price_Diff_Comp': price - comp_price,
            'Effective_Price': price * (1 - discount / 100.0),
            'Stock_to_Rolling_Ratio': max(0, sim_stok) / (roll_7 + 1)
        }
        
        X_input = pd.DataFrame([row_dict])[features]
        for col in cat_cols:
            if col in X_input.columns:
                X_input[col] = X_input[col].astype('category')
                
        pred_unit = max(1, int(round(float(model.predict(X_input)[0]))))
        pred_sales.append(pred_unit)
        recent_sales.append(pred_unit)
        sim_stok = max(0, sim_stok - pred_unit)

    # Logika Rekomendasi Stok Bisnis UMKM
    total_prediksi_7_hari = sum(pred_sales)
    rata_harian = total_prediksi_7_hari / 7.0
    safety_stock = int(np.ceil(rata_harian * state['lead_time_hari'] * 1.2))
    kebutuhan_total = total_prediksi_7_hari + safety_stock
    saran_order = max(0, int(kebutuhan_total - state['stok_saat_ini']))
    hari_habis = int(state['stok_saat_ini'] / rata_harian) if rata_harian > 0 else 99
    
    if saran_order > 0 and hari_habis <= 3:
        status_stok = "KRITIS"
    elif saran_order > 0:
        status_stok = "PERLU RESTOCK"
    else:
        status_stok = "AMAN"

    # Alasan Explainable AI
    alasan_ai = []
    if hari_habis <= 3:
        alasan_ai.append(f"Stok diprediksi habis dalam {hari_habis} hari")
    if pred_sales[-1] > hist_sales[-1]:
        alasan_ai.append("Tren permintaan akhir pekan meningkat")
    if last_row['Price'] <= last_row['Competitor Pricing']:
        alasan_ai.append("Harga lebih kompetitif dari pesaing")
    if not alasan_ai:
        alasan_ai.append("Stok mencukupi untuk menutup proyeksi 7 hari + safety stock")

    return {
        "product_id": pid,
        "nama_produk": state['nama_produk'],
        "kategori": state['kategori'],
        "harga_idr": state['harga_idr'],
        "stok_saat_ini": state['stok_saat_ini'],
        "prediksi_7_hari": total_prediksi_7_hari,
        "potensi_omzet_7_hari": total_prediksi_7_hari * state['harga_idr'],
        "safety_stock": safety_stock,
        "rekomendasi_order": saran_order,
        "estimasi_modal_restock": saran_order * int(state['harga_idr'] * 0.7), # Asumsi HPP 70%
        "hari_habis": hari_habis,
        "status_stok": status_stok,
        "alasan_ai": ", ".join(alasan_ai),
        "status_keputusan": state['status_keputusan'],
        "jumlah_disetujui": state['jumlah_disetujui'],
        "chart": {
            "hist_dates": hist_dates,
            "hist_sales": hist_sales,
            "pred_dates": pred_dates,
            "pred_sales": pred_sales
        }
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/dashboard", methods=["GET"])
def get_dashboard():
    hasil_semua = [hitung_prediksi_dan_rekomendasi(pid) for pid in sorted(produk_state.keys())]
    
    total_potensi_omzet = sum(item['potensi_omzet_7_hari'] for item in hasil_semua)
    produk_kritis = sum(1 for item in hasil_semua if item['status_stok'] == "KRITIS")
    total_rekomendasi_unit = sum(item['rekomendasi_order'] for item in hasil_semua)
    
    return jsonify({
        "summary": {
            "total_potensi_omzet": total_potensi_omzet,
            "produk_kritis": produk_kritis,
            "total_rekomendasi_unit": total_rekomendasi_unit,
            "akurasi_model": "80.35%"
        },
        "products": hasil_semua,
        "logs": decision_logs[::-1] # Terbaru di atas
    })

@app.route("/api/keputusan", methods=["POST"])
def simpan_keputusan():
    data = request.json
    pid = data.get("product_id")
    aksi = data.get("aksi") # 'SETUJUI', 'UBAH', 'ABAIKAN'
    jumlah_final = int(data.get("jumlah_final", 0))
    catatan = data.get("catatan", "-")
    
    if pid not in produk_state:
        return jsonify({"error": "Produk tidak ditemukan"}), 404
        
    state = produk_state[pid]
    
    if aksi in ["SETUJUI", "UBAH"]:
        state["stok_saat_ini"] += jumlah_final
        state["status_keputusan"] = f"DISETUJUI ({jumlah_final} unit)"
        state["jumlah_disetujui"] = jumlah_final
    else:
        state["status_keputusan"] = "DIABAIKAN MANUSIA"
        state["jumlah_disetujui"] = 0

    decision_logs.append({
        "waktu": datetime.now().strftime("%H:%M:%S"),
        "produk": state["nama_produk"],
        "aksi": aksi,
        "jumlah": jumlah_final if aksi != "ABAIKAN" else 0,
        "catatan": catatan
    })
    
    return jsonify({"message": "Keputusan bisnis berhasil dicatat!", "state": state})

@app.route("/api/upload-csv", methods=["POST"])
def upload_csv():
    global df_seed
    if 'file' not in request.files:
        return jsonify({"error": "File tidak ditemukan"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Belum ada file yang dipilih"}), 400

    try:
        filename_lower = file.filename.lower()
        if filename_lower.endswith(('.xlsx', '.xls')):
            new_df = pd.read_excel(file)
        elif filename_lower.endswith('.csv'):
            new_df = pd.read_csv(file)
        else:
            return jsonify({"error": "Format file tidak didukung. Gunakan .csv, .xlsx, atau .xls"}), 400

        required_cols = ['Date', 'Product ID', 'Nama_Produk', 'Kategori_UMKM', 'Harga_IDR', 'Inventory Level', 'Units Sold']
        missing = [c for c in required_cols if c not in new_df.columns]
        if missing:
            return jsonify({"error": f"Kolom file kurang: {', '.join(missing)}"}), 400

        new_df['Date'] = pd.to_datetime(new_df['Date'])
        
        defaults = {
            'Store ID': 'S001', 'Category': 'Groceries', 'Region': 'North',
            'Units Ordered': 50, 'Price': 50.0, 'Discount': 0,
            'Weather Condition': 'Sunny', 'Competitor Pricing': 50.0, 'Seasonality': 'Summer'
        }
        for col, val in defaults.items():
            if col not in new_df.columns:
                new_df[col] = val

        df_seed = new_df
        init_state()
        decision_logs.append({
            "waktu": datetime.now().strftime("%H:%M:%S"),
            "produk": "SISTEM DATA",
            "aksi": "UPLOAD DATA",
            "jumlah": len(df_seed),
            "catatan": f"Memuat {len(df_seed)} baris data penjualan dari {file.filename}"
        })
        return jsonify({"message": f"Berhasil memuat {len(df_seed)} baris data penjualan dari {file.filename}!"})
    except Exception as e:
        return jsonify({"error": f"Gagal memproses file: {str(e)}"}), 500

@app.route("/api/download-template", methods=["GET"])
def download_template():
    cols = ['Date', 'Product ID', 'Nama_Produk', 'Kategori_UMKM', 'Harga_IDR', 'Inventory Level', 'Units Sold']
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_seed[cols].to_excel(writer, index=False, sheet_name='Penjualan_UMKM')
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-disposition": "attachment; filename=template_penjualan_umkm.xlsx"}
    )

# ==========================================================
# AI BUSINESS ADVISOR (GEMINI INTEGRATION)
# ==========================================================
@app.route("/api/advisor", methods=["POST"])
def ai_business_advisor():
    if not os.getenv("GEMINI_API_KEY"):
        return jsonify({"error": "GEMINI_API_KEY belum diatur di file .env"}), 500

    data = request.json or {}
    pertanyaan_user = data.get("pertanyaan", "").strip()
    
    hasil_semua = [hitung_prediksi_dan_rekomendasi(pid) for pid in sorted(produk_state.keys())]
    
    ringkasan_data = []
    for item in hasil_semua:
        ringkasan_data.append(
            f"- {item['nama_produk']} ({item['kategori']}): Harga Rp{item['harga_idr']:,}, "
            f"Stok Gudang={item['stok_saat_ini']} unit, Prediksi Terjual 7 Hari={item['prediksi_7_hari']} unit "
            f"(Potensi Omzet Rp{item['potensi_omzet_7_hari']:,}), Status={item['status_stok']} (habis dalam {item['hari_habis']} hari), "
            f"Rekomendasi Restock={item['rekomendasi_order']} unit (Est. Modal Rp{item['estimasi_modal_restock']:,}), "
            f"Status Keputusan Pemilik={item['status_keputusan']}."
        )
    konteks_toko = "\n".join(ringkasan_data)

    if pertanyaan_user:
        prompt = f"""Kamu adalah SmartUMKM AI Business Advisor, konsultan bisnis ritel & UMKM Indonesia yang cerdas, taktis, dan langsung ke inti masalah.
Berikut adalah data real-time toko hasil analisis prediksi model Machine Learning (LightGBM) untuk 7 hari ke depan:

{konteks_toko}

Pertanyaan Pemilik UMKM: "{pertanyaan_user}"

Berikan jawaban strategis, hitung-hitungan angka yang akurat berdasarkan data di atas, dan saran tindakan konkret dalam bahasa Indonesia yang ramah namun profesional (maksimal 3 paragraf singkat atau poin-poin padat)."""
    else:
        prompt = f"""Kamu adalah SmartUMKM AI Business Advisor, konsultan bisnis UMKM Indonesia.
Berikut adalah data real-time toko hasil prediksi model Machine Learning (LightGBM) untuk 7 hari ke depan:

{konteks_toko}

Buatlah **Briefing Strategi Bisnis Harian** singkat untuk pemilik UMKM ini dalam bahasa Indonesia:
1. **Prioritas Utama Hari Ini:** Produk mana yang paling mendesak di-restock dan berapa estimasi modal yang harus disiapkan.
2. **Peluang Cuan & Efisiensi:** Produk mana yang berpotensi menyumbang omzet terbesar minggu ini dan produk mana yang stoknya masih aman (tidak perlu belanja dulu agar arus kas terjaga).
3. **Saran Promo/Taktik Penjualan:** Satu ide aksi cepat untuk memaksimalkan penjualan minggu ini.
Gunakan format poin-poin yang rapi, tegas, dan langsung menyebut angka dari data toko."""

    try:
        response = gemini_client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
        )
        return jsonify({"jawaban": response.text})
    except Exception as e:
        return jsonify({"error": f"Gagal menghubungi AI Advisor: {str(e)}"}), 500

# ==========================================================
# MODUL OPERASIONAL (Blueprint v2.0)
# ==========================================================
app.secret_key = os.getenv("SECRET_KEY") or "smartumkm-operasional-secret"

from operasional import operasional_bp
app.register_blueprint(operasional_bp)

if __name__ == "__main__":
    app.run(debug=True, port=5000)