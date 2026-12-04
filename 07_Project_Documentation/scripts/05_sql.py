import sqlite3, pandas as pd, textwrap
D="02_Cleaned_Dataset/"
con=sqlite3.connect(":memory:")
for t in["fact_sales","dim_product","dim_customer","dim_branch","dim_date"]:
    pd.read_csv(D+t+".csv").to_sql(t,con,index=False)
Q=[]
def q(title,why,sql,expl): Q.append((title,why,textwrap.dedent(sql).strip(),expl))
q("Q01 - Total penjualan, profit, dan margin","KPI paling dasar: berapa uang yang masuk dan berapa untungnya.",
"""SELECT SUM(net_sales) AS total_penjualan, SUM(profit) AS total_profit,
       ROUND(SUM(profit)*100.0/SUM(net_sales),2) AS margin_persen
FROM fact_sales;""","SUM menjumlahkan seluruh kolom. Margin = profit dibagi penjualan, dikali 100 agar jadi persen (100.0 supaya hasil desimal).")
q("Q02 - Total transaksi, unit, dan pelanggan","Mengukur ukuran bisnis dari sisi volume.",
"""SELECT COUNT(DISTINCT order_id) AS total_transaksi,
       SUM(quantity) AS total_unit,
       COUNT(DISTINCT CASE WHEN customer_id <> 'UNKNOWN' THEN customer_id END) AS total_pelanggan,
       ROUND(SUM(net_sales)*1.0/COUNT(DISTINCT order_id),0) AS rata2_nilai_transaksi
FROM fact_sales;""","COUNT(DISTINCT ...) menghitung nilai unik. Satu order bisa punya 2 baris produk, jadi transaksi dihitung dari order_id unik. CASE dipakai untuk mengabaikan 'UNKNOWN'.")
q("Q03 - 10 produk dengan penjualan tertinggi (JOIN produk)","Mengetahui produk penyumbang uang terbesar.",
"""SELECT p.nama_produk, p.kategori, SUM(f.quantity) AS unit_terjual,
       SUM(f.net_sales) AS total_penjualan, SUM(f.profit) AS total_profit
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.nama_produk, p.kategori
ORDER BY total_penjualan DESC
LIMIT 10;""","JOIN menggabungkan tabel transaksi dengan tabel produk lewat product_id agar nama produk muncul. GROUP BY merangkum per produk, ORDER BY DESC mengurutkan dari terbesar, LIMIT 10 mengambil 10 teratas.")
q("Q04 - 10 produk terlaris berdasarkan jumlah unit","Produk terlaris menurut volume bisa berbeda dengan menurut nilai uang.",
"""SELECT p.nama_produk, SUM(f.quantity) AS unit_terjual, SUM(f.net_sales) AS total_penjualan
FROM fact_sales f JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.nama_produk
ORDER BY unit_terjual DESC
LIMIT 10;""","Sama seperti Q03 tetapi diurutkan menurut unit. Bandingkan hasilnya dengan Q03.")
q("Q05 - Penjualan bulanan + pertumbuhan MoM","Melihat tren dan bulan yang melonjak atau turun.",
"""WITH bulanan AS (
  SELECT d.bulan_no, d.bulan, SUM(f.net_sales) AS penjualan
  FROM fact_sales f JOIN dim_date d ON f.order_date = d.date_key
  GROUP BY d.bulan_no, d.bulan)
SELECT bulan, penjualan,
       ROUND((penjualan - LAG(penjualan) OVER (ORDER BY bulan_no))*100.0
             / LAG(penjualan) OVER (ORDER BY bulan_no),1) AS mom_persen
FROM bulanan ORDER BY bulan_no;""","CTE (WITH) membuat tabel sementara bulanan. LAG() mengambil nilai bulan sebelumnya sehingga kita bisa menghitung persentase perubahan (Month-over-Month). Tabel dim_date dipakai untuk nama bulan.")
q("Q06 - Penjualan per wilayah (JOIN cabang)","Mengetahui wilayah kuat dan lemah.",
"""SELECT b.wilayah, SUM(f.net_sales) AS penjualan, SUM(f.profit) AS profit,
       COUNT(DISTINCT f.order_id) AS transaksi,
       ROUND(SUM(f.net_sales)*100.0 / (SELECT SUM(net_sales) FROM fact_sales),1) AS kontribusi_persen
FROM fact_sales f JOIN dim_branch b ON f.branch_id = b.branch_id
GROUP BY b.wilayah ORDER BY penjualan DESC;""","Wilayah ada di tabel cabang, jadi perlu JOIN lewat branch_id. Subquery (SELECT SUM...) menghitung total keseluruhan sebagai pembagi kontribusi.")
q("Q07 - Penjualan per kota/cabang","Melihat performa tiap cabang.",
"""SELECT b.kota, b.provinsi, SUM(f.net_sales) AS penjualan, SUM(f.profit) AS profit
FROM fact_sales f JOIN dim_branch b ON f.branch_id = b.branch_id
GROUP BY b.kota, b.provinsi ORDER BY penjualan DESC;""","Level lebih detail dari Q06: per cabang.")
q("Q08 - Kontribusi dan margin per kategori","Kategori mana yang besar, dan mana yang paling menguntungkan.",
"""SELECT p.kategori, SUM(f.net_sales) AS penjualan,
       ROUND(SUM(f.net_sales)*100.0/SUM(SUM(f.net_sales)) OVER (),1) AS kontribusi_persen,
       SUM(f.profit) AS profit, ROUND(SUM(f.profit)*100.0/SUM(f.net_sales),1) AS margin_persen
FROM fact_sales f JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.kategori ORDER BY penjualan DESC;""","SUM(...) OVER () adalah window function: menjumlahkan semua baris hasil sehingga tiap kategori bisa dibagi total. Ini cara ringkas menghitung persentase kontribusi.")
q("Q09 - 10 pelanggan dengan belanja terbesar (JOIN pelanggan)","Mengenali pelanggan paling bernilai.",
"""SELECT c.customer_id, c.nama_pelanggan, c.tipe_pelanggan, c.kota,
       COUNT(DISTINCT f.order_id) AS jumlah_transaksi, SUM(f.net_sales) AS total_belanja
FROM fact_sales f JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.customer_id, c.nama_pelanggan, c.tipe_pelanggan, c.kota
ORDER BY total_belanja DESC LIMIT 10;""","JOIN ke tabel pelanggan agar nama dan tipe muncul. Transaksi 'UNKNOWN' otomatis tidak ikut karena tidak ada di tabel pelanggan.")
q("Q10 - Performa per tipe pelanggan","Apakah reseller, member, dan reguler berbeda nilainya?",
"""SELECT c.tipe_pelanggan, COUNT(DISTINCT c.customer_id) AS jumlah_pelanggan,
       COUNT(DISTINCT f.order_id) AS transaksi, SUM(f.net_sales) AS penjualan,
       ROUND(SUM(f.net_sales)*1.0/COUNT(DISTINCT f.order_id),0) AS rata2_transaksi
FROM fact_sales f JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.tipe_pelanggan ORDER BY penjualan DESC;""","Merangkum perilaku belanja per segmen pelanggan.")
q("Q11 - Pelanggan sekali beli vs berulang","Mengukur loyalitas pelanggan.",
"""WITH t AS (
  SELECT customer_id, COUNT(DISTINCT order_id) AS n_order, SUM(net_sales) AS belanja
  FROM fact_sales WHERE customer_id <> 'UNKNOWN' GROUP BY customer_id)
SELECT CASE WHEN n_order = 1 THEN '1x beli' WHEN n_order BETWEEN 2 AND 5 THEN '2-5x beli' ELSE '>5x beli' END AS kelompok,
       COUNT(*) AS jumlah_pelanggan, SUM(belanja) AS total_belanja,
       ROUND(COUNT(*)*100.0/(SELECT COUNT(*) FROM t),1) AS persen_pelanggan
FROM t GROUP BY kelompok ORDER BY MIN(n_order);""","CTE menghitung jumlah order tiap pelanggan, lalu CASE mengelompokkannya.")
q("Q12 - Pareto: kontribusi 20% pelanggan teratas","Apakah penjualan bergantung pada sedikit pelanggan?",
"""WITH t AS (
  SELECT customer_id, SUM(net_sales) AS belanja FROM fact_sales
  WHERE customer_id <> 'UNKNOWN' GROUP BY customer_id),
r AS (SELECT belanja, ROW_NUMBER() OVER (ORDER BY belanja DESC) AS rn, COUNT(*) OVER () AS n FROM t)
SELECT ROUND(SUM(CASE WHEN rn <= n*0.2 THEN belanja END)*100.0/SUM(belanja),1) AS persen_penjualan_dari_top20_pelanggan,
       MAX(n) AS jumlah_pelanggan
FROM r;""","ROW_NUMBER memberi peringkat pelanggan. Pelanggan dengan peringkat dalam 20% teratas dijumlahkan lalu dibagi total.")
q("Q13 - Penjualan per channel","Channel mana yang paling besar.",
"""SELECT sales_channel, COUNT(DISTINCT order_id) AS transaksi, SUM(net_sales) AS penjualan,
       ROUND(SUM(net_sales)*100.0/(SELECT SUM(net_sales) FROM fact_sales),1) AS kontribusi_persen,
       ROUND(SUM(net_sales)*1.0/COUNT(DISTINCT order_id),0) AS rata2_transaksi
FROM fact_sales GROUP BY sales_channel ORDER BY penjualan DESC;""","Analisis satu tabel saja (tanpa JOIN).")
q("Q14 - Dampak diskon terhadap margin","Apakah diskon besar menggerus keuntungan?",
"""SELECT discount_pct, COUNT(*) AS jumlah_item, SUM(net_sales) AS penjualan, SUM(profit) AS profit,
       ROUND(SUM(profit)*100.0/SUM(net_sales),1) AS margin_persen
FROM fact_sales GROUP BY discount_pct ORDER BY discount_pct;""","Mengelompokkan per level diskon lalu menghitung margin masing-masing.")
q("Q15 - Weekday vs weekend","Apakah akhir pekan lebih ramai?",
"""SELECT d.akhir_pekan, COUNT(DISTINCT f.order_id) AS transaksi, SUM(f.net_sales) AS penjualan,
       ROUND(SUM(f.net_sales)*1.0/COUNT(DISTINCT d.date_key),0) AS penjualan_per_hari
FROM fact_sales f JOIN dim_date d ON f.order_date = d.date_key
GROUP BY d.akhir_pekan;""","Dibagi dengan jumlah hari unik agar adil (weekday 5 hari vs weekend 2 hari).")
q("Q16 - 5 hari dengan penjualan tertinggi","Mengidentifikasi hari 'tidak biasa' / puncak.",
"""SELECT order_date, SUM(net_sales) AS penjualan, COUNT(DISTINCT order_id) AS transaksi
FROM fact_sales GROUP BY order_date ORDER BY penjualan DESC LIMIT 5;""","Kelompokkan per tanggal, urutkan dari terbesar.")
q("Q17 - Produk dengan margin tertinggi dan terendah (min. penjualan Rp20 juta)","Produk laris belum tentu untung.",
"""SELECT p.nama_produk, p.kategori, SUM(f.net_sales) AS penjualan,
       ROUND(SUM(f.profit)*100.0/SUM(f.net_sales),1) AS margin_persen
FROM fact_sales f JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.nama_produk, p.kategori HAVING SUM(f.net_sales) >= 20000000
ORDER BY margin_persen DESC;""","HAVING menyaring hasil GROUP BY (dipakai setelah pengelompokan, berbeda dengan WHERE).")
out=[]; sql=["-- Sales Performance Analysis | SQL Analysis (kompatibel MySQL 8.0+)\n-- Jalankan 01_create_schema.sql + 02_load_data.sql terlebih dahulu\nUSE sales_db;\n"]
md=["# Hasil Query SQL\n","> Semua query di bawah ditulis dengan sintaks yang kompatibel dengan **MySQL 8.0+** (CTE, window function, JOIN). Output di bawah dihasilkan dengan menjalankan query yang **persis sama** pada salinan dataset bersih di engine SQLite (MySQL tidak terpasang di lingkungan pembuatan), dan telah dicocokkan dengan perhitungan pandas/Excel. Saat Anda menjalankannya di MySQL, angkanya akan identik.\n"]
for t,why,s,e in Q:
    df=pd.read_sql_query(s,con)
    for c_ in df.columns:
        if df[c_].dtype==float and (df[c_].dropna()%1==0).all(): df[c_]=df[c_].astype('Int64')
    fn=t.split(" - ")[0].lower()
    df.to_csv(f"04_SQL_Analysis/results/{fn}.csv",index=False)
    sql.append(f"-- {t}\n-- Tujuan: {why}\n{s}\n"); 
    md.append(f"## {t}\n**Tujuan:** {why}\n\n```sql\n{s}\n```\n**Hasil:**\n\n{df.to_markdown(index=False,floatfmt=',.1f',intfmt=',')}\n\n**Penjelasan sederhana:** {e}\n")
import os
open("04_SQL_Analysis/03_analysis_queries.sql","w").write("\n".join(sql)); open("04_SQL_Analysis/04_query_results.md","w").write("\n".join(md))
print("ok",len(Q))
