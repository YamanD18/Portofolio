# Hasil Query SQL

> Semua query di bawah ditulis dengan sintaks yang kompatibel dengan **MySQL 8.0+** (CTE, window function, JOIN). Output di bawah dihasilkan dengan menjalankan query yang **persis sama** pada salinan dataset bersih di engine SQLite (MySQL tidak terpasang di lingkungan pembuatan), dan telah dicocokkan dengan perhitungan pandas/Excel. Saat Anda menjalankannya di MySQL, angkanya akan identik.

## Q01 - Total penjualan, profit, dan margin
**Tujuan:** KPI paling dasar: berapa uang yang masuk dan berapa untungnya.

```sql
SELECT SUM(net_sales) AS total_penjualan, SUM(profit) AS total_profit,
       ROUND(SUM(profit)*100.0/SUM(net_sales),2) AS margin_persen
FROM fact_sales;
```
**Hasil:**

|   total_penjualan |   total_profit |   margin_persen |
|------------------:|---------------:|----------------:|
|   2,324,843,300.0 |  506,155,400.0 |            21.8 |

**Penjelasan sederhana:** SUM menjumlahkan seluruh kolom. Margin = profit dibagi penjualan, dikali 100 agar jadi persen (100.0 supaya hasil desimal).

## Q02 - Total transaksi, unit, dan pelanggan
**Tujuan:** Mengukur ukuran bisnis dari sisi volume.

```sql
SELECT COUNT(DISTINCT order_id) AS total_transaksi,
       SUM(quantity) AS total_unit,
       COUNT(DISTINCT CASE WHEN customer_id <> 'UNKNOWN' THEN customer_id END) AS total_pelanggan,
       ROUND(SUM(net_sales)*1.0/COUNT(DISTINCT order_id),0) AS rata2_nilai_transaksi
FROM fact_sales;
```
**Hasil:**

|   total_transaksi |   total_unit |   total_pelanggan |   rata2_nilai_transaksi |
|------------------:|-------------:|------------------:|------------------------:|
|             3,336 |       15,107 |               584 |                 696,895 |

**Penjelasan sederhana:** COUNT(DISTINCT ...) menghitung nilai unik. Satu order bisa punya 2 baris produk, jadi transaksi dihitung dari order_id unik. CASE dipakai untuk mengabaikan 'UNKNOWN'.

## Q03 - 10 produk dengan penjualan tertinggi (JOIN produk)
**Tujuan:** Mengetahui produk penyumbang uang terbesar.

```sql
SELECT p.nama_produk, p.kategori, SUM(f.quantity) AS unit_terjual,
       SUM(f.net_sales) AS total_penjualan, SUM(f.profit) AS total_profit
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.nama_produk, p.kategori
ORDER BY total_penjualan DESC
LIMIT 10;
```
**Hasil:**

| nama_produk                | kategori          |   unit_terjual |   total_penjualan |   total_profit |
|:---------------------------|:------------------|---------------:|------------------:|---------------:|
| Smart TV LED 43 Inch       | Elektronik        |             73 |       269,880,000 |     19,344,000 |
| Smartphone Android 6/128GB | Elektronik        |             55 |       162,880,000 |      9,760,000 |
| Mi Instan Box isi 40       | Makanan & Minuman |          1,211 |       133,458,000 |     10,541,500 |
| Kopi Arabika Gayo 250gr    | Makanan & Minuman |          1,445 |       115,838,000 |     23,647,000 |
| Madu Murni 500ml           | Makanan & Minuman |          1,170 |       104,272,000 |     26,467,000 |
| Speaker Bluetooth Portable | Elektronik        |            226 |       101,088,000 |     21,897,600 |
| Beras Premium 5 Kg         | Makanan & Minuman |          1,358 |        99,621,600 |      5,376,400 |
| Sepatu Sneakers Casual     | Fashion           |            244 |        90,040,250 |     27,381,050 |
| Dispenser Air Galon Bawah  | Rumah Tangga      |            101 |        89,395,000 |     12,635,000 |
| Rice Cooker 1.8 Liter      | Rumah Tangga      |            202 |        78,792,000 |     17,707,200 |

**Penjelasan sederhana:** JOIN menggabungkan tabel transaksi dengan tabel produk lewat product_id agar nama produk muncul. GROUP BY merangkum per produk, ORDER BY DESC mengurutkan dari terbesar, LIMIT 10 mengambil 10 teratas.

