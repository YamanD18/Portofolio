# Business Questions & Data-Driven Answers

Seluruh angka pada dokumen ini dihitung langsung dari `02_Cleaned_Dataset/sales_clean_flat.csv` (3.873 baris, 3.336 transaksi, periode 1 Jan - 31 Des 2025). Angka yang sama muncul di Excel (sheet Analisis), SQL (file `04_SQL_Analysis`), dan PPT. **Definisi:** *Penjualan* = Net Sales (setelah diskon); *Profit* = Net Sales - HPP; *Transaksi* = jumlah order_id unik.


---
## 1. Berapa total penjualan perusahaan?
**Mengapa penting:** Angka dasar untuk menilai skala bisnis dan menjadi pembanding target.

**Analisis yang digunakan:** SUM Net_Sales (Excel: Analisis!B4 | SQL: Q01).

**Hasil:** Total penjualan 2025 sebesar **Rp 2.324.843.300** (Rp 2,32 miliar), dengan profit **Rp 506.155.400** (margin 21,8%).

**Bukti:**

| Ukuran | Nilai |
|---|---|
| Gross sales | Rp 2.479.436.000 |
| Total diskon | Rp 154.592.700 (6,2% dari gross) |
| Net sales | Rp 2.324.843.300 |
| HPP | Rp 1.818.687.900 |
| Profit | Rp 506.155.400 |

**Insight:** Dari setiap Rp100 yang masuk, sekitar Rp22 menjadi profit. Diskon 'memakan' 6,2% dari potensi penjualan kotor.

**Rekomendasi bisnis:** Tetapkan target margin per kategori dan pantau diskon sebagai biaya, bukan sekadar alat promosi.


---
## 2. Berapa transaksi, produk terjual, pelanggan, dan rata-rata nilai transaksi?
**Mengapa penting:** Mengetahui volume dan 'ukuran keranjang' untuk strategi upsell.

**Analisis yang digunakan:** COUNT DISTINCT order_id, SUM Qty, COUNT DISTINCT customer (Excel: Analisis!B7:B12 | SQL: Q02).

**Hasil:** **3.336** transaksi, **15.107** unit terjual, **584** pelanggan teridentifikasi, rata-rata nilai transaksi **Rp 696.895**.

**Bukti:**

| KPI | Nilai |
|---|---|
| Transaksi | 3.336 |
| Unit terjual | 15.107 |
| Pelanggan aktif | 584 (dari 700 terdaftar = 83,4%) |
| AOV | Rp 696.895 |
| Item per transaksi | 1,16 baris produk (4,5 unit) |

**Insight:** Hanya 16,1% transaksi berisi 2 jenis produk; sisanya 1 jenis. Keranjang belanja relatif 'sempit'.

**Rekomendasi bisnis:** Dorong cross-sell (bundling produk pelengkap, mis. Rice Cooker + Set Panci) untuk menaikkan jumlah jenis produk per transaksi.


---
## 3. Pada bulan apa penjualan tertinggi dan terendah?
**Mengapa penting:** Menentukan periode puncak untuk perencanaan stok, tenaga kerja, dan promosi.

**Analisis yang digunakan:** GROUP BY bulan (Excel: Analisis!A16:G27 | SQL: Q05).

**Hasil:** Tertinggi: **Desember (Rp 312.396.950)**. Terendah: **Januari (Rp 116.700.850)**. Desember 2,7x lipat Januari (+168%).

**Bukti:**

| Bulan     | Penjualan (Rp)   | MoM    | Margin   |
|:----------|:-----------------|:-------|:---------|
| Januari   | 116.700.850      | -      | 24,3%    |
| Februari  | 145.916.450      | +25,0% | 23,8%    |
| Maret     | 231.525.900      | +58,7% | 22,5%    |
| April     | 190.216.650      | -17,8% | 22,0%    |
| Mei       | 160.313.750      | -15,7% | 23,1%    |
| Juni      | 228.853.700      | +42,8% | 22,2%    |
| Juli      | 177.344.550      | -22,5% | 21,8%    |
| Agustus   | 154.526.100      | -12,9% | 23,0%    |
| September | 178.971.500      | +15,8% | 22,8%    |
| Oktober   | 184.896.950      | +3,3%  | 21,7%    |
| November  | 243.179.950      | +31,5% | 18,9%    |
| Desember  | 312.396.950      | +28,5% | 19,3%    |

