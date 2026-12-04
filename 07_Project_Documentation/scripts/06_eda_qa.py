import pandas as pd, numpy as np, json, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,"axes.titleweight":"bold","axes.titlesize":13,"figure.dpi":130})
NAVY,BLUE,LB,GR="#0B1F3A","#1F6FEB","#9CC1FA","#8A94A6"
f=pd.read_csv("02_Cleaned_Dataset/sales_clean_flat.csv",parse_dates=["order_date"])
k=f[f.customer_id!="UNKNOWN"]
def idn(n,d=0): return f"{n:,.{d}f}".replace(",","X").replace(".",",").replace("X",".")
def rp(n): return "Rp "+idn(n)
def jt(n,d=1): return "Rp "+idn(n/1e6,d)+" juta"
def mi(n,d=2): return "Rp "+idn(n/1e9,d)+" miliar"
def pc(x,d=1): return idn(x*100,d)+"%"
CH="07_Project_Documentation/charts/"
bn=["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"]
BL=["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]
tot=f.net_sales.sum(); prof=f.profit.sum(); orders=f.order_id.nunique(); units=f.quantity.sum(); ncust=k.customer_id.nunique(); aov=tot/orders
mo=f.groupby("bulan_no").agg(s=("net_sales","sum"),p=("profit","sum"),o=("order_id","nunique"),u=("quantity","sum"),d=("discount_amount","sum"),g=("gross_sales","sum"))
mo["margin"]=mo.p/mo.s; mo["dr"]=mo.d/mo.g; mo["mom"]=mo.s.pct_change()
mo["res"]=f[f.tipe_pelanggan=="Reseller"].groupby("bulan_no").net_sales.sum()/mo.s
cat=f.groupby("kategori").agg(s=("net_sales","sum"),p=("profit","sum"),u=("quantity","sum"),o=("order_id","nunique")).sort_values("s",ascending=False)
cat["sh"]=cat.s/tot; cat["m"]=cat.p/cat.s; cat["psh"]=cat.p/prof
pr=f.groupby(["product_id","nama_produk","kategori"]).agg(s=("net_sales","sum"),u=("quantity","sum"),p=("profit","sum")).reset_index(); pr["m"]=pr.p/pr.s
prs=pr.sort_values("s",ascending=False).reset_index(drop=True); pru=pr.sort_values("u",ascending=False).reset_index(drop=True)
rg=f.groupby("wilayah").agg(s=("net_sales","sum"),p=("profit","sum"),o=("order_id","nunique")).sort_values("s",ascending=False); rg["sh"]=rg.s/tot; rg["aov"]=rg.s/rg.o; rg["m"]=rg.p/rg.s
ct=f.groupby("kota").agg(s=("net_sales","sum"),p=("profit","sum")).sort_values("s",ascending=False)
chn=f.groupby("sales_channel").agg(s=("net_sales","sum"),o=("order_id","nunique"),p=("profit","sum")).sort_values("s",ascending=False); chn["sh"]=chn.s/tot; chn["aov"]=chn.s/chn.o; chn["m"]=chn.p/chn.s
tp=k.groupby("tipe_pelanggan").agg(s=("net_sales","sum"),c=("customer_id","nunique"),o=("order_id","nunique")).sort_values("s",ascending=False); tp["sh"]=tp.s/k.net_sales.sum(); tp["csh"]=tp.c/tp.c.sum(); tp["aov"]=tp.s/tp.o; tp["pc"]=tp.s/tp.c
cu=k.groupby("customer_id").agg(s=("net_sales","sum"),o=("order_id","nunique"),last=("order_date","max")).sort_values("s",ascending=False)
top20=cu.s.head(int(len(cu)*.2)).sum()/cu.s.sum(); top10c=cu.s.head(10).sum()/cu.s.sum()
rep=(cu.o>1).mean(); one=int((cu.o==1).sum())
dsc=f.groupby("discount_pct").agg(n=("order_id","count"),s=("net_sales","sum"),p=("profit","sum")); dsc["m"]=dsc.p/dsc.s
dorm=cu[cu["last"]<"2025-10-01"]; dormv=dorm.s.sum(); big=dorm[dorm.s>=cu.s.median()]
dday=f.groupby("order_date").net_sales.sum().sort_values(ascending=False)
wk=f.assign(w=f.order_date.dt.dayofweek>=5).groupby("w").agg(s=("net_sales","sum")); wd_days=f[f.order_date.dt.dayofweek<5].order_date.nunique(); we_days=f[f.order_date.dt.dayofweek>=5].order_date.nunique()
perday_wd=wk.s[False]/wd_days; perday_we=wk.s[True]/we_days
pay=f.groupby("payment_method").net_sales.sum().sort_values(ascending=False)
cs=prs.s.cumsum()/prs.s.sum(); n80=int((cs<0.8).sum()+1)
h1=f[f.bulan_no<=6].net_sales.sum(); h2=f[f.bulan_no>6].net_sales.sum()
qs=f.groupby((f.bulan_no-1)//3+1).net_sales.sum()
pk=mo.s.idxmax(); lo=mo.s.idxmin()
nd_share=(mo.s[11]+mo.s[12])/tot
disc_big=f[f.discount_pct>=15]
# ---- asersi agar narasi konsisten dengan data
assert pk==12 and lo==1 and cat.index[0]=="Elektronik" and cat.m.idxmax()=="Kecantikan & Perawatan" and cat.p.idxmax()=="Fashion"
assert rg.index[0]=="Jawa" and chn.index[0]=="WhatsApp/Reseller" and tp.index[0]=="Reseller" and mo.res.idxmax()==6
assert prs.nama_produk[0]=="Smart TV LED 43 Inch" and pru.nama_produk[0]=="Kopi Arabika Gayo 250gr" and mo.margin[[11,12]].max()<mo.margin.drop([11,12]).min()
# ================= GRAFIK =================
fm=FuncFormatter(lambda x,_:f"{x/1e6:,.0f}")
fig,ax=plt.subplots(figsize=(9,4.2)); cols=[BLUE if i not in(12,3,6) else NAVY for i in mo.index]
ax.bar(bn,mo.s,color=cols,width=.65); ax.yaxis.set_major_formatter(fm); ax.set_ylabel("Penjualan (Rp juta)"); ax.set_title("Tren Penjualan Bulanan 2025")
for i,v in enumerate(mo.s): ax.text(i,v+4e6,f"{v/1e6:,.0f}",ha="center",fontsize=8,color=NAVY)
ax2=ax.twinx(); ax2.plot(bn,mo.margin*100,color="#F59E0B",marker="o",lw=2); ax.set_ylim(0,470e6); ax2.set_ylim(-45,27); ax2.set_yticks([15,20,25])
for i,v in enumerate(mo.margin): ax2.text(i,v*100+1.6,f"{v*100:.1f}%",ha="center",fontsize=7,color="#B45309")
ax2.set_ylabel("Margin profit (%)",color="#B45309"); ax2.spines["right"].set_visible(True)
plt.tight_layout(); plt.savefig(CH+"c01_tren_bulanan.png"); plt.close()
fig,axs=plt.subplots(1,2,figsize=(10,4.2)); c_=cat.sort_values("s")
axs[0].barh(c_.index,c_.s,color=BLUE); axs[0].xaxis.set_major_formatter(fm); axs[0].set_title("Penjualan per Kategori (Rp juta)")
for i,v in enumerate(c_.s): axs[0].text(v+5e6,i,f"{v/1e6:,.0f} ({c_.sh.iloc[i]*100:.0f}%)",va="center",fontsize=8)
axs[0].set_xlim(0,c_.s.max()*1.3)
c2=cat.sort_values("m"); axs[1].barh(c2.index,c2.m*100,color=NAVY); axs[1].set_title("Margin Profit per Kategori (%)")
for i,v in enumerate(c2.m): axs[1].text(v*100+.8,i,f"{v*100:.1f}%",va="center",fontsize=8)
axs[1].set_xlim(0,58); axs[1].set_yticklabels([])
plt.tight_layout(); plt.savefig(CH+"c02_kategori.png"); plt.close()
t10=prs.head(10).iloc[::-1]; fig,ax=plt.subplots(figsize=(8.5,4.4)); ax.barh(t10.nama_produk,t10.s,color=[NAVY if kt=="Elektronik" else BLUE for kt in t10.kategori]); ax.xaxis.set_major_formatter(fm)
ax.set_title("Top 10 Produk berdasarkan Penjualan (Rp juta)")
for i,(v,m_) in enumerate(zip(t10.s,t10.m)): ax.text(v+3e6,i,f"{v/1e6:,.0f}  | margin {m_*100:.0f}%",va="center",fontsize=8)
ax.set_xlim(0,t10.s.max()*1.35); plt.tight_layout(); plt.savefig(CH+"c03_top10_produk.png"); plt.close()
fig,axs=plt.subplots(1,2,figsize=(10,4)); r_=rg.sort_values("s")
axs[0].barh(r_.index,r_.s,color=BLUE); axs[0].xaxis.set_major_formatter(fm); axs[0].set_title("Penjualan per Wilayah (Rp juta)")
for i,v in enumerate(r_.s): axs[0].text(v+4e6,i,f"{v/1e6:,.0f} ({r_.sh.iloc[i]*100:.0f}%)",va="center",fontsize=8)
axs[0].set_xlim(0,r_.s.max()*1.3)
a_=rg.sort_values("aov"); axs[1].barh(a_.index,a_.aov/1e3,color=NAVY); axs[1].set_title("Rata-rata Nilai Transaksi (Rp ribu)"); axs[1].set_yticklabels([])
for i,v in enumerate(a_.aov): axs[1].text(v/1e3+8,i,f"{v/1e3:,.0f}",va="center",fontsize=8)
axs[1].set_xlim(0,900); plt.tight_layout(); plt.savefig(CH+"c04_wilayah.png"); plt.close()
fig,axs=plt.subplots(1,2,figsize=(10,4)); c_=chn.drop("Tidak Diketahui")
axs[0].pie(c_.s,labels=c_.index,autopct="%1.0f%%",colors=[NAVY,BLUE,LB,"#D6E4FB"],startangle=90,wedgeprops=dict(width=.45,edgecolor="white"),textprops={"fontsize":8}); axs[0].set_title("Kontribusi Channel")
axs[1].bar(tp.index,tp.sh*100,color=NAVY,width=.5,label="% penjualan"); axs[1].bar(tp.index,tp.csh*100,color=LB,width=.3,label="% pelanggan"); axs[1].legend(fontsize=8); axs[1].set_title("Tipe Pelanggan: % Pelanggan vs % Penjualan")
for i,(a,b) in enumerate(zip(tp.sh,tp.csh)): axs[1].text(i,a*100+1,f"{a*100:.0f}%",ha="center",fontsize=8); axs[1].text(i+.32,b*100,f"{b*100:.0f}%",fontsize=8)
plt.tight_layout(); plt.savefig(CH+"c05_channel_pelanggan.png"); plt.close()
fig,ax=plt.subplots(figsize=(7.5,4)); ax.bar([f"{i}%" for i in dsc.index],dsc.m*100,color=[NAVY if i<15 else "#DC2626" for i in dsc.index],width=.6)
ax.set_title("Margin Profit menurut Level Diskon"); ax.set_ylabel("Margin (%)")
for i,v in enumerate(dsc.m): ax.text(i,v*100+.5,f"{v*100:.1f}%",ha="center",fontsize=9)
plt.tight_layout(); plt.savefig(CH+"c06_diskon_margin.png"); plt.close()
hm=f.pivot_table(index="kategori",columns="bulan_no",values="net_sales",aggfunc="sum").loc[cat.index]; hm=hm.div(hm.sum(axis=1),axis=0)*100
fig,ax=plt.subplots(figsize=(9.5,3.8)); im=ax.imshow(hm.values,cmap="Blues",aspect="auto"); ax.set_xticks(range(12)); ax.set_xticklabels(bn); ax.set_yticks(range(6)); ax.set_yticklabels(hm.index)
for i in range(6):
    for j in range(12): ax.text(j,i,f"{hm.values[i,j]:.0f}",ha="center",va="center",fontsize=8,color="white" if hm.values[i,j]>11 else NAVY)
ax.set_title("Pola Musiman: % penjualan tahunan tiap kategori per bulan"); ax.spines[:].set_visible(False); plt.tight_layout(); plt.savefig(CH+"c07_heatmap_musiman.png"); plt.close()
cum=cu.s.cumsum()/cu.s.sum(); x=np.arange(1,len(cu)+1)/len(cu)*100
fig,ax=plt.subplots(figsize=(6.5,4)); ax.plot(x,cum.values*100,color=NAVY,lw=2.5); ax.axvline(20,color=GR,ls="--"); ax.axhline(top20*100,color=GR,ls="--")
ax.text(22,top20*100-8,f"20% pelanggan teratas = {top20*100:.0f}% penjualan",fontsize=9,color=NAVY); ax.set_xlabel("% pelanggan (urut dari belanja terbesar)"); ax.set_ylabel("% penjualan kumulatif"); ax.set_title("Kurva Pareto Pelanggan")
plt.tight_layout(); plt.savefig(CH+"c08_pareto_pelanggan.png"); plt.close()

# ================= METRICS JSON (dipakai PPT) =================
M=dict(total=int(tot),profit=int(prof),margin=prof/tot,orders=int(orders),units=int(units),customers=int(ncust),aov=aov,discount_total=int(f.discount_amount.sum()),
 months=dict(labels=bn,sales=[int(v) for v in mo.s],profit=[int(v) for v in mo.p],margin=[round(v,4) for v in mo.margin]),
 cat=dict(labels=list(cat.index),sales=[int(v) for v in cat.s],margin=[round(v,4) for v in cat.m],share=[round(v,4) for v in cat.sh],profit=[int(v) for v in cat.p]),
 top10=dict(labels=list(prs.head(10).nama_produk),sales=[int(v) for v in prs.head(10).s],margin=[round(v,4) for v in prs.head(10).m]),
 region=dict(labels=list(rg.index),sales=[int(v) for v in rg.s],share=[round(v,4) for v in rg.sh],aov=[int(v) for v in rg.aov]),
 channel=dict(labels=list(chn.drop("Tidak Diketahui").index),sales=[int(v) for v in chn.drop("Tidak Diketahui").s]),
 seg=dict(labels=list(tp.index),sales_share=[round(v,4) for v in tp.sh],cust_share=[round(v,4) for v in tp.csh],aov=[int(v) for v in tp.aov]),
 disc=dict(labels=[f"{i}%" for i in dsc.index],margin=[round(v,4) for v in dsc.m]),
 top20=top20,repeat=rep,dormant=len(dorm),dormant_val=int(dormv),dec=int(mo.s[12]),jan=int(mo.s[1]),h1=int(h1),h2=int(h2),nd_share=nd_share)
json.dump(M,open("07_Project_Documentation/metrics.json","w"),ensure_ascii=False,indent=1)

# ================= BUSINESS Q&A =================
def tbl(df,fmt=None): return df.to_markdown(index=False)
out=["# Business Questions & Data-Driven Answers\n",
"Seluruh angka pada dokumen ini dihitung langsung dari `02_Cleaned_Dataset/sales_clean_flat.csv` (3.873 baris, 3.336 transaksi, periode 1 Jan - 31 Des 2025). Angka yang sama muncul di Excel (sheet Analisis), SQL (file `04_SQL_Analysis`), dan PPT. **Definisi:** *Penjualan* = Net Sales (setelah diskon); *Profit* = Net Sales - HPP; *Transaksi* = jumlah order_id unik.\n"]
def Q(n,q,why,meth,res,ev,ins,rec,chart=None):
    s=f"\n---\n## {n}. {q}\n**Mengapa penting:** {why}\n\n**Analisis yang digunakan:** {meth}\n\n**Hasil:** {res}\n\n**Bukti:**\n\n{ev}\n"
    if chart: s+=f"\n![{q}](charts/{chart})\n"
    s+=f"\n**Insight:** {ins}\n\n**Rekomendasi bisnis:** {rec}\n"
    out.append(s)
q11=pd.read_csv('04_SQL_Analysis/results/q11.csv')
mt=pd.DataFrame({"Bulan":BL,"Penjualan (Rp)":[idn(v) for v in mo.s],"MoM":["-"]+[("+" if v>0 else "")+idn(v*100,1)+"%" for v in mo.mom[1:]],"Margin":[pc(v) for v in mo.margin]})
Q(1,"Berapa total penjualan perusahaan?","Angka dasar untuk menilai skala bisnis dan menjadi pembanding target.","SUM Net_Sales (Excel: Analisis!B4 | SQL: Q01).",
 f"Total penjualan 2025 sebesar **{rp(tot)}** ({mi(tot)}), dengan profit **{rp(prof)}** (margin {pc(prof/tot)}).",
 f"| Ukuran | Nilai |\n|---|---|\n| Gross sales | {rp(f.gross_sales.sum())} |\n| Total diskon | {rp(f.discount_amount.sum())} ({pc(f.discount_amount.sum()/f.gross_sales.sum())} dari gross) |\n| Net sales | {rp(tot)} |\n| HPP | {rp(f.cogs.sum())} |\n| Profit | {rp(prof)} |",
 f"Dari setiap Rp100 yang masuk, sekitar Rp{idn(prof/tot*100,0)} menjadi profit. Diskon 'memakan' {pc(f.discount_amount.sum()/f.gross_sales.sum())} dari potensi penjualan kotor.",
 "Tetapkan target margin per kategori dan pantau diskon sebagai biaya, bukan sekadar alat promosi.")
Q(2,"Berapa transaksi, produk terjual, pelanggan, dan rata-rata nilai transaksi?","Mengetahui volume dan 'ukuran keranjang' untuk strategi upsell.","COUNT DISTINCT order_id, SUM Qty, COUNT DISTINCT customer (Excel: Analisis!B7:B12 | SQL: Q02).",
 f"**{idn(orders)}** transaksi, **{idn(units)}** unit terjual, **{idn(ncust)}** pelanggan teridentifikasi, rata-rata nilai transaksi **{rp(aov)}**.",
 f"| KPI | Nilai |\n|---|---|\n| Transaksi | {idn(orders)} |\n| Unit terjual | {idn(units)} |\n| Pelanggan aktif | {idn(ncust)} (dari 700 terdaftar = {pc(ncust/700)}) |\n| AOV | {rp(aov)} |\n| Item per transaksi | {idn(len(f)/orders,2)} baris produk ({idn(units/orders,1)} unit) |",
 f"Hanya {pc((f.groupby('order_id').size()==2).mean())} transaksi berisi 2 jenis produk; sisanya 1 jenis. Keranjang belanja relatif 'sempit'.",
 "Dorong cross-sell (bundling produk pelengkap, mis. Rice Cooker + Set Panci) untuk menaikkan jumlah jenis produk per transaksi.")
Q(3,"Pada bulan apa penjualan tertinggi dan terendah?","Menentukan periode puncak untuk perencanaan stok, tenaga kerja, dan promosi.","GROUP BY bulan (Excel: Analisis!A16:G27 | SQL: Q05).",
 f"Tertinggi: **Desember ({rp(mo.s[12])})**. Terendah: **Januari ({rp(mo.s[1])})**. Desember {idn(mo.s[12]/mo.s[1],1)}x lipat Januari (+{pc(mo.s[12]/mo.s[1]-1,0)}).",tbl(mt),
 f"November-Desember menyumbang {pc(nd_share)} penjualan tahunan (hanya 2 dari 12 bulan). Januari-Februari paling lemah.","Siapkan stok dan kapasitas logistik Q4 lebih awal; gunakan Januari-Februari untuk program pemacu permintaan (mis. kategori Olahraga yang relatif kuat di awal tahun).","c01_tren_bulanan.png")
Q(4,"Apakah penjualan meningkat atau menurun sepanjang tahun?","Menilai arah pertumbuhan bisnis.","Perbandingan semester dan kuartal.",
 f"Secara umum **meningkat**: semester 2 ({rp(h2)}) lebih tinggi {pc(h2/h1-1)} dari semester 1 ({rp(h1)}). Kuartal: Q1 {jt(qs[1])}, Q2 {jt(qs[2])}, Q3 {jt(qs[3])}, Q4 {jt(qs[4])}.",
 f"| Kuartal | Penjualan (Rp) | Perubahan QoQ |\n|---|---|---|\n| Q1 | {idn(qs[1])} | - |\n| Q2 | {idn(qs[2])} | {pc(qs[2]/qs[1]-1)} |\n| Q3 | {idn(qs[3])} | {pc(qs[3]/qs[2]-1)} |\n| Q4 | {idn(qs[4])} | {pc(qs[4]/qs[3]-1)} |",
 f"Q3 sempat turun {pc(abs(qs[3]/qs[2]-1))} setelah Q2, lalu Q4 melonjak {pc(qs[4]/qs[3]-1)}. Pertumbuhan sangat bergantung pada momen akhir tahun, bukan pertumbuhan organik yang stabil.","Bangun momen penjualan di Q3 (mis. 'back to school', gajian-mid-year) agar tidak terlalu bergantung pada Q4.")
Q(5,"Apakah ada bulan dengan penjualan yang tidak biasa?","Anomali bisa berarti peluang yang bisa diulang atau risiko yang perlu dipahami.","Perbandingan MoM, z-score bulanan, dan komposisi tipe pelanggan per bulan.",
 f"Dua pola menonjol: (1) **Desember** tertinggi (z-score {idn((mo.s[12]-mo.s.mean())/mo.s.std(),2)}); (2) **Juni** melonjak {pc(mo.mom[6],0)} dari Mei dan hampir setara Maret (selisih {pc(mo.s[6]/mo.s[3]-1,1)}), padahal Juni bukan bulan perayaan. Penyebab Juni: porsi **reseller mencapai {pc(mo.res[6])}** dari penjualan Juni (rata-rata bulan lain {pc(mo.res.drop(6).mean())}).",
 tbl(pd.DataFrame({"Bulan":BL,"Penjualan (jt)":[idn(v/1e6,1) for v in mo.s],"Porsi Reseller":[pc(v) for v in mo.res]})),
 f"Lonjakan Juni bukan musiman konsumen umum, melainkan didorong pesanan reseller. Maret (+{pc(mo.mom[3],0)} MoM) berkaitan dengan persiapan Lebaran (Fashion {pc(f[(f.bulan_no==3)&(f.kategori=='Fashion')].net_sales.sum()/cat.s['Fashion'],1)} dari penjualan tahunan Fashion terjadi di Maret).",
 "Jadikan Juni sebagai 'kampanye reseller' tahunan (mis. paket grosir semester). Pantau konsentrasi reseller karena penjualan bisa fluktuatif jika sedikit reseller berhenti.")
Q(6,"Produk apa yang paling banyak terjual?","Volume tinggi mempengaruhi stok, gudang, dan logistik.","SUM Qty per produk (SQL: Q04).",
 f"**{pru.nama_produk[0]}** terlaris menurut unit ({idn(pru.u[0])} unit), diikuti {pru.nama_produk[1]} ({idn(pru.u[1])}) dan {pru.nama_produk[2]} ({idn(pru.u[2])}).",
 tbl(pru.head(5).assign(u=lambda d:d.u.map(idn),s=lambda d:d.s.map(idn))[["nama_produk","kategori","u","s"]].rename(columns={"nama_produk":"Produk","kategori":"Kategori","u":"Unit","s":"Penjualan (Rp)"})),
 "Produk volume tertinggi seluruhnya kategori Makanan & Minuman (harga murah, perputaran cepat) - berbeda dengan produk penyumbang uang terbesar (Q7).","Jaga ketersediaan stok produk volume tinggi; gunakan sebagai 'traffic driver' untuk menarik pelanggan, lalu tawarkan produk bermargin lebih tinggi.")
Q(7,"Produk apa yang memberi kontribusi penjualan terbesar?","Nilai uang menentukan prioritas fokus, bukan sekadar volume.","SUM Net_Sales per produk + margin (Excel: Analisis!A49 | SQL: Q03).",
 f"**{prs.nama_produk[0]}** ({rp(prs.s[0])}, {pc(prs.s[0]/tot)}) dan **{prs.nama_produk[1]}** ({rp(prs.s[1])}, {pc(prs.s[1]/tot)}). Tiga teratas = {pc(prs.head(3).s.sum()/tot)} dari total.",
 tbl(prs.head(10).assign(s=lambda d:d.s.map(idn),u=lambda d:d.u.map(idn),m=lambda d:d.m.map(pc))[["nama_produk","kategori","s","u","m"]].rename(columns={"nama_produk":"Produk","kategori":"Kategori","s":"Penjualan (Rp)","u":"Unit","m":"Margin"})),
 f"Dua produk elektronik besar (TV & smartphone) bernilai tinggi tetapi margin hanya {pc(prs.m[0],0)} dan {pc(prs.m[1],0)}: ramai tetapi tipis keuntungannya.","Naikkan profit lewat paket (TV + soundbar/aksesori) dan negosiasi HPP dengan pemasok untuk produk besar.","c03_top10_produk.png")
Q(8,"Berapa produk yang menyumbang 80% penjualan?","Menentukan fokus portofolio (analisis ABC/Pareto).","Cumulative share penjualan per produk.",
 f"**{n80} dari {len(prs)} produk** ({pc(n80/len(prs),0)}) menyumbang 80% penjualan.",
 tbl(pd.DataFrame({"Kelompok":["Top 3","Top 10",f"Top {n80}","Seluruh 36"],"% Penjualan":[pc(prs.head(3).s.sum()/tot),pc(prs.head(10).s.sum()/tot),pc(cs[n80-1]),"100%"]})),
 "Distribusi penjualan cukup merata (tidak terlalu timpang), tetapi ada ekor panjang produk bernilai kecil (Sabun Cuci Muka, Botol Minum, Shampoo masing-masing sekitar Rp14-15 juta).","Evaluasi produk ekor: bundling, naikkan visibilitas, atau pangkas SKU yang lambat dan bermargin rendah.")
Q(9,"Kategori mana yang kontribusi penjualannya paling besar?","Menentukan kategori inti bisnis.","GROUP BY kategori (Excel: Analisis!A32 | SQL: Q08).",
 f"**{cat.index[0]}** terbesar ({rp(cat.s.iloc[0])}; {pc(cat.sh.iloc[0])}), lalu {cat.index[1]} ({pc(cat.sh.iloc[1])}) dan {cat.index[2]} ({pc(cat.sh.iloc[2])}).",
 tbl(cat.reset_index().assign(s=lambda d:d.s.map(idn),sh=lambda d:d.sh.map(pc),u=lambda d:d.u.map(idn))[["kategori","s","sh","u"]].rename(columns={"kategori":"Kategori","s":"Penjualan (Rp)","sh":"Kontribusi","u":"Unit"})),
 "Elektronik dan Makanan & Minuman bersama menyumbang lebih dari separuh penjualan.","Pertahankan dua kategori ini sebagai 'mesin omzet', namun jangan abaikan kategori lain yang lebih menguntungkan (Q10).","c02_kategori.png")
Q(10,"Kategori produk apa yang paling menguntungkan?","Omzet besar belum tentu untung besar.","Profit dan margin per kategori.",
 f"Margin tertinggi: **Kecantikan & Perawatan ({pc(cat.m['Kecantikan & Perawatan'])})**. Profit terbesar (nominal): **Fashion ({rp(cat.p['Fashion'])}; {pc(cat.psh['Fashion'])} dari total profit)** meski hanya {pc(cat.sh['Fashion'])} dari penjualan. Elektronik terbesar penjualannya tapi margin hanya {pc(cat.m['Elektronik'])}.",
 tbl(cat.sort_values("p",ascending=False).reset_index().assign(p=lambda d:d.p.map(idn),m=lambda d:d.m.map(pc),psh=lambda d:d.psh.map(pc),sh=lambda d:d.sh.map(pc))[["kategori","p","psh","sh","m"]].rename(columns={"kategori":"Kategori","p":"Profit (Rp)","psh":"% dari profit","sh":"% dari penjualan","m":"Margin"})),
 "Terdapat 'jurang' antara kontribusi penjualan dan kontribusi profit: Elektronik 31% penjualan tetapi 18% profit; Fashion 15% penjualan tetapi 25% profit.","Alihkan sebagian anggaran promosi ke Fashion dan Kecantikan (profit per rupiah penjualan paling tinggi), sambil menjaga Elektronik di volume yang sehat.")
Q(11,"Wilayah mana yang menghasilkan penjualan tertinggi?","Menentukan prioritas investasi dan distribusi.","GROUP BY wilayah (Excel: Analisis!A41 | SQL: Q06).",
 f"**{rg.index[0]}** ({rp(rg.s.iloc[0])}; {pc(rg.sh.iloc[0])}) sedikit di atas **{rg.index[1]}** ({pc(rg.sh.iloc[1])}). Keduanya = {pc(rg.sh.iloc[:2].sum())} penjualan nasional.",
 tbl(rg.reset_index().assign(s=lambda d:d.s.map(idn),sh=lambda d:d.sh.map(pc),aov=lambda d:d.aov.map(idn),m=lambda d:d.m.map(pc))[["wilayah","s","sh","aov","m"]].rename(columns={"wilayah":"Wilayah","s":"Penjualan (Rp)","sh":"Kontribusi","aov":"AOV (Rp)","m":"Margin"})),
 f"Penjualan terpusat di Pulau Jawa. Margin antarwilayah hampir sama ({pc(rg.m.min())} - {pc(rg.m.max())}), sehingga perbedaan performa lebih ke volume, bukan efisiensi.","Fokus pertumbuhan di wilayah volume rendah (Sulawesi, Kalimantan) dengan program yang sesuai karakter lokal.","c04_wilayah.png")
Q(12,"Cabang/kota mana yang terbaik dan terlemah?","Evaluasi kinerja cabang individual.","GROUP BY kota (SQL: Q07).",
 f"Terbaik **{ct.index[0]}** ({rp(ct.s.iloc[0])}); terendah **{ct.index[-1]}** ({rp(ct.s.iloc[-1])}).",
 tbl(ct.reset_index().assign(s=lambda d:d.s.map(idn),p=lambda d:d.p.map(idn)).rename(columns={"kota":"Kota","s":"Penjualan (Rp)","p":"Profit (Rp)"})),
 f"Jakarta menyumbang {pc(ct.s.iloc[0]/tot)} penjualan. Cabang Tangerang ({rp(ct.s['Tangerang'])}) dan Palembang ({rp(ct.s['Palembang'])}) terendah.","Evaluasi potensi pasar Tangerang & Palembang (lokasi, promosi lokal, stok) sebelum menambah investasi.")
Q(13,"Apakah ada wilayah dengan nilai transaksi tinggi tetapi volume kecil?","Menemukan pasar 'kecil tapi bernilai'.","AOV per wilayah.",
 f"**Sumatera** ({rp(rg.aov['Sumatera'])}) dan **Kalimantan** ({rp(rg.aov['Kalimantan'])}) memiliki AOV tertinggi, sedangkan **Sulawesi** terendah ({rp(rg.aov['Sulawesi'])}). Kalimantan hanya {pc(rg.sh['Kalimantan'])} penjualan.",
 tbl(rg.sort_values("aov",ascending=False).reset_index().assign(aov=lambda d:d.aov.map(idn),o=lambda d:d.o.map(idn))[["wilayah","aov","o"]].rename(columns={"wilayah":"Wilayah","aov":"AOV (Rp)","o":"Transaksi"})),
 "Kalimantan: transaksi sedikit tetapi bernilai tinggi -> pelanggan di sana cenderung belanja besar sekali beli (stok/ongkir mungkin menjadi pertimbangan).","Uji program gratis ongkir/paket hemat di Kalimantan untuk menambah frekuensi transaksi.")
Q(14,"Channel penjualan mana yang paling besar?","Menentukan kanal yang perlu diperkuat.","GROUP BY sales_channel (Excel: Analisis!A63 | SQL: Q13).",
 f"**WhatsApp/Reseller** terbesar ({rp(chn.s['WhatsApp/Reseller'])}; {pc(chn.sh['WhatsApp/Reseller'])}) dengan hanya {pc(chn.o['WhatsApp/Reseller']/orders)} dari jumlah transaksi. Toko Fisik {pc(chn.sh['Toko Fisik'])}, Marketplace {pc(chn.sh['Marketplace'])}, Website/App {pc(chn.sh['Website/App'])}.",
 tbl(chn.reset_index().assign(s=lambda d:d.s.map(idn),o=lambda d:d.o.map(idn),sh=lambda d:d.sh.map(pc),aov=lambda d:d.aov.map(idn),m=lambda d:d.m.map(pc))[["sales_channel","s","o","sh","aov","m"]].rename(columns={"sales_channel":"Channel","s":"Penjualan (Rp)","o":"Transaksi","sh":"Kontribusi","aov":"AOV (Rp)","m":"Margin"})),
 f"Kanal digital milik sendiri (Website/App) paling kecil, padahal margin antarkanal relatif sama ({pc(chn.m.min())} - {pc(chn.m.max())}).","Perkuat Website/App (kupon pengguna baru, program loyalitas) dan formalkan program reseller (harga tier, katalog digital).","c05_channel_pelanggan.png")
Q(15,"Bagaimana perilaku belanja berdasarkan tipe pelanggan?","Segmentasi menentukan strategi retensi.","GROUP BY tipe_pelanggan (SQL: Q10).",
 f"**Reseller** hanya {pc(tp.csh['Reseller'])} dari pelanggan ({idn(tp.c['Reseller'])} orang) tetapi menyumbang **{pc(tp.sh['Reseller'])}** penjualan; belanja per transaksi {rp(tp.aov['Reseller'])} vs {rp(tp.aov['Reguler'])} (Reguler).",
 tbl(tp.reset_index().assign(c=lambda d:d.c.map(idn),sh=lambda d:d.sh.map(pc),csh=lambda d:d.csh.map(pc),aov=lambda d:d.aov.map(idn),pc=lambda d:d.pc.map(idn))[["tipe_pelanggan","c","csh","sh","aov","pc"]].rename(columns={"tipe_pelanggan":"Tipe","c":"Pelanggan","csh":"% Pelanggan","sh":"% Penjualan","aov":"AOV (Rp)","pc":"Belanja/pelanggan (Rp)"})),
 f"Member ({idn(tp.c['Member'])} pelanggan) belanja per transaksi sebanding Reguler ({rp(tp.aov['Member'])} vs {rp(tp.aov['Reguler'])}) - status Member belum menaikkan nilai belanja.","Beri insentif Member yang menaikkan frekuensi/nilai (poin berjenjang), dan layani reseller dengan account manager.")
Q(16,"Berapa persen pelanggan yang berbelanja lebih dari sekali?","Retensi lebih murah daripada akuisisi.","Jumlah order per pelanggan (SQL: Q11).",
 f"**{pc(rep)}** pelanggan berbelanja lebih dari sekali; {idn(one)} pelanggan ({pc(one/len(cu))}) hanya sekali.",
 tbl(pd.read_csv("04_SQL_Analysis/results/q11.csv").assign(total_belanja=lambda d:d.total_belanja.map(idn)).rename(columns={"kelompok":"Kelompok","jumlah_pelanggan":"Pelanggan","total_belanja":"Total belanja (Rp)","persen_pelanggan":"% Pelanggan"})),
 f"Pelanggan >5x beli adalah {pc(q11.jumlah_pelanggan[2]/q11.jumlah_pelanggan.sum())} pelanggan tetapi menghasilkan {pc(q11.total_belanja[2]/q11.total_belanja.sum())} penjualan pelanggan teridentifikasi.","Program 'beli kedua' (voucher setelah pembelian pertama) untuk memindahkan pelanggan 1x ke kelompok 2-5x.")
Q(17,"Seberapa bergantung penjualan pada sedikit pelanggan?","Konsentrasi pelanggan adalah risiko bisnis.","Analisis Pareto (SQL: Q12).",
 f"20% pelanggan teratas menghasilkan **{pc(top20)}** penjualan; 10 pelanggan teratas saja {pc(top10c)}.",
 tbl(cu.head(5).reset_index().assign(s=lambda d:d.s.map(idn))[["customer_id","o","s"]].rename(columns={"customer_id":"Customer","o":"Jumlah order","s":"Total belanja (Rp)"})),
 "Konsentrasi tinggi: kehilangan beberapa pelanggan besar akan terasa pada omzet.","Kelola pelanggan top (kunjungan, harga khusus, SLA) dan perbesar basis pelanggan menengah.","c08_pareto_pelanggan.png")
Q(18,"Bagaimana dampak diskon terhadap profit?","Diskon menaikkan volume tetapi menekan margin.","Margin per level diskon (SQL: Q14).",
 f"Margin turun dari **{pc(dsc.m[0])}** (tanpa diskon) menjadi **{pc(dsc.m[20])}** (diskon 20%). Transaksi diskon >=15% = {pc(len(disc_big)/len(f))} baris, {pc(disc_big.net_sales.sum()/tot)} penjualan, tetapi hanya {pc(disc_big.profit.sum()/prof)} profit.",
 tbl(dsc.reset_index().assign(n=lambda d:d.n.map(idn),s=lambda d:d.s.map(idn),m=lambda d:d.m.map(pc))[["discount_pct","n","s","m"]].rename(columns={"discount_pct":"Diskon %","n":"Item","s":"Penjualan (Rp)","m":"Margin"})),
 f"Pada Nov-Des tingkat diskon naik jadi {pc(mo.dr[11])}-{pc(mo.dr[12])} (bulan lain sekitar {pc(mo.dr.drop([11,12]).mean())}), margin turun ke {pc(mo.margin[11])}-{pc(mo.margin[12])} dari {pc(mo.margin.drop([11,12]).mean())}. Omzet Desember tertinggi, tetapi profit per rupiah penjualan terendah.",
 "Batasi diskon >=15% hanya untuk produk dengan margin tinggi (Kecantikan, Fashion); untuk Elektronik pakai bundling/hadiah, bukan potongan harga.","c06_diskon_margin.png")
Q(19,"Apakah akhir pekan atau tanggal gajian lebih ramai?","Menentukan jadwal promosi dan staf.","Rata-rata penjualan per hari weekday vs weekend; porsi tanggal 25-28 (SQL: Q15).",
 f"Rata-rata penjualan per hari **akhir pekan {rp(perday_we)}** vs weekday {rp(perday_wd)} ({pc(perday_we/perday_wd-1,0)} lebih tinggi). Tanggal 25-28 menyumbang {pc(f[f.order_date.dt.day.between(25,28)].net_sales.sum()/tot)} penjualan (hanya 4 dari ~30 hari = 13%).",
 tbl(dday.head(5).reset_index().assign(order_date=lambda d:d.order_date.dt.strftime('%d %b %Y'),net_sales=lambda d:d.net_sales.map(idn)).rename(columns={"order_date":"Hari puncak","net_sales":"Penjualan (Rp)"})),
 "Hari puncak: 25 Des, 12 Des (12.12), 29 Mar (jelang Lebaran). Pola gajian dan weekend nyata.","Jadwalkan flash sale pada akhir pekan dan tanggal 25-28; tambah staf toko/admin WA di jam & hari tersebut.")
Q(20,"Pelanggan mana yang berisiko hilang (dormant)?","Win-back lebih murah daripada akuisisi baru.","Pelanggan yang terakhir belanja sebelum 1 Okt 2025 (>90 hari tanpa transaksi).",
 f"**{idn(len(dorm))} pelanggan ({pc(len(dorm)/len(cu))})** tidak berbelanja sejak sebelum Oktober, dengan nilai belanja historis {rp(dormv)} ({pc(dormv/cu.s.sum())} penjualan pelanggan). **{len(big)} di antaranya** bernilai di atas median ({rp(big.s.sum())}).",
 tbl(big.sort_values("s",ascending=False).head(5).reset_index().assign(s=lambda d:d.s.map(idn),last=lambda d:d['last'].dt.strftime('%d %b %Y'))[["customer_id","o","s","last"]].rename(columns={"customer_id":"Customer","o":"Jumlah order","s":"Total belanja (Rp)","last":"Terakhir belanja"})),
 "Sekitar sepertiga basis pelanggan 'tidur', beberapa di antaranya pelanggan bernilai.","Kampanye win-back personal (WhatsApp) untuk pelanggan dormant bernilai tinggi dengan voucher terbatas waktu.")
Q(21,"Strategi apa yang dapat dilakukan untuk meningkatkan penjualan?","Merangkum seluruh temuan menjadi tindakan.","Sintesis Q1-Q20.",
 "Lima strategi prioritas (rinci di dokumen Insight & Rekomendasi): (1) optimalkan diskon, (2) perkuat reseller & loyalitas, (3) dorong kategori profit tinggi, (4) kembangkan wilayah di luar Jawa, (5) kurangi ketergantungan pada Q4.",
 tbl(pd.DataFrame({"Strategi":["Disiplin diskon","Program reseller & loyalitas","Fokus kategori profit tinggi","Ekspansi wilayah","Ratakan musiman"],"Bukti":[f"Margin {pc(dsc.m[0])} -> {pc(dsc.m[20])} pada diskon 20%",f"Reseller {pc(tp.csh['Reseller'])} pelanggan = {pc(tp.sh['Reseller'])} penjualan","Fashion 25% profit dari 15% penjualan",f"Kalimantan & Sulawesi hanya {pc(rg.sh['Kalimantan']+rg.sh['Sulawesi'])}",f"Nov-Des = {pc(nd_share)} penjualan"]})),
 "Pertumbuhan terbaik datang dari memperbaiki kualitas penjualan (margin, retensi) - bukan hanya menaikkan omzet.","Mulai dari tindakan berdampak cepat: batasi diskon, kampanye win-back, dan paket produk.")
open("07_Project_Documentation/03_Business_Questions_and_Answers.md","w").write("\n".join(out)); print("QA ok",len(out)-2)
print(dict(top20=top20,rep=rep,dorm=len(dorm),big=len(big)))