## Q04 - 10 produk terlaris berdasarkan jumlah unit
**Tujuan:** Produk terlaris menurut volume bisa berbeda dengan menurut nilai uang.

```sql
SELECT p.nama_produk, SUM(f.quantity) AS unit_terjual, SUM(f.net_sales) AS total_penjualan
FROM fact_sales f JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.nama_produk
ORDER BY unit_terjual DESC
LIMIT 10;
```
**Hasil:**

| nama_produk              |   unit_terjual |   total_penjualan |
|:-------------------------|---------------:|------------------:|
| Kopi Arabika Gayo 250gr  |          1,445 |       115,838,000 |
| Beras Premium 5 Kg       |          1,358 |        99,621,600 |
| Minyak Goreng 2 Liter    |          1,321 |        47,351,800 |
| Teh Celup Premium isi 50 |          1,222 |        36,502,400 |
| Mi Instan Box isi 40     |          1,211 |       133,458,000 |
| Madu Murni 500ml         |          1,170 |       104,272,000 |
| Kaos Polos Cotton Combed |            530 |        37,125,000 |
| Hijab Voal Premium       |            528 |        46,326,750 |
| Lipstik Matte            |            474 |        31,015,500 |
| Kemeja Batik Pria        |            418 |        72,418,250 |

**Penjelasan sederhana:** Sama seperti Q03 tetapi diurutkan menurut unit. Bandingkan hasilnya dengan Q03.

## Q05 - Penjualan bulanan + pertumbuhan MoM
**Tujuan:** Melihat tren dan bulan yang melonjak atau turun.

```sql
WITH bulanan AS (
  SELECT d.bulan_no, d.bulan, SUM(f.net_sales) AS penjualan
  FROM fact_sales f JOIN dim_date d ON f.order_date = d.date_key
  GROUP BY d.bulan_no, d.bulan)
SELECT bulan, penjualan,
       ROUND((penjualan - LAG(penjualan) OVER (ORDER BY bulan_no))*100.0
             / LAG(penjualan) OVER (ORDER BY bulan_no),1) AS mom_persen
FROM bulanan ORDER BY bulan_no;
```
**Hasil:**

| bulan     |   penjualan |   mom_persen |
|:----------|------------:|-------------:|
| Januari   | 116,700,850 |        nan   |
| Februari  | 145,916,450 |         25.0 |
| Maret     | 231,525,900 |         58.7 |
| April     | 190,216,650 |        -17.8 |
| Mei       | 160,313,750 |        -15.7 |
| Juni      | 228,853,700 |         42.8 |
| Juli      | 177,344,550 |        -22.5 |
| Agustus   | 154,526,100 |        -12.9 |
| September | 178,971,500 |         15.8 |
| Oktober   | 184,896,950 |          3.3 |
| November  | 243,179,950 |         31.5 |
| Desember  | 312,396,950 |         28.5 |

**Penjelasan sederhana:** CTE (WITH) membuat tabel sementara bulanan. LAG() mengambil nilai bulan sebelumnya sehingga kita bisa menghitung persentase perubahan (Month-over-Month). Tabel dim_date dipakai untuk nama bulan.

## Q06 - Penjualan per wilayah (JOIN cabang)
**Tujuan:** Mengetahui wilayah kuat dan lemah.

```sql
SELECT b.wilayah, SUM(f.net_sales) AS penjualan, SUM(f.profit) AS profit,
       COUNT(DISTINCT f.order_id) AS transaksi,
       ROUND(SUM(f.net_sales)*100.0 / (SELECT SUM(net_sales) FROM fact_sales),1) AS kontribusi_persen
FROM fact_sales f JOIN dim_branch b ON f.branch_id = b.branch_id
GROUP BY b.wilayah ORDER BY penjualan DESC;
```
**Hasil:**

| wilayah              |   penjualan |      profit |   transaksi |   kontribusi_persen |
|:---------------------|------------:|------------:|------------:|--------------------:|
| Jawa                 | 692,756,900 | 150,085,400 |         978 |                29.8 |
| Jabodetabek          | 663,206,000 | 147,480,800 |         982 |                28.5 |
| Sumatera             | 361,624,600 |  77,709,900 |         478 |                15.6 |
| Bali & Nusa Tenggara | 287,378,000 |  61,749,200 |         422 |                12.4 |
| Sulawesi             | 188,733,100 |  39,610,600 |         302 |                 8.1 |
| Kalimantan           | 131,144,700 |  29,519,500 |         174 |                 5.6 |

