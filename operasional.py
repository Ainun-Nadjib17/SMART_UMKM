import json
from datetime import date, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import get_supabase

operasional_bp = Blueprint("operasional", __name__)


# ----------------------------------------------------------
# Helper & Filter
# ----------------------------------------------------------
@operasional_bp.app_template_filter("rupiah")
def rupiah(value):
    try:
        angka = int(round(float(value or 0)))
    except (TypeError, ValueError):
        angka = 0
    return "Rp " + f"{angka:,}".replace(",", ".")


def _to_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _to_int(value, default=0):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


@operasional_bp.app_template_filter("qty")
def qty_filter(value):
    try:
        angka = float(value or 0)
    except (TypeError, ValueError):
        return 0
    return int(angka) if angka == int(angka) else angka


def _status_piutang(sisa, jatuh_tempo):
    if sisa <= 0:
        return "Lunas"
    if jatuh_tempo and str(jatuh_tempo) < date.today().isoformat():
        return "Jatuh Tempo"
    return "Belum Lunas"


def _status_stok(stok):
    if stok <= 0:
        return "Habis"
    if stok <= 5:
        return "Menipis"
    return "Tersedia"


def _db_atau_flash():
    db = get_supabase()
    if db is None:
        flash("SUPABASE_URL / SUPABASE_KEY belum diatur di file .env.", "error")
    return db


# ----------------------------------------------------------
# Dashboard
# ----------------------------------------------------------
@operasional_bp.route("/dashboard")
def dashboard():
    kpi = {
        "penjualan_hari_ini": 0.0,
        "penjualan_bulan_ini": 0.0,
        "total_utang": 0.0,
        "stok_menipis": 0,
    }
    db = _db_atau_flash()
    if db is not None:
        try:
            hari_ini = date.today().isoformat()
            bulan_ini = hari_ini[:7]

            penjualan = db.table("penjualan").select("tanggal,total").execute().data or []
            for row in penjualan:
                tanggal = str(row.get("tanggal") or "")
                total = _to_float(row.get("total"))
                if tanggal == hari_ini:
                    kpi["penjualan_hari_ini"] += total
                if tanggal[:7] == bulan_ini:
                    kpi["penjualan_bulan_ini"] += total

            piutang = (
                db.table("piutang")
                .select("sisa,status")
                .neq("status", "Lunas")
                .execute()
                .data
                or []
            )
            kpi["total_utang"] = sum(_to_float(p.get("sisa")) for p in piutang)

            produk = (
                db.table("produk").select("stok").eq("dihapus", False).execute().data or []
            )
            kpi["stok_menipis"] = sum(1 for p in produk if _to_int(p.get("stok")) <= 5)
        except Exception as e:
            flash(f"Gagal memuat data dashboard: {e}", "error")

    return render_template("dashboard.html", kpi=kpi)


