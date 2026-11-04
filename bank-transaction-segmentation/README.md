# Segmentasi Nasabah dan Deteksi Anomali Transaksi Bank

Analisis 2.516 transaksi bank untuk mengelompokkan pola transaksi, menandai transaksi yang menyimpang, dan menguji apa yang sebenarnya membedakan tiap kelompok. Dibangun dengan Python, scikit-learn, dan pipeline yang dapat diulang (*reproducible*).

> **Proyek ini adalah pengerjaan ulang.** Versi pertama (tugas kursus) menghasilkan cluster yang ternyata hanya memisahkan **kota**, bukan perilaku nasabah. Versi ini mereproduksi kesalahan tersebut, membuktikannya secara kuantitatif, lalu memperbaikinya. Lihat bagian [Pelajaran dari versi pertama](#pelajaran-dari-versi-pertama).

## Pertanyaan yang dijawab

1. Seberapa bersih data transaksi ini, dan bagaimana menanganinya tanpa membuang sinyal penting?
2. Adakah kelompok transaksi dengan pola berbeda yang bisa dipakai tim bisnis?
3. Transaksi mana yang paling layak ditinjau lebih dulu oleh tim fraud?
4. Bisakah segmen ditetapkan dengan cepat untuk transaksi baru, dan fitur apa yang sebenarnya menentukannya?

## Hasil utama

| Aspek | Temuan |
|---|---|
| **Kualitas data** | 15% baris memiliki nilai kosong, 21 baris duplikat. `AccountID` tidak konsisten (99% akun dengan banyak transaksi tercatat dengan umur berbeda-beda), dan seluruh cap waktu transaksi hanya berjarak 6 menit |
| **Segmentasi** | 4 segmen yang stabil (ARI bootstrap 0,90). Struktur cluster **lemah** (silhouette 0,25), jadi segmen dibaca sebagai kecenderungan pola |
| **Anomali** | 126 transaksi (5%) ditandai. 77 dari 93 transaksi dengan login ≥ 3 kali tertangkap, ditambah 41 transaksi bernominal sangat besar dibanding saldo |
| **Klasifikasi** | Akurasi uji 96% (F1-macro sekitar 0,96), tetapi uji ablasi menunjukkan segmen **sepenuhnya** ditentukan oleh nominal, durasi, umur, dan saldo |

### Empat segmen yang ditemukan

| Segmen | Ukuran | Ciri utama |
|---|---|---|
| Muda & Saldo Rendah | 25,8% | Umur ±26 tahun, saldo ±1.019, 83% mahasiswa |
| Transaksi Durasi Panjang | 17,8% | Durasi ±221 detik, hampir dua kali rata-rata (119 detik) |
| Transaksi Nominal Besar | 38,3% | Nominal ±408 dan durasi tersingkat (±87 detik), usia ±54 tahun |
| Transaksi Nominal Kecil | 18,1% | Nominal ±41, jauh di bawah rata-rata (298) |

![Profil segmen](images/06_profil_segmen.png)

### Deteksi anomali

Isolation Forest dipadukan dengan aturan transparan (login ≥ 3 kali) untuk menentukan tingkat risiko: **Tinggi** (ditandai model dan login berulang, 77 transaksi), **Sedang** (salah satunya, 65 transaksi), dan Normal.

![Anomali](images/08_anomali.png)

### Apa yang menentukan segmen?

Permutation importance memperlihatkan hanya nominal, durasi, saldo, dan umur yang berpengaruh. Kota, kanal, tipe transaksi, login, dan jeda hari mendekati nol.

![Permutation importance](images/10_permutation_importance.png)

## Pelajaran dari versi pertama

| Versi pertama | Masalah | Versi ini |
|---|---|---|
| `Location` di-label-encode tanpa scaling lalu ikut di-cluster | Cluster hanya memisahkan kota (η² = 0,88), semua fitur perilaku ≈ 0 | `Location` dikeluarkan setelah uji Kruskal-Wallis menunjukkan tidak berpengaruh |
| Outlier dibuang dengan IQR | `LoginAttempts` menjadi konstan; sinyal anomali terpenting hilang | Outlier dipertahankan dan dipakai langsung pada deteksi anomali |
| `dropna()` | ±15% baris terbuang karena sel kosong | Imputasi di dalam pipeline (tanpa kebocoran data) |
| Silhouette 0,49 dibaca sebagai bukti cluster bagus | Skor tinggi berasal dari satu sumbu yang tidak bermakna | Ditambah η², stabilitas bootstrap, dan profil segmen |
| Akurasi 99% tanpa pembanding | Model hanya meniru aturan K-Means | Baseline, cross-validation, ablasi fitur, permutation importance |

![Versi 1 vs versi 2](images/04_perbandingan_versi1_vs_versi2.png)

## Metodologi

1. **Pembersihan.** Hapus duplikat; nilai kosong ditangani oleh `SimpleImputer` di dalam pipeline.
2. **Rekayasa fitur.** `LogAmount`, `LogBalance`, `LogRatio` (nominal terhadap saldo), `DaysSincePrevious`. Fitur jam transaksi tidak dibuat karena semua cap waktu berada dalam jendela 6 menit.
3. **Segmentasi.** K-Means pada 4 fitur terstandardisasi. k dipilih dari elbow, silhouette, Davies-Bouldin, dan stabilitas bootstrap, lalu diperiksa kebermaknaannya lewat profil segmen.
4. **Anomali.** Isolation Forest (`contamination = 0,05`) pada nominal, durasi, login, dan rasio nominal/saldo, lengkap dengan alasan utama per transaksi.
5. **Klasifikasi.** Perbandingan 4 model dan 1 baseline dengan 5-fold CV, tuning `GridSearchCV` pada Hist Gradient Boosting, ablasi fitur, dan pohon keputusan dangkal sebagai aturan yang bisa dibaca.

## Struktur proyek

```
.
├── notebooks/
│   └── analisis_transaksi_bank.ipynb   # analisis lengkap beserta output
├── src/
│   ├── fitur.py                        # rekayasa fitur (dipakai notebook dan skrip)
│   └── predict.py                      # skrip prediksi untuk CSV baru
├── data/
│   ├── bank_transactions_raw.csv       # data mentah
│   └── processed/
│       ├── hasil_segmentasi_anomali.csv
│       └── transaksi_anomali.csv       # daftar tinjauan, urut skor tertinggi
├── models/                             # model terlatih (.joblib) dan nama segmen
├── images/                             # grafik hasil analisis
└── requirements.txt
```

## Cara menjalankan

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Membuka notebook
jupyter lab notebooks/analisis_transaksi_bank.ipynb

# Memproses file transaksi baru
python src/predict.py --input data/bank_transactions_raw.csv --output hasil_prediksi.csv
```

Keluaran `predict.py` menambahkan kolom `Segmen`, `SkorAnomali`, `TerdeteksiAnomali`, `AlasanUtama`, dan `KategoriRisiko`.

> Hasil bisa berbeda sangat tipis antar versi scikit-learn (misalnya F1-macro klasifikasi 0,955 vs 0,957), dan model `.joblib` tidak selalu kompatibel lintas versi. Jika muncul peringatan saat memuat model, jalankan ulang notebook dari atas ke bawah untuk membuat ulang file di folder `models/`.

## Keterbatasan

- **Data sintetis.** Hampir semua fitur tidak berkorelasi (kecuali umur dan saldo), sehingga hasil tidak dapat digeneralisasi ke perilaku nasabah bank sebenarnya.
- **Struktur cluster lemah.** Segmen saling tumpang-tindih; k = 5 sama sahih secara metrik.
- **Tidak ada label fraud.** Deteksi anomali tidak bisa dievaluasi dengan precision/recall, dan ambang 5% adalah keputusan operasional.
- **Level transaksi, bukan nasabah**, karena `AccountID` tidak konsisten.
- **Klasifikasi bersifat sirkular.** Label berasal dari fitur yang sama; nilainya ada pada penetapan cepat dan diagnosis fitur, bukan pada akurasinya.

## Langkah lanjutan

- Membandingkan dengan Gaussian Mixture, DBSCAN, atau LOF.
- Evaluasi dengan precision@k dan PR-AUC jika tersedia label fraud nyata.
- Dashboard Streamlit untuk antrean tinjauan anomali.

## Teknologi

Python · pandas · NumPy · scikit-learn · SciPy · matplotlib · seaborn · Jupyter

## Dataset

Transaksi bank sintetis yang mengacu pada dataset publik *Bank Transaction Dataset for Fraud Detection* (Kaggle). Salinan di folder `data/` telah disunting sehingga mengandung nilai kosong dan baris duplikat untuk keperluan latihan pembersihan data. Periksa lisensi dan atribusi pada halaman sumber sebelum membagikan ulang.

---

Dibuat oleh **M. Yaman**
