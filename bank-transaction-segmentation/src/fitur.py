"""Fungsi bersama untuk notebook dan skrip prediksi.

Seluruh rekayasa fitur ditempatkan di satu tempat agar logika yang dipakai saat
pelatihan (notebook) sama persis dengan yang dipakai saat prediksi (src/predict.py).
"""
import numpy as np
import pandas as pd

# Fitur yang dipakai untuk segmentasi nasabah (K-Means)
FITUR_SEGMENTASI = ["LogAmount", "CustomerAge", "TransactionDuration", "LogBalance"]

# Fitur yang dipakai untuk deteksi anomali (Isolation Forest)
FITUR_ANOMALI = ["LogAmount", "TransactionDuration", "LoginAttempts", "LogRatio"]

# Fitur mentah yang dipakai model klasifikasi segmen
FITUR_NUMERIK_KLASIFIKASI = [
    "TransactionAmount", "CustomerAge", "TransactionDuration",
    "AccountBalance", "LoginAttempts", "DaysSincePrevious",
]
FITUR_KATEGORIK_KLASIFIKASI = ["TransactionType", "Channel", "CustomerOccupation", "Location"]

LABEL_ALASAN = {
    "LogAmount": "Nominal transaksi tidak wajar",
    "TransactionDuration": "Durasi transaksi tidak wajar",
    "LoginAttempts": "Percobaan login berulang",
    "LogRatio": "Nominal sangat besar dibanding saldo",
}


def siapkan_fitur(df: pd.DataFrame) -> pd.DataFrame:
    """Menambahkan fitur turunan ke data transaksi mentah.

    Tidak ada imputasi di sini. Nilai kosong ditangani oleh SimpleImputer di dalam
    pipeline model supaya tidak terjadi kebocoran informasi dari data uji.
    """
    d = df.copy()
    # format="mixed": jam tanpa angka nol di depan (8:08:08) dan dengan nol (08:08:08) sama-sama terbaca
    tgl = pd.to_datetime(d["TransactionDate"], errors="coerce", format="mixed")
    tgl_sebelumnya = pd.to_datetime(d["PreviousTransactionDate"], errors="coerce", format="mixed")

    # Selisih hari antara transaksi saat ini dan transaksi sebelumnya
    d["DaysSincePrevious"] = (tgl - tgl_sebelumnya).dt.total_seconds() / 86400

    # Nominal dan saldo sangat miring ke kanan, sehingga ditransformasi log
    d["LogAmount"] = np.log1p(d["TransactionAmount"])
    d["LogBalance"] = np.log1p(d["AccountBalance"])

    # Seberapa besar transaksi dibanding saldo akun setelah transaksi
    d["AmountToBalance"] = d["TransactionAmount"] / (d["AccountBalance"] + 1)
    d["LogRatio"] = np.log1p(d["AmountToBalance"])
    return d


def alasan_anomali(pipeline_anomali, X: pd.DataFrame) -> pd.Series:
    """Menentukan fitur yang paling menyimpang (z-score absolut terbesar) per baris."""
    Z = pipeline_anomali[:-1].transform(X[FITUR_ANOMALI])
    Z = pd.DataFrame(np.abs(Z), columns=FITUR_ANOMALI, index=X.index)
    return Z.idxmax(axis=1).map(LABEL_ALASAN)


def kategori_risiko(flag_anomali: pd.Series, login_attempts: pd.Series) -> pd.Series:
    """Tinggi: ditandai model DAN login berulang. Sedang: salah satunya. Normal: tidak ada."""
    multi_login = login_attempts.fillna(1) >= 3
    skor = flag_anomali.astype(int) + multi_login.astype(int)
    return skor.map({0: "Normal", 1: "Sedang", 2: "Tinggi"})
