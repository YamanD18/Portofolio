-- Sales Performance Analysis | SQL Analysis (kompatibel MySQL 8.0+)
-- Jalankan 01_create_schema.sql + 02_load_data.sql terlebih dahulu
USE sales_db;

-- Q01 - Total penjualan, profit, dan margin
-- Tujuan: KPI paling dasar: berapa uang yang masuk dan berapa untungnya.
SELECT SUM(net_sales) AS total_penjualan, SUM(profit) AS total_profit,
       ROUND(SUM(profit)*100.0/SUM(net_sales),2) AS margin_persen
FROM fact_sales;

-- Q02 - Total transaksi, unit, dan pelanggan
-- Tujuan: Mengukur ukuran bisnis dari sisi volume.
SELECT COUNT(DISTINCT order_id) AS total_transaksi,
       SUM(quantity) AS total_unit,
       COUNT(DISTINCT CASE WHEN customer_id <> 'UNKNOWN' THEN customer_id END) AS total_pelanggan,
       ROUND(SUM(net_sales)*1.0/COUNT(DISTINCT order_id),0) AS rata2_nilai_transaksi
FROM fact_sales;

-- Q03 - 10 produk dengan penjualan tertinggi (JOIN produk)
-- Tujuan: Mengetahui produk penyumbang uang terbesar.
SELECT p.nama_produk, p.kategori, SUM(f.quantity) AS unit_terjual,
       SUM(f.net_sales) AS total_penjualan, SUM(f.profit) AS total_profit
FROM fact_sales f
JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.nama_produk, p.kategori
ORDER BY total_penjualan DESC
LIMIT 10;

-- Q04 - 10 produk terlaris berdasarkan jumlah unit
-- Tujuan: Produk terlaris menurut volume bisa berbeda dengan menurut nilai uang.
SELECT p.nama_produk, SUM(f.quantity) AS unit_terjual, SUM(f.net_sales) AS total_penjualan
FROM fact_sales f JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.nama_produk
ORDER BY unit_terjual DESC
LIMIT 10;

-- Q05 - Penjualan bulanan + pertumbuhan MoM
-- Tujuan: Melihat tren dan bulan yang melonjak atau turun.
WITH bulanan AS (
  SELECT d.bulan_no, d.bulan, SUM(f.net_sales) AS penjualan
  FROM fact_sales f JOIN dim_date d ON f.order_date = d.date_key
  GROUP BY d.bulan_no, d.bulan)
SELECT bulan, penjualan,
       ROUND((penjualan - LAG(penjualan) OVER (ORDER BY bulan_no))*100.0
             / LAG(penjualan) OVER (ORDER BY bulan_no),1) AS mom_persen
FROM bulanan ORDER BY bulan_no;

-- Q06 - Penjualan per wilayah (JOIN cabang)
-- Tujuan: Mengetahui wilayah kuat dan lemah.
SELECT b.wilayah, SUM(f.net_sales) AS penjualan, SUM(f.profit) AS profit,
       COUNT(DISTINCT f.order_id) AS transaksi,
       ROUND(SUM(f.net_sales)*100.0 / (SELECT SUM(net_sales) FROM fact_sales),1) AS kontribusi_persen
FROM fact_sales f JOIN dim_branch b ON f.branch_id = b.branch_id
GROUP BY b.wilayah ORDER BY penjualan DESC;

-- Q07 - Penjualan per kota/cabang
-- Tujuan: Melihat performa tiap cabang.
SELECT b.kota, b.provinsi, SUM(f.net_sales) AS penjualan, SUM(f.profit) AS profit
FROM fact_sales f JOIN dim_branch b ON f.branch_id = b.branch_id
GROUP BY b.kota, b.provinsi ORDER BY penjualan DESC;

-- Q08 - Kontribusi dan margin per kategori
-- Tujuan: Kategori mana yang besar, dan mana yang paling menguntungkan.
SELECT p.kategori, SUM(f.net_sales) AS penjualan,
       ROUND(SUM(f.net_sales)*100.0/SUM(SUM(f.net_sales)) OVER (),1) AS kontribusi_persen,
       SUM(f.profit) AS profit, ROUND(SUM(f.profit)*100.0/SUM(f.net_sales),1) AS margin_persen
FROM fact_sales f JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.kategori ORDER BY penjualan DESC;

-- Q09 - 10 pelanggan dengan belanja terbesar (JOIN pelanggan)
-- Tujuan: Mengenali pelanggan paling bernilai.
SELECT c.customer_id, c.nama_pelanggan, c.tipe_pelanggan, c.kota,
       COUNT(DISTINCT f.order_id) AS jumlah_transaksi, SUM(f.net_sales) AS total_belanja