![Pada bulan apa penjualan tertinggi dan terendah?](charts/c01_tren_bulanan.png)

**Insight:** November-Desember menyumbang 23,9% penjualan tahunan (hanya 2 dari 12 bulan). Januari-Februari paling lemah.

**Rekomendasi bisnis:** Siapkan stok dan kapasitas logistik Q4 lebih awal; gunakan Januari-Februari untuk program pemacu permintaan (mis. kategori Olahraga yang relatif kuat di awal tahun).


---
## 4. Apakah penjualan meningkat atau menurun sepanjang tahun?
**Mengapa penting:** Menilai arah pertumbuhan bisnis.

**Analisis yang digunakan:** Perbandingan semester dan kuartal.

**Hasil:** Secara umum **meningkat**: semester 2 (Rp 1.251.316.000) lebih tinggi 16,6% dari semester 1 (Rp 1.073.527.300). Kuartal: Q1 Rp 494,1 juta, Q2 Rp 579,4 juta, Q3 Rp 510,8 juta, Q4 Rp 740,5 juta.

**Bukti:**

| Kuartal | Penjualan (Rp) | Perubahan QoQ |
|---|---|---|
| Q1 | 494.143.200 | - |
| Q2 | 579.384.100 | 17,3% |
| Q3 | 510.842.150 | -11,8% |
| Q4 | 740.473.850 | 45,0% |

**Insight:** Q3 sempat turun 11,8% setelah Q2, lalu Q4 melonjak 45,0%. Pertumbuhan sangat bergantung pada momen akhir tahun, bukan pertumbuhan organik yang stabil.

**Rekomendasi bisnis:** Bangun momen penjualan di Q3 (mis. 'back to school', gajian-mid-year) agar tidak terlalu bergantung pada Q4.


---
## 5. Apakah ada bulan dengan penjualan yang tidak biasa?
**Mengapa penting:** Anomali bisa berarti peluang yang bisa diulang atau risiko yang perlu dipahami.

**Analisis yang digunakan:** Perbandingan MoM, z-score bulanan, dan komposisi tipe pelanggan per bulan.

**Hasil:** Dua pola menonjol: (1) **Desember** tertinggi (z-score 2,25); (2) **Juni** melonjak 43% dari Mei dan hampir setara Maret (selisih -1,2%), padahal Juni bukan bulan perayaan. Penyebab Juni: porsi **reseller mencapai 49,0%** dari penjualan Juni (rata-rata bulan lain 40,8%).

**Bukti:**

| Bulan     | Penjualan (jt)   | Porsi Reseller   |
|:----------|:-----------------|:-----------------|
| Januari   | 116,7            | 40,4%            |
| Februari  | 145,9            | 39,9%            |
| Maret     | 231,5            | 46,5%            |
| April     | 190,2            | 41,6%            |
| Mei       | 160,3            | 41,7%            |
| Juni      | 228,9            | 49,0%            |
| Juli      | 177,3            | 37,3%            |
| Agustus   | 154,5            | 36,3%            |
| September | 179,0            | 43,5%            |
| Oktober   | 184,9            | 36,3%            |
| November  | 243,2            | 37,6%            |
| Desember  | 312,4            | 47,6%            |

**Insight:** Lonjakan Juni bukan musiman konsumen umum, melainkan didorong pesanan reseller. Maret (+59% MoM) berkaitan dengan persiapan Lebaran (Fashion 12,7% dari penjualan tahunan Fashion terjadi di Maret).

