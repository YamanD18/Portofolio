"""Menerapkan model yang sudah dilatih pada file CSV transaksi baru.

Contoh:
    python src/predict.py --input data/bank_transactions_raw.csv --output hasil_prediksi.csv

File input harus memiliki kolom yang sama dengan dataset mentah.
"""
import argparse
import json
import sys
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.fitur import (  # noqa: E402
    FITUR_ANOMALI, FITUR_SEGMENTASI, alasan_anomali, kategori_risiko, siapkan_fitur,
)


def prediksi(df: pd.DataFrame) -> pd.DataFrame:
    models = ROOT / "models"
    seg_model = joblib.load(models / "segmentasi_kmeans.joblib")
    ano_model = joblib.load(models / "deteksi_anomali.joblib")
    with open(models / "nama_segmen.json", encoding="utf-8") as f:
        nama_segmen = {int(k): v for k, v in json.load(f).items()}

    X = siapkan_fitur(df)
    hasil = df.copy()

    hasil["Segmen"] = pd.Series(seg_model.predict(X[FITUR_SEGMENTASI]), index=X.index).map(nama_segmen)

    skor = -ano_model.score_samples(X[FITUR_ANOMALI])  # makin besar = makin janggal
    hasil["SkorAnomali"] = skor.round(4)
    flag = pd.Series(ano_model.predict(X[FITUR_ANOMALI]) == -1, index=X.index)
    hasil["TerdeteksiAnomali"] = flag
    hasil["AlasanUtama"] = alasan_anomali(ano_model, X).where(flag)
    hasil["KategoriRisiko"] = kategori_risiko(flag, X["LoginAttempts"])
    return hasil


def main():
    parser = argparse.ArgumentParser(description="Segmentasi dan deteksi anomali transaksi bank")
    parser.add_argument("--input", required=True, help="Path CSV transaksi")
    parser.add_argument("--output", default="hasil_prediksi.csv", help="Path CSV keluaran")
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    hasil = prediksi(df)
    hasil.to_csv(args.output, index=False)
    print(f"{len(hasil)} transaksi diproses -> {args.output}")
    print(hasil["Segmen"].value_counts().to_string())
    print(hasil["KategoriRisiko"].value_counts().to_string())


if __name__ == "__main__":
    main()
