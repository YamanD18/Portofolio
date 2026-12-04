-- MySQL 8.0 | Skema database Sales Performance Analysis (star schema)
CREATE DATABASE IF NOT EXISTS sales_db CHARACTER SET utf8mb4;
USE sales_db;
DROP TABLE IF EXISTS fact_sales; DROP TABLE IF EXISTS dim_product; DROP TABLE IF EXISTS dim_customer; DROP TABLE IF EXISTS dim_branch; DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_branch (
  branch_id VARCHAR(5) PRIMARY KEY, nama_cabang VARCHAR(50), kota VARCHAR(50), provinsi VARCHAR(50), wilayah VARCHAR(50));
CREATE TABLE dim_product (
  product_id VARCHAR(5) PRIMARY KEY, nama_produk VARCHAR(100), kategori VARCHAR(50), harga_jual INT, harga_pokok INT);
CREATE TABLE dim_customer (
  customer_id VARCHAR(10) PRIMARY KEY, nama_pelanggan VARCHAR(100), jenis_kelamin VARCHAR(20), tipe_pelanggan VARCHAR(20), kota VARCHAR(50), tanggal_daftar DATE);
CREATE TABLE dim_date (
  date_key CHAR(10) PRIMARY KEY, tahun INT, bulan_no INT, bulan VARCHAR(15), kuartal CHAR(2), hari_ke INT, nama_hari VARCHAR(10), akhir_pekan VARCHAR(5));
CREATE TABLE fact_sales (
  order_id VARCHAR(20), line_no INT, order_date CHAR(10), customer_id VARCHAR(10), product_id VARCHAR(5), branch_id VARCHAR(5),
  quantity INT, unit_price INT, discount_pct INT, gross_sales BIGINT, discount_amount BIGINT, net_sales BIGINT, cogs BIGINT, profit BIGINT,
  payment_method VARCHAR(30), sales_channel VARCHAR(30),
  PRIMARY KEY (order_id, line_no),
  FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
  FOREIGN KEY (branch_id)  REFERENCES dim_branch(branch_id));
-- Catatan: customer_id 'UNKNOWN' (transaksi tanpa identitas) sengaja TIDAK diberi foreign key ke dim_customer.
-- order_date disimpan sebagai teks yyyy-mm-dd agar mudah di-JOIN ke dim_date.date_key.
CREATE INDEX idx_sales_date ON fact_sales(order_date);
CREATE INDEX idx_sales_cust ON fact_sales(customer_id);