**Rekomendasi bisnis:** Jadikan Juni sebagai 'kampanye reseller' tahunan (mis. paket grosir semester). Pantau konsentrasi reseller karena penjualan bisa fluktuatif jika sedikit reseller berhenti.


---
## 6. Produk apa yang paling banyak terjual?
**Mengapa penting:** Volume tinggi mempengaruhi stok, gudang, dan logistik.

**Analisis yang digunakan:** SUM Qty per produk (SQL: Q04).

**Hasil:** **Kopi Arabika Gayo 250gr** terlaris menurut unit (1.445 unit), diikuti Beras Premium 5 Kg (1.358) dan Minyak Goreng 2 Liter (1.321).

**Bukti:**

| Produk                   | Kategori          |   Unit | Penjualan (Rp)   |
|:-------------------------|:------------------|-------:|:-----------------|
| Kopi Arabika Gayo 250gr  | Makanan & Minuman |  1.445 | 115.838.000      |
| Beras Premium 5 Kg       | Makanan & Minuman |  1.358 | 99.621.600       |
| Minyak Goreng 2 Liter    | Makanan & Minuman |  1.321 | 47.351.800       |
| Teh Celup Premium isi 50 | Makanan & Minuman |  1.222 | 36.502.400       |
| Mi Instan Box isi 40     | Makanan & Minuman |  1.211 | 133.458.000      |

**Insight:** Produk volume tertinggi seluruhnya kategori Makanan & Minuman (harga murah, perputaran cepat) - berbeda dengan produk penyumbang uang terbesar (Q7).

**Rekomendasi bisnis:** Jaga ketersediaan stok produk volume tinggi; gunakan sebagai 'traffic driver' untuk menarik pelanggan, lalu tawarkan produk bermargin lebih tinggi.


---
## 7. Produk apa yang memberi kontribusi penjualan terbesar?
**Mengapa penting:** Nilai uang menentukan prioritas fokus, bukan sekadar volume.

**Analisis yang digunakan:** SUM Net_Sales per produk + margin (Excel: Analisis!A49 | SQL: Q03).

**Hasil:** **Smart TV LED 43 Inch** (Rp 269.880.000, 11,6%) dan **Smartphone Android 6/128GB** (Rp 162.880.000, 7,0%). Tiga teratas = 24,4% dari total.

**Bukti:**

| Produk                     | Kategori          | Penjualan (Rp)   |    Unit | Margin   |
|:---------------------------|:------------------|:-----------------|--------:|:---------|
| Smart TV LED 43 Inch       | Elektronik        | 269.880.000      |  73     | 7,2%     |
| Smartphone Android 6/128GB | Elektronik        | 162.880.000      |  55     | 6,0%     |
| Mi Instan Box isi 40       | Makanan & Minuman | 133.458.000      |   1.211 | 7,9%     |
| Kopi Arabika Gayo 250gr    | Makanan & Minuman | 115.838.000      |   1.445 | 20,4%    |
| Madu Murni 500ml           | Makanan & Minuman | 104.272.000      |   1.17  | 25,4%    |
| Speaker Bluetooth Portable | Elektronik        | 101.088.000      | 226     | 21,7%    |
| Beras Premium 5 Kg         | Makanan & Minuman | 99.621.600       |   1.358 | 5,4%     |
| Sepatu Sneakers Casual     | Fashion           | 90.040.250       | 244     | 30,4%    |
| Dispenser Air Galon Bawah  | Rumah Tangga      | 89.395.000       | 101     | 14,1%    |
| Rice Cooker 1.8 Liter      | Rumah Tangga      | 78.792.000       | 202     | 22,5%    |

![Produk apa yang memberi kontribusi penjualan terbesar?](charts/c03_top10_produk.png)

**Insight:** Dua produk elektronik besar (TV & smartphone) bernilai tinggi tetapi margin hanya 7% dan 6%: ramai tetapi tipis keuntungannya.