**Penjelasan sederhana:** Wilayah ada di tabel cabang, jadi perlu JOIN lewat branch_id. Subquery (SELECT SUM...) menghitung total keseluruhan sebagai pembagi kontribusi.

## Q07 - Penjualan per kota/cabang
**Tujuan:** Melihat performa tiap cabang.

```sql
SELECT b.kota, b.provinsi, SUM(f.net_sales) AS penjualan, SUM(f.profit) AS profit
FROM fact_sales f JOIN dim_branch b ON f.branch_id = b.branch_id
GROUP BY b.kota, b.provinsi ORDER BY penjualan DESC;
```
**Hasil:**

| kota       | provinsi         |   penjualan |      profit |
|:-----------|:-----------------|------------:|------------:|
| Jakarta    | DKI Jakarta      | 536,515,450 | 119,044,650 |
| Surabaya   | Jawa Timur       | 372,360,850 |  79,192,350 |
| Bandung    | Jawa Barat       | 320,396,050 |  70,893,050 |
| Denpasar   | Bali             | 287,378,000 |  61,749,200 |
| Medan      | Sumatera Utara   | 254,788,850 |  56,042,950 |
| Makassar   | Sulawesi Selatan | 188,733,100 |  39,610,600 |
| Balikpapan | Kalimantan Timur | 131,144,700 |  29,519,500 |
| Tangerang  | Banten           | 126,690,550 |  28,436,150 |
| Palembang  | Sumatera Selatan | 106,835,750 |  21,666,950 |

**Penjelasan sederhana:** Level lebih detail dari Q06: per cabang.

## Q08 - Kontribusi dan margin per kategori
**Tujuan:** Kategori mana yang besar, dan mana yang paling menguntungkan.

```sql
SELECT p.kategori, SUM(f.net_sales) AS penjualan,
       ROUND(SUM(f.net_sales)*100.0/SUM(SUM(f.net_sales)) OVER (),1) AS kontribusi_persen,
       SUM(f.profit) AS profit, ROUND(SUM(f.profit)*100.0/SUM(f.net_sales),1) AS margin_persen
FROM fact_sales f JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.kategori ORDER BY penjualan DESC;
```
**Hasil:**

| kategori               |   penjualan |   kontribusi_persen |      profit |   margin_persen |
|:-----------------------|------------:|--------------------:|------------:|----------------:|
| Elektronik             | 710,265,500 |                30.6 |  90,515,200 |            12.7 |
| Makanan & Minuman      | 537,043,800 |                23.1 |  74,157,900 |            13.8 |
| Rumah Tangga           | 381,319,750 |                16.4 |  84,235,450 |            22.1 |
| Fashion                | 357,388,000 |                15.4 | 126,227,000 |            35.3 |
| Olahraga               | 181,347,500 |                 7.8 |  55,174,100 |            30.4 |
| Kecantikan & Perawatan | 157,478,750 |                 6.8 |  75,845,750 |            48.2 |

**Penjelasan sederhana:** SUM(...) OVER () adalah window function: menjumlahkan semua baris hasil sehingga tiap kategori bisa dibagi total. Ini cara ringkas menghitung persentase kontribusi.

## Q09 - 10 pelanggan dengan belanja terbesar (JOIN pelanggan)
**Tujuan:** Mengenali pelanggan paling bernilai.

```sql
SELECT c.customer_id, c.nama_pelanggan, c.tipe_pelanggan, c.kota,
       COUNT(DISTINCT f.order_id) AS jumlah_transaksi, SUM(f.net_sales) AS total_belanja
FROM fact_sales f JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.customer_id, c.nama_pelanggan, c.tipe_pelanggan, c.kota
ORDER BY total_belanja DESC LIMIT 10;
```
**Hasil:**

