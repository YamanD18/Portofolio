-- MySQL 8.0 | Mengisi tabel dari file CSV pada folder 02_Cleaned_Dataset
-- Ganti PATH sesuai lokasi folder di komputer Anda. Aktifkan: SET GLOBAL local_infile = 1;
-- Jalankan klien dengan:  mysql --local-infile=1 -u root -p
USE sales_db;
LOAD DATA LOCAL INFILE 'PATH/02_Cleaned_Dataset/dim_branch.csv'   INTO TABLE dim_branch   FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'PATH/02_Cleaned_Dataset/dim_product.csv'  INTO TABLE dim_product  FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'PATH/02_Cleaned_Dataset/dim_customer.csv' INTO TABLE dim_customer FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'PATH/02_Cleaned_Dataset/dim_date.csv'     INTO TABLE dim_date     FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'PATH/02_Cleaned_Dataset/fact_sales.csv'   INTO TABLE fact_sales   FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 LINES;
-- Validasi: harus 9, 36, 700, 365, 3873
SELECT (SELECT COUNT(*) FROM dim_branch) b,(SELECT COUNT(*) FROM dim_product) p,(SELECT COUNT(*) FROM dim_customer) c,(SELECT COUNT(*) FROM dim_date) d,(SELECT COUNT(*) FROM fact_sales) f;