**Rekomendasi bisnis:** Naikkan profit lewat paket (TV + soundbar/aksesori) dan negosiasi HPP dengan pemasok untuk produk besar.


---
## 8. Berapa produk yang menyumbang 80% penjualan?
**Mengapa penting:** Menentukan fokus portofolio (analisis ABC/Pareto).

**Analisis yang digunakan:** Cumulative share penjualan per produk.

**Hasil:** **21 dari 36 produk** (58%) menyumbang 80% penjualan.

**Bukti:**

| Kelompok   | % Penjualan   |
|:-----------|:--------------|
| Top 3      | 24,4%         |
| Top 10     | 53,6%         |
| Top 21     | 80,6%         |
| Seluruh 36 | 100%          |

**Insight:** Distribusi penjualan cukup merata (tidak terlalu timpang), tetapi ada ekor panjang produk bernilai kecil (Sabun Cuci Muka, Botol Minum, Shampoo masing-masing sekitar Rp14-15 juta).

**Rekomendasi bisnis:** Evaluasi produk ekor: bundling, naikkan visibilitas, atau pangkas SKU yang lambat dan bermargin rendah.


---
## 9. Kategori mana yang kontribusi penjualannya paling besar?
**Mengapa penting:** Menentukan kategori inti bisnis.

**Analisis yang digunakan:** GROUP BY kategori (Excel: Analisis!A32 | SQL: Q08).

**Hasil:** **Elektronik** terbesar (Rp 710.265.500; 30,6%), lalu Makanan & Minuman (23,1%) dan Rumah Tangga (16,4%).

**Bukti:**

| Kategori               | Penjualan (Rp)   | Kontribusi   |    Unit |
|:-----------------------|:-----------------|:-------------|--------:|
| Elektronik             | 710.265.500      | 30,6%        | 887     |
| Makanan & Minuman      | 537.043.800      | 23,1%        |   7.727 |
| Rumah Tangga           | 381.319.750      | 16,4%        |   1.007 |
| Fashion                | 357.388.000      | 15,4%        |   2.246 |
| Olahraga               | 181.347.500      | 7,8%         |   1.008 |
| Kecantikan & Perawatan | 157.478.750      | 6,8%         |   2.232 |

![Kategori mana yang kontribusi penjualannya paling besar?](charts/c02_kategori.png)

**Insight:** Elektronik dan Makanan & Minuman bersama menyumbang lebih dari separuh penjualan.

**Rekomendasi bisnis:** Pertahankan dua kategori ini sebagai 'mesin omzet', namun jangan abaikan kategori lain yang lebih menguntungkan (Q10).


---
## 10. Kategori produk apa yang paling menguntungkan?
**Mengapa penting:** Omzet besar belum tentu untung besar.

**Analisis yang digunakan:** Profit dan margin per kategori.

**Hasil:** Margin tertinggi: **Kecantikan & Perawatan (48,2%)**. Profit terbesar (nominal): **Fashion (Rp 126.227.000; 24,9% dari total profit)** meski hanya 15,4% dari penjualan. Elektronik terbesar penjualannya tapi margin hanya 12,7%.

**Bukti:**

| Kategori               | Profit (Rp)   | % dari profit   | % dari penjualan   | Margin   |
|:-----------------------|:--------------|:----------------|:-------------------|:---------|
| Fashion                | 126.227.000   | 24,9%           | 15,4%              | 35,3%    |
| Elektronik             | 90.515.200    | 17,9%           | 30,6%              | 12,7%    |
| Rumah Tangga           | 84.235.450    | 16,6%           | 16,4%              | 22,1%    |
| Kecantikan & Perawatan | 75.845.750    | 15,0%           | 6,8%               | 48,2%    |
| Makanan & Minuman      | 74.157.900    | 14,7%           | 23,1%              | 13,8%    |
| Olahraga               | 55.174.100    | 10,9%           | 7,8%               | 30,4%    |