FROM fact_sales f JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.customer_id, c.nama_pelanggan, c.tipe_pelanggan, c.kota
ORDER BY total_belanja DESC LIMIT 10;

-- Q10 - Performa per tipe pelanggan
-- Tujuan: Apakah reseller, member, dan reguler berbeda nilainya?
SELECT c.tipe_pelanggan, COUNT(DISTINCT c.customer_id) AS jumlah_pelanggan,
       COUNT(DISTINCT f.order_id) AS transaksi, SUM(f.net_sales) AS penjualan,
       ROUND(SUM(f.net_sales)*1.0/COUNT(DISTINCT f.order_id),0) AS rata2_transaksi
FROM fact_sales f JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.tipe_pelanggan ORDER BY penjualan DESC;

-- Q11 - Pelanggan sekali beli vs berulang
-- Tujuan: Mengukur loyalitas pelanggan.
WITH t AS (
  SELECT customer_id, COUNT(DISTINCT order_id) AS n_order, SUM(net_sales) AS belanja
  FROM fact_sales WHERE customer_id <> 'UNKNOWN' GROUP BY customer_id)
SELECT CASE WHEN n_order = 1 THEN '1x beli' WHEN n_order BETWEEN 2 AND 5 THEN '2-5x beli' ELSE '>5x beli' END AS kelompok,
       COUNT(*) AS jumlah_pelanggan, SUM(belanja) AS total_belanja,
       ROUND(COUNT(*)*100.0/(SELECT COUNT(*) FROM t),1) AS persen_pelanggan
FROM t GROUP BY kelompok ORDER BY MIN(n_order);

-- Q12 - Pareto: kontribusi 20% pelanggan teratas
-- Tujuan: Apakah penjualan bergantung pada sedikit pelanggan?
WITH t AS (
  SELECT customer_id, SUM(net_sales) AS belanja FROM fact_sales
  WHERE customer_id <> 'UNKNOWN' GROUP BY customer_id),
r AS (SELECT belanja, ROW_NUMBER() OVER (ORDER BY belanja DESC) AS rn, COUNT(*) OVER () AS n FROM t)
SELECT ROUND(SUM(CASE WHEN rn <= n*0.2 THEN belanja END)*100.0/SUM(belanja),1) AS persen_penjualan_dari_top20_pelanggan,
       MAX(n) AS jumlah_pelanggan
FROM r;

-- Q13 - Penjualan per channel
-- Tujuan: Channel mana yang paling besar.
SELECT sales_channel, COUNT(DISTINCT order_id) AS transaksi, SUM(net_sales) AS penjualan,
       ROUND(SUM(net_sales)*100.0/(SELECT SUM(net_sales) FROM fact_sales),1) AS kontribusi_persen,
       ROUND(SUM(net_sales)*1.0/COUNT(DISTINCT order_id),0) AS rata2_transaksi
FROM fact_sales GROUP BY sales_channel ORDER BY penjualan DESC;

-- Q14 - Dampak diskon terhadap margin
-- Tujuan: Apakah diskon besar menggerus keuntungan?
SELECT discount_pct, COUNT(*) AS jumlah_item, SUM(net_sales) AS penjualan, SUM(profit) AS profit,
       ROUND(SUM(profit)*100.0/SUM(net_sales),1) AS margin_persen
FROM fact_sales GROUP BY discount_pct ORDER BY discount_pct;

-- Q15 - Weekday vs weekend
-- Tujuan: Apakah akhir pekan lebih ramai?
SELECT d.akhir_pekan, COUNT(DISTINCT f.order_id) AS transaksi, SUM(f.net_sales) AS penjualan,
       ROUND(SUM(f.net_sales)*1.0/COUNT(DISTINCT d.date_key),0) AS penjualan_per_hari
FROM fact_sales f JOIN dim_date d ON f.order_date = d.date_key
GROUP BY d.akhir_pekan;

-- Q16 - 5 hari dengan penjualan tertinggi
-- Tujuan: Mengidentifikasi hari 'tidak biasa' / puncak.
SELECT order_date, SUM(net_sales) AS penjualan, COUNT(DISTINCT order_id) AS transaksi
FROM fact_sales GROUP BY order_date ORDER BY penjualan DESC LIMIT 5;

-- Q17 - Produk dengan margin tertinggi dan terendah (min. penjualan Rp20 juta)
-- Tujuan: Produk laris belum tentu untung.
SELECT p.nama_produk, p.kategori, SUM(f.net_sales) AS penjualan,
       ROUND(SUM(f.profit)*100.0/SUM(f.net_sales),1) AS margin_persen
FROM fact_sales f JOIN dim_product p ON f.product_id = p.product_id
GROUP BY p.nama_produk, p.kategori HAVING SUM(f.net_sales) >= 20000000
ORDER BY margin_persen DESC;
