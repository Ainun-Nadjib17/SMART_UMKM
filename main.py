import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(10)
hari_ini = datetime.now().date()

skenario_list = {
    "1_skenario_normal_kedai_kopi.xlsx": [
        ("P0001", "Kopi Susu Gula Aren", "Minuman", 18000, 40, 60),
        ("P0002", "Matcha Latte Botol", "Minuman", 22000, 20, 120),
        ("P0003", "Croissant Coklat", "Roti & Kue", 25000, 15, 25),
        ("P0004", "Americano 250ml", "Minuman", 15000, 30, 200),
    ],
    "2_skenario_lonjakan_ramadhan.xlsx": [
        ("P0001", "Sirup Cocopandan 460ml", "Minuman", 24000, 85, 90),
        ("P0002", "Kurma Tunisia 500g", "Makanan", 55000, 60, 70),
        ("P0003", "Biskuit Kaleng Lebaran", "Makanan Ringan", 48000, 45, 50),
        ("P0004", "Nata De Coco 1kg", "Minuman", 16000, 70, 110),
    ],
    "3_skenario_stok_menumpuk.xlsx": [
        ("P0001", "Kaos Polos Cotton Combed", "Fashion", 65000, 4, 350),
        ("P0002", "Totebag Kanvas Sablon", "Aksesoris", 35000, 3, 280),
        ("P0003", "Topi Baseball Bordir", "Aksesoris", 45000, 2, 190),
        ("P0004", "Kaos Kaki Motif", "Fashion", 15000, 12, 95),
    ]
}

for nama_file, daftar_produk in skenario_list.items():
    rows = []
    for pid, nama, kat, harga, rata_laku, stok_akhir in daftar_produk:
        stok_jalan = stok_akhir + (rata_laku * 14)
        for i in range(14, 0, -1):
            tgl = hari_ini - timedelta(days=i)
            terjual = max(1, int(np.random.normal(rata_laku, max(1, rata_laku * 0.2))))
            stok_hari = stok_akhir if i == 1 else max(terjual + 5, stok_jalan)
            stok_jalan = max(stok_akhir, stok_hari - terjual)
            rows.append({
                "Date": tgl.strftime("%Y-%m-%d"),
                "Product ID": pid,
                "Nama_Produk": nama,
                "Kategori_UMKM": kat,
                "Harga_IDR": harga,
                "Inventory Level": stok_hari,
                "Units Sold": terjual
            })
    pd.DataFrame(rows).to_excel(nama_file, index=False)
    print(f"File siap uji: {nama_file}")