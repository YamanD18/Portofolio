# Data Dictionary

Perusahaan fiktif: **PT Nusantara Retail Sejahtera**; periode **1 Jan - 31 Des 2025**. Data bersifat sintetis (dibangkitkan dengan seed tetap sehingga selalu reproducible) namun dirancang realistis.

## Ringkasan file
| File | Baris | Keterangan |
|---|---|---|
| raw_sales.csv | 3.929 | Data mentah transaksi (berisi masalah kualitas data) |
| raw_products.csv | 36 | Master produk mentah (kategori tidak konsisten) |
| raw_customers.csv | 700 | Pelanggan mentah (kota tidak konsisten, gender kosong) |
| raw_branches.csv | 9 | Cabang |
| fact_sales.csv | 3.873 | Fakta penjualan bersih |
| dim_product / dim_customer / dim_branch / dim_date | 36 / 700 / 9 / 365 | Dimensi |
| sales_clean_flat.csv | 3.873 | Tabel datar siap pakai |

## Kolom
| Tabel            | Kolom                                                                      | Tipe            | Deskripsi                                                                                        | Contoh               |
|:-----------------|:---------------------------------------------------------------------------|:----------------|:-------------------------------------------------------------------------------------------------|:---------------------|
| fact_sales       | order_id                                                                   | Teks            | Nomor invoice (INV-2025-xxxxx). 1 order bisa punya 1-2 baris produk                              | INV-2025-00001       |
| fact_sales       | line_no                                                                    | Angka           | Urutan baris produk dalam order                                                                  | 1                    |
| fact_sales       | order_date                                                                 | Teks yyyy-mm-dd | Tanggal transaksi (kunci ke dim_date.date_key)                                                   | 2025-01-01           |
| fact_sales       | customer_id                                                                | Teks            | ID pelanggan; 'UNKNOWN' jika kosong di data mentah                                               | C0611                |
| fact_sales       | product_id                                                                 | Teks            | ID produk (FK dim_product)                                                                       | P015                 |
| fact_sales       | branch_id                                                                  | Teks            | ID cabang (FK dim_branch)                                                                        | B03                  |
| fact_sales       | quantity                                                                   | Angka           | Jumlah unit terjual (>0)                                                                         | 2                    |
| fact_sales       | unit_price                                                                 | Angka (Rp)      | Harga satuan sebelum diskon (sama dengan master produk)                                          | 385000               |
| fact_sales       | discount_pct                                                               | Angka (%)       | Persentase diskon (0,5,10,15,20)                                                                 | 5                    |
| fact_sales       | gross_sales                                                                | Angka (Rp)      | quantity x unit_price                                                                            | 770000               |
| fact_sales       | discount_amount                                                            | Angka (Rp)      | gross_sales x discount_pct / 100                                                                 | 38500                |
| fact_sales       | net_sales                                                                  | Angka (Rp)      | Penjualan bersih = gross - diskon (dasar semua KPI penjualan)                                    | 731500               |
| fact_sales       | cogs                                                                       | Angka (Rp)      | Harga pokok penjualan = quantity x harga_pokok                                                   | ...                  |
| fact_sales       | profit                                                                     | Angka (Rp)      | net_sales - cogs                                                                                 | ...                  |
| fact_sales       | payment_method                                                             | Teks            | QRIS, Transfer Bank, E-Wallet, Kartu Kredit, Tunai, COD, Tidak Diketahui                         | QRIS                 |
| fact_sales       | sales_channel                                                              | Teks            | Toko Fisik, Marketplace, Website/App, WhatsApp/Reseller, Tidak Diketahui                         | Marketplace          |
| dim_product      | product_id                                                                 | Teks            | Kunci produk (P001-P036)                                                                         | P001                 |
| dim_product      | nama_produk                                                                | Teks            | Nama produk                                                                                      | Smart TV LED 43 Inch |
| dim_product      | kategori                                                                   | Teks            | 6 kategori baku                                                                                  | Elektronik           |
| dim_product      | harga_jual                                                                 | Angka (Rp)      | Harga jual resmi                                                                                 | 3900000              |
| dim_product      | harga_pokok                                                                | Angka (Rp)      | HPP per unit                                                                                     | 3400000              |
| dim_customer     | customer_id                                                                | Teks            | Kunci pelanggan (C0001-C0700)                                                                    | C0001                |
| dim_customer     | nama_pelanggan                                                             | Teks            | Nama (fiktif)                                                                                    | Budi Santoso         |
| dim_customer     | jenis_kelamin                                                              | Teks            | Laki-laki / Perempuan / Tidak Diketahui                                                          | Perempuan            |
| dim_customer     | tipe_pelanggan                                                             | Teks            | Reguler, Member, Reseller                                                                        | Member               |
| dim_customer     | kota                                                                       | Teks            | Kota domisili (sudah dirapikan)                                                                  | Bandung              |
| dim_customer     | tanggal_daftar                                                             | Tanggal         | Tanggal registrasi                                                                               | 2023-05-14           |
| dim_branch       | branch_id                                                                  | Teks            | Kunci cabang B01-B09                                                                             | B01                  |
| dim_branch       | nama_cabang / kota / provinsi / wilayah                                    | Teks            | Atribut lokasi; wilayah: Jabodetabek, Jawa, Sumatera, Sulawesi, Kalimantan, Bali & Nusa Tenggara | Jakarta              |
| dim_date         | date_key, tahun, bulan_no, bulan, kuartal, hari_ke, nama_hari, akhir_pekan | Campuran        | Kalender 1 Jan-31 Des 2025                                                                       | 2025-01-01           |
| sales_clean_flat | (gabungan)                                                                 | -               | Tabel datar: fact + atribut produk/pelanggan/cabang. Siap untuk Excel/Power BI cepat             |                      |

**Kolom raw_sales:** order_id, order_date (format campuran), customer_id, product_id, quantity, unit_price (kadang teks 'Rp 1.250.000'), discount_pct, payment_method, sales_channel, branch_id.
