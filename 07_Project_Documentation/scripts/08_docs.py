import pandas as pd, json, shutil, os
M=json.load(open("07_Project_Documentation/metrics.json"))
f=pd.read_csv("02_Cleaned_Dataset/sales_clean_flat.csv"); log=pd.read_csv("02_Cleaned_Dataset/cleaning_log.csv")
def idn(n,d=0): return f"{n:,.{d}f}".replace(",","X").replace(".",",").replace("X",".")
def rp(n): return "Rp "+idn(n)
def pc(x,d=1): return idn(x*100,d)+"%"
D="07_Project_Documentation/"; P="05_PowerBI_Dashboard/"
tot=M["total"]; prof=M["profit"]
mo=M["months"]; nd=(mo["profit"][10]+mo["profit"][11])/(mo["sales"][10]+mo["sales"][11]); jo=sum(mo["profit"][:10])/sum(mo["sales"][:10])
g20=f[f.discount_pct==20].gross_sales.sum(); gain=g20*0.10
dorm_big=193257950
# ---------- data dictionary
dd=[("fact_sales","order_id","Teks","Nomor invoice (INV-2025-xxxxx). 1 order bisa punya 1-2 baris produk","INV-2025-00001"),
("fact_sales","line_no","Angka","Urutan baris produk dalam order","1"),("fact_sales","order_date","Teks yyyy-mm-dd","Tanggal transaksi (kunci ke dim_date.date_key)","2025-01-01"),
("fact_sales","customer_id","Teks","ID pelanggan; 'UNKNOWN' jika kosong di data mentah","C0611"),("fact_sales","product_id","Teks","ID produk (FK dim_product)","P015"),("fact_sales","branch_id","Teks","ID cabang (FK dim_branch)","B03"),
("fact_sales","quantity","Angka","Jumlah unit terjual (>0)","2"),("fact_sales","unit_price","Angka (Rp)","Harga satuan sebelum diskon (sama dengan master produk)","385000"),("fact_sales","discount_pct","Angka (%)","Persentase diskon (0,5,10,15,20)","5"),
("fact_sales","gross_sales","Angka (Rp)","quantity x unit_price","770000"),("fact_sales","discount_amount","Angka (Rp)","gross_sales x discount_pct / 100","38500"),("fact_sales","net_sales","Angka (Rp)","Penjualan bersih = gross - diskon (dasar semua KPI penjualan)","731500"),
("fact_sales","cogs","Angka (Rp)","Harga pokok penjualan = quantity x harga_pokok","..."),("fact_sales","profit","Angka (Rp)","net_sales - cogs","..."),("fact_sales","payment_method","Teks","QRIS, Transfer Bank, E-Wallet, Kartu Kredit, Tunai, COD, Tidak Diketahui","QRIS"),("fact_sales","sales_channel","Teks","Toko Fisik, Marketplace, Website/App, WhatsApp/Reseller, Tidak Diketahui","Marketplace"),
("dim_product","product_id","Teks","Kunci produk (P001-P036)","P001"),("dim_product","nama_produk","Teks","Nama produk","Smart TV LED 43 Inch"),("dim_product","kategori","Teks","6 kategori baku","Elektronik"),("dim_product","harga_jual","Angka (Rp)","Harga jual resmi","3900000"),("dim_product","harga_pokok","Angka (Rp)","HPP per unit","3400000"),
("dim_customer","customer_id","Teks","Kunci pelanggan (C0001-C0700)","C0001"),("dim_customer","nama_pelanggan","Teks","Nama (fiktif)","Budi Santoso"),("dim_customer","jenis_kelamin","Teks","Laki-laki / Perempuan / Tidak Diketahui","Perempuan"),("dim_customer","tipe_pelanggan","Teks","Reguler, Member, Reseller","Member"),("dim_customer","kota","Teks","Kota domisili (sudah dirapikan)","Bandung"),("dim_customer","tanggal_daftar","Tanggal","Tanggal registrasi","2023-05-14"),
("dim_branch","branch_id","Teks","Kunci cabang B01-B09","B01"),("dim_branch","nama_cabang / kota / provinsi / wilayah","Teks","Atribut lokasi; wilayah: Jabodetabek, Jawa, Sumatera, Sulawesi, Kalimantan, Bali & Nusa Tenggara","Jakarta"),
("dim_date","date_key, tahun, bulan_no, bulan, kuartal, hari_ke, nama_hari, akhir_pekan","Campuran","Kalender 1 Jan-31 Des 2025","2025-01-01"),
("sales_clean_flat","(gabungan)","-","Tabel datar: fact + atribut produk/pelanggan/cabang. Siap untuk Excel/Power BI cepat","")]
ddf=pd.DataFrame(dd,columns=["Tabel","Kolom","Tipe","Deskripsi","Contoh"]); ddf.to_csv("02_Cleaned_Dataset/data_dictionary.csv",index=False)
open(D+"01_Data_Dictionary.md","w").write("# Data Dictionary\n\nPerusahaan fiktif: **PT Nusantara Retail Sejahtera**; periode **1 Jan - 31 Des 2025**. Data bersifat sintetis (dibangkitkan dengan seed tetap sehingga selalu reproducible) namun dirancang realistis.\n\n## Ringkasan file\n| File | Baris | Keterangan |\n|---|---|---|\n| raw_sales.csv | 3.929 | Data mentah transaksi (berisi masalah kualitas data) |\n| raw_products.csv | 36 | Master produk mentah (kategori tidak konsisten) |\n| raw_customers.csv | 700 | Pelanggan mentah (kota tidak konsisten, gender kosong) |\n| raw_branches.csv | 9 | Cabang |\n| fact_sales.csv | 3.873 | Fakta penjualan bersih |\n| dim_product / dim_customer / dim_branch / dim_date | 36 / 700 / 9 / 365 | Dimensi |\n| sales_clean_flat.csv | 3.873 | Tabel datar siap pakai |\n\n## Kolom\n"+ddf.to_markdown(index=False)+"\n\n**Kolom raw_sales:** order_id, order_date (format campuran), customer_id, product_id, quantity, unit_price (kadang teks 'Rp 1.250.000'), discount_pct, payment_method, sales_channel, branch_id.\n")
# ---------- cleaning doc
issues=log.to_markdown(index=False)
open(D+"02_Data_Cleaning_Documentation.md","w").write(f"""# Dokumentasi Data Cleaning

Proses dilakukan dengan dua cara yang hasilnya identik: **(1) Excel** (rumus pada sheet `Raw_Sales`, `Master_Produk`, `Ref_Mapping`; untuk belajar) dan **(2) Python** (`scripts/02_clean_data.py`; untuk otomatisasi & validasi silang). Total Net Sales hasil rumus Excel dari data mentah = hasil Python = **{rp(tot)}** (lihat sheet `Validasi`).

## Ringkasan masalah & penanganan
{issues}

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
- Penghapusan total 56 baris ({pc(56/3929)} dari data mentah) tidak mengubah pola utama analisis.
""")
# ---------- pivot guide
open(D+"05_Panduan_PivotTable_Slicer.md","w").write("""# Panduan Membuat PivotTable, Pivot Chart, dan Slicer (Excel)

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
""")
# ---------- Power BI
for t in["fact_sales","dim_product","dim_customer","dim_branch","dim_date","sales_clean_flat"]:
    os.makedirs(P+"data",exist_ok=True); shutil.copy(f"02_Cleaned_Dataset/{t}.csv",P+f"data/{t}.csv")