# ----------------------------------------------------------
# Penjualan
# ----------------------------------------------------------
@operasional_bp.route("/penjualan", methods=["GET", "POST"])
def penjualan():
    db = _db_atau_flash()

    if request.method == "POST":
        if db is None:
            return redirect(url_for("operasional.penjualan"))
        try:
            tanggal = request.form.get("tanggal") or date.today().isoformat()
            pembayaran = request.form.get("pembayaran") or "Tunai"
            catatan = request.form.get("catatan") or None

            produk_ids = request.form.getlist("produk_id")
            qtys = request.form.getlist("qty")

            semua_produk = {
                str(p["id"]): p
                for p in (
                    db.table("produk").select("*").eq("dihapus", False).execute().data or []
                )
            }

            items = []
            total = 0.0
            for pid, qty_raw in zip(produk_ids, qtys):
                qty = _to_int(qty_raw)
                produk = semua_produk.get(str(pid))
                if produk is None or qty <= 0:
                    continue
                harga_satuan = _to_float(produk.get("harga_jual"))
                subtotal = harga_satuan * qty
                total += subtotal
                items.append({
                    "produk_id": produk["id"],
                    "qty": qty,
                    "harga_satuan": harga_satuan,
                    "subtotal": subtotal,
                    "stok_lama": _to_int(produk.get("stok")),
                })

            if not items:
                flash("Pilih minimal satu produk dengan jumlah lebih dari 0.", "error")
                return redirect(url_for("operasional.penjualan"))

            tempo = pembayaran == "Tempo/Kasbon"
            status = "Belum Lunas" if tempo else "Lunas"

            penjualan_baru = (
                db.table("penjualan")
                .insert({
                    "tanggal": tanggal,
                    "total": total,
                    "pembayaran": pembayaran,
                    "status": status,
                    "catatan": catatan,
                })
                .execute()
                .data[0]
            )
            penjualan_id = penjualan_baru["id"]

            db.table("penjualan_detail").insert([
                {
                    "penjualan_id": penjualan_id,
                    "produk_id": item["produk_id"],
                    "qty": item["qty"],
                    "harga_satuan": item["harga_satuan"],
                    "subtotal": item["subtotal"],
                }
                for item in items
            ]).execute()

            # Kurangi stok produk
            for item in items:
                stok_baru = max(0, item["stok_lama"] - item["qty"])
                db.table("produk").update({"stok": stok_baru}).eq(
                    "id", item["produk_id"]
                ).execute()

            # Buat piutang otomatis untuk Tempo/Kasbon
            if tempo:
                pelanggan = (request.form.get("pelanggan") or "").strip() or "Pelanggan"
                jatuh_tempo = request.form.get("jatuh_tempo") or (
                    date.today() + timedelta(days=7)
                ).isoformat()
                db.table("piutang").insert({
                    "pelanggan": pelanggan,
                    "tanggal": tanggal,
                    "jatuh_tempo": jatuh_tempo,
                    "awal": total,
                    "dibayar": 0,
                    "sisa": total,
                    "status": _status_piutang(total, jatuh_tempo),
                }).execute()

            flash("Transaksi penjualan berhasil disimpan.", "success")
        except Exception as e:
            flash(f"Gagal menyimpan penjualan: {e}", "error")
        return redirect(url_for("operasional.penjualan"))

    # GET
    daftar = []
    produk_list = []
    edit = None
    edit_id = request.args.get("edit")
    if db is not None:
        try:
            daftar = (
                db.table("penjualan")
                .select("*")
                .order("tanggal", desc=True)
                .order("id", desc=True)
                .execute()
                .data
                or []
            )
            produk_list = (
                db.table("produk")
                .select("*")
                .eq("dihapus", False)
                .order("nama")
                .execute()
                .data
                or []
            )
            if edit_id:
                edit = next((p for p in daftar if str(p["id"]) == str(edit_id)), None)
        except Exception as e:
            flash(f"Gagal memuat data penjualan: {e}", "error")

    return render_template(
        "penjualan.html",
        penjualan=daftar,
        produk_list=produk_list,
        edit=edit,
        today=date.today().isoformat(),
    )


@operasional_bp.route("/penjualan/<int:penjualan_id>/edit", methods=["POST"])
def penjualan_edit(penjualan_id):
    db = _db_atau_flash()
    if db is not None:
        try:
            data = {
                "tanggal": request.form.get("tanggal") or date.today().isoformat(),
                "pembayaran": request.form.get("pembayaran") or "Tunai",
                "status": request.form.get("status") or "Lunas",
                "catatan": request.form.get("catatan") or None,
            }
            db.table("penjualan").update(data).eq("id", penjualan_id).execute()
            flash("Penjualan berhasil diperbarui.", "success")
        except Exception as e:
            flash(f"Gagal memperbarui penjualan: {e}", "error")
    return redirect(url_for("operasional.penjualan"))


@operasional_bp.route("/penjualan/<int:penjualan_id>/hapus", methods=["POST"])
def penjualan_hapus(penjualan_id):
    db = _db_atau_flash()
    if db is not None:
        try:
            db.table("penjualan_detail").delete().eq(
                "penjualan_id", penjualan_id
            ).execute()
            db.table("penjualan").delete().eq("id", penjualan_id).execute()
            flash("Penjualan berhasil dihapus.", "success")
        except Exception as e:
            flash(f"Gagal menghapus penjualan: {e}", "error")
    return redirect(url_for("operasional.penjualan"))


