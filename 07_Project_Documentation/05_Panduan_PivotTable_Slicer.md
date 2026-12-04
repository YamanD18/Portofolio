# Panduan Membuat PivotTable, Pivot Chart, dan Slicer (Excel)

Skrip tidak dapat membuat objek PivotTable/Slicer secara langsung, jadi lakukan langkah berikut (5-10 menit). Data sudah berupa Excel Table bernama **tblSales** pada sheet `Clean_Sales`.

1. Klik sel mana pun di `Clean_Sales` > **Insert > PivotTable** > From Table/Range `tblSales` > New Worksheet.
2. **Pivot 1 - Tren bulanan:** Rows = `Bulan_No` (lalu `Bulan`), Values = Sum of `Net_Sales`. Insert > PivotChart > Line.
3. **Pivot 2 - Kategori:** Rows = `Kategori`; Values = Sum of `Net_Sales`, Sum of `Profit`. Klik kanan nilai > Show Values As > % of Grand Total. PivotChart > Bar.
4. **Pivot 3 - Wilayah:** Rows = `Wilayah`; Values = Sum of `Net_Sales`. PivotChart > Column.
5. **Pivot 4 - Top 10 produk:** Rows = `Nama_Produk`; Values = Sum of `Net_Sales`; klik panah Row Labels > Value Filters > **Top 10**. 
6. **Transaksi unik:** gunakan Sum of `Flag_Order` (bukan Count) agar order dengan 2 baris tidak terhitung dua kali.
7. **Slicer:** pilih PivotTable > PivotTable Analyze > **Insert Slicer** > centang `Wilayah`, `Kategori`, `Bulan`. Hubungkan ke semua pivot: klik kanan slicer > **Report Connections**.
8. **Timeline (tanggal):** PivotTable Analyze > Insert Timeline > `Tanggal`.
9. Susun semua pivot chart + slicer pada satu sheet baru bernama `Pivot_Dashboard`. Cocokkan angkanya dengan sheet `Analisis` (total penjualan harus Rp 2.324.843.300).
