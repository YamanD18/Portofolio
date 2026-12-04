# Panduan Membangun Dashboard Power BI

> **Status:** dashboard hasil pengerjaan sudah tersedia di `SalesPerformance.pbix` (5 halaman) dan `SalesPerformance_Dashboard.pdf`. Dokumen ini adalah panduan yang dipakai untuk membangunnya.

## 1. Impor data
1. Power BI Desktop > **Get Data > Text/CSV**, impor 5 file dari folder `data/`: `fact_sales`, `dim_product`, `dim_customer`, `dim_branch`, `dim_date` (opsional `sales_clean_flat` jika ingin tabel datar).
2. Di Power Query: ubah `fact_sales[order_date]` dan `dim_date[date_key]` menjadi tipe **Date**; kolom Rp bertipe Whole Number.
3. Tutup & Terapkan.

## 2. Relasi (Model view) - skema bintang
| Dari (many) | Ke (one) | Kardinalitas |
|---|---|---|
| fact_sales[order_date] | dim_date[date_key] | * : 1, single |
| fact_sales[product_id] | dim_product[product_id] | * : 1 |
| fact_sales[branch_id] | dim_branch[branch_id] | * : 1 |
| fact_sales[customer_id] | dim_customer[customer_id] | * : 1 |

Catatan: `customer_id = UNKNOWN` tidak punya pasangan di dim_customer (muncul sebagai (Blank)); itu disengaja. Tandai `dim_date` sebagai Date table (Table tools > Mark as date table > date_key). Urutkan `dim_date[bulan]` berdasarkan `bulan_no` (Column tools > Sort by column).

## 3. Ukuran DAX
Salin seluruh isi `DAX_Measures.dax` (Home > New measure satu per satu). Format: Total Sales/Profit = Currency (Rp), Margin/Share/Rate = Percentage 1 desimal.

## 4. Tema
View > Themes > Browse for themes > pilih `SalesBlue_theme.json` (biru, putih, hitam-navy).

## 5. Desain halaman (kanvas 16:9, 1280x720)
Latar putih; judul halaman font 24 bold navy di kiri atas (x=24,y=16). Slicer di baris atas (y=64, tinggi 48): **Tanggal** (Between), **Kategori** (dropdown), **Wilayah** (dropdown). Sinkronkan slicer ke semua halaman (View > Sync slicers).

**Halaman 1 - Overview**
| Visual | Posisi (x,y,w,h) | Isi |
|---|---|---|
| 6 Card | y=124, tiap 195x92 | Total Sales, Total Profit, Margin %, Total Orders, Units Sold, AOV |
| Line + column chart | 24,236,760,230 | Sumbu X: dim_date[bulan]; kolom: Total Sales; garis: Margin % |
| Bar chart | 800,236,456,230 | Total Sales per dim_product[kategori] |
| Column chart | 24,480,620,220 | Total Sales per dim_branch[wilayah] |
| Donut | 660,480,260,220 | Total Sales per sales_channel |
| Tabel kecil | 940,480,316,220 | Sales MoM % per bulan (conditional formatting hijau/merah) |

**Halaman 2 - Produk & Kategori:** Bar Top 10 produk (filter visual: Top N = 10 by Total Sales); scatter (X = Total Sales, Y = Margin %, Detail = nama_produk, warna = kategori) untuk melihat 'besar tapi tipis'; clustered bar Sales Share % vs Profit Share % per kategori; matriks kategori x bulan (heatmap conditional formatting).

**Halaman 3 - Wilayah:** Map/filled map (atau bar) Total Sales per provinsi; tabel kota: Sales, Profit, Margin %, AOV; bar AOV per wilayah.

**Halaman 4 - Pelanggan:** Card Customers, Repeat Rate %, Dormant Customers, Reseller Sales %; bar Sales per tipe_pelanggan; tabel Top 10 pelanggan (customer_id, nama, Total Sales, Total Orders); Pareto (line cumulative) - bisa memakai Quick measure 'Running total'.

**Halaman 5 - Profit & Diskon:** column Margin % per discount_pct; line Discount Rate % per bulan vs Margin %; waterfall Gross Sales > Diskon > HPP > Profit.

## 6. Pemeriksaan akhir (harus sama dengan Excel/SQL)
Total Sales **Rp 2.324.843.300** | Profit **Rp 506.155.400** | Margin **21,8%** | Orders **3.336** | Units **15.107** | Customers **584** | AOV **Rp 696.895**.
Tips estetika: sudut kartu membulat, bayangan halus, hanya 2-3 warna biru + aksen kuning untuk penanda, judul visual berupa kalimat insight singkat.