# ----------------------------------------------------------
# Riwayat Penjualan Per-Item (Format Excel)
# ----------------------------------------------------------
@operasional_bp.route("/riwayat")
def riwayat():
    daftar = []
    db = _db_atau_flash()
    if db is not None:
        try:
            transaksi = (
                db.table("penjualan")
                .select("*")
                .order("tanggal", desc=True)
                .order("id", desc=True)
                .execute()
                .data
                or []
            )
            detail = db.table("penjualan_detail").select("*").execute().data or []
            produk = db.table("produk").select("*").execute().data or []
            peta_produk = {str(p["id"]): p for p in produk}
            urutan = {str(p["id"]): i for i, p in enumerate(transaksi)}
            peta_transaksi = {str(p["id"]): p for p in transaksi}

            # JOIN penjualan + penjualan_detail + produk di sisi Python
            for d in detail:
                trx = peta_transaksi.get(str(d.get("penjualan_id")))
                pr = peta_produk.get(str(d.get("produk_id")))
                if trx is None or pr is None:
                    continue
                daftar.append({
                    "tanggal": trx.get("tanggal"),
                    "produk_id": pr["id"],
                    "nama_produk": pr.get("nama"),
                    "kategori_umkm": pr.get("kategori") or pr.get("Kategori_UMKM") or "-",
                    "harga_idr": _to_float(pr.get("harga_jual")),
                    "inventory": _to_int(pr.get("stok")),
                    "units_sold": _to_int(d.get("qty")),
                    "_urut": urutan.get(str(trx["id"]), 0),
                    "_detail_id": _to_int(d.get("id")),
                })

            daftar.sort(key=lambda r: (r["_urut"], -r["_detail_id"]))
            for r in daftar:
                r.pop("_urut", None)
                r.pop("_detail_id", None)
        except Exception as e:
            flash(f"Gagal memuat riwayat penjualan: {e}", "error")

    return render_template("riwayat.html", riwayat=daftar)


# ----------------------------------------------------------
# Produk & Stok
# ----------------------------------------------------------
def _simpan_kategori(db, nama):
    """Pastikan nama kategori tersimpan di tabel kategori (abaikan jika gagal)."""
    if not nama:
        return
    try:
        ada = db.table("kategori").select("id").eq("nama", nama).execute().data or []
        if not ada:
            db.table("kategori").insert({"nama": nama}).execute()
    except Exception:
        pass


@operasional_bp.route("/produk", methods=["GET", "POST"])
def produk():
    db = _db_atau_flash()

    if request.method == "POST":
        if db is None:
            return redirect(url_for("operasional.produk"))
        try:
            nama = (request.form.get("nama") or "").strip()
            if not nama:
                flash("Nama produk wajib diisi.", "error")
                return redirect(url_for("operasional.produk"))
            kategori = (request.form.get("kategori") or "").strip() or None
            db.table("produk").insert({
                "nama": nama,
                "kategori": kategori,
                "stok": max(0, _to_int(request.form.get("stok"))),
                "harga_beli": _to_float(request.form.get("harga_beli")),
                "harga_jual": _to_float(request.form.get("harga_jual")),
            }).execute()
            _simpan_kategori(db, kategori)
            flash("Produk berhasil ditambahkan.", "success")
        except Exception as e:
            flash(f"Gagal menambah produk: {e}", "error")
        return redirect(url_for("operasional.produk"))

    daftar = []
    kategori_list = []
    edit = None
    edit_id = request.args.get("edit")
    if db is not None:
        try:
            daftar = (
                db.table("produk")
                .select("*")
                .eq("dihapus", False)
                .order("nama")
                .execute()
                .data
                or []
            )
            for p in daftar:
                p["status"] = _status_stok(_to_int(p.get("stok")))
                p.setdefault("kategori", None)
            if edit_id:
                edit = next((p for p in daftar if str(p["id"]) == str(edit_id)), None)
        except Exception as e:
            flash(f"Gagal memuat produk: {e}", "error")
        try:
            kategori_list = [
                k["nama"]
                for k in (db.table("kategori").select("nama").order("nama").execute().data or [])
            ]
        except Exception:
            kategori_list = []

    return render_template(
        "produk.html", produk=daftar, edit=edit, kategori_list=kategori_list
    )


