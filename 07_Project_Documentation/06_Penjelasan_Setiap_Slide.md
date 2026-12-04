# Penjelasan Setiap Slide (Skrip Presentasi)

Durasi: ±1,5 menit per slide (±20-25 menit). Teks di bawah juga tersimpan sebagai *speaker notes* di file PPTX.

## Slide 1 - Sales Performance Analysis
Selamat datang. Saya M. Yaman Darmawan. Ini project portofolio Data Analyst: menganalisis kinerja penjualan PT Nusantara Retail Sejahtera sepanjang 2025, dari data mentah sampai rekomendasi bisnis.

## Slide 2 - Project Overview
Project ini menjawab satu pertanyaan besar: apa yang mendorong dan menghambat penjualan, dan apa yang harus dilakukan. Alurnya lima tahap: data, cleaning, eksplorasi, dashboard, rekomendasi. Kotak alur bisa diklik untuk loncat ke slide terkait.

*Tips:* Tunjukkan alur sambil mengklik kotak navigasi.

## Slide 3 - Business Background
PT Nusantara Retail Sejahtera adalah ritel multi-kategori fiktif yang saya modelkan agar realistis. Perusahaan punya 9 cabang di 6 wilayah, 36 produk, dan 4 kanal penjualan. Manajemen ingin tahu apa yang menggerakkan penjualan agar bisa memutuskan promosi, stok, dan ekspansi.

## Slide 4 - Business Problems
Dari data saya menemukan empat masalah. Pertama margin turun saat Nov-Des karena diskon besar. Kedua penjualan menumpuk di akhir tahun. Ketiga ketergantungan pada sedikit pelanggan. Keempat sepertiga pelanggan tidak aktif. Setiap masalah ada angkanya.

## Slide 5 - Project Objectives
Ada enam tujuan analisis. Tiap tujuan dijawab oleh pertanyaan bisnis pada dokumen Q&A, sehingga tidak ada analisis tanpa tujuan.

## Slide 6 - Dataset Overview
Data berbentuk star schema: satu tabel fakta penjualan dan empat tabel dimensi. Data mentah 3.929 baris sengaja mengandung masalah kualitas yang wajar; data bersih 3.873 baris dipakai untuk semua analisis. Dataset ini sintetis tetapi dibuat realistis dan konsisten.

## Slide 7 - Data Cleaning Process
Cleaning dilakukan sistematis dan tercatat. Dari 3.929 baris, 40 duplikat dan 16 baris qty tidak valid dibuang, sisanya diperbaiki: format tanggal diseragamkan, harga teks diubah ke angka, nilai kosong diisi dengan aturan yang jelas. Semua langkah ada di Excel lengkap dengan rumus, dan 10 pemeriksaan validasi lulus.

*Tips:* Siap menjelaskan alasan setiap aturan cleaning, terutama mengapa qty besar reseller tidak dihapus.

## Slide 8 - Exploratory Data Analysis
Penjualan naik sepanjang tahun dan memuncak di Desember. Maret naik karena Lebaran dan Juni naik karena pesanan reseller. Di sisi wilayah, Jawa dan Jabodetabek menyumbang 58 persen. Margin antarwilayah hampir sama, jadi perbedaannya ada di volume.

## Slide 9 - Key Performance Indicators
Delapan KPI utama. Total penjualan Rp 2,32 miliar dengan profit Rp 506 juta, margin 21,8 persen. Rata-rata nilai transaksi sekitar Rp 697 ribu. Diskon yang diberikan total Rp 154,6 juta atau 6,2 persen dari penjualan kotor.

## Slide 10 - Dashboard Overview
Ini halaman Overview dashboard Power BI yang saya bangun: KPI, penjualan per kategori, channel, wilayah, tren bulanan dan pertumbuhan MoM, dengan filter tanggal, wilayah, dan kategori. Dashboard punya 5 halaman: Overview, Products & Categories, Region Analysis, Customer Analysis, dan Profit & Diskon. Angkanya sama dengan Excel, SQL, dan Python: Total Sales Rp 2.324,8 juta, profit Rp 506 juta, margin 21,8 persen. Saya juga membuat dashboard Excel interaktif dengan dropdown filter sebagai pembanding.

*Tips:* Jika ditanya soal Power BI: siap menjelaskan satu halaman Power BI secara rinci (model bintang, ukuran DAX seperti Margin % dan Sales MoM %) dan membandingkannya dengan dashboard Excel.

## Slide 11 - Business Questions & Answers
Dari 21 pertanyaan bisnis saya tampilkan enam sorotan. Semua jawaban dihitung dari dataset dan sama dengan angka di Excel dan SQL. Setiap pertanyaan lengkap dengan alasan, bukti, insight, dan rekomendasi ada di dokumen Q&A.

*Tips:* Siapkan jawaban mengapa jawaban dapat dipercaya: dihitung dari data, diverifikasi lewat Excel, SQL, dan Python.

## Slide 12 - Key Insights
Insight utama: omzet dan profit tidak sejalan. Elektronik 31 persen penjualan tapi hanya 18 persen profit. Fashion 15 persen penjualan tapi 25 persen profit. Artinya fokus pada rupiah penjualan saja bisa menyesatkan; kualitas penjualan lebih penting.

## Slide 13 - Business Recommendations
Lima rekomendasi, masing-masing dengan bukti. Satu: disiplin diskon. Dua: kelola reseller dan pelanggan besar. Tiga: dorong kategori profit tinggi. Empat: win-back pelanggan dormant. Lima: kembangkan wilayah di luar Jawa dan ratakan musiman. Simulasi dampak ada di dokumen insight dan jelas ditandai sebagai asumsi.

## Slide 14 - Conclusion
Kesimpulan: bisnis tumbuh sehat, semester 2 naik 16,6 persen, tapi kualitas pertumbuhan perlu dijaga. Margin, retensi, dan ketergantungan pada Q4 dan reseller adalah fokus berikutnya. Langkah lanjut: membangun dashboard Power BI, memantau KPI bulanan, dan menguji rekomendasi lewat uji coba kecil.

## Slide 15 - Skills & Tools Used
Ini keterampilan yang saya tunjukkan: Excel untuk cleaning, rumus, dan dashboard; SQL MySQL untuk JOIN, CTE, dan window function; Power BI untuk pemodelan dan DAX; Python untuk membuat dan memvalidasi data; serta storytelling bisnis lewat PowerPoint.

## Slide 16 - Terima Kasih
Terima kasih. Saya siap menjelaskan detail analisis, menjalankan query SQL, atau mendemokan dashboard. Silakan ajukan pertanyaan.


## Kemungkinan pertanyaan dosen/recruiter
- **Mengapa datanya sintetis?** Agar bisa dibagikan publik tanpa isu kerahasiaan dan memuat masalah kualitas data yang terkontrol; proses analisisnya sama dengan data nyata.
- **Mengapa Juni naik?** Porsi reseller 49% pada Juni (lihat Q5).
- **Mengapa baris dihapus?** Duplikat dan qty tidak valid; total 56 baris (1,4%), terdokumentasi di log cleaning.
- **Apa keterbatasannya?** Satu tahun data; tanpa data pesaing/biaya operasional; simulasi dampak bersifat asumsi.
