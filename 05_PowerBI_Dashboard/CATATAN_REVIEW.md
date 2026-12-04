# Catatan Review Dashboard Power BI

Angka pada semua halaman telah dicocokkan dengan Excel, SQL, dan Python (Total Sales Rp2.324.843.300, profit Rp506.155.400, margin 21,8%, 3.336 transaksi, 584 pelanggan).

## Definisi yang perlu diketahui
- **Dormant Customers = 191:** pelanggan dengan > 90 hari sejak order terakhir (dihitung per 31 Des 2025). Dokumen analisis memakai aturan "sebelum 1 Okt" sehingga hasilnya 190.
- **Reseller Sales % = 42,1%:** dibagi seluruh penjualan, termasuk transaksi tanpa ID pelanggan. Dokumen analisis memakai penjualan pelanggan teridentifikasi (42,6%).

## Keterbatasan visual yang diketahui (tidak diubah)
- Halaman 1: tabel MoM bertumpuk dengan judul grafik tren, dan baris Total (15,52%) tidak bermakna.
- Halaman 2: matriks kategori x bulan terpotong pada ekspor PDF.
- Halaman 4: `(Blank)` (transaksi tanpa ID pelanggan) masih tampil di grafik Pareto dan tipe pelanggan.
- Halaman 5: belum ada kartu KPI, matriks kategori x diskon, dan bar diskon per kategori (tersedia di panduan).
- Model masih memuat tabel `sales_clean_flat` yang tidak berelasi.
