"""Membuat dataset RAW penjualan PT Nusantara Retail Sejahtera (FY2025).
Data sintetis tetapi realistis (seed tetap -> hasil selalu sama). Berisi masalah kualitas data yang wajar."""
import numpy as np, pandas as pd, random
from datetime import date, timedelta
rng = np.random.default_rng(2025); random.seed(2025)

branches = pd.DataFrame([
 ("B01","Cabang Jakarta","Jakarta","DKI Jakarta","Jabodetabek",22),
 ("B02","Cabang Tangerang","Tangerang","Banten","Jabodetabek",8),
 ("B03","Cabang Bandung","Bandung","Jawa Barat","Jawa",14),
 ("B04","Cabang Surabaya","Surabaya","Jawa Timur","Jawa",17),
 ("B05","Cabang Medan","Medan","Sumatera Utara","Sumatera",11),
 ("B06","Cabang Palembang","Palembang","Sumatera Selatan","Sumatera",5),
 ("B07","Cabang Makassar","Makassar","Sulawesi Selatan","Sulawesi",9),
 ("B08","Cabang Balikpapan","Balikpapan","Kalimantan Timur","Kalimantan",6),
 ("B09","Cabang Denpasar","Denpasar","Bali","Bali & Nusa Tenggara",8)],
 columns=["branch_id","nama_cabang","kota","provinsi","wilayah","w"])

P = [
("Elektronik",[("Smartphone Android 6/128GB",3200000,.13),("Earbuds Bluetooth TWS",350000,.30),("Power Bank 10000mAh",220000,.28),("Smart TV LED 43 Inch",3900000,.12),("Speaker Bluetooth Portable",480000,.27),("Smartwatch Fitness Band",750000,.25)]),
("Fashion",[("Kemeja Batik Pria",185000,.42),("Hijab Voal Premium",95000,.45),("Kaos Polos Cotton Combed",75000,.40),("Celana Chino Slim Fit",235000,.38),("Sepatu Sneakers Casual",395000,.35),("Tas Ransel Urban",210000,.40)]),
("Rumah Tangga",[("Rice Cooker 1.8 Liter",420000,.28),("Blender Multifungsi",310000,.30),("Set Panci Anti Lengket",385000,.33),("Dispenser Air Galon Bawah",950000,.20),("Setrika Uap",275000,.30),("Kipas Angin Berdiri",340000,.27)]),
("Makanan & Minuman",[("Kopi Arabika Gayo 250gr",85000,.25),("Teh Celup Premium isi 50",32000,.22),("Minyak Goreng 2 Liter",38000,.10),("Beras Premium 5 Kg",78000,.11),("Mi Instan Box isi 40",118000,.14),("Madu Murni 500ml",95000,.30)]),
("Kecantikan & Perawatan",[("Serum Wajah Niacinamide",89000,.55),("Sunscreen SPF 50",75000,.52),("Sabun Cuci Muka Gentle",45000,.48),("Shampoo Anti Ketombe",38000,.40),("Lipstik Matte",69000,.55),("Parfum Eau de Toilette",165000,.50)]),
("Olahraga",[("Matras Yoga Premium",145000,.38),("Dumbbell Set 10 Kg",260000,.30),("Raket Badminton Carbon",320000,.35),("Bola Futsal Official",175000,.32),("Botol Minum Sport 1L",55000,.45),("Sepatu Lari Ringan",450000,.33)])]
prod=[]; i=1
for cat,items in P:
    for n_,pr_,m in items:
        prod.append((f"P{i:03d}",n_,cat,pr_,int(round(pr_*(1-m),-2)))); i+=1
products=pd.DataFrame(prod,columns=["product_id","nama_produk","kategori","harga_jual","harga_pokok"])
cat_w={"Elektronik":.17,"Fashion":.20,"Rumah Tangga":.15,"Makanan & Minuman":.23,"Kecantikan & Perawatan":.15,"Olahraga":.10}
products["w"]=[cat_w[c]/6*(1.6 if p<150000 else 1.0 if p<500000 else .6) for c,p in zip(products.kategori,products.harga_jual)]

