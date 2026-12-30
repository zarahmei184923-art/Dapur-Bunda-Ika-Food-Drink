import json
from pathlib import Path
from urllib.parse import quote

import streamlit as st


st.set_page_config(page_title="Katalog & Pesanan MB Ika", page_icon="🍜", layout="wide")

NOMOR_WA = "6281357678558"  
FILE_DATA = Path("data_mb_ika.json")
SANDI_PENJUAL = st.secrets["SANDI_PENJUAL"]  


st.markdown("""
<style>
.stApp, header[data-testid="stHeader"] { background:#ffffff; }
.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label { color:#1f2933; }

[class*="st-key-pesan_"] button, [class*="st-key-tambah_"] button,
.st-key-kirim_wa a {
    background:#15803d !important; border-color:#15803d !important;
}
[class*="st-key-hapus_"] button, [class*="st-key-kurang_"] button,
.st-key-kosongkan button {
    background:#dc2626 !important; border-color:#dc2626 !important;
}
[class*="st-key-pesan_"] button *, [class*="st-key-tambah_"] button *,
.st-key-kirim_wa a, .st-key-kirim_wa a *,
[class*="st-key-hapus_"] button *, [class*="st-key-kurang_"] button *,
.st-key-kosongkan button * { color:#ffffff !important; }
button:disabled { opacity:0.45; }
</style>
""", unsafe_allow_html=True)


MAKANAN = [
    ("Mie pangsit dower", 10000, 20), ("Wonton dower", 10000, 20),
    ("Bakso Aci komplit", 10000, 15), ("Pempek", 10000, 15),
    ("Cireng isi (/pcs)", 2000, 50), ("Cireng bumbu rujak", 5000, 25),
    ("Risol all varian (/pcs)", 2000, 50), ("Tempura Chilli oil", 5000, 25),
    ("Kentang goreng", 5000, 20), ("Tahu kocek foam (kecil)", 6000, 15),
    ("Tahu kocek foam (besar)", 10000, 15), ("Mix platter", 12000, 10),
    ("Kebab", 8000, 20), ("Nasi jagung", 10000, 15),
]
MINUMAN = [
    ("Es teh solo", 4000, 30), ("Es lemontea", 5000, 25),
    ("Es Thai tea (kecil)", 5000, 20), ("Es Thai tea (besar)", 7000, 20),
    ("Es teh hijau (kecil)", 5000, 20), ("Es teh hijau (besar)", 7000, 20),
    ("Es bunga telang lemon (kecil)", 5000, 15), ("Es bunga telang lemon (besar)", 7000, 15),
    ("Es bunga telang milk (kecil)", 5000, 15), ("Es bunga telang milk (besar)", 7000, 15),
    ("Es jeruk", 5000, 25), ("Pop ice", 5000, 25), ("Es capcin", 5000, 25),
    ("Es fruit soda blue Curacao (kecil)", 5000, 20), ("Es fruit soda blue Curacao (besar)", 7000, 20),
    ("Es fruit soda strawberry (kecil)", 5000, 20), ("Es fruit soda strawberry (besar)", 7000, 20),
    ("Es fruit soda melon (kecil)", 5000, 20), ("Es fruit soda melon (besar)", 7000, 20),
    ("Es podeng", 10000, 15), ("Es pisjo", 10000, 15), ("Es teh rempah (rimpang)", 5000, 0),
]
PAKET = [("Snack box", 0, 10), ("Nasi box", 0, 10)]

SEMUA = (
    [("Makanan", m) for m in MAKANAN]
    + [("Minuman", m) for m in MINUMAN]
    + [("Paket", m) for m in PAKET]
)
DATA_AWAL = [
    {"id": i, "nama": n, "kategori": k, "harga": h, "stok": s}
    for i, (k, (n, h, s)) in enumerate(SEMUA, start=1)
]


def rupiah(nilai):
    return f"Rp {nilai:,.0f}".replace(",", ".")