**Insight:** Terdapat 'jurang' antara kontribusi penjualan dan kontribusi profit: Elektronik 31% penjualan tetapi 18% profit; Fashion 15% penjualan tetapi 25% profit.

**Rekomendasi bisnis:** Alihkan sebagian anggaran promosi ke Fashion dan Kecantikan (profit per rupiah penjualan paling tinggi), sambil menjaga Elektronik di volume yang sehat.


---
## 11. Wilayah mana yang menghasilkan penjualan tertinggi?
**Mengapa penting:** Menentukan prioritas investasi dan distribusi.

**Analisis yang digunakan:** GROUP BY wilayah (Excel: Analisis!A41 | SQL: Q06).

**Hasil:** **Jawa** (Rp 692.756.900; 29,8%) sedikit di atas **Jabodetabek** (28,5%). Keduanya = 58,3% penjualan nasional.

**Bukti:**

| Wilayah              | Penjualan (Rp)   | Kontribusi   |   AOV (Rp) | Margin   |
|:---------------------|:-----------------|:-------------|-----------:|:---------|
| Jawa                 | 692.756.900      | 29,8%        |    708.34  | 21,7%    |
| Jabodetabek          | 663.206.000      | 28,5%        |    675.363 | 22,2%    |
| Sumatera             | 361.624.600      | 15,6%        |    756.537 | 21,5%    |
| Bali & Nusa Tenggara | 287.378.000      | 12,4%        |    680.991 | 21,5%    |
| Sulawesi             | 188.733.100      | 8,1%         |    624.944 | 21,0%    |
| Kalimantan           | 131.144.700      | 5,6%         |    753.705 | 22,5%    |

![Wilayah mana yang menghasilkan penjualan tertinggi?](charts/c04_wilayah.png)

**Insight:** Penjualan terpusat di Pulau Jawa. Margin antarwilayah hampir sama (21,0% - 22,5%), sehingga perbedaan performa lebih ke volume, bukan efisiensi.

**Rekomendasi bisnis:** Fokus pertumbuhan di wilayah volume rendah (Sulawesi, Kalimantan) dengan program yang sesuai karakter lokal.


---
## 12. Cabang/kota mana yang terbaik dan terlemah?
**Mengapa penting:** Evaluasi kinerja cabang individual.

**Analisis yang digunakan:** GROUP BY kota (SQL: Q07).

**Hasil:** Terbaik **Jakarta** (Rp 536.515.450); terendah **Palembang** (Rp 106.835.750).

**Bukti:**

| Kota       | Penjualan (Rp)   | Profit (Rp)   |
|:-----------|:-----------------|:--------------|
| Jakarta    | 536.515.450      | 119.044.650   |
| Surabaya   | 372.360.850      | 79.192.350    |
| Bandung    | 320.396.050      | 70.893.050    |
| Denpasar   | 287.378.000      | 61.749.200    |
| Medan      | 254.788.850      | 56.042.950    |
| Makassar   | 188.733.100      | 39.610.600    |
| Balikpapan | 131.144.700      | 29.519.500    |
| Tangerang  | 126.690.550      | 28.436.150    |
| Palembang  | 106.835.750      | 21.666.950    |

**Insight:** Jakarta menyumbang 23,1% penjualan. Cabang Tangerang (Rp 126.690.550) dan Palembang (Rp 106.835.750) terendah.

**Rekomendasi bisnis:** Evaluasi potensi pasar Tangerang & Palembang (lokasi, promosi lokal, stok) sebelum menambah investasi.


---
## 13. Apakah ada wilayah dengan nilai transaksi tinggi tetapi volume kecil?
**Mengapa penting:** Menemukan pasar 'kecil tapi bernilai'.

**Analisis yang digunakan:** AOV per wilayah.

**Hasil:** **Sumatera** (Rp 756.537) dan **Kalimantan** (Rp 753.705) memiliki AOV tertinggi, sedangkan **Sulawesi** terendah (Rp 624.944). Kalimantan hanya 5,6% penjualan.

**Bukti:**

| Wilayah              |   AOV (Rp) |   Transaksi |
|:---------------------|-----------:|------------:|
| Sumatera             |    756.537 |         478 |
| Kalimantan           |    753.705 |         174 |
| Jawa                 |    708.34  |         978 |
| Bali & Nusa Tenggara |    680.991 |         422 |
| Jabodetabek          |    675.363 |         982 |
| Sulawesi             |    624.944 |         302 |

**Insight:** Kalimantan: transaksi sedikit tetapi bernilai tinggi -> pelanggan di sana cenderung belanja besar sekali beli (stok/ongkir mungkin menjadi pertimbangan).

**Rekomendasi bisnis:** Uji program gratis ongkir/paket hemat di Kalimantan untuk menambah frekuensi transaksi.


---
## 14. Channel penjualan mana yang paling besar?
**Mengapa penting:** Menentukan kanal yang perlu diperkuat.

**Analisis yang digunakan:** GROUP BY sales_channel (Excel: Analisis!A63 | SQL: Q13).

**Hasil:** **WhatsApp/Reseller** terbesar (Rp 803.853.600; 34,6%) dengan hanya 23,2% dari jumlah transaksi. Toko Fisik 32,9%, Marketplace 20,8%, Website/App 10,9%.

**Bukti:**

| Channel           | Penjualan (Rp)   |   Transaksi | Kontribusi   | AOV (Rp)   | Margin   |
|:------------------|:-----------------|------------:|:-------------|:-----------|:---------|
| WhatsApp/Reseller | 803.853.600      |     774     | 34,6%        | 1.038.571  | 21,7%    |
| Toko Fisik        | 765.144.950      |       1.278 | 32,9%        | 598.705    | 22,5%    |
| Marketplace       | 484.685.750      |     809     | 20,8%        | 599.117    | 21,0%    |
| Website/App       | 252.668.600      |     445     | 10,9%        | 567.795    | 21,4%    |
| Tidak Diketahui   | 18.490.400       |      38     | 0,8%         | 486.589    | 24,3%    |

![Channel penjualan mana yang paling besar?](charts/c05_channel_pelanggan.png)

**Insight:** Kanal digital milik sendiri (Website/App) paling kecil, padahal margin antarkanal relatif sama (21,0% - 24,3%).

**Rekomendasi bisnis:** Perkuat Website/App (kupon pengguna baru, program loyalitas) dan formalkan program reseller (harga tier, katalog digital).


---
## 15. Bagaimana perilaku belanja berdasarkan tipe pelanggan?
**Mengapa penting:** Segmentasi menentukan strategi retensi.

**Analisis yang digunakan:** GROUP BY tipe_pelanggan (SQL: Q10).

**Hasil:** **Reseller** hanya 10,3% dari pelanggan (60 orang) tetapi menyumbang **42,6%** penjualan; belanja per transaksi Rp 1.315.234 vs Rp 516.064 (Reguler).

**Bukti:**

| Tipe     |   Pelanggan | % Pelanggan   | % Penjualan   | AOV (Rp)   | Belanja/pelanggan (Rp)   |
|:---------|------------:|:--------------|:--------------|:-----------|:-------------------------|
| Reseller |          60 | 10,3%         | 42,6%         | 1.315.234  | 16.308.905               |
| Reguler  |         343 | 58,7%         | 39,2%         | 516.064    | 2.619.436                |
| Member   |         181 | 31,0%         | 18,2%         | 516.377    | 2.308.007                |

**Insight:** Member (181 pelanggan) belanja per transaksi sebanding Reguler (Rp 516.377 vs Rp 516.064) - status Member belum menaikkan nilai belanja.

**Rekomendasi bisnis:** Beri insentif Member yang menaikkan frekuensi/nilai (poin berjenjang), dan layani reseller dengan account manager.


