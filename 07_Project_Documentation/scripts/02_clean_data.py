"""Pipeline data cleaning (Python/pandas) - padanan langkah yang juga dilakukan di Excel."""
import pandas as pd, numpy as np, re, json
raw=pd.read_csv("01_Raw_Dataset/raw_sales.csv",dtype=str)
prd=pd.read_csv("01_Raw_Dataset/raw_products.csv",dtype=str)
cus=pd.read_csv("01_Raw_Dataset/raw_customers.csv",dtype=str)
brn=pd.read_csv("01_Raw_Dataset/raw_branches.csv",dtype=str)
log=[]
def L(step,issue,found,action,after=None): log.append(dict(langkah=step,masalah=issue,jumlah_ditemukan=int(found),penanganan=action))
n0=len(raw); L("0","Jumlah baris data mentah",n0,"Titik awal")

# --- master produk
prd["nama_produk"]=prd.nama_produk.str.replace(r"\s+"," ",regex=True).str.strip()
cat_map={"elektronik":"Elektronik","fashion":"Fashion","rumah tangga":"Rumah Tangga","makanan&minuman":"Makanan & Minuman","makanan & minuman":"Makanan & Minuman",
 "kecantikan & perawatan":"Kecantikan & Perawatan","kecantikan&perawatan":"Kecantikan & Perawatan","olahraga":"Olahraga"}
bad_cat=(prd.kategori!=prd.kategori.map(lambda x:cat_map[x.strip().lower()])).sum()
prd["kategori"]=prd.kategori.map(lambda x:cat_map[x.strip().lower()])
for c in["harga_jual","harga_pokok"]: prd[c]=prd[c].astype(int)
L("1a","Kategori produk tidak konsisten (huruf/spasi/&)",bad_cat,"TRIM+LOWER lalu mapping ke 6 kategori baku")
# --- pelanggan
bad_city=(cus.kota!=cus.kota.str.strip().str.title()).sum()
cus["kota"]=cus.kota.str.strip().str.title()
miss_g=cus.jenis_kelamin.isna().sum(); cus["jenis_kelamin"]=cus.jenis_kelamin.fillna("Tidak Diketahui")
L("1b","Penulisan kota pelanggan tidak konsisten",bad_city,"TRIM + PROPER")
L("1c","Jenis kelamin pelanggan kosong",miss_g,"Diisi 'Tidak Diketahui'")

# --- sales
s=raw.copy()
# 2 id produk
badid=(s.product_id!=s.product_id.str.strip().str.upper()).sum()
s["product_id"]=s.product_id.str.strip().str.upper()
L("2","product_id huruf kecil / ada spasi",badid,"TRIM + UPPER")
# 3 duplikat
dups=s.duplicated(keep="first").sum(); s=s.drop_duplicates(keep="first").reset_index(drop=True)
L("3","Baris duplikat persis (semua kolom sama)",dups,"Dihapus, simpan kemunculan pertama")
# 4 tanggal
mon={"Jan":1,"Feb":2,"Mar":3,"Apr":4,"Mei":5,"Jun":6,"Jul":7,"Agu":8,"Sep":9,"Okt":10,"Nov":11,"Des":12}
def pdate(x):
    x=x.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}",x): return pd.Timestamp(x)
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}",x): d,m,y=x.split("/"); return pd.Timestamp(int(y),int(m),int(d))
    d,m,y=x.split(); return pd.Timestamp(int(y),mon[m],int(d))