json.dump({"name":"Sales Blue","dataColors":["#1F6FEB","#0B1F3A","#6FA8FF","#B9D3FA","#F59E0B","#6B7280","#3B82F6","#93C5FD"],"background":"#FFFFFF","foreground":"#0B1F3A","tableAccent":"#1F6FEB","good":"#16A34A","bad":"#DC2626","neutral":"#F59E0B","textClasses":{"title":{"fontFace":"Segoe UI Semibold","color":"#0B1F3A","fontSize":14},"label":{"fontFace":"Segoe UI","color":"#374151","fontSize":10},"callout":{"fontFace":"Segoe UI Semibold","color":"#0B1F3A","fontSize":28}}},open(P+"SalesBlue_theme.json","w"),indent=1)
dax='''// ===== Measures untuk Power BI (buat di tabel kosong "_Measures") =====
Total Sales = SUM(fact_sales[net_sales])
Total Profit = SUM(fact_sales[profit])
Margin % = DIVIDE([Total Profit], [Total Sales])
Total Orders = DISTINCTCOUNT(fact_sales[order_id])
Units Sold = SUM(fact_sales[quantity])
AOV = DIVIDE([Total Sales], [Total Orders])
Customers = CALCULATE(DISTINCTCOUNT(fact_sales[customer_id]), fact_sales[customer_id] <> "UNKNOWN")
Gross Sales = SUM(fact_sales[gross_sales])
Discount Rate % = DIVIDE(SUM(fact_sales[discount_amount]), [Gross Sales])
Sales LM = CALCULATE([Total Sales], DATEADD(dim_date[date_key], -1, MONTH))
Sales MoM % = DIVIDE([Total Sales] - [Sales LM], [Sales LM])
Sales Share % = DIVIDE([Total Sales], CALCULATE([Total Sales], ALLSELECTED()))
Profit Share % = DIVIDE([Total Profit], CALCULATE([Total Profit], ALLSELECTED()))
Product Rank = RANKX(ALL(dim_product[nama_produk]), [Total Sales], , DESC)
Orders per Customer = DIVIDE([Total Orders], [Customers])
Repeat Customers = COUNTROWS(FILTER(VALUES(fact_sales[customer_id]), fact_sales[customer_id] <> "UNKNOWN" && [Total Orders] > 1))
Repeat Rate % = DIVIDE([Repeat Customers], [Customers])
Last Order Date = MAX(fact_sales[order_date])
Days Since Last Order = DATEDIFF([Last Order Date], DATE(2025,12,31), DAY)
Dormant Customers = COUNTROWS(FILTER(VALUES(fact_sales[customer_id]), fact_sales[customer_id] <> "UNKNOWN" && [Days Since Last Order] > 90))
Reseller Sales % = DIVIDE(CALCULATE([Total Sales], dim_customer[tipe_pelanggan] = "Reseller"), [Total Sales])
'''
open(P+"DAX_Measures.dax","w").write(dax)
open(P+"README_PowerBI_Guide.md","w").write(f"""# Panduan Membangun Dashboard Power BI

> **Status jujur:** file `.pbix` tidak dapat dibuat di lingkungan pembuatan project ini (Power BI Desktop hanya tersedia di Windows). Folder ini berisi semua yang dibutuhkan agar Anda dapat membangunnya sendiri dalam sekitar 45-60 menit: data model-ready, tema, 20 ukuran DAX, relasi, dan tata letak per halaman. Dashboard Excel (`03_Excel_Analysis`) sudah jadi dan angkanya identik.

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
Total Sales **{rp(tot)}** | Profit **{rp(prof)}** | Margin **{pc(M['margin'])}** | Orders **{idn(M['orders'])}** | Units **{idn(M['units'])}** | Customers **{idn(M['customers'])}** | AOV **{rp(M['aov'])}**.
Tips estetika: sudut kartu membulat, bayangan halus, hanya 2-3 warna biru + aksen kuning untuk penanda, judul visual berupa kalimat insight singkat.
""")
# ---------- insights
open(D+"04_Insights_and_Recommendations.md","w").write(f"""# Insight & Business Recommendations

Semua angka berasal dari `sales_clean_flat.csv` (lihat `03_Business_Questions_and_Answers.md` untuk bukti per pertanyaan).

## 1. Key Findings
- Total penjualan **{rp(tot)}**, profit **{rp(prof)}** (margin {pc(M['margin'])}); {idn(M['orders'])} transaksi; {idn(M['customers'])} pelanggan; AOV {rp(M['aov'])}.
- Puncak penjualan Desember ({rp(M['dec'])}); terendah Januari ({rp(M['jan'])}). Semester 2 lebih tinggi {pc(M['h2']/M['h1']-1)} dari semester 1. Nov-Des = {pc(M['nd_share'])} omzet.
- Elektronik kategori terbesar (30,6% penjualan) namun margin hanya 12,7%; Fashion memberi profit terbesar (24,9%); Kecantikan margin tertinggi (48,2%).
- Jawa (29,8%) dan Jabodetabek (28,5%) = 58,3% penjualan. Sumatera/Kalimantan AOV tertinggi.
- WhatsApp/Reseller kanal terbesar ({pc(M['channel']['sales'][0]/tot)} dari penjualan).
- Reseller {pc(M['seg']['cust_share'][0])} pelanggan = {pc(M['seg']['sales_share'][0])} penjualan; 20% pelanggan teratas = {pc(M['top20'])}.

## 2. Business Insights
- **Omzet dan profit tidak sejalan:** margin Nov-Des {pc(nd)} vs {pc(jo)} Jan-Okt karena tingkat diskon melonjak (sekitar 9% vs 5%).
- **Lonjakan Juni berasal dari reseller** (49% penjualan Juni), bukan musiman konsumen.
- **Akhir pekan dan tanggal 25-28** lebih ramai (akhir pekan {pc(0.227,0)} lebih tinggi per hari).
- **Loyalitas baik** ({pc(M['repeat'])} pelanggan repeat) tetapi {M['dormant']} pelanggan tidak aktif sejak sebelum Oktober.

## 3. Business Problems
1. Diskon besar menggerus margin (diskon 20% -> margin 8,9% vs 27,1% tanpa diskon).
2. Ketergantungan musiman: Nov-Des hampir 24% omzet.
3. Konsentrasi pelanggan: top 20% = {pc(M['top20'])}; reseller sangat dominan.
4. Penjualan terpusat di Jawa/Jabodetabek; Kalimantan & Sulawesi hanya 14%.
5. {M['dormant']} pelanggan dormant (nilai historis {rp(M['dormant_val'])}).
6. Kualitas data input: sekitar 29% tanggal berformat tidak standar, 1% duplikat, 6% harga tersimpan sebagai teks -> perlu validasi input di POS.

## 4. Business Recommendations
| # | Rekomendasi | Alasan & bukti | Estimasi dampak (asumsi) |
|---|---|---|---|
| 1 | Batasi diskon >=15% hanya untuk kategori margin tinggi; gunakan bundling untuk Elektronik | Margin turun 27,1% -> 8,9%; diskon >=15% = 15,2% penjualan tetapi 8,9% profit | *Simulasi:* menurunkan diskon 20% menjadi 10% pada baris yang kini 20% (gross {rp(g20)}) menambah profit ±{rp(gain)} ({pc(gain/prof)} dari profit) **jika volume tidak turun** (asumsi optimistis) |
| 2 | Program reseller bertingkat + account manager; kurangi risiko konsentrasi | Reseller 10,3% pelanggan = 42,6% penjualan; AOV {rp(M['seg']['aov'][0])} | Menjaga basis omzet terbesar |
| 3 | Alihkan anggaran promosi ke Fashion & Kecantikan; bundling | Profit/rupiah tertinggi (35% & 48%) | Naiknya porsi kategori ini menaikkan margin total |
| 4 | Win-back personal untuk pelanggan dormant | {M['dormant']} pelanggan, {dorm_big and 47} di antaranya bernilai di atas median ({rp(dorm_big)} historis) | *Simulasi:* jika 20% kembali dengan nilai historis rata-rata, ±{rp(dorm_big*0.2)} |
| 5 | Kembangkan Kalimantan/Sulawesi & ratakan musiman (kampanye Q3) | Dua wilayah = 14% penjualan; Q3 turun dari Q2; Nov-Des 24% | Mengurangi risiko musiman |

## 5. Potential Business Opportunities
- Bundling lintas kategori (Rice Cooker + Set Panci; Smart TV + aksesori) untuk menaikkan item per transaksi (kini 1,16 jenis produk).
- Memperkuat Website/App (kanal terkecil, 10,9%) lewat kupon & program loyalitas.
- Event 'kampanye reseller Juni' tahunan & event Lebaran untuk Fashion/F&B.
- Free ongkir/paket hemat di Kalimantan (AOV tinggi, frekuensi rendah).
- Flash sale akhir pekan dan tanggal gajian.

*Catatan: simulasi bersifat ilustratif dan bergantung pada asumsi yang tertulis; bukan prediksi pasti.*
""")
# ---------- slide explanations
notes=json.load(open("06_PPT_Presentation/slide_notes.json"))
tips={2:"Tunjukkan alur sambil mengklik kotak navigasi.",10:"Jika ditanya soal Power BI: jelaskan bahwa file .pbix belum dibuat otomatis, tetapi model, DAX, dan layout sudah disiapkan; Anda dapat mendemokan dashboard Excel.",11:"Siapkan jawaban mengapa jawaban dapat dipercaya: dihitung dari data, diverifikasi lewat Excel, SQL, dan Python.",7:"Siap menjelaskan alasan setiap aturan cleaning, terutama mengapa qty besar reseller tidak dihapus."}
md=["# Penjelasan Setiap Slide (Skrip Presentasi)\n","Durasi: ±1,5 menit per slide (±20-25 menit). Teks di bawah juga tersimpan sebagai *speaker notes* di file PPTX.\n"]
for n in notes:
    md.append(f"## Slide {n['no']} - {n['title']}\n{n['notes']}\n"+(f"\n*Tips:* {tips[n['no']]}\n" if n['no'] in tips else ""))
md.append("\n## Kemungkinan pertanyaan dosen/recruiter\n- **Mengapa datanya sintetis?** Agar bisa dibagikan publik tanpa isu kerahasiaan dan memuat masalah kualitas data yang terkontrol; proses analisisnya sama dengan data nyata.\n- **Mengapa Juni naik?** Porsi reseller 49% pada Juni (lihat Q5).\n- **Mengapa baris dihapus?** Duplikat dan qty tidak valid; total 56 baris (1,4%), terdokumentasi di log cleaning.\n- **Apa keterbatasannya?** Satu tahun data; tanpa data pesaing/biaya operasional; simulasi dampak bersifat asumsi.\n")
open(D+"06_Penjelasan_Setiap_Slide.md","w").write("\n".join(md))
print("docs ok")