first=["Budi","Siti","Agus","Dewi","Rizky","Putri","Andi","Rina","Fajar","Sari","Dimas","Ayu","Eko","Nur","Hendra","Intan","Bayu","Maya","Yoga","Lestari","Arif","Wulan","Joko","Fitri","Rama","Citra","Ilham","Dian","Taufik","Novi"]
last=["Santoso","Wijaya","Pratama","Hidayat","Saputra","Lestari","Kusuma","Nugroho","Rahmawati","Setiawan","Purnama","Siregar","Hutagalung","Lubis","Daeng","Wibowo","Suryani","Mahendra","Susanto","Ramadhan","Simanjuntak","Utami","Firmansyah","Gunawan"]
NC=700
cust=[]
bw=(branches.w/branches.w.sum()).values
for k in range(1,NC+1):
    b=rng.choice(branches.branch_id,p=bw); city=branches.set_index("branch_id").loc[b,"kota"]
    jd=date(2022,1,1)+timedelta(days=int(rng.integers(0,1460)))
    cust.append((f"C{k:04d}",f"{random.choice(first)} {random.choice(last)}",rng.choice(["Laki-laki","Perempuan"]),
                 rng.choice(["Reguler","Member","Reseller"],p=[.6,.3,.1]),city,jd.isoformat(),b))
customers=pd.DataFrame(cust,columns=["customer_id","nama_pelanggan","jenis_kelamin","tipe_pelanggan","kota","tanggal_daftar","home_branch"])
cw=rng.lognormal(0,1.0,NC); cw=np.where(customers.tipe_pelanggan=="Reseller",cw*2.5,cw); cw=cw/cw.sum()

month_w={1:.80,2:.85,3:1.25,4:.95,5:.90,6:.95,7:.90,8:1.0,9:1.0,10:1.05,11:1.25,12:1.45}
days=[date(2025,1,1)+timedelta(days=d) for d in range(365)]
dw=[]
for d in days:
    w=month_w[d.month]
    if d.weekday()>=5: w*=1.25
    if d.day in (25,26,27,28): w*=1.20
    if (d.month,d.day) in [(11,11),(12,12)]: w*=3.0
    if (d.month,d.day) in [(3,27),(3,28),(3,29),(3,30)]: w*=1.5
    if (d.month==3 and d.day==31) or (d.month==4 and d.day<=3): w*=0.25
    dw.append(w)
dw=np.array(dw)/sum(dw)
NORD=3350
odates=rng.choice(len(days),NORD,p=dw)
cats=products.kategori.values
ch=["Toko Fisik","Marketplace","Website/App","WhatsApp/Reseller"]; chp=[.45,.28,.15,.12]
pay=["QRIS","Transfer Bank","E-Wallet","Kartu Kredit","Tunai","COD"]; pp=[.27,.22,.20,.12,.12,.07]
rows=[]; oid=0
for di in sorted(odates):
    d=days[di]; oid+=1
    cidx=rng.choice(NC,p=cw); c=customers.iloc[cidx]
    b=c.home_branch if rng.random()<.85 else rng.choice(branches.branch_id,p=bw)
    channel=rng.choice(ch,p=chp)
    if c.tipe_pelanggan=="Reseller" and rng.random()<.6: channel="WhatsApp/Reseller"
    payment=rng.choice(pay,p=pp)
    dp=[.45,.2,.2,.1,.05]
    if d.month in (11,12): dp=[.2,.2,.3,.2,.1]
    disc=rng.choice([0,5,10,15,20],p=dp)
    nl=1 if rng.random()<.84 else 2
    pw=products.w.values.copy()
    for j,cat in enumerate(cats):
        if d.month==3 and cat in("Fashion","Makanan & Minuman"): pw[j]*=1.5
        if d.month in(11,12) and cat in("Elektronik","Rumah Tangga"): pw[j]*=1.5
        if d.month in(1,2) and cat=="Olahraga": pw[j]*=1.4
    pw=pw/pw.sum()
    for ln in rng.choice(len(products),nl,replace=False,p=pw):
        p_=products.iloc[ln]
        mx={"Elektronik":2,"Fashion":3,"Rumah Tangga":2,"Makanan & Minuman":8,"Kecantikan & Perawatan":4,"Olahraga":3}[p_.kategori]
        q=int(rng.integers(1,mx+1)) if p_.harga_jual<1_000_000 else int(rng.choice([1,1,1,2]))
        if c.tipe_pelanggan=="Reseller" and p_.harga_jual<1_000_000: q*=int(rng.integers(2,5))
        rows.append(dict(order_id=f"INV-2025-{oid:05d}",order_date=d,customer_id=c.customer_id,product_id=p_.product_id,
                         quantity=q,unit_price=int(p_.harga_jual),discount_pct=int(disc),payment_method=payment,
                         sales_channel=channel,branch_id=b))
sales=pd.DataFrame(rows)
print("baris dasar:",len(sales),"order:",sales.order_id.nunique())