nonstd=(~s.order_date.str.fullmatch(r"\d{4}-\d{2}-\d{2}")).sum()
s["order_date"]=s.order_date.map(pdate)
L("4","Format tanggal tidak seragam (dd/mm/yyyy, '12 Mar 2025')",nonstd,"Diparsing ke satu format yyyy-mm-dd")
# 5 harga teks
txt=s.unit_price.str.contains("Rp",na=False).sum()
s["unit_price"]=s.unit_price.str.replace(r"[Rp\.\s]","",regex=True).astype(float)
L("5","unit_price tersimpan sebagai teks 'Rp 1.250.000'",txt,"Hapus 'Rp', titik, spasi lalu ubah ke angka")
s["quantity"]=s.quantity.astype(int)
# 6 qty tidak valid
m=prd.set_index("product_id")
s["harga_master"]=s.product_id.map(m.harga_jual)
mahal=s.harga_master>=1_000_000
out_mask=mahal&(s.quantity>5)      # barang >=Rp1 juta: wajar 1-2 unit, >5 dianggap salah input
neg_mask=s.quantity<=0
inv=s[neg_mask|out_mask]
L("6a","Quantity <=0 (negatif/nol)",neg_mask.sum(),"Baris dihapus dari analisis (bukan penjualan valid)")
L("6b","Quantity outlier (>5 unit) pada barang harga >= Rp1 juta",out_mask.sum(),"Baris dihapus (dugaan salah input). Qty besar untuk barang murah/reseller TIDAK dianggap error")
s=s[~(neg_mask|out_mask)].copy()
# 7 harga vs master
assert s.harga_master.notna().all()
badp=(s.unit_price!=s.harga_master)
L("7","unit_price = 0 atau berbeda jauh dari harga master (salah ketik x10)",badp.sum(),"Diganti dengan harga_jual dari master produk (INDEX/MATCH)")
s["unit_price"]=s.harga_master.astype(int); s=s.drop(columns="harga_master")
# 8 missing
L("8a","customer_id kosong",s.customer_id.isna().sum(),"Diisi 'UNKNOWN' (transaksi tetap valid)")
s["customer_id"]=s.customer_id.fillna("UNKNOWN")
L("8b","payment_method kosong",s.payment_method.isna().sum(),"Diisi 'Tidak Diketahui'")
L("8c","discount_pct kosong",s.discount_pct.isna().sum(),"Diisi 0 (asumsi: tidak ada diskon)")
L("8d","sales_channel kosong",s.sales_channel.isna().sum(),"Diisi 'Tidak Diketahui'")
s["discount_pct"]=s.discount_pct.fillna(0).astype(float).astype(int)
# 9 konsistensi teks
chmap={"toko fisik":"Toko Fisik","offline":"Toko Fisik","marketplace":"Marketplace","market place":"Marketplace","website":"Website/App","web/app":"Website/App","website/app":"Website/App",
       "whatsapp/reseller":"WhatsApp/Reseller","wa reseller":"WhatsApp/Reseller","tidak diketahui":"Tidak Diketahui"}
pymap={"qris":"QRIS","transfer":"Transfer Bank","transfer bank":"Transfer Bank","ewallet":"E-Wallet","e-wallet":"E-Wallet","kartu kredit":"Kartu Kredit","cc":"Kartu Kredit",
       "tunai":"Tunai","cash":"Tunai","cod":"COD","tidak diketahui":"Tidak Diketahui"}