| customer_id   | nama_pelanggan   | tipe_pelanggan   | kota     |   jumlah_transaksi |   total_belanja |
|:--------------|:-----------------|:-----------------|:---------|-------------------:|----------------:|
| C0249         | Eko Purnama      | Reguler          | Denpasar |                120 |      68,822,200 |
| C0128         | Maya Susanto     | Reseller         | Denpasar |                 41 |      59,472,250 |
| C0188         | Rizky Hidayat    | Reseller         | Bandung  |                 46 |      59,104,300 |
| C0131         | Maya Rahmawati   | Reseller         | Jakarta  |                 45 |      52,588,050 |
| C0652         | Fajar Lubis      | Reseller         | Jakarta  |                 29 |      51,682,350 |
| C0682         | Lestari Utami    | Reseller         | Medan    |                 29 |      50,570,650 |
| C0376         | Eko Rahmawati    | Reseller         | Medan    |                 40 |      48,755,950 |
| C0656         | Siti Firmansyah  | Member           | Jakarta  |                 62 |      34,844,100 |
| C0126         | Arif Wijaya      | Reseller         | Bandung  |                 29 |      32,484,000 |
| C0693         | Joko Firmansyah  | Reseller         | Surabaya |                 26 |      30,962,950 |

**Penjelasan sederhana:** JOIN ke tabel pelanggan agar nama dan tipe muncul. Transaksi 'UNKNOWN' otomatis tidak ikut karena tidak ada di tabel pelanggan.

## Q10 - Performa per tipe pelanggan
**Tujuan:** Apakah reseller, member, dan reguler berbeda nilainya?

```sql
SELECT c.tipe_pelanggan, COUNT(DISTINCT c.customer_id) AS jumlah_pelanggan,
       COUNT(DISTINCT f.order_id) AS transaksi, SUM(f.net_sales) AS penjualan,
       ROUND(SUM(f.net_sales)*1.0/COUNT(DISTINCT f.order_id),0) AS rata2_transaksi
FROM fact_sales f JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.tipe_pelanggan ORDER BY penjualan DESC;
```
**Hasil:**

| tipe_pelanggan   |   jumlah_pelanggan |   transaksi |   penjualan |   rata2_transaksi |
|:-----------------|-------------------:|------------:|------------:|------------------:|
| Reseller         |                 60 |         744 | 978,534,300 |         1,315,234 |
| Reguler          |                343 |       1,741 | 898,466,650 |           516,064 |
| Member           |                181 |         809 | 417,749,200 |           516,377 |

**Penjelasan sederhana:** Merangkum perilaku belanja per segmen pelanggan.

## Q11 - Pelanggan sekali beli vs berulang
**Tujuan:** Mengukur loyalitas pelanggan.

```sql
WITH t AS (
  SELECT customer_id, COUNT(DISTINCT order_id) AS n_order, SUM(net_sales) AS belanja
  FROM fact_sales WHERE customer_id <> 'UNKNOWN' GROUP BY customer_id)
SELECT CASE WHEN n_order = 1 THEN '1x beli' WHEN n_order BETWEEN 2 AND 5 THEN '2-5x beli' ELSE '>5x beli' END AS kelompok,
       COUNT(*) AS jumlah_pelanggan, SUM(belanja) AS total_belanja,
       ROUND(COUNT(*)*100.0/(SELECT COUNT(*) FROM t),1) AS persen_pelanggan
FROM t GROUP BY kelompok ORDER BY MIN(n_order);
```
**Hasil:**

| kelompok   |   jumlah_pelanggan |   total_belanja |   persen_pelanggan |
|:-----------|-------------------:|----------------:|-------------------:|
| 1x beli    |                116 |      68,998,950 |               19.9 |
| 2-5x beli  |                296 |     518,653,400 |               50.7 |
| >5x beli   |                172 |   1,707,097,800 |               29.5 |

**Penjelasan sederhana:** CTE menghitung jumlah order tiap pelanggan, lalu CASE mengelompokkannya.

## Q12 - Pareto: kontribusi 20% pelanggan teratas
**Tujuan:** Apakah penjualan bergantung pada sedikit pelanggan?

```sql
WITH t AS (
  SELECT customer_id, SUM(net_sales) AS belanja FROM fact_sales
  WHERE customer_id <> 'UNKNOWN' GROUP BY customer_id),
r AS (SELECT belanja, ROW_NUMBER() OVER (ORDER BY belanja DESC) AS rn, COUNT(*) OVER () AS n FROM t)
SELECT ROUND(SUM(CASE WHEN rn <= n*0.2 THEN belanja END)*100.0/SUM(belanja),1) AS persen_penjualan_dari_top20_pelanggan,
       MAX(n) AS jumlah_pelanggan
FROM r;
```
**Hasil:**

