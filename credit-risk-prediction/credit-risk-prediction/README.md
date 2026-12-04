# 💳 Prediksi Risiko Kredit (Credit Risk Prediction)

Proyek *machine learning* end-to-end untuk memprediksi **peluang gagal bayar** calon peminjam, lengkap dengan analisis data, perbandingan model, penentuan threshold berbasis biaya, dan aplikasi web interaktif (Streamlit).

> **Demo langsung:** _(isi dengan tautan Streamlit Community Cloud setelah deploy)_
> **Notebook:** [`notebooks/Credit_Risk_Prediction.ipynb`](notebooks/Credit_Risk_Prediction.ipynb)

<!-- Tambahkan screenshot aplikasi di sini setelah dijalankan:
![Tampilan aplikasi](images/app_screenshot.png) -->

## 🎯 Masalah bisnis

Pemberi pinjaman ingin **menekan kredit macet tanpa menolak terlalu banyak nasabah yang sebenarnya layak**. Proyek ini menjawab tiga pertanyaan:

1. Faktor apa yang paling membedakan nasabah gagal bayar dari yang lancar?
2. Model apa yang paling andal, dan seberapa baik performanya?
3. Di mana sebaiknya batas keputusan (*threshold*) ditetapkan, jika meloloskan nasabah gagal bayar lebih mahal daripada menolak nasabah layak?

## 📊 Dataset

[Credit Risk Dataset (Kaggle)](https://www.kaggle.com/datasets/laotse/credit-risk-dataset): 32.581 pinjaman, 12 kolom (umur, pendapatan, status tempat tinggal, lama kerja, tujuan pinjaman, grade, jumlah pinjaman, suku bunga, riwayat kredit, dll.). Target `loan_status`: 0 = lancar, 1 = gagal bayar (±22%, jadi data **tidak seimbang**). Nilai uang dalam USD. Periksa lisensi pada halaman Kaggle sebelum mempublikasikan ulang data.

## 🔧 Metodologi

| Tahap | Yang dilakukan |
|---|---|
| Kualitas data | Hapus 165 duplikat dan 7 baris tidak masuk akal (umur 144 tahun, lama kerja 123 tahun); total 0,5% data dibuang |
| Pra-pemrosesan | `Pipeline` + `ColumnTransformer`: imputasi median, standardisasi, One-Hot dan Ordinal Encoding. Imputasi dilakukan **setelah** split, sehingga tidak ada kebocoran data |
| Pemilihan model | 5-fold stratified cross-validation untuk Logistic Regression, Decision Tree, Random Forest, dan Gradient Boosting |
| Metrik | ROC-AUC dan PR-AUC (utama), recall, precision, F1. Akurasi saja menyesatkan karena 78% data adalah kelas lancar |
| Ketidakseimbangan kelas | Dibandingkan `class_weight` vs. penyesuaian threshold |
| Tuning | `RandomizedSearchCV` pada Gradient Boosting |
| Threshold | Dipilih dari prediksi out-of-fold data latih dengan asumsi biaya FN:FP = 5:1 |
| Evaluasi akhir | Satu kali pada 6.482 data uji yang tidak pernah dipakai untuk keputusan apa pun |
| Interpretasi | Permutation importance, uji ablasi fitur, kurva kalibrasi |

## 🏆 Hasil

**Perbandingan model (rata-rata 5-fold CV pada data latih)**

| Model | ROC-AUC | PR-AUC |
|---|---|---|
| **Gradient Boosting** | **0,942** | **0,896** |
| Random Forest | 0,931 | 0,883 |
| Decision Tree | 0,905 | 0,837 |
| Logistic Regression | 0,867 | 0,708 |

**Performa akhir pada data uji** (Gradient Boosting yang sudah di-tuning)

| Metrik | Nilai |
|---|---|
| ROC-AUC | **0,949** |
| PR-AUC | **0,908** |
| Brier score (kalibrasi) | 0,050 |
| Recall gagal bayar (threshold 0,14) | 87,2% |
| Precision gagal bayar (threshold 0,14) | 65,2% |

**Dampak threshold berbasis biaya:** dibanding threshold default 0,50, nasabah gagal bayar yang lolos turun dari **368 menjadi 181** (−51%), dengan konsekuensi nasabah layak yang ditolak naik dari 27 menjadi 659. Trade-off ini adalah keputusan bisnis; threshold 0,30 adalah kompromi (recall ±78%, precision ±90%).

![Evaluasi akhir](images/06_evaluasi_akhir.png)

## 💡 Temuan utama

- **Rasio pinjaman terhadap pendapatan punya titik patah di ±30%.** Di bawah 30%, tingkat gagal bayar 11–22%; di atasnya melonjak menjadi 67–75%.
- **Status tempat tinggal sangat berpengaruh:** penyewa gagal bayar ±32%, pemilik rumah hanya ±7,5%.
- **Grade pinjaman** memisahkan risiko dengan tajam: ±10% (A) → ±59% (D) → hampir 100% (G).
- Probabilitas model **terkalibrasi dengan baik**, sehingga angka "peluang gagal bayar" di aplikasi dapat dipercaya secara empiris.
- Tanpa `loan_grade` dan `loan_int_rate` (nilai yang ditetapkan pemberi pinjaman), ROC-AUC turun dari ±0,94 ke ±0,89: sebagian kekuatan prediksi berasal dari penilaian internal pemberi pinjaman.

![Risiko per kategori](images/02_risiko_per_kategori.png)
![Rasio pinjaman](images/03_rasio_pinjaman.png)

## 🚀 Cara menjalankan

Membutuhkan **Python 3.11+**.

```bash
git clone https://github.com/<username>/credit-risk-prediction.git
cd credit-risk-prediction

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py
```

Untuk melatih ulang model dan membuka notebook:

```bash
pip install jupyter
jupyter notebook notebooks/Credit_Risk_Prediction.ipynb   # jalankan semua sel
```

Notebook akan menulis ulang `models/` dan `images/`. Jika versi scikit-learn Anda berbeda dari `requirements.txt`, lakukan langkah ini agar model kompatibel.

Menjalankan tes (opsional): `pip install pytest && pytest`

## 🗂️ Struktur proyek

```
credit-risk-prediction/
├── app.py                  # Aplikasi Streamlit
├── src/predict.py          # Logika prediksi (dipisah agar mudah diuji)
├── notebooks/              # Analisis lengkap: EDA → model → evaluasi
├── models/                 # Model (pipeline + threshold) dan metadata
├── data/                   # credit_risk_dataset.csv
├── images/                 # Grafik hasil notebook
├── tests/                  # Tes logika prediksi
└── requirements.txt
```

## ⚠️ Keterbatasan

- Dataset historis dari konteks lain; belum divalidasi pada nasabah Indonesia.
- Asumsi biaya FN:FP = 5:1 hanya ilustrasi; nilai nyata harus berasal dari data keuangan.
- `loan_grade` dan `loan_int_rate` ditetapkan setelah penilaian risiko, jadi model ini tidak cocok bila prediksi harus dibuat sebelum penilaian tersebut.
- Model memakai umur; penggunaannya dalam keputusan kredit nyata perlu tinjauan hukum dan analisis keadilan antar kelompok.
- Aplikasi ini alat bantu analisis, **bukan** pengambil keputusan kredit tunggal.

## 🔭 Pengembangan lanjutan

XGBoost/LightGBM, penjelasan prediksi individual dengan SHAP, analisis *fairness* per kelompok umur, validasi *out-of-time*, dan pemantauan *data drift*.