s["sales_channel"]=s.sales_channel.fillna("Tidak Diketahui"); s["payment_method"]=s.payment_method.fillna("Tidak Diketahui")
c0=(~s.sales_channel.isin(chmap.values())).sum(); p0=(~s.payment_method.isin(pymap.values())).sum()
s["sales_channel"]=s.sales_channel.str.strip().str.lower().map(chmap); s["payment_method"]=s.payment_method.str.strip().str.lower().map(pymap)
assert s.sales_channel.notna().all() and s.payment_method.notna().all()
L("9a","Penulisan sales_channel tidak konsisten",c0,"TRIM+LOWER lalu mapping nilai baku")
L("9b","Penulisan payment_method tidak konsisten",p0,"TRIM+LOWER lalu mapping nilai baku")
# hitung kolom turunan
s["discount_pct"]=s.discount_pct.astype(int)
s=s.merge(prd[["product_id","nama_produk","kategori","harga_pokok"]],on="product_id").merge(brn,on="branch_id")
s["gross_sales"]=s.quantity*s.unit_price
s["discount_amount"]=(s.gross_sales*s.discount_pct/100).round(0)
s["net_sales"]=s.gross_sales-s.discount_amount
s["cogs"]=s.quantity*s.harga_pokok
s["profit"]=s.net_sales-s.cogs
s=s.sort_values(["order_date","order_id","product_id"]).reset_index(drop=True)
s["line_no"]=s.groupby("order_id").cumcount()+1
s["tahun"]=s.order_date.dt.year; s["bulan_no"]=s.order_date.dt.month
bn=["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]
s["bulan"]=s.bulan_no.map(lambda i:bn[i-1])
L("10","Jumlah baris data bersih",len(s),f"{n0} - {dups} duplikat - {len(inv)} qty tidak valid = {len(s)}")

# ---- output
fact=s[["order_id","line_no","order_date","customer_id","product_id","branch_id","quantity","unit_price","discount_pct","gross_sales","discount_amount","net_sales","cogs","profit","payment_method","sales_channel"]].copy()
fact["order_date"]=fact.order_date.dt.strftime("%Y-%m-%d")
for c in["gross_sales","discount_amount","net_sales","cogs","profit"]: fact[c]=fact[c].astype(int)
fact.to_csv("02_Cleaned_Dataset/fact_sales.csv",index=False)
prd.to_csv("02_Cleaned_Dataset/dim_product.csv",index=False)
cus.to_csv("02_Cleaned_Dataset/dim_customer.csv",index=False)
brn.to_csv("02_Cleaned_Dataset/dim_branch.csv",index=False)
dd=pd.DataFrame({"date":pd.date_range("2025-01-01","2025-12-31")})
dd["date_key"]=dd.date.dt.strftime("%Y-%m-%d"); dd["tahun"]=2025; dd["bulan_no"]=dd.date.dt.month; dd["bulan"]=dd.bulan_no.map(lambda i:bn[i-1])
dd["kuartal"]="Q"+dd.date.dt.quarter.astype(str); dd["hari_ke"]=dd.date.dt.dayofweek+1
dd["nama_hari"]=dd.date.dt.dayofweek.map(["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"].__getitem__)
dd["akhir_pekan"]=np.where(dd.date.dt.dayofweek>=5,"Ya","Tidak"); dd=dd.drop(columns="date")
dd.to_csv("02_Cleaned_Dataset/dim_date.csv",index=False)
flat=s.merge(cus[["customer_id","nama_pelanggan","tipe_pelanggan","jenis_kelamin"]],on="customer_id",how="left")
flat["nama_pelanggan"]=flat.nama_pelanggan.fillna("Tidak Diketahui"); flat["tipe_pelanggan"]=flat.tipe_pelanggan.fillna("Tidak Diketahui")
flat["order_date"]=flat.order_date.dt.strftime("%Y-%m-%d")
flat=flat[["order_id","line_no","order_date","tahun","bulan_no","bulan","customer_id","nama_pelanggan","tipe_pelanggan","product_id","nama_produk","kategori","branch_id","kota","provinsi","wilayah","sales_channel","payment_method","quantity","unit_price","discount_pct","gross_sales","discount_amount","net_sales","cogs","profit"]]
for c in["gross_sales","discount_amount","net_sales","cogs","profit"]: flat[c]=flat[c].astype(int)
flat.to_csv("02_Cleaned_Dataset/sales_clean_flat.csv",index=False)
pd.DataFrame(log).to_csv("02_Cleaned_Dataset/cleaning_log.csv",index=False)

# ---- validasi
V=[]
def chk(name,ok): V.append((name,bool(ok))); print(("LULUS " if ok else "GAGAL ")+name)
chk("Tidak ada nilai kosong",flat.isna().sum().sum()==0)
chk("Tidak ada duplikat (order_id+product_id)",not flat.duplicated(["order_id","product_id"]).any())
chk("Quantity > 0 dan harga > 0",(flat.quantity>0).all() and (flat.unit_price>0).all())
chk("Tanggal dalam 2025",flat.order_date.between("2025-01-01","2025-12-31").all())
chk("6 kategori baku",flat.kategori.nunique()==6)
chk("net_sales = qty x harga x (1-diskon)",(abs(flat.net_sales-flat.quantity*flat.unit_price*(1-flat.discount_pct/100))<=1).all())
chk("Semua product_id ada di master",set(flat.product_id)<=set(prd.product_id))
chk("Semua branch_id ada di master",set(flat.branch_id)<=set(brn.branch_id))
chk("Customer_id valid atau UNKNOWN",set(flat.customer_id)-{"UNKNOWN"}<=set(cus.customer_id))
chk("Rekonsiliasi baris: raw - dup - invalid = clean",n0-dups-len(inv)==len(flat))
pd.DataFrame(V,columns=["pemeriksaan","lulus"]).to_csv("02_Cleaned_Dataset/validation_result.csv",index=False)
print("raw",n0,"clean",len(flat)); print(pd.DataFrame(log).to_string())
