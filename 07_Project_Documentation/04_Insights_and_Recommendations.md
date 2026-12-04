# Insight & Business Recommendations

Semua angka berasal dari `sales_clean_flat.csv` (lihat `03_Business_Questions_and_Answers.md` untuk bukti per pertanyaan).

## 1. Key Findings
- Total penjualan **Rp 2.324.843.300**, profit **Rp 506.155.400** (margin 21,8%); 3.336 transaksi; 584 pelanggan; AOV Rp 696.895.
- Puncak penjualan Desember (Rp 312.396.950); terendah Januari (Rp 116.700.850). Semester 2 lebih tinggi 16,6% dari semester 1. Nov-Des = 23,9% omzet.
- Elektronik kategori terbesar (30,6% penjualan) namun margin hanya 12,7%; Fashion memberi profit terbesar (24,9%); Kecantikan margin tertinggi (48,2%).
- Jawa (29,8%) dan Jabodetabek (28,5%) = 58,3% penjualan. Sumatera/Kalimantan AOV tertinggi.
- WhatsApp/Reseller kanal terbesar (34,6% dari penjualan).
- Reseller 10,3% pelanggan = 42,6% penjualan; 20% pelanggan teratas = 70,3%.

## 2. Business Insights
- **Omzet dan profit tidak sejalan:** margin Nov-Des 19,1% vs 22,6% Jan-Okt karena tingkat diskon melonjak (sekitar 9% vs 5%).
- **Lonjakan Juni berasal dari reseller** (49% penjualan Juni), bukan musiman konsumen.
- **Akhir pekan dan tanggal 25-28** lebih ramai (akhir pekan 23% lebih tinggi per hari).
- **Loyalitas baik** (80,1% pelanggan repeat) tetapi 190 pelanggan tidak aktif sejak sebelum Oktober.

## 3. Business Problems
1. Diskon besar menggerus margin (diskon 20% -> margin 8,9% vs 27,1% tanpa diskon).
2. Ketergantungan musiman: Nov-Des hampir 24% omzet.
3. Konsentrasi pelanggan: top 20% = 70,3%; reseller sangat dominan.
4. Penjualan terpusat di Jawa/Jabodetabek; Kalimantan & Sulawesi hanya 14%.
5. 190 pelanggan dormant (nilai historis Rp 278.510.750).
6. Kualitas data input: sekitar 29% tanggal berformat tidak standar, 1% duplikat, 6% harga tersimpan sebagai teks -> perlu validasi input di POS.

## 4. Business Recommendations
| # | Rekomendasi | Alasan & bukti | Estimasi dampak (asumsi) |
|---|---|---|---|
| 1 | Batasi diskon >=15% hanya untuk kategori margin tinggi; gunakan bundling untuk Elektronik | Margin turun 27,1% -> 8,9%; diskon >=15% = 15,2% penjualan tetapi 8,9% profit | *Simulasi:* menurunkan diskon 20% menjadi 10% pada baris yang kini 20% (gross Rp 157.748.000) menambah profit ±Rp 15.774.800 (3,1% dari profit) **jika volume tidak turun** (asumsi optimistis) |
| 2 | Program reseller bertingkat + account manager; kurangi risiko konsentrasi | Reseller 10,3% pelanggan = 42,6% penjualan; AOV Rp 1.315.234 | Menjaga basis omzet terbesar |
| 3 | Alihkan anggaran promosi ke Fashion & Kecantikan; bundling | Profit/rupiah tertinggi (35% & 48%) | Naiknya porsi kategori ini menaikkan margin total |
| 4 | Win-back personal untuk pelanggan dormant | 190 pelanggan, 47 di antaranya bernilai di atas median (Rp 193.257.950 historis) | *Simulasi:* jika 20% kembali dengan nilai historis rata-rata, ±Rp 38.651.590 |
| 5 | Kembangkan Kalimantan/Sulawesi & ratakan musiman (kampanye Q3) | Dua wilayah = 14% penjualan; Q3 turun dari Q2; Nov-Des 24% | Mengurangi risiko musiman |

## 5. Potential Business Opportunities
- Bundling lintas kategori (Rice Cooker + Set Panci; Smart TV + aksesori) untuk menaikkan item per transaksi (kini 1,16 jenis produk).
- Memperkuat Website/App (kanal terkecil, 10,9%) lewat kupon & program loyalitas.
- Event 'kampanye reseller Juni' tahunan & event Lebaran untuk Fashion/F&B.
- Free ongkir/paket hemat di Kalimantan (AOV tinggi, frekuensi rendah).
- Flash sale akhir pekan dan tanggal gajian.

*Catatan: simulasi bersifat ilustratif dan bergantung pada asumsi yang tertulis; bukan prediksi pasti.*
