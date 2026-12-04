# Sales Performance Analysis

Proyek portofolio Data Analyst: analisis kinerja penjualan perusahaan ritel fiktif **PT Nusantara Retail Sejahtera** (Januari–Desember 2025), dari data mentah sampai rekomendasi bisnis.

**Tools:** Excel · SQL (MySQL) · Power BI · Python (pandas) · PowerPoint

*English summary: end-to-end sales analysis project covering data cleaning (3,929 → 3,873 rows), SQL analysis, a 5-page Power BI dashboard, and business recommendations. The dataset is synthetic.*

![Power BI Overview](05_PowerBI_Dashboard/screenshots/page1_overview.png)
![Profit & Diskon](05_PowerBI_Dashboard/screenshots/page5_profit_diskon.png)

📄 [Dashboard (PDF)](05_PowerBI_Dashboard/SalesPerformance_Dashboard.pdf) · 📊 [Presentasi (PPTX)](06_PPT_Presentation/Sales_Performance_Analysis.pptx) · 📘 [21 Pertanyaan Bisnis](07_Project_Documentation/03_Business_Questions_and_Answers.md) · 💡 [Insight & Rekomendasi](07_Project_Documentation/04_Insights_and_Recommendations.md)

## Masalah Bisnis
Manajemen ingin tahu apa yang mendorong penjualan, di mana keuntungan bocor, dan ke mana bisnis harus bertumbuh.

## Hasil Utama
| KPI | Nilai |
|---|---|
| Total penjualan | Rp 2.324.843.300 |
| Profit / margin | Rp 506.155.400 / 21,8% |
| Transaksi / pelanggan | 3.336 / 584 |
| Rata-rata nilai transaksi | Rp 696.895 |

- Penjualan tertinggi di Desember; semester 2 naik 16,6% dibanding semester 1.
- **Diskon 20% menurunkan margin dari 27,1% menjadi 8,9%**; pada Elektronik dan Makanan & Minuman margin menjadi negatif.
- Elektronik = 30,6% penjualan tetapi hanya 17,9% profit; Fashion memberi profit terbesar.
- Reseller = 10,3% pelanggan tetapi sekitar 42% penjualan.
- 191 pelanggan tidak aktif lebih dari 90 hari.

## Rekomendasi
1. Batasi diskon ≥15% pada produk bermargin tinggi.
2. Program reseller bertingkat.
3. Dorong Fashion dan Kecantikan.
4. Kampanye win-back pelanggan dormant.
5. Kembangkan wilayah di luar Jawa dan ratakan musiman.

## Dataset
Data **sintetis** (dibuat dengan seed tetap) yang dirancang realistis. Raw: 3.929 baris transaksi dengan masalah kualitas data yang disengaja. Clean: 3.873 baris dalam skema bintang (`fact_sales` + 4 dimensi). Kamus data: `07_Project_Documentation/01_Data_Dictionary.md`.

## Proses
1. **Cleaning (Excel + Python):** tanggal berformat campuran, harga bertipe teks, duplikat, nilai kosong, anomali, penulisan tidak konsisten. 10 pemeriksaan validasi lulus.
2. **EDA & dashboard Excel:** sheet Analisis dan dashboard dengan filter dropdown.
3. **SQL:** 17 query (JOIN, CTE, window function) di `04_SQL_Analysis/`.
4. **Power BI:** model bintang, ukuran DAX, 5 halaman (`05_PowerBI_Dashboard/SalesPerformance.pbix`).
5. **Insight & presentasi.**

## Struktur Folder
```
01_Raw_Dataset/           data mentah
02_Cleaned_Dataset/       data bersih, log cleaning, kamus data
03_Excel_Analysis/        workbook: cleaning dengan rumus, analisis, dashboard
04_SQL_Analysis/          skema, load data, query, hasil
05_PowerBI_Dashboard/     .pbix, PDF, screenshot, DAX, tema
06_PPT_Presentation/      presentasi 16 slide
07_Project_Documentation/ dokumentasi, Q&A bisnis, insight, skrip Python
```

## Keterbatasan
- Data sintetis, satu tahun, tanpa biaya operasional.
- Query SQL ditulis kompatibel MySQL 8.0+.
- Simulasi dampak rekomendasi bersifat asumsi.
- Beberapa kerapian visual Power BI belum disempurnakan (lihat `05_PowerBI_Dashboard/CATATAN_REVIEW.md`).


## Kontak
M. Yaman Darmawan · linkedin.com/in/m-yaman-darmawan/ · yamandarmawan3@gmail.com