---
## 16. Berapa persen pelanggan yang berbelanja lebih dari sekali?
**Mengapa penting:** Retensi lebih murah daripada akuisisi.

**Analisis yang digunakan:** Jumlah order per pelanggan (SQL: Q11).

**Hasil:** **80,1%** pelanggan berbelanja lebih dari sekali; 116 pelanggan (19,9%) hanya sekali.

**Bukti:**

| Kelompok   |   Pelanggan | Total belanja (Rp)   |   % Pelanggan |
|:-----------|------------:|:---------------------|--------------:|
| 1x beli    |         116 | 68.998.950           |          19.9 |
| 2-5x beli  |         296 | 518.653.400          |          50.7 |
| >5x beli   |         172 | 1.707.097.800        |          29.5 |

**Insight:** Pelanggan >5x beli adalah 29,5% pelanggan tetapi menghasilkan 74,4% penjualan pelanggan teridentifikasi.

**Rekomendasi bisnis:** Program 'beli kedua' (voucher setelah pembelian pertama) untuk memindahkan pelanggan 1x ke kelompok 2-5x.


---
## 17. Seberapa bergantung penjualan pada sedikit pelanggan?
**Mengapa penting:** Konsentrasi pelanggan adalah risiko bisnis.

**Analisis yang digunakan:** Analisis Pareto (SQL: Q12).

**Hasil:** 20% pelanggan teratas menghasilkan **70,3%** penjualan; 10 pelanggan teratas saja 21,3%.

**Bukti:**

| Customer   |   Jumlah order | Total belanja (Rp)   |
|:-----------|---------------:|:---------------------|
| C0249      |            120 | 68.822.200           |
| C0128      |             41 | 59.472.250           |
| C0188      |             46 | 59.104.300           |
| C0131      |             45 | 52.588.050           |
| C0652      |             29 | 51.682.350           |

![Seberapa bergantung penjualan pada sedikit pelanggan?](charts/c08_pareto_pelanggan.png)

**Insight:** Konsentrasi tinggi: kehilangan beberapa pelanggan besar akan terasa pada omzet.

**Rekomendasi bisnis:** Kelola pelanggan top (kunjungan, harga khusus, SLA) dan perbesar basis pelanggan menengah.


---
## 18. Bagaimana dampak diskon terhadap profit?
**Mengapa penting:** Diskon menaikkan volume tetapi menekan margin.

**Analisis yang digunakan:** Margin per level diskon (SQL: Q14).

**Hasil:** Margin turun dari **27,1%** (tanpa diskon) menjadi **8,9%** (diskon 20%). Transaksi diskon >=15% = 17,3% baris, 15,2% penjualan, tetapi hanya 8,9% profit.

**Bukti:**

|   Diskon % |    Item | Penjualan (Rp)   | Margin   |
|-----------:|--------:|:-----------------|:---------|
|          0 |   1.552 | 981.231.000      | 27,1%    |
|          5 | 766     | 461.753.200      | 21,4%    |
|         10 | 885     | 529.557.300      | 18,1%    |
|         15 | 433     | 226.103.400      | 15,0%    |
|         20 | 237     | 126.198.400      | 8,9%     |

![Bagaimana dampak diskon terhadap profit?](charts/c06_diskon_margin.png)

**Insight:** Pada Nov-Des tingkat diskon naik jadi 9,6%-8,8% (bulan lain sekitar 5,3%), margin turun ke 18,9%-19,3% dari 22,7%. Omzet Desember tertinggi, tetapi profit per rupiah penjualan terendah.

**Rekomendasi bisnis:** Batasi diskon >=15% hanya untuk produk dengan margin tinggi (Kecantikan, Fashion); untuk Elektronik pakai bundling/hadiah, bukan potongan harga.


---
## 19. Apakah akhir pekan atau tanggal gajian lebih ramai?
**Mengapa penting:** Menentukan jadwal promosi dan staf.