def simpan_data():
    FILE_DATA.write_text(
        json.dumps(st.session_state.menu, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def muat_data():
    if FILE_DATA.exists():
        try:
            data = json.loads(FILE_DATA.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except (json.JSONDecodeError, OSError):
            pass
    return [item.copy() for item in DATA_AWAL]


def cari_menu(item_id):
    return next((m for m in st.session_state.menu if m["id"] == item_id), None)


if "menu" not in st.session_state:
    st.session_state.menu = muat_data()
if "keranjang" not in st.session_state:
    st.session_state.keranjang = {}
if "mode_penjual" not in st.session_state:
    st.session_state.mode_penjual = False

st.title("🍜 Dapoer Bunda Food & Drink")
st.caption(
    "Tampilan Penjual: atur stok, tambah/hapus menu, dan pantau pesanan."
    if st.session_state.mode_penjual
    else "Tampilan Pelanggan: pilih menu dan masukkan ke keranjang."
)

col1, col2, col3 = st.columns([1, 1, 2])
with col1:
    if st.button("Mode Pelanggan", use_container_width=True):
        st.session_state.mode_penjual = False
        st.session_state.minta_sandi = False
        st.rerun()
with col2:
    if st.button("Mode Penjual", use_container_width=True):
        st.session_state.minta_sandi = not st.session_state.mode_penjual
        st.rerun()
with col3:
    if st.session_state.mode_penjual and st.button("Reset Data Awal"):
        st.session_state.menu = [item.copy() for item in DATA_AWAL]
        st.session_state.keranjang = {}
        simpan_data()
        st.rerun()

if st.session_state.get("minta_sandi"):
    with st.form("form_sandi", clear_on_submit=True):
        sandi = st.text_input("Kata sandi penjual", type="password")
        if st.form_submit_button("Masuk"):
            if sandi == SANDI_PENJUAL:
                st.session_state.mode_penjual = True
                st.session_state.minta_sandi = False
                st.rerun()
            else:
                st.error("Kata sandi salah. Coba lagi.")

st.divider()

cari_col, kategori_col, urut_col = st.columns([2, 1, 1])
with cari_col:
    kata_kunci = st.text_input("Cari menu", placeholder="Misalnya: cireng, es, pangsit...").strip().lower()
with kategori_col:
    kategori_pilih = st.selectbox("Kategori", ["Semua", "Makanan", "Minuman", "Paket"])
with urut_col:
    urutan = st.selectbox("Urutkan harga", ["Bawaan", "Termurah ke Termahal", "Termahal ke Termurah"])

menu_tampil = [
    item for item in st.session_state.menu
    if kata_kunci in item["nama"].lower()
    and kategori_pilih in ("Semua", item["kategori"])
]
if urutan != "Bawaan":
    menu_tampil.sort(key=lambda x: x["harga"], reverse=urutan == "Termahal ke Termurah")

kolom_menu, kolom_keranjang = st.columns([2, 1], gap="large")

with kolom_menu:
    st.subheader("Daftar Menu")
    if not menu_tampil:
        st.info("Menu tidak ditemukan.")
    for nomor, item in enumerate(menu_tampil, start=1):
        with st.container(border=True):
            info, aksi = st.columns([3, 2])
            with info:
                st.markdown(f"**{nomor}. {item['nama']}**")
                harga = rupiah(item["harga"]) if item["harga"] > 0 else "Harga menyesuaikan"
                st.caption(f"{item['kategori']} · {harga}")
                if st.session_state.mode_penjual:
                    status = "Tersedia" if item["stok"] > 0 else "Habis"
                    st.caption(f"Stok: {item['stok']} · Status: {status}")
            with aksi:
                if item["stok"] > 0:
                    if st.button("+ Pesan", key=f"pesan_{item['id']}", use_container_width=True):
                        item["stok"] -= 1
                        keranjang = st.session_state.keranjang
                        if item["id"] in keranjang:
                            keranjang[item["id"]]["qty"] += 1
                        else:
                            keranjang[item["id"]] = {
                                "id": item["id"], "nama": item["nama"],
                                "harga": item["harga"], "qty": 1,
                            }
                        simpan_data()
                        st.rerun()
                else:
                    st.button("Habis", key=f"habis_{item['id']}", disabled=True, use_container_width=True)

                if st.session_state.mode_penjual:
                    if st.button("+1 Stok", key=f"stok_{item['id']}", use_container_width=True):
                        item["stok"] += 1
                        simpan_data()
                        st.rerun()
                    if st.button("Hapus Menu", key=f"hapus_{item['id']}", use_container_width=True):
                        st.session_state.menu = [
                            m for m in st.session_state.menu if m["id"] != item["id"]
                        ]
                        st.session_state.keranjang.pop(item["id"], None)
                        simpan_data()
                        st.rerun()

with kolom_keranjang:
    st.subheader("🛒 Keranjang Pesanan")
    keranjang = st.session_state.keranjang
    if not keranjang:
        st.caption("Belum ada pesanan.")

    total_item = sum(x["qty"] for x in keranjang.values())
    total_bayar = sum(x["harga"] * x["qty"] for x in keranjang.values())

    for item_id in list(keranjang):
        item = keranjang[item_id]
        with st.container(border=True):
            st.markdown(f"**{item['nama']}**")
            if item["harga"] > 0:
                st.caption(
                    f"{rupiah(item['harga'])} × {item['qty']} = {rupiah(item['harga'] * item['qty'])}"
                )
            else:
                st.caption(f"{item['qty']} porsi · Harga menyesuaikan")

            minus_col, qty_col, plus_col = st.columns(3)
            menu_asli = cari_menu(item_id)
            with minus_col:
                if st.button("-", key=f"kurang_{item_id}", use_container_width=True):
                    if menu_asli:
                        menu_asli["stok"] += 1
                    item["qty"] -= 1
                    if item["qty"] <= 0:
                        del keranjang[item_id]
                    simpan_data()
                    st.rerun()
            with qty_col:
                st.markdown(
                    f"<div style='text-align:center;padding-top:7px'>{item['qty']}</div>",
                    unsafe_allow_html=True,
                )
            with plus_col:
                habis = not (menu_asli and menu_asli["stok"] > 0)
                if st.button("+", key=f"tambah_{item_id}", disabled=habis, use_container_width=True):
                    menu_asli["stok"] -= 1
                    item["qty"] += 1
                    simpan_data()
                    st.rerun()

    st.divider()
    st.write("Jumlah Item", total_item)
    st.markdown(f"### Total Bayar: {rupiah(total_bayar)}")

    baris = ["Pesanan MB Ika:"]
    for item in keranjang.values():
        if item["harga"] > 0:
            baris.append(f"- {item['nama']} ({item['qty']}x) = {rupiah(item['harga'] * item['qty'])}")
        else:
            baris.append(f"- {item['nama']} ({item['qty']}x) - harga menyesuaikan")
    baris += [f"Total item: {total_item}", f"Total bayar: {rupiah(total_bayar)}"]
    teks_rekap = "\n".join(baris) if keranjang else ""

    if keranjang:
        st.code(teks_rekap, language=None)
        with st.container(key="kirim_wa"):
            st.link_button(
                "Kirim Pesanan via WhatsApp",
                f"https://wa.me/{NOMOR_WA}?text={quote(teks_rekap)}",
                use_container_width=True,
            )
        # Keranjang dikosongkan, stok TIDAK dikembalikan karena sudah terjual
        if st.button("Sudah Terkirim, Pesanan Baru", use_container_width=True):
            st.session_state.keranjang = {}
            st.rerun()

    st.download_button(
        "Unduh Ringkasan (.txt)",
        data=teks_rekap or "Belum ada pesanan.",
        file_name="ringkasan_pesanan_mb_ika.txt",
        mime="text/plain",
        disabled=not keranjang,
        use_container_width=True,
    )

    
    if st.button("Kosongkan Keranjang", key="kosongkan", use_container_width=True, disabled=not keranjang):
        for item in keranjang.values():
            menu_asli = cari_menu(item["id"])
            if menu_asli:
                menu_asli["stok"] += item["qty"]
        st.session_state.keranjang = {}
        simpan_data()
        st.rerun()

if st.session_state.mode_penjual:
    st.divider()
    st.subheader("➕ Tambah Menu Baru (Khusus Penjual)")
    with st.form("form_tambah_menu", clear_on_submit=True):
        nama = st.text_input("Nama Menu")
        kategori = st.selectbox("Kategori Menu", ["Makanan", "Minuman", "Paket"])
        harga = st.number_input("Harga (Rp)", min_value=0, step=500, value=4000)
        stok = st.number_input("Stok", min_value=0, step=1, value=10)

        if st.form_submit_button("Simpan Menu"):
            if not nama.strip():
                st.error("Nama menu harus diisi.")
            else:
                id_baru = max((m["id"] for m in st.session_state.menu), default=0) + 1
                st.session_state.menu.append({
                    "id": id_baru, "nama": nama.strip(), "kategori": kategori,
                    "harga": int(harga), "stok": int(stok),
                })
                simpan_data()
                st.rerun()

st.caption(
    "Catatan: Data menu disimpan pada file data_mb_ika.json di folder aplikasi. "
    "Keranjang pesanan berlaku selama sesi aplikasi berjalan."
)
