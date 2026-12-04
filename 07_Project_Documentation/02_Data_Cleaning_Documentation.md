# Dokumentasi Data Cleaning

Proses dilakukan dengan dua cara yang hasilnya identik: **(1) Excel** (rumus pada sheet `Raw_Sales`, `Master_Produk`, `Ref_Mapping`; untuk belajar) dan **(2) Python** (`scripts/02_clean_data.py`; untuk otomatisasi & validasi silang). Total Net Sales hasil rumus Excel dari data mentah = hasil Python = **Rp 2.324.843.300** (lihat sheet `Validasi`).

## Ringkasan masalah & penanganan
| langkah   | masalah                                                              |   jumlah_ditemukan | penanganan                                                                                     |
|:----------|:---------------------------------------------------------------------|-------------------:|:-----------------------------------------------------------------------------------------------|
| 0         | Jumlah baris data mentah                                             |               3929 | Titik awal                                                                                     |
| 1a        | Kategori produk tidak konsisten (huruf/spasi/&)                      |                 12 | TRIM+LOWER lalu mapping ke 6 kategori baku                                                     |
| 1b        | Penulisan kota pelanggan tidak konsisten                             |                 60 | TRIM + PROPER                                                                                  |
| 1c        | Jenis kelamin pelanggan kosong                                       |                 22 | Diisi 'Tidak Diketahui'                                                                        |
| 2         | product_id huruf kecil / ada spasi                                   |                 15 | TRIM + UPPER                                                                                   |
| 3         | Baris duplikat persis (semua kolom sama)                             |                 40 | Dihapus, simpan kemunculan pertama                                                             |
| 4         | Format tanggal tidak seragam (dd/mm/yyyy, '12 Mar 2025')             |               1151 | Diparsing ke satu format yyyy-mm-dd                                                            |
| 5         | unit_price tersimpan sebagai teks 'Rp 1.250.000'                     |                231 | Hapus 'Rp', titik, spasi lalu ubah ke angka                                                    |
| 6a        | Quantity <=0 (negatif/nol)                                           |                 12 | Baris dihapus dari analisis (bukan penjualan valid)                                            |
| 6b        | Quantity outlier (>5 unit) pada barang harga >= Rp1 juta             |                  4 | Baris dihapus (dugaan salah input). Qty besar untuk barang murah/reseller TIDAK dianggap error |
| 7         | unit_price = 0 atau berbeda jauh dari harga master (salah ketik x10) |                 10 | Diganti dengan harga_jual dari master produk (INDEX/MATCH)                                     |
| 8a        | customer_id kosong                                                   |                 58 | Diisi 'UNKNOWN' (transaksi tetap valid)                                                        |
| 8b        | payment_method kosong                                                |                 77 | Diisi 'Tidak Diketahui'                                                                        |
| 8c        | discount_pct kosong                                                  |                115 | Diisi 0 (asumsi: tidak ada diskon)                                                             |
| 8d        | sales_channel kosong                                                 |                 38 | Diisi 'Tidak Diketahui'                                                                        |
| 9a        | Penulisan sales_channel tidak konsisten                              |                459 | TRIM+LOWER lalu mapping nilai baku                                                             |
| 9b        | Penulisan payment_method tidak konsisten                             |                455 | TRIM+LOWER lalu mapping nilai baku                                                             |
| 10        | Jumlah baris data bersih                                             |               3873 | 3929 - 40 duplikat - 16 qty tidak valid = 3873                                                 |

## Langkah di Excel (ikuti urutan ini)
1. **Buka sheet `Raw_Sales`.** Kolom A-J adalah data mentah; kolom L-W adalah kolom bantu berisi rumus.
2. **Missing values:** `=COUNTBLANK(A2:J2)` (kolom T). Filter T > 0. Atau tandai: Home > Find & Select > Go To Special > Blanks.
3. **ID produk:** `=UPPER(TRIM(D2))` (L) membuang spasi dan menyeragamkan huruf besar.
4. **Duplikat:** `=COUNTIFS($A$2:A2,A2,$B$2:B2,B2,$L$2:L2,L2,$E$2:E2,E2)` (M). Rentang yang 'bertambah' ($A$2:A2) membuat kemunculan pertama bernilai 1 dan salinannya 2. Alternatif manual: Data > Remove Duplicates.
5. **Format tanggal:** rumus panjang pada kolom N membaca tiga pola (yyyy-mm-dd, dd/mm/yyyy, '12 Mar 2025') lalu menyusun `DATE(tahun,bulan,hari)`.
6. **Tipe data harga:** `=IF(ISNUMBER(F2),F2,VALUE(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(F2,"Rp",""),".","")," ","")))` (O). Cek tipe data dengan `=ISNUMBER(F2)`.
7. **Nilai tidak wajar:** harga dibandingkan master `=INDEX(Master_Produk!$D:$D,MATCH(L2,Master_Produk!$A:$A,0))` (P) lalu `=IF(O2<>P2,"ANOMALI","OK")` (Q). Qty: `=IF(E2<=0,"INVALID",IF(AND(P2>=1000000,E2>5),"INVALID","OK"))` (R).
8. **Konsistensi kategori/channel/payment:** `TRIM` + tabel `Ref_Mapping` + `INDEX/MATCH` (kolom U, V) dan rumus `PROPER(TRIM(SUBSTITUTE(...)))` pada `Master_Produk!F`.
9. **Keputusan baris:** `=IF(M2>1,"HAPUS-DUPLIKAT",IF(R2="INVALID","HAPUS-QTY","SIMPAN"))` (S). Filter S = SIMPAN, lalu bandingkan dengan sheet `Clean_Sales`.
10. **Validasi:** sheet `Validasi` merekonsiliasi jumlah baris dan total penjualan (semua 'OK').

## Keputusan & asumsi (penting dicantumkan di portofolio)
- Harga anomali (0 atau x10) **diganti harga master** karena harga transaksi selalu mengikuti harga master; perbedaan diskon dicatat di kolom terpisah.
- Qty <= 0 dihapus (bukan penjualan). Qty > 5 pada barang >= Rp1 juta dianggap salah input dan dihapus. Qty besar pada barang murah **tidak** dihapus karena wajar untuk reseller.
- `customer_id` kosong diisi `UNKNOWN` (transaksi tetap masuk penjualan, tidak ikut analisis pelanggan). Diskon kosong diasumsikan 0.
- Penghapusan total 56 baris (1,4% dari data mentah) tidak mengubah pola utama analisis.