@operasional_bp.route("/produk/<int:produk_id>/edit", methods=["POST"])
def produk_edit(produk_id):
    db = _db_atau_flash()
    if db is not None:
        try:
            nama = (request.form.get("nama") or "").strip()
            if not nama:
                flash("Nama produk wajib diisi.", "error")
                return redirect(url_for("operasional.produk"))
            kategori = (request.form.get("kategori") or "").strip() or None
            db.table("produk").update({
                "nama": nama,
                "kategori": kategori,
                "stok": max(0, _to_int(request.form.get("stok"))),
                "harga_beli": _to_float(request.form.get("harga_beli")),
                "harga_jual": _to_float(request.form.get("harga_jual")),
            }).eq("id", produk_id).execute()
            _simpan_kategori(db, kategori)
            flash("Produk berhasil diperbarui.", "success")
        except Exception as e:
            flash(f"Gagal memperbarui produk: {e}", "error")
    return redirect(url_for("operasional.produk"))


@operasional_bp.route("/produk/<int:produk_id>/hapus", methods=["POST"])
def produk_hapus(produk_id):
    db = _db_atau_flash()
    if db is not None:
        try:
            # Soft delete: produk hanya ditandai terhapus, riwayat tetap aman
            db.table("produk").update({"dihapus": True}).eq("id", produk_id).execute()
            flash("Produk berhasil dihapus.", "success")
        except Exception as e:
            flash(f"Gagal menghapus produk: {e}", "error")
    return redirect(url_for("operasional.produk"))


# ----------------------------------------------------------
# Piutang
# ----------------------------------------------------------
@operasional_bp.route("/piutang", methods=["GET", "POST"])
def piutang():
    db = _db_atau_flash()

    if request.method == "POST":
        if db is None:
            return redirect(url_for("operasional.piutang"))
        try:
            pelanggan = (request.form.get("pelanggan") or "").strip()
            if not pelanggan:
                flash("Nama pelanggan wajib diisi.", "error")
                return redirect(url_for("operasional.piutang"))
            tanggal = request.form.get("tanggal") or date.today().isoformat()
            jatuh_tempo = request.form.get("jatuh_tempo") or tanggal
            awal = max(0.0, _to_float(request.form.get("awal")))
            dibayar = max(0.0, _to_float(request.form.get("dibayar")))
            sisa = max(0.0, awal - dibayar)
            db.table("piutang").insert({
                "pelanggan": pelanggan,
                "tanggal": tanggal,
                "jatuh_tempo": jatuh_tempo,
                "awal": awal,
                "dibayar": dibayar,
                "sisa": sisa,
                "status": _status_piutang(sisa, jatuh_tempo),
            }).execute()
            flash("Piutang berhasil ditambahkan.", "success")
        except Exception as e:
            flash(f"Gagal menambah piutang: {e}", "error")
        return redirect(url_for("operasional.piutang"))

    daftar = []
    edit = None
    edit_id = request.args.get("edit")
    if db is not None:
        try:
            daftar = (
                db.table("piutang")
                .select("*")
                .order("jatuh_tempo", desc=False)
                .order("id", desc=True)
                .execute()
                .data
                or []
            )
            if edit_id:
                edit = next((p for p in daftar if str(p["id"]) == str(edit_id)), None)
        except Exception as e:
            flash(f"Gagal memuat piutang: {e}", "error")

    return render_template(
        "piutang.html", piutang=daftar, edit=edit, today=date.today().isoformat()
    )


@operasional_bp.route("/piutang/<int:piutang_id>/cicil", methods=["POST"])
def piutang_cicil(piutang_id):
    db = _db_atau_flash()
    if db is not None:
        try:
            bayar = _to_float(request.form.get("bayar"))
            if bayar <= 0:
                flash("Nominal bayar harus lebih dari 0.", "error")
                return redirect(url_for("operasional.piutang"))
            rows = db.table("piutang").select("*").eq("id", piutang_id).execute().data
            if not rows:
                flash("Data piutang tidak ditemukan.", "error")
                return redirect(url_for("operasional.piutang"))
            row = rows[0]
            awal = _to_float(row.get("awal"))
            dibayar = _to_float(row.get("dibayar")) + bayar
            if dibayar > awal:
                dibayar = awal
            sisa = max(0.0, awal - dibayar)
            db.table("piutang").update({
                "dibayar": dibayar,
                "sisa": sisa,
                "status": _status_piutang(sisa, row.get("jatuh_tempo")),
            }).eq("id", piutang_id).execute()
            flash("Pembayaran piutang berhasil dicatat.", "success")
        except Exception as e:
            flash(f"Gagal mencatat pembayaran: {e}", "error")
    return redirect(url_for("operasional.piutang"))