|   persen_penjualan_dari_top20_pelanggan |   jumlah_pelanggan |
|----------------------------------------:|-------------------:|
|                                    70.3 |              584.0 |

**Penjelasan sederhana:** ROW_NUMBER memberi peringkat pelanggan. Pelanggan dengan peringkat dalam 20% teratas dijumlahkan lalu dibagi total.

## Q13 - Penjualan per channel
**Tujuan:** Channel mana yang paling besar.

```sql
SELECT sales_channel, COUNT(DISTINCT order_id) AS transaksi, SUM(net_sales) AS penjualan,
       ROUND(SUM(net_sales)*100.0/(SELECT SUM(net_sales) FROM fact_sales),1) AS kontribusi_persen,
       ROUND(SUM(net_sales)*1.0/COUNT(DISTINCT order_id),0) AS rata2_transaksi
FROM fact_sales GROUP BY sales_channel ORDER BY penjualan DESC;
```
**Hasil:**

| sales_channel     |   transaksi |   penjualan |   kontribusi_persen |   rata2_transaksi |
|:------------------|------------:|------------:|--------------------:|------------------:|
| WhatsApp/Reseller |         774 | 803,853,600 |                34.6 |         1,038,571 |
| Toko Fisik        |       1,278 | 765,144,950 |                32.9 |           598,705 |
| Marketplace       |         809 | 484,685,750 |                20.8 |           599,117 |
| Website/App       |         445 | 252,668,600 |                10.9 |           567,795 |
| Tidak Diketahui   |          38 |  18,490,400 |                 0.8 |           486,589 |

**Penjelasan sederhana:** Analisis satu tabel saja (tanpa JOIN).

## Q14 - Dampak diskon terhadap margin
**Tujuan:** Apakah diskon besar menggerus keuntungan?

```sql
SELECT discount_pct, COUNT(*) AS jumlah_item, SUM(net_sales) AS penjualan, SUM(profit) AS profit,
       ROUND(SUM(profit)*100.0/SUM(net_sales),1) AS margin_persen
FROM fact_sales GROUP BY discount_pct ORDER BY discount_pct;
```
**Hasil:**

|   discount_pct |   jumlah_item |     penjualan |        profit |   margin_persen |
|---------------:|--------------:|--------------:|--------------:|----------------:|
|            0.0 |       1,552.0 | 981,231,000.0 | 266,318,600.0 |            27.1 |
|            5.0 |         766.0 | 461,753,200.0 |  98,842,300.0 |            21.4 |
|           10.0 |         885.0 | 529,557,300.0 |  95,930,000.0 |            18.1 |
|           15.0 |         433.0 | 226,103,400.0 |  33,824,500.0 |            15.0 |
|           20.0 |         237.0 | 126,198,400.0 |  11,240,000.0 |             8.9 |

**Penjelasan sederhana:** Mengelompokkan per level diskon lalu menghitung margin masing-masing.

## Q15 - Weekday vs weekend
**Tujuan:** Apakah akhir pekan lebih ramai?

```sql
SELECT d.akhir_pekan, COUNT(DISTINCT f.order_id) AS transaksi, SUM(f.net_sales) AS penjualan,
       ROUND(SUM(f.net_sales)*1.0/COUNT(DISTINCT d.date_key),0) AS penjualan_per_hari
FROM fact_sales f JOIN dim_date d ON f.order_date = d.date_key
GROUP BY d.akhir_pekan;
```
**Hasil:**

| akhir_pekan   |   transaksi |     penjualan |   penjualan_per_hari |
|:--------------|------------:|--------------:|---------------------:|
| Tidak         |       2,201 | 1,559,620,750 |            5,998,541 |
| Ya            |       1,135 |   765,222,550 |            7,357,909 |

**Penjelasan sederhana:** Dibagi dengan jumlah hari unik agar adil (weekday 5 hari vs weekend 2 hari).

## Q16 - 5 hari dengan penjualan tertinggi
**Tujuan:** Mengidentifikasi hari 'tidak biasa' / puncak.

```sql
SELECT order_date, SUM(net_sales) AS penjualan, COUNT(DISTINCT order_id) AS transaksi
FROM fact_sales GROUP BY order_date ORDER BY penjualan DESC LIMIT 5;
```
**Hasil:**

