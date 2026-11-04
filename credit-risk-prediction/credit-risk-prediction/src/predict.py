"""Fungsi inti untuk memuat model dan membuat prediksi risiko kredit.

Dipisahkan dari app.py agar logika prediksi bisa diuji tanpa Streamlit.
"""
import json
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "credit_risk_model.joblib"
METADATA_PATH = ROOT / "models" / "model_metadata.json"

# Label tampilan (Indonesia) -> nilai asli pada dataset
STATUS_RUMAH = {
    "Sewa": "RENT",
    "KPR (Mortgage)": "MORTGAGE",
    "Milik sendiri": "OWN",
    "Lainnya": "OTHER",
}
TUJUAN_PINJAMAN = {
    "Konsolidasi utang": "DEBTCONSOLIDATION",
    "Pendidikan": "EDUCATION",
    "Renovasi rumah": "HOMEIMPROVEMENT",
    "Biaya medis": "MEDICAL",
    "Keperluan pribadi": "PERSONAL",
    "Modal usaha": "VENTURE",
}
GRADE = list("ABCDEFG")


def load_artifacts():
    """Memuat pipeline, threshold, dan metadata model."""
    artefak = joblib.load(MODEL_PATH)
    metadata = {}
    if METADATA_PATH.exists():
        metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    return artefak, metadata


def hitung_rasio(jumlah_pinjaman: float, pendapatan: float) -> float:
    """Rasio pinjaman terhadap pendapatan tahunan (sama dengan saat pelatihan)."""
    return round(jumlah_pinjaman / pendapatan, 4) if pendapatan > 0 else 0.0


def bangun_data(umur, pendapatan, status_rumah, lama_kerja, tujuan, grade,
                jumlah_pinjaman, suku_bunga, pernah_gagal_bayar, riwayat_kredit) -> pd.DataFrame:
    """Menyusun satu baris data nasabah dengan nama kolom persis seperti saat pelatihan."""
    return pd.DataFrame([{
        "person_age": umur,
        "person_income": pendapatan,
        "person_home_ownership": STATUS_RUMAH[status_rumah],
        "person_emp_length": lama_kerja,
        "loan_intent": TUJUAN_PINJAMAN[tujuan],
        "loan_grade": grade,
        "loan_amnt": jumlah_pinjaman,
        "loan_int_rate": suku_bunga,
        "loan_percent_income": hitung_rasio(jumlah_pinjaman, pendapatan),
        "cb_person_default_on_file": "Y" if pernah_gagal_bayar else "N",
        "cb_person_cred_hist_length": riwayat_kredit,
    }])


def prediksi(artefak: dict, data: pd.DataFrame) -> tuple[float, bool]:
    """Mengembalikan (probabilitas gagal bayar, apakah termasuk risiko tinggi)."""
    proba = float(artefak["pipeline"].predict_proba(data[artefak["kolom_fitur"]])[0, 1])
    return proba, proba >= artefak["threshold"]