@operasional_bp.route("/piutang/<int:piutang_id>/edit", methods=["POST"])
def piutang_edit(piutang_id):
    db = _db_atau_flash()
    if db is not None:
        try:
            pelanggan = (request.form.get("pelanggan") or "").strip()
            if not pelanggan:
                flash("Nama pelanggan wajib diisi.", "error")
                return redirect(url_for("operasional.piutang"))
            tanggal = request.form.get("tanggal") or date.today().isoformat()
            jatuh_tempo = request.form.get("jatuh_tempo") or tanggal
            awal = max(0.0, _to_float(request.form.get("awal")))
            dibayar = max(0.0, _to_float(request.form.get("dibayar")))
            sisa = max(0.0, awal - dibayar)
            db.table("piutang").update({
                "pelanggan": pelanggan,
                "tanggal": tanggal,
                "jatuh_tempo": jatuh_tempo,
                "awal": awal,
                "dibayar": dibayar,
                "sisa": sisa,
                "status": _status_piutang(sisa, jatuh_tempo),
            }).eq("id", piutang_id).execute()
            flash("Piutang berhasil diperbarui.", "success")
        except Exception as e:
            flash(f"Gagal memperbarui piutang: {e}", "error")
    return redirect(url_for("operasional.piutang"))


@operasional_bp.route("/piutang/<int:piutang_id>/hapus", methods=["POST"])
def piutang_hapus(piutang_id):
    db = _db_atau_flash()
    if db is not None:
        try:
            db.table("piutang").delete().eq("id", piutang_id).execute()
            flash("Piutang berhasil dihapus.", "success")
        except Exception as e:
            flash(f"Gagal menghapus piutang: {e}", "error")
    return redirect(url_for("operasional.piutang"))


# ----------------------------------------------------------
# Daftar Belanja (items disimpan sebagai JSON di kolom items)
# ----------------------------------------------------------
SATUAN_LIST = ["pcs", "dus", "pack", "kg", "liter"]


def _parse_items(raw):
    """Ubah kolom items (JSON baru atau teks lama) menjadi list item belanja."""
    if not raw:
        return []
    try:
        data = json.loads(raw)
        if isinstance(data, list):
            hasil = []
            for it in data:
                if not isinstance(it, dict):
                    continue
                nama = str(it.get("nama") or "").strip()
                if not nama:
                    continue
                qty = max(0.0, _to_float(it.get("qty"), 1))
                harga = max(0.0, _to_float(it.get("harga")))
                hasil.append({
                    "nama": nama,
                    "qty": qty,
                    "satuan": str(it.get("satuan") or "pcs"),
                    "harga": harga,
                    "subtotal": qty * harga,
                })
            return hasil
    except Exception:
        pass
    # Teks lama (satu item per baris)
    return [
        {"nama": baris.strip(), "qty": 1, "satuan": "pcs", "harga": 0.0, "subtotal": 0.0}
        for baris in str(raw).splitlines()
        if baris.strip()
    ]


def _baca_items_form():
    namas = request.form.getlist("nama_item")
    qtys = request.form.getlist("qty_item")
    satuans = request.form.getlist("satuan_item")
    hargas = request.form.getlist("harga_item")
    items = []
    for i, nama in enumerate(namas):
        nama = (nama or "").strip()
        if not nama:
            continue
        qty = max(0.0, _to_float(qtys[i] if i < len(qtys) else 1, 1))
        harga = max(0.0, _to_float(hargas[i] if i < len(hargas) else 0))
        items.append({
            "nama": nama,
            "qty": qty,
            "satuan": (satuans[i] if i < len(satuans) else "pcs") or "pcs",
            "harga": harga,
            "subtotal": qty * harga,
        })
    return items