**Analisis yang digunakan:** Rata-rata penjualan per hari weekday vs weekend; porsi tanggal 25-28 (SQL: Q15).

**Hasil:** Rata-rata penjualan per hari **akhir pekan Rp 7.357.909** vs weekday Rp 5.998.541 (23% lebih tinggi). Tanggal 25-28 menyumbang 16,6% penjualan (hanya 4 dari ~30 hari = 13%).

**Bukti:**

| Hari puncak   | Penjualan (Rp)   |
|:--------------|:-----------------|
| 25 Dec 2025   | 31.149.900       |
| 12 Dec 2025   | 26.128.700       |
| 29 Mar 2025   | 21.706.650       |
| 08 Dec 2025   | 19.795.650       |
| 09 Dec 2025   | 18.343.450       |

**Insight:** Hari puncak: 25 Des, 12 Des (12.12), 29 Mar (jelang Lebaran). Pola gajian dan weekend nyata.

**Rekomendasi bisnis:** Jadwalkan flash sale pada akhir pekan dan tanggal 25-28; tambah staf toko/admin WA di jam & hari tersebut.


---
## 20. Pelanggan mana yang berisiko hilang (dormant)?
**Mengapa penting:** Win-back lebih murah daripada akuisisi baru.

**Analisis yang digunakan:** Pelanggan yang terakhir belanja sebelum 1 Okt 2025 (>90 hari tanpa transaksi).

**Hasil:** **190 pelanggan (32,5%)** tidak berbelanja sejak sebelum Oktober, dengan nilai belanja historis Rp 278.510.750 (12,1% penjualan pelanggan). **47 di antaranya** bernilai di atas median (Rp 193.257.950).

**Bukti:**

| Customer   |   Jumlah order | Total belanja (Rp)   | Terakhir belanja   |
|:-----------|---------------:|:---------------------|:-------------------|
| C0165      |             12 | 19.898.200           | 09 Sep 2025        |
| C0118      |              9 | 14.486.800           | 08 Aug 2025        |
| C0529      |              6 | 9.639.000            | 27 Jul 2025        |
| C0564      |              1 | 7.865.550            | 07 Jul 2025        |
| C0542      |              1 | 7.800.000            | 28 Jun 2025        |

**Insight:** Sekitar sepertiga basis pelanggan 'tidur', beberapa di antaranya pelanggan bernilai.

**Rekomendasi bisnis:** Kampanye win-back personal (WhatsApp) untuk pelanggan dormant bernilai tinggi dengan voucher terbatas waktu.


---
## 21. Strategi apa yang dapat dilakukan untuk meningkatkan penjualan?
**Mengapa penting:** Merangkum seluruh temuan menjadi tindakan.

**Analisis yang digunakan:** Sintesis Q1-Q20.

**Hasil:** Lima strategi prioritas (rinci di dokumen Insight & Rekomendasi): (1) optimalkan diskon, (2) perkuat reseller & loyalitas, (3) dorong kategori profit tinggi, (4) kembangkan wilayah di luar Jawa, (5) kurangi ketergantungan pada Q4.

**Bukti:**

| Strategi                     | Bukti                                      |
|:-----------------------------|:-------------------------------------------|
| Disiplin diskon              | Margin 27,1% -> 8,9% pada diskon 20%       |
| Program reseller & loyalitas | Reseller 10,3% pelanggan = 42,6% penjualan |
| Fokus kategori profit tinggi | Fashion 25% profit dari 15% penjualan      |
| Ekspansi wilayah             | Kalimantan & Sulawesi hanya 13,8%          |
| Ratakan musiman              | Nov-Des = 23,9% penjualan                  |

**Insight:** Pertumbuhan terbaik datang dari memperbaiki kualitas penjualan (margin, retensi) - bukan hanya menaikkan omzet.

**Rekomendasi bisnis:** Mulai dari tindakan berdampak cepat: batasi diskon, kampanye win-back, dan paket produk.
