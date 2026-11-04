"""Aplikasi Streamlit: Prediksi Risiko Kredit.

Jalankan dengan:  streamlit run app.py
"""
import streamlit as st

from src.predict import (GRADE, STATUS_RUMAH, TUJUAN_PINJAMAN, bangun_data,
                         hitung_rasio, load_artifacts, prediksi)

st.set_page_config(page_title="Prediksi Risiko Kredit", page_icon="💳", layout="wide")


@st.cache_resource
def muat_model():
    return load_artifacts()


try:
    artefak, metadata = muat_model()
except FileNotFoundError:
    st.error("File model tidak ditemukan. Jalankan notebook `notebooks/Credit_Risk_Prediction.ipynb` "
             "terlebih dahulu agar folder `models/` terisi.")
    st.stop()

# ----------------------------------------------------------------------------
# Judul dan penjelasan
# ----------------------------------------------------------------------------
st.title("💳 Prediksi Risiko Kredit")
st.write(
    "Estimasi **peluang gagal bayar** seorang calon peminjam berdasarkan profil dan detail pinjamannya. "
    "Model: Gradient Boosting yang dilatih pada *Credit Risk Dataset* (±32 ribu pinjaman)."
)
st.caption("⚠️ Aplikasi demo untuk portofolio. Nilai uang dalam **USD** sesuai dataset pelatihan. "
           "Bukan pengganti keputusan kredit yang sebenarnya.")
st.divider()

# ----------------------------------------------------------------------------
# Input (rentang disesuaikan dengan data pelatihan)
# ----------------------------------------------------------------------------
kolom_kiri, kolom_kanan = st.columns(2)

with kolom_kiri:
    st.subheader("Profil peminjam")
    umur = st.number_input("Umur (tahun)", min_value=20, max_value=100, value=30)
    pendapatan = st.number_input("Pendapatan tahunan (USD)", min_value=4000, max_value=2_000_000,
                                 value=55000, step=1000)
    status_rumah = st.selectbox("Status tempat tinggal", list(STATUS_RUMAH))
    lama_kerja = st.number_input("Lama bekerja (tahun)", min_value=0.0, max_value=60.0, value=4.0, step=1.0)
    riwayat_kredit = st.number_input("Lama riwayat kredit (tahun)", min_value=2, max_value=30, value=4)
    pernah_gagal_bayar = st.checkbox("Pernah gagal bayar menurut biro kredit")

with kolom_kanan:
    st.subheader("Detail pinjaman")
    tujuan = st.selectbox("Tujuan pinjaman", list(TUJUAN_PINJAMAN))
    jumlah_pinjaman = st.number_input("Jumlah pinjaman (USD)", min_value=500, max_value=35000,
                                      value=8000, step=500)
    grade = st.selectbox("Grade pinjaman (A terbaik, G terburuk)", GRADE, index=1)
    suku_bunga = st.number_input("Suku bunga (%)", min_value=5.0, max_value=25.0, value=11.0, step=0.1)

    rasio = hitung_rasio(jumlah_pinjaman, pendapatan)
    st.metric("Rasio pinjaman terhadap pendapatan (dihitung otomatis)", f"{rasio:.1%}")
    if rasio > 0.30:
        st.warning("Rasio di atas 30%: pada data pelatihan, kelompok ini memiliki tingkat gagal bayar jauh lebih tinggi.")

# Validasi logika sederhana
input_valid = True
if lama_kerja > umur - 14:
    st.warning("Lama bekerja tampak tidak wajar dibanding umur. Periksa kembali input.")
    input_valid = False

st.divider()

# ----------------------------------------------------------------------------
# Prediksi
# ----------------------------------------------------------------------------
if st.button("🔍 Prediksi risiko kredit", type="primary", disabled=not input_valid):
    data = bangun_data(umur, pendapatan, status_rumah, lama_kerja, tujuan, grade,
                       jumlah_pinjaman, suku_bunga, pernah_gagal_bayar, riwayat_kredit)
    proba, risiko_tinggi = prediksi(artefak, data)

    hasil_kiri, hasil_kanan = st.columns([1, 2])
    with hasil_kiri:
        st.metric("Peluang gagal bayar", f"{proba:.1%}")
        st.progress(min(max(proba, 0.0), 1.0))
    with hasil_kanan:
        if risiko_tinggi:
            st.error(f"❌ **RISIKO TINGGI** — peluang gagal bayar melebihi batas keputusan "
                     f"({artefak['threshold']:.0%}).")
        else:
            st.success(f"✅ **RISIKO RENDAH** — peluang gagal bayar di bawah batas keputusan "
                       f"({artefak['threshold']:.0%}).")
        st.caption("Batas keputusan ditetapkan dari asumsi biaya: meloloskan nasabah gagal bayar dianggap "
                   "5x lebih merugikan daripada menolak nasabah yang layak.")

# ----------------------------------------------------------------------------
# Informasi model
# ----------------------------------------------------------------------------
with st.expander("ℹ️ Tentang model"):
    m = metadata.get("metrik_data_uji", {})
    if m:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("ROC-AUC", f"{m['roc_auc']:.3f}")
        c2.metric("PR-AUC", f"{m['pr_auc']:.3f}")
        c3.metric("Recall gagal bayar", f"{m['recall']:.1%}")
        c4.metric("Precision", f"{m['precision']:.1%}")
        st.caption(f"Dievaluasi pada {metadata.get('jumlah_data_uji', '-'):,} data uji yang tidak dipakai saat pelatihan.")
    st.markdown(
        "- Fitur: umur, pendapatan, status tempat tinggal, lama kerja, tujuan pinjaman, grade, jumlah pinjaman, "
        "suku bunga, rasio pinjaman/pendapatan, riwayat gagal bayar, dan lama riwayat kredit.\n"
        "- `loan_grade` dan `loan_int_rate` ditetapkan pemberi pinjaman setelah penilaian risiko, sehingga model ini "
        "paling cocok dipakai setelah kedua nilai itu diketahui.\n"
        "- Data berasal dari konteks lain dan belum divalidasi pada nasabah Indonesia."
    )