@operasional_bp.route("/belanja", methods=["GET", "POST"])
def belanja():
    db = _db_atau_flash()

    if request.method == "POST":
        if db is None:
            return redirect(url_for("operasional.belanja"))
        try:
            nama_daftar = (request.form.get("nama_daftar") or "").strip()
            items = _baca_items_form()
            if not nama_daftar or not items:
                flash("Nama daftar dan minimal satu item wajib diisi.", "error")
                return redirect(url_for("operasional.belanja"))
            db.table("daftar_belanja").insert({
                "nama_daftar": nama_daftar,
                "items": json.dumps(items),
                "status": "Belum Dibeli",
                "tanggal": request.form.get("tanggal") or date.today().isoformat(),
            }).execute()
            flash("Daftar belanja berhasil ditambahkan.", "success")
        except Exception as e:
            flash(f"Gagal menambah daftar belanja: {e}", "error")
        return redirect(url_for("operasional.belanja"))

    daftar = []
    edit = None
    edit_id = request.args.get("edit")
    if db is not None:
        try:
            daftar = (
                db.table("daftar_belanja")
                .select("*")
                .order("tanggal", desc=True)
                .order("id", desc=True)
                .execute()
                .data
                or []
            )
            for b in daftar:
                b["items_list"] = _parse_items(b.get("items"))
                b["total"] = sum(it["subtotal"] for it in b["items_list"])
            if edit_id:
                edit = next((p for p in daftar if str(p["id"]) == str(edit_id)), None)
        except Exception as e:
            flash(f"Gagal memuat daftar belanja: {e}", "error")

    return render_template(
        "belanja.html",
        belanja=daftar,
        edit=edit,
        today=date.today().isoformat(),
        satuan_list=SATUAN_LIST,
    )


@operasional_bp.route("/belanja/<int:belanja_id>/toggle", methods=["POST"])
def belanja_toggle(belanja_id):
    db = _db_atau_flash()
    if db is not None:
        try:
            rows = (
                db.table("daftar_belanja")
                .select("status")
                .eq("id", belanja_id)
                .execute()
                .data
            )
            if not rows:
                flash("Data belanja tidak ditemukan.", "error")
                return redirect(url_for("operasional.belanja"))
            status_baru = "Belum Dibeli" if rows[0].get("status") == "Selesai" else "Selesai"
            db.table("daftar_belanja").update({"status": status_baru}).eq(
                "id", belanja_id
            ).execute()
            flash(f"Status daftar belanja diubah menjadi {status_baru}.", "success")
        except Exception as e:
            flash(f"Gagal mengubah status belanja: {e}", "error")
    return redirect(url_for("operasional.belanja"))


@operasional_bp.route("/belanja/<int:belanja_id>/edit", methods=["POST"])
def belanja_edit(belanja_id):
    db = _db_atau_flash()
    if db is not None:
        try:
            nama_daftar = (request.form.get("nama_daftar") or "").strip()
            items = _baca_items_form()
            if not nama_daftar or not items:
                flash("Nama daftar dan minimal satu item wajib diisi.", "error")
                return redirect(url_for("operasional.belanja"))
            db.table("daftar_belanja").update({
                "nama_daftar": nama_daftar,
                "items": json.dumps(items),
                "status": request.form.get("status") or "Belum Dibeli",
                "tanggal": request.form.get("tanggal") or date.today().isoformat(),
            }).eq("id", belanja_id).execute()
            flash("Daftar belanja berhasil diperbarui.", "success")
        except Exception as e:
            flash(f"Gagal memperbarui daftar belanja: {e}", "error")
    return redirect(url_for("operasional.belanja"))


@operasional_bp.route("/belanja/<int:belanja_id>/hapus", methods=["POST"])
def belanja_hapus(belanja_id):
    db = _db_atau_flash()
    if db is not None:
        try:
            db.table("daftar_belanja").delete().eq("id", belanja_id).execute()
            flash("Daftar belanja berhasil dihapus.", "success")
        except Exception as e:
            flash(f"Gagal menghapus daftar belanja: {e}", "error")
    return redirect(url_for("operasional.belanja"))