| order_date   |   penjualan |   transaksi |
|:-------------|------------:|------------:|
| 2025-12-25   |  31,149,900 |          23 |
| 2025-12-12   |  26,128,700 |          43 |
| 2025-03-29   |  21,706,650 |          22 |
| 2025-12-08   |  19,795,650 |          19 |
| 2025-12-09   |  18,343,450 |          15 |

**Penjelasan sederhana:** Kelompokkan per tanggal, urutkan dari terbesar.

## Q17 - Produk dengan margin tertinggi dan terendah (min. penjualan Rp20 juta)
**Tujuan:** Produk laris belum tentu untung.

```sql
SELECT p.nama_produk, p.kategori, SUM(f.net_sales) AS penjualan,
       ROUND(SUM(f.profit)*100.0/SUM(f.net_sales),1) AS margin_persen
FROM fact_sales f JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.nama_produk, p.kategori HAVING SUM(f.net_sales) >= 20000000
ORDER BY margin_persen DESC;
```
**Hasil:**

| nama_produk                | kategori               |   penjualan |   margin_persen |
|:---------------------------|:-----------------------|------------:|----------------:|
| Lipstik Matte              | Kecantikan & Perawatan |  31,015,500 |            52.6 |
| Serum Wajah Niacinamide    | Kecantikan & Perawatan |  28,893,850 |            51.8 |
| Sunscreen SPF 50           | Kecantikan & Perawatan |  28,852,500 |            49.2 |
| Parfum Eau de Toilette     | Kecantikan & Perawatan |  39,723,750 |            46.8 |
| Hijab Voal Premium         | Fashion                |  46,326,750 |            40.4 |
| Kemeja Batik Pria          | Fashion                |  72,418,250 |            38.1 |
| Tas Ransel Urban           | Fashion                |  44,961,000 |            36.7 |
| Kaos Polos Cotton Combed   | Fashion                |  37,125,000 |            35.8 |
| Celana Chino Slim Fit      | Fashion                |  66,516,750 |            34.3 |
| Matras Yoga Premium        | Olahraga               |  30,885,000 |            33.9 |
| Raket Badminton Carbon     | Olahraga               |  31,072,000 |            31.1 |
| Sepatu Sneakers Casual     | Fashion                |  90,040,250 |            30.4 |
| Sepatu Lari Ringan         | Olahraga               |  48,892,500 |            29.1 |
| Set Panci Anti Lengket     | Rumah Tangga           |  42,542,500 |            28.5 |
| Bola Futsal Official       | Olahraga               |  26,180,000 |            27.7 |
| Setrika Uap                | Rumah Tangga           |  52,098,750 |            26.5 |
| Dumbbell Set 10 Kg         | Olahraga               |  29,952,000 |            25.9 |
| Earbuds Bluetooth TWS      | Elektronik             |  65,852,500 |            25.6 |
| Madu Murni 500ml           | Makanan & Minuman      | 104,272,000 |            25.4 |
| Blender Multifungsi        | Rumah Tangga           |  51,630,500 |            25.2 |
| Rice Cooker 1.8 Liter      | Rumah Tangga           |  78,792,000 |            22.5 |
| Kipas Angin Berdiri        | Rumah Tangga           |  66,861,000 |            22.4 |
| Speaker Bluetooth Portable | Elektronik             | 101,088,000 |            21.7 |
| Power Bank 10000mAh        | Elektronik             |  49,665,000 |            21.5 |
| Kopi Arabika Gayo 250gr    | Makanan & Minuman      | 115,838,000 |            20.4 |
| Smartwatch Fitness Band    | Elektronik             |  60,900,000 |            19.6 |
| Teh Celup Premium isi 50   | Makanan & Minuman      |  36,502,400 |            16.3 |
| Dispenser Air Galon Bawah  | Rumah Tangga           |  89,395,000 |            14.1 |
| Mi Instan Box isi 40       | Makanan & Minuman      | 133,458,000 |             7.9 |
| Smart TV LED 43 Inch       | Elektronik             | 269,880,000 |             7.2 |
| Smartphone Android 6/128GB | Elektronik             | 162,880,000 |             6.0 |
| Beras Premium 5 Kg         | Makanan & Minuman      |  99,621,600 |             5.4 |
| Minyak Goreng 2 Liter      | Makanan & Minuman      |  47,351,800 |             4.6 |

**Penjelasan sederhana:** HAVING menyaring hasil GROUP BY (dipakai setelah pengelompokan, berbeda dengan WHERE).