# ===== Injeksi masalah kualitas data (RAW) =====
s=sales.copy().astype(object)
n=len(s); idx=lambda k: rng.choice(n,k,replace=False)
mon=["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"]
def fmt(d,kind):
    return d.isoformat() if kind==0 else d.strftime("%d/%m/%Y") if kind==1 else f"{d.day:02d} {mon[d.month-1]} {d.year}"
kinds=rng.choice(3,n,p=[.70,.20,.10]); s["order_date"]=[fmt(d,k) for d,k in zip(s.order_date,kinds)]
for i in idx(int(n*.06)):
    s.at[i,"unit_price"]="Rp "+f"{int(s.at[i,'unit_price']):,}".replace(",",".")
used=set()
def pick(k):
    out=[]
    while len(out)<k:
        i=int(rng.integers(n))
        if i not in used: used.add(i); out.append(i)
    return out
for i in pick(6): s.at[i,"unit_price"]=0
for i in pick(4): s.at[i,"unit_price"]=int(sales.at[i,"unit_price"])*10
for i in pick(7): s.at[i,"quantity"]=-int(rng.integers(1,3))
for i in pick(5): s.at[i,"quantity"]=0
big=[i for i in range(n) if sales.at[i,"product_id"] in("P001","P004") and i not in used]
for i in big[:4]: s.at[i,"quantity"]=int(rng.choice([100,120,150])); used.add(i)
for i in idx(int(n*.015)): s.at[i,"customer_id"]=np.nan
for i in idx(int(n*.02)): s.at[i,"payment_method"]=np.nan
for i in idx(int(n*.03)): s.at[i,"discount_pct"]=np.nan
for i in idx(int(n*.01)): s.at[i,"sales_channel"]=np.nan
chv={"Toko Fisik":["toko fisik","TOKO FISIK ","Offline"],"Marketplace":["marketplace","Market Place"],"Website/App":["website","Web/App"],"WhatsApp/Reseller":["whatsapp/reseller","WA Reseller"]}
pyv={"QRIS":["qris","Qris "],"Transfer Bank":["transfer","transfer bank"],"E-Wallet":["Ewallet","e-wallet"],"Kartu Kredit":["kartu kredit","CC"],"Tunai":["tunai","Cash"],"COD":["cod"]}
for i in idx(int(n*.12)):
    v=s.at[i,"sales_channel"]
    if isinstance(v,str) and v in chv: s.at[i,"sales_channel"]=random.choice(chv[v])
for i in idx(int(n*.12)):
    v=s.at[i,"payment_method"]
    if isinstance(v,str) and v in pyv: s.at[i,"payment_method"]=random.choice(pyv[v])
for i in idx(15):
    s.at[i,"product_id"]=random.choice([s.at[i,"product_id"].lower(), " "+s.at[i,"product_id"]+" "])
dup=s.sample(40,random_state=7)
s=pd.concat([s,dup]).sort_index(kind="stable").reset_index(drop=True)
print("raw sales rows:",len(s))
s.to_csv("01_Raw_Dataset/raw_sales.csv",index=False)

pr=products[["product_id","nama_produk","kategori","harga_jual","harga_pokok"]].copy()
cv={"Elektronik":["elektronik","Elektronik ","ELEKTRONIK"],"Fashion":["fashion","FASHION"],"Rumah Tangga":["rumah tangga","Rumah tangga "],
    "Makanan & Minuman":["Makanan&Minuman","makanan & minuman"],"Kecantikan & Perawatan":["kecantikan & perawatan","Kecantikan&Perawatan"],"Olahraga":["olahraga","Olahraga "]}
for i in rng.choice(len(pr),12,replace=False):
    pr.at[i,"kategori"]=random.choice(cv[pr.at[i,"kategori"]])
for i in rng.choice(len(pr),4,replace=False): pr.at[i,"nama_produk"]=pr.at[i,"nama_produk"].replace(" ","  ",1)
pr.to_csv("01_Raw_Dataset/raw_products.csv",index=False)
cu=customers.drop(columns=["home_branch"]).copy().astype(object)
for i in rng.choice(NC,60,replace=False): cu.at[i,"kota"]=random.choice([str(cu.at[i,"kota"]).lower(),str(cu.at[i,"kota"]).upper(),str(cu.at[i,"kota"])+" "])
for i in rng.choice(NC,22,replace=False): cu.at[i,"jenis_kelamin"]=np.nan
cu.to_csv("01_Raw_Dataset/raw_customers.csv",index=False)
branches.drop(columns="w").to_csv("01_Raw_Dataset/raw_branches.csv",index=False)
print("OK")
