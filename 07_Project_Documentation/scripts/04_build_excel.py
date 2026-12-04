import pandas as pd, numpy as np, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.comments import Comment

NAVY="0B1F3A"; BLUE="1F6FEB"; LBLUE="DCE9FD"; GREY="F3F5F9"; F="Arial"
fH=Font(name=F,bold=True,color="FFFFFF",size=10); fB=Font(name=F,size=10); fBold=Font(name=F,size=10,bold=True)
fT=Font(name=F,size=16,bold=True,color=NAVY); fIn=Font(name=F,size=10,color="0000FF",bold=True)
hfill=PatternFill("solid",fgColor=NAVY); bfill=PatternFill("solid",fgColor=BLUE); lfill=PatternFill("solid",fgColor=LBLUE); gfill=PatternFill("solid",fgColor=GREY)
thin=Side(style="thin",color="C9D3E3"); box=Border(left=thin,right=thin,top=thin,bottom=thin)
def hdr(ws,row,c1,labels,fill=hfill):
    for i,l in enumerate(labels):
        c=ws.cell(row,c1+i,l); c.font=fH; c.fill=fill; c.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True); c.border=box
def style_range(ws,rng,font=fB,fmt=None,fill=None):
    for row in ws[rng]:
        for c in row:
            c.font=font; c.border=box
            if fmt: c.number_format=fmt
            if fill: c.fill=fill

raw=pd.read_csv("01_Raw_Dataset/raw_sales.csv",dtype=str)
prd=pd.read_csv("01_Raw_Dataset/raw_products.csv",dtype=str)
flat=pd.read_csv("02_Cleaned_Dataset/sales_clean_flat.csv")
prd_clean=pd.read_csv("02_Cleaned_Dataset/dim_product.csv")
cleanlog=pd.read_csv("02_Cleaned_Dataset/cleaning_log.csv")
wb=Workbook()

# ============ 1. PETUNJUK ============
ws=wb.active; ws.title="Petunjuk"; ws.sheet_view.showGridLines=False
ws["B2"]="Sales Performance Analysis - Workbook Excel"; ws["B2"].font=fT
ws["B3"]="PT Nusantara Retail Sejahtera | Periode Jan-Des 2025 | Disusun oleh: M. Yaman Darmawan"; ws["B3"].font=Font(name=F,size=10,italic=True,color="555555")
rows=[("Dashboard","Dashboard interaktif: pilih Wilayah & Kategori pada sel biru, semua KPI dan grafik ikut berubah."),
("Analisis","Tabel EDA (KPI, bulanan, kategori, produk, wilayah, channel, tipe pelanggan) - semuanya rumus SUMIFS/COUNTIFS."),
("Dash_Data","Tabel perantara yang menjadi sumber grafik dashboard (mengikuti pilihan filter)."),
("Clean_Sales","Data bersih siap analisis (3.873 baris). Sudah berformat Excel Table 'tblSales' -> siap untuk Insert > PivotTable."),
("Raw_Sales","Data mentah apa adanya + kolom bantu rumus cleaning (kolom L-W). INI tempat belajar proses cleaning."),
("Master_Produk","Master produk mentah + rumus pembersih kategori/nama (kolom F-G)."),
("Ref_Mapping","Tabel acuan penyeragaman penulisan channel & metode bayar."),
("Log_Cleaning","Ringkasan masalah data yang ditemukan dan cara penanganannya."),
("Rumus_Cleaning","Penjelasan sederhana setiap rumus yang dipakai."),
("Validasi","Pemeriksaan rekonsiliasi raw vs clean (semua harus 'OK').")]
hdr(ws,5,2,["Sheet","Isi"])
for i,(a,b) in enumerate(rows):
    ws.cell(6+i,2,a).font=fBold; ws.cell(6+i,3,b).font=fB
    ws.cell(6+i,2).hyperlink=f"#'{a}'!A1"; ws.cell(6+i,2).font=Font(name=F,size=10,bold=True,color=BLUE,underline="single")
ws["B18"]="Legenda warna"; ws["B18"].font=fBold
ws["B19"]="Biru tebal"; ws["B19"].font=fIn; ws["C19"]="Sel input/filter yang boleh Anda ubah (dropdown di Dashboard)"; ws["C19"].font=fB
ws["B20"]="Header biru tua"; ws["B20"].fill=hfill; ws["B20"].font=fH; ws["C20"]="Judul kolom"; ws["C20"].font=fB
ws["B22"]="Catatan: PivotTable & Slicer tidak dapat dibuat otomatis oleh skrip, tetapi panduan langkah-demi-langkahnya ada di 07_Project_Documentation/05_Panduan_PivotTable_Slicer.md. Dashboard ini memakai dropdown + rumus sebagai filter interaktif."
ws["B22"].font=Font(name=F,size=10,italic=True); ws["B22"].alignment=Alignment(wrap_text=True,vertical="top"); ws.merge_cells("B22:C24")
ws.column_dimensions["A"].width=2; ws.column_dimensions["B"].width=22; ws.column_dimensions["C"].width=110

# ============ 2. RAW_SALES ============
rs=wb.create_sheet("Raw_Sales")
cols=list(raw.columns)
hdr(rs,1,1,cols)
NR=len(raw); LR=NR+1
def conv(col,v):
    if pd.isna(v): return None
    if col in("quantity","discount_pct"): return int(float(v))
    if col=="unit_price": return int(v) if re.fullmatch(r"\d+",v) else v
    return v
for r,row in enumerate(raw.itertuples(index=False),start=2):
    for c,(col,v) in enumerate(zip(cols,row),start=1):
        rs.cell(r,c,conv(col,v))
helpers=["ID_Bersih","Cek_Duplikat","Tgl_Bersih","Harga_Angka","Harga_Master","Cek_Harga","Cek_Qty","Status_Baris","Jml_Kosong","Channel_Bersih","Payment_Bersih","Diskon_Bersih"]
hdr(rs,1,12,helpers,fill=bfill)
PM=f"Master_Produk!$A$2:$A${len(prd)+1}"; PH=f"Master_Produk!$D$2:$D${len(prd)+1}"
months='{"Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"}'
for r in range(2,LR+1):
    rs[f"L{r}"]=f"=UPPER(TRIM(D{r}))"
    rs[f"M{r}"]=f'=COUNTIFS($A$2:A{r},A{r},$B$2:B{r},B{r},$L$2:L{r},L{r},$E$2:E{r},E{r})'
    rs[f"N{r}"]=(f'=IF(ISNUMBER(FIND("-",B{r})),DATE(VALUE(LEFT(B{r},4)),VALUE(MID(B{r},6,2)),VALUE(RIGHT(B{r},2))),'
                 f'IF(ISNUMBER(FIND("/",B{r})),DATE(VALUE(RIGHT(B{r},4)),VALUE(MID(B{r},4,2)),VALUE(LEFT(B{r},2))),'
                 f'DATE(VALUE(RIGHT(B{r},4)),MATCH(MID(B{r},4,3),{months},0),VALUE(LEFT(B{r},2)))))')
    rs[f"O{r}"]=f'=IF(ISNUMBER(F{r}),F{r},VALUE(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(F{r},"Rp",""),".","")," ","")))'
    rs[f"P{r}"]=f'=INDEX({PH},MATCH(L{r},{PM},0))'
    rs[f"Q{r}"]=f'=IF(O{r}<>P{r},"ANOMALI","OK")'
    rs[f"R{r}"]=f'=IF(E{r}<=0,"INVALID",IF(AND(P{r}>=1000000,E{r}>5),"INVALID","OK"))'
    rs[f"S{r}"]=f'=IF(M{r}>1,"HAPUS-DUPLIKAT",IF(R{r}="INVALID","HAPUS-QTY","SIMPAN"))'
    rs[f"T{r}"]=f'=COUNTBLANK(A{r}:J{r})'
    rs[f"U{r}"]=f'=IF(TRIM(I{r})="","Tidak Diketahui",INDEX(Ref_Mapping!$B$2:$B$14,MATCH(TRIM(I{r}),Ref_Mapping!$A$2:$A$14,0)))'
    rs[f"V{r}"]=f'=IF(TRIM(H{r})="","Tidak Diketahui",INDEX(Ref_Mapping!$E$2:$E$16,MATCH(TRIM(H{r}),Ref_Mapping!$D$2:$D$16,0)))'
    rs[f"W{r}"]=f'=IF(G{r}="",0,G{r})'
    rs[f"N{r}"].number_format="dd/mm/yyyy"
    for c in "OP": rs[f"{c}{r}"].number_format="#,##0"
for row in rs.iter_rows(min_row=2,max_row=LR):
    for c in row: c.font=fB
rs.freeze_panes="B2"; rs.auto_filter.ref=f"A1:W{LR}"
for i,w in enumerate([16,14,11,11,9,15,10,14,18,9,2,11,11,12,13,13,10,10,16,10,17,16,12],start=1): rs.column_dimensions[CL(i)].width=w
rs["L1"].comment=Comment("Kolom L-W = kolom bantu (rumus) untuk proses cleaning. Lihat sheet Rumus_Cleaning.","Analis")

# ============ 3. MASTER_PRODUK ============
mp=wb.create_sheet("Master_Produk")
hdr(mp,1,1,list(prd.columns)); hdr(mp,1,6,["Kategori_Bersih","Nama_Bersih"],fill=bfill)
for r,row in enumerate(prd.itertuples(index=False),start=2):
    for c,v in enumerate(row,start=1): mp.cell(r,c,int(v) if c>=4 else v).font=fB
    mp[f"F{r}"]=f'=PROPER(TRIM(SUBSTITUTE(SUBSTITUTE(LOWER(C{r})," & ","&"),"&"," & ")))'
    mp[f"G{r}"]=f'=TRIM(B{r})'; mp[f"F{r}"].font=fB; mp[f"G{r}"].font=fB
    mp[f"D{r}"].number_format="#,##0"; mp[f"E{r}"].number_format="#,##0"
for i,w in enumerate([11,34,26,12,13,26,34],start=1): mp.column_dimensions[CL(i)].width=w
mp.freeze_panes="A2"

# ============ 4. REF_MAPPING ============
rm=wb.create_sheet("Ref_Mapping")
ch=[("Toko Fisik","Toko Fisik"),("toko fisik","Toko Fisik"),("Offline","Toko Fisik"),("Marketplace","Marketplace"),("Market Place","Marketplace"),("Website/App","Website/App"),("website","Website/App"),("Web/App","Website/App"),("WhatsApp/Reseller","WhatsApp/Reseller"),("WA Reseller","WhatsApp/Reseller")]
py=[("QRIS","QRIS"),("Transfer Bank","Transfer Bank"),("transfer","Transfer Bank"),("E-Wallet","E-Wallet"),("Ewallet","E-Wallet"),("Kartu Kredit","Kartu Kredit"),("CC","Kartu Kredit"),("Tunai","Tunai"),("Cash","Tunai"),("COD","COD")]
hdr(rm,1,1,["Variasi Channel (mentah)","Channel Baku"]); hdr(rm,1,4,["Variasi Payment (mentah)","Payment Baku"])
for i,(a,b) in enumerate(ch,start=2): rm.cell(i,1,a).font=fB; rm.cell(i,2,b).font=fB
for i,(a,b) in enumerate(py,start=2): rm.cell(i,4,a).font=fB; rm.cell(i,5,b).font=fB
rm["A13"]="(MATCH tidak membedakan huruf besar/kecil, jadi 'qris' & 'QRIS' otomatis cocok; TRIM menghapus spasi liar)"; rm["A13"].font=Font(name=F,size=9,italic=True)
for c,w in zip("ABCDE",[26,20,3,26,20]): rm.column_dimensions[c].width=w

# ============ 5. CLEAN_SALES ============
cs=wb.create_sheet("Clean_Sales")
cc=["Order_ID","Line_No","Tanggal","Tahun","Bulan_No","Bulan","Customer_ID","Nama_Pelanggan","Tipe_Pelanggan","Product_ID","Nama_Produk","Kategori","Kota","Wilayah","Channel","Payment","Qty","Harga_Satuan","Diskon_Pct","Harga_Pokok","Gross_Sales","Diskon_Rp","Net_Sales","COGS","Profit","Flag_Order","Flag_Order_Kategori"]
hdr(cs,1,1,cc)
flat=flat.merge(prd_clean[["product_id","harga_pokok"]],on="product_id")
flat=flat.sort_values(["order_date","order_id","line_no"]).reset_index(drop=True)
flat["flag_order"]=(flat.line_no==1).astype(int)
first_cat=flat.groupby("order_id").kategori.transform("first")
flat["flag_ok"]=((flat.line_no==1)|(flat.kategori!=first_cat)).astype(int)
NC=len(flat); LC=NC+1
import datetime as dt
for r,x in enumerate(flat.itertuples(index=False),start=2):
    d=dt.datetime.strptime(x.order_date,"%Y-%m-%d")
    vals=[x.order_id,x.line_no,d,x.tahun,x.bulan_no,x.bulan,x.customer_id,x.nama_pelanggan,x.tipe_pelanggan,x.product_id,x.nama_produk,x.kategori,x.kota,x.wilayah,x.sales_channel,x.payment_method,x.quantity,x.unit_price,x.discount_pct,x.harga_pokok]
    for c,v in enumerate(vals,start=1): cs.cell(r,c,v)
    cs[f"U{r}"]=f"=Q{r}*R{r}"; cs[f"V{r}"]=f"=ROUND(U{r}*S{r}/100,0)"; cs[f"W{r}"]=f"=U{r}-V{r}"; cs[f"X{r}"]=f"=Q{r}*T{r}"; cs[f"Y{r}"]=f"=W{r}-X{r}"
    cs[f"Z{r}"]=int(x.flag_order); cs[f"AA{r}"]=int(x.flag_ok)
    cs[f"C{r}"].number_format="dd/mm/yyyy"
    for c in ["R","T","U","V","W","X","Y"]: cs[f"{c}{r}"].number_format="#,##0"
for row in cs.iter_rows(min_row=2,max_row=LC):
    for c in row: c.font=fB
t=Table(displayName="tblSales",ref=f"A1:AA{LC}"); t.tableStyleInfo=TableStyleInfo(name="TableStyleMedium2",showRowStripes=True); cs.add_table(t)
cs.freeze_panes="D2"
for i,w in enumerate([16,8,11,7,9,11,11,20,13,10,28,22,12,20,17,14,6,12,9,12,13,11,13,13,12,10,12],start=1): cs.column_dimensions[CL(i)].width=w
cs["Z1"].comment=Comment("Kolom bantu: 1 = baris pertama dari sebuah order (untuk menghitung jumlah transaksi unik).","Analis")
cs["AA1"].comment=Comment("Kolom bantu: 1 = kemunculan pertama pasangan (order, kategori) - untuk hitung transaksi unik saat filter kategori.","Analis")
R=lambda col: f"Clean_Sales!${col}$2:${col}${LC}"
NET,PRO,QTY,KAT,WIL,CHN,ORD,OKT,BLN,PID,NAM,CID,TIP=R("W"),R("Y"),R("Q"),R("L"),R("N"),R("O"),R("Z"),R("AA"),R("E"),R("J"),R("K"),R("G"),R("I")

# ============ 6. ANALISIS ============
an=wb.create_sheet("Analisis"); an.sheet_view.showGridLines=False
an["A1"]="Exploratory Data Analysis (EDA) - semua angka berasal dari rumus pada Clean_Sales"; an["A1"].font=fT
hdr(an,3,1,["KPI","Nilai","Rumus"])
kp=[("Total Penjualan (Net Sales, Rp)",f"=SUM({NET})","#,##0","SUM(Net_Sales)"),
("Total Profit (Rp)",f"=SUM({PRO})","#,##0","SUM(Profit)"),
("Margin Profit",f"=B5/B4","0.0%","Profit / Net Sales"),
("Total Transaksi (order unik)",f"=SUM({ORD})","#,##0","Jumlah Flag_Order = 1"),
("Total Item Terjual (unit)",f"=SUM({QTY})","#,##0","SUM(Qty)"),
("Jumlah Pelanggan Aktif (tanpa UNKNOWN)",f'=SUMPRODUCT(({CID}<>"UNKNOWN")/COUNTIF({CID},{CID}&""))',"#,##0","Hitung unik customer_id"),
("Rata-rata Nilai Transaksi (AOV, Rp)",f"=B4/B7","#,##0","Net Sales / Transaksi"),
("Total Diskon Diberikan (Rp)",f"=SUM({R('V')})","#,##0","SUM(Diskon_Rp)"),
("Rata-rata Item per Transaksi",f"=B8/B7","0.00","Unit / Transaksi")]
for i,(a,f_,fmt,d) in enumerate(kp,start=4):
    an.cell(i,1,a); an.cell(i,2,f_); an.cell(i,3,d)
    style_range(an,f"A{i}:C{i}"); an.cell(i,2).number_format=fmt; an.cell(i,2).font=fBold
# Bulanan
bn=["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus","September","Oktober","November","Desember"]
hdr(an,15,1,["Bulan","Penjualan (Rp)","Profit (Rp)","Transaksi","Unit","MoM %","Kontribusi %"])
for i,b in enumerate(bn):
    r=16+i; an.cell(r,1,b)
    an.cell(r,2,f"=SUMIFS({NET},{BLN},{i+1})"); an.cell(r,3,f"=SUMIFS({PRO},{BLN},{i+1})")
    an.cell(r,4,f"=SUMIFS({ORD},{BLN},{i+1})"); an.cell(r,5,f"=SUMIFS({QTY},{BLN},{i+1})")
    an.cell(r,6,"" if i==0 else f"=B{r}/B{r-1}-1"); an.cell(r,7,f"=B{r}/$B$4")
    style_range(an,f"A{r}:G{r}")
    for c,fm in zip("BCDEFG",["#,##0","#,##0","#,##0","#,##0","0.0%","0.0%"]): an[f"{c}{r}"].number_format=fm
an["A28"]="Total"; an["B28"]="=SUM(B16:B27)"; an["C28"]="=SUM(C16:C27)"; an["D28"]="=SUM(D16:D27)"; an["E28"]="=SUM(E16:E27)"
style_range(an,"A28:G28",font=fBold,fill=lfill)
for c in "BCDE": an[f"{c}28"].number_format="#,##0"
# Kategori
cats=flat.groupby("kategori").net_sales.sum().sort_values(ascending=False).index.tolist()
hdr(an,31,1,["Kategori","Penjualan (Rp)","Profit (Rp)","Unit","Kontribusi Penjualan %","Margin %"])
for i,k in enumerate(cats):
    r=32+i; an.cell(r,1,k)
    an.cell(r,2,f"=SUMIFS({NET},{KAT},A{r})"); an.cell(r,3,f"=SUMIFS({PRO},{KAT},A{r})"); an.cell(r,4,f"=SUMIFS({QTY},{KAT},A{r})")
    an.cell(r,5,f"=B{r}/$B$4"); an.cell(r,6,f"=C{r}/B{r}"); style_range(an,f"A{r}:F{r}")
    for c,fm in zip("BCDEF",["#,##0","#,##0","#,##0","0.0%","0.0%"]): an[f"{c}{r}"].number_format=fm
# Wilayah
regs=flat.groupby("wilayah").net_sales.sum().sort_values(ascending=False).index.tolist()
hdr(an,40,1,["Wilayah","Penjualan (Rp)","Profit (Rp)","Transaksi","Kontribusi %","AOV (Rp)"])
for i,k in enumerate(regs):
    r=41+i; an.cell(r,1,k)
    an.cell(r,2,f"=SUMIFS({NET},{WIL},A{r})"); an.cell(r,3,f"=SUMIFS({PRO},{WIL},A{r})"); an.cell(r,4,f"=SUMIFS({ORD},{WIL},A{r})")
    an.cell(r,5,f"=B{r}/$B$4"); an.cell(r,6,f"=B{r}/D{r}"); style_range(an,f"A{r}:F{r}")
    for c,fm in zip("BCDEF",["#,##0","#,##0","#,##0","0.0%","#,##0"]): an[f"{c}{r}"].number_format=fm
# Top 10 produk
top=flat.groupby(["product_id","nama_produk"]).net_sales.sum().sort_values(ascending=False).head(10).reset_index()
hdr(an,49,1,["Peringkat","Product_ID","Nama Produk","Penjualan (Rp)","Unit","Profit (Rp)","Margin %"])
for i,x in enumerate(top.itertuples()):
    r=50+i; an.cell(r,1,i+1); an.cell(r,2,x.product_id); an.cell(r,3,x.nama_produk)
    an.cell(r,4,f"=SUMIFS({NET},{PID},B{r})"); an.cell(r,5,f"=SUMIFS({QTY},{PID},B{r})"); an.cell(r,6,f"=SUMIFS({PRO},{PID},B{r})"); an.cell(r,7,f"=F{r}/D{r}")
    style_range(an,f"A{r}:G{r}")
    for c,fm in zip("DEFG",["#,##0","#,##0","#,##0","0.0%"]): an[f"{c}{r}"].number_format=fm
# Channel
chs=["WhatsApp/Reseller","Toko Fisik","Marketplace","Website/App","Tidak Diketahui"]
hdr(an,62,1,["Channel","Penjualan (Rp)","Transaksi","Kontribusi %","AOV (Rp)"])
for i,k in enumerate(chs):
    r=63+i; an.cell(r,1,k); an.cell(r,2,f"=SUMIFS({NET},{CHN},A{r})"); an.cell(r,3,f"=SUMIFS({ORD},{CHN},A{r})"); an.cell(r,4,f"=B{r}/$B$4"); an.cell(r,5,f"=B{r}/C{r}")
    style_range(an,f"A{r}:E{r}")
    for c,fm in zip("BCDE",["#,##0","#,##0","0.0%","#,##0"]): an[f"{c}{r}"].number_format=fm
# Tipe pelanggan
tps=["Reseller","Reguler","Member","Tidak Diketahui"]
hdr(an,70,1,["Tipe Pelanggan","Penjualan (Rp)","Transaksi","Kontribusi %","AOV (Rp)"])
for i,k in enumerate(tps):
    r=71+i; an.cell(r,1,k); an.cell(r,2,f"=SUMIFS({NET},{TIP},A{r})"); an.cell(r,3,f"=SUMIFS({ORD},{TIP},A{r})"); an.cell(r,4,f"=B{r}/$B$4"); an.cell(r,5,f"=B{r}/C{r}")
    style_range(an,f"A{r}:E{r}")
    for c,fm in zip("BCDE",["#,##0","#,##0","0.0%","#,##0"]): an[f"{c}{r}"].number_format=fm
for c,w in zip("ABCDEFG",[38,18,30,17,20,16,14]): an.column_dimensions[c].width=w

# ============ 7. DASH_DATA + DASHBOARD ============
dd=wb.create_sheet("Dash_Data"); db=wb.create_sheet("Dashboard",1); db.sheet_view.showGridLines=False
wl=["Semua"]+regs; kl=["Semua"]+cats
dd["A1"]="Kriteria Wilayah"; dd["B1"]='=IF(Dashboard!$D$4="Semua","*",Dashboard!$D$4)'
dd["A2"]="Kriteria Kategori"; dd["B2"]='=IF(Dashboard!$D$5="Semua","*",Dashboard!$D$5)'
dd["D1"]="List Wilayah"; dd["E1"]="List Kategori"
for i,v in enumerate(wl): dd.cell(2+i,4,v)
for i,v in enumerate(kl): dd.cell(2+i,5,v)
CW,CK="Dash_Data!$B$1","Dash_Data!$B$2"
hdr(dd,5,1,["Bulan","Penjualan (Rp jt)","Profit (Rp jt)"])
for i,b in enumerate(bn):
    r=6+i; dd.cell(r,1,b[:3]); dd.cell(r,2,f"=SUMIFS({NET},{BLN},{i+1},{WIL},{CW},{KAT},{CK})/1000000"); dd.cell(r,3,f"=SUMIFS({PRO},{BLN},{i+1},{WIL},{CW},{KAT},{CK})/1000000")
hdr(dd,20,1,["Kategori","Penjualan (Rp jt)"])
for i,k in enumerate(cats): r=21+i; dd.cell(r,1,k); dd.cell(r,2,f"=SUMIFS({NET},{KAT},A{r},{WIL},{CW})/1000000")
hdr(dd,29,1,["Wilayah","Penjualan (Rp jt)"])
for i,k in enumerate(regs): r=30+i; dd.cell(r,1,k); dd.cell(r,2,f"=SUMIFS({NET},{WIL},A{r},{KAT},{CK})/1000000")
hdr(dd,38,1,["Produk (Top 10 keseluruhan)","Penjualan (Rp jt)"])
for i,x in enumerate(top.itertuples()): r=39+i; dd.cell(r,1,x.nama_produk); dd.cell(r,2,f"=SUMIFS({NET},{PID},\"{x.product_id}\",{WIL},{CW},{KAT},{CK})/1000000")
hdr(dd,51,1,["Channel","Penjualan (Rp jt)"])
for i,k in enumerate(chs[:4]): r=52+i; dd.cell(r,1,k); dd.cell(r,2,f"=SUMIFS({NET},{CHN},A{r},{WIL},{CW},{KAT},{CK})/1000000")
for row in dd.iter_rows(min_row=1,max_row=60):
    for c in row:
        if c.font!=fH and c.fill!=hfill: c.font=fB
for r in list(range(6,18))+list(range(21,27))+list(range(30,36))+list(range(39,49))+list(range(52,56)):
    for c in "BC": dd[f"{c}{r}"].number_format="#,##0.0"
dd.column_dimensions["A"].width=30
for c in "BCDE": dd.column_dimensions[c].width=22
# Dashboard
for c in range(1,30): db.column_dimensions[CL(c)].width=11
db.column_dimensions["A"].width=2
for r in range(1,3):
    for c in range(1,20): db.cell(r,c).fill=hfill
db["B1"]="SALES PERFORMANCE DASHBOARD"; db["B1"].font=Font(name=F,size=20,bold=True,color="FFFFFF")
db["B2"]="PT Nusantara Retail Sejahtera  |  Januari - Desember 2025  |  Satuan grafik: Rp juta"; db["B2"].font=Font(name=F,size=10,color="BFD3F5")
db.row_dimensions[1].height=34
db["B4"]="Filter Wilayah:"; db["B5"]="Filter Kategori:"
for a in("B4","B5"): db[a].font=fBold
db["D4"]="Semua"; db["D5"]="Semua"
for a in ("D4","D5"):
    db.merge_cells(f"{a}:F{a[1]}"); db[a].font=fIn; db[a].fill=lfill; db[a].border=box; db[a].alignment=Alignment(horizontal="center")
dv1=DataValidation(type="list",formula1=f"=Dash_Data!$D$2:$D${1+len(wl)}",allow_blank=False); dv2=DataValidation(type="list",formula1=f"=Dash_Data!$E$2:$E${1+len(kl)}",allow_blank=False)
db.add_data_validation(dv1); db.add_data_validation(dv2); dv1.add("D4"); dv2.add("D5")
db["H4"]="<- pilih dari dropdown (sel biru). Semua KPI & grafik otomatis menyesuaikan."; db["H4"].font=Font(name=F,size=9,italic=True,color="555555")
SW=f"{WIL},{CW},{KAT},{CK}"
cards=[("Total Penjualan",f"=SUMIFS({NET},{SW})",'"Rp "#,##0.0,," jt"'),
("Total Profit",f"=SUMIFS({PRO},{SW})",'"Rp "#,##0.0,," jt"'),
("Margin Profit",f"=IF(B8=0,0,E8/B8)".replace("B8","B8"),"0.0%"),
("Jumlah Transaksi",f'=IF(Dashboard!$D$5="Semua",SUMIFS({ORD},{WIL},{CW}),SUMIFS({OKT},{WIL},{CW},{KAT},{CK}))',"#,##0"),
("Unit Terjual",f"=SUMIFS({QTY},{SW})","#,##0"),
("Rata-rata Nilai Transaksi","=IF(K8=0,0,B8/K8)",'"Rp "#,##0,," rb"')]
# posisi kartu: tiap kartu 3 kolom (B-D, E-G, H-J, K-M, N-P, Q-S)
pos=[2,5,8,11,14,17]
cards=[("Total Penjualan",f"=SUMIFS({NET},{SW})",'"Rp "#,##0.0,," jt"'),
("Total Profit",f"=SUMIFS({PRO},{SW})",'"Rp "#,##0.0,," jt"'),
("Margin Profit","=IF(B8=0,0,E8/B8)","0.0%"),
("Jumlah Transaksi",f'=IF(Dashboard!$D$5="Semua",SUMIFS({ORD},{WIL},{CW}),SUMIFS({OKT},{WIL},{CW},{KAT},{CK}))',"#,##0"),
("Unit Terjual",f"=SUMIFS({QTY},{SW})","#,##0"),
("Rata-rata Nilai Transaksi","=IF(K8=0,0,B8/K8)",'"Rp "#,##0," rb"')]
for (lab,fm,nf),c0 in zip(cards,pos):
    a=CL(c0); z=CL(c0+2)
    db.merge_cells(f"{a}7:{z}7"); db.merge_cells(f"{a}8:{z}9")
    db[f"{a}7"]=lab; db[f"{a}7"].font=Font(name=F,size=9,bold=True,color="3A4A66"); db[f"{a}7"].alignment=Alignment(horizontal="left",indent=1)
    db[f"{a}8"]=fm; db[f"{a}8"].number_format=nf; db[f"{a}8"].font=Font(name=F,size=18,bold=True,color=NAVY); db[f"{a}8"].alignment=Alignment(horizontal="left",vertical="center",indent=1)
    for r in (7,8,9):
        for c in range(c0,c0+3): db.cell(r,c).fill=gfill
    for c in range(c0,c0+3):
        db.cell(7,c).border=Border(top=Side(style="medium",color=BLUE))
def style_chart(ch,title,w=19.0,h=7.6):
    ch.title=title; ch.width=w; ch.height=h; ch.legend=None
def bar(title,cat_ref,val_ref,anchor,horizontal=False,color=BLUE):
    c=BarChart(); c.type="bar" if horizontal else "col"; style_chart(c,title)
    c.add_data(val_ref,titles_from_data=True); c.set_categories(cat_ref); c.series[0].graphicalProperties.solidFill=color; c.gapWidth=60
    c.dataLabels=DataLabelList(); c.dataLabels.showVal=True; c.dataLabels.numFmt="#,##0"; c.dataLabels.showSerName=False; c.dataLabels.showCatName=False; c.dataLabels.showLegendKey=False
    if horizontal: c.x_axis.scaling.orientation="maxMin"
    c.y_axis.numFmt="#,##0"; c.y_axis.majorGridlines=None; c.x_axis.delete=False; c.y_axis.delete=False
    db.add_chart(c,anchor)
# 1 tren
lc=LineChart(); style_chart(lc,"Tren Penjualan & Profit Bulanan (Rp jt)",w=38.2)
lc.add_data(Reference(dd,min_col=2,max_col=3,min_row=5,max_row=17),titles_from_data=True); lc.set_categories(Reference(dd,min_col=1,min_row=6,max_row=17))
lc.series[0].graphicalProperties.line.solidFill=BLUE; lc.series[0].graphicalProperties.line.width=32000; lc.series[0].smooth=False
lc.series[1].graphicalProperties.line.solidFill="0B1F3A"; lc.series[1].graphicalProperties.line.width=24000; lc.series[1].smooth=False
lc.legend=lc.legend if False else None
from openpyxl.chart.legend import Legend
lc.legend=Legend(); lc.legend.position="b"; lc.y_axis.numFmt="#,##0"; lc.x_axis.delete=False; lc.y_axis.delete=False
db.add_chart(lc,"B11")
bar("Penjualan per Kategori (Rp jt)",Reference(dd,min_col=1,min_row=21,max_row=26),Reference(dd,min_col=2,min_row=20,max_row=26),"B27",horizontal=True)
bar("Penjualan per Wilayah (Rp jt)",Reference(dd,min_col=1,min_row=30,max_row=35),Reference(dd,min_col=2,min_row=29,max_row=35),"K27",color="0B1F3A")
bar("Top 10 Produk Terlaris (Rp jt)",Reference(dd,min_col=1,min_row=39,max_row=48),Reference(dd,min_col=2,min_row=38,max_row=48),"B43",horizontal=True)
dn=PieChart(); style_chart(dn,"Kontribusi Channel Penjualan"); dn.legend=Legend(); dn.legend.position="r"
dn.add_data(Reference(dd,min_col=2,min_row=51,max_row=55),titles_from_data=True); dn.set_categories(Reference(dd,min_col=1,min_row=52,max_row=55)); pass
from openpyxl.chart.series import DataPoint
for i,colr in enumerate(["0B1F3A","1F6FEB","6FA8FF","B9D3FA"]):
    p=DataPoint(idx=i); p.graphicalProperties.solidFill=colr; dn.series[0].dPt.append(p)
dn.dataLabels=DataLabelList(); dn.dataLabels.showPercent=True; dn.dataLabels.showVal=False; dn.dataLabels.showCatName=False; dn.dataLabels.showSerName=False; dn.dataLabels.showLegendKey=False; dn.dataLabels.position='outEnd'
db.add_chart(dn,"K43")

# ============ 8. LOG, RUMUS, VALIDASI ============
lg=wb.create_sheet("Log_Cleaning"); hdr(lg,1,1,["Langkah","Masalah yang ditemukan","Jumlah","Penanganan"])
for i,x in enumerate(cleanlog.itertuples(index=False),start=2):
    for c,v in enumerate(x,start=1): lg.cell(i,c,str(v) if c==1 else v).font=fB; lg.cell(i,c).border=box; lg.cell(i,c).alignment=Alignment(wrap_text=True,vertical="top")
for c,w in zip("ABCD",[9,60,10,70]): lg.column_dimensions[c].width=w
fx=wb.create_sheet("Rumus_Cleaning"); hdr(fx,1,1,["Tujuan","Rumus Excel (contoh baris 2)","Penjelasan sederhana"])
FX=[("Rapikan Product_ID","=UPPER(TRIM(D2))","TRIM membuang spasi di awal/akhir, UPPER membuat huruf besar semua -> ' p007 ' menjadi 'P007'."),
("Deteksi duplikat","=COUNTIFS($A$2:A2,A2,$B$2:B2,B2,$L$2:L2,L2,$E$2:E2,E2)","Menghitung berapa kali kombinasi order+tanggal+produk+qty muncul dari baris 2 sampai baris ini. Nilai >1 = baris duplikat."),
("Seragamkan tanggal","=IF(ISNUMBER(FIND(\"-\",B2)),DATE(...),IF(ISNUMBER(FIND(\"/\",B2)),DATE(...),DATE(...)))","Cek pola tanggal: yyyy-mm-dd, dd/mm/yyyy, atau '12 Mar 2025'. Tiap pola dipotong dengan LEFT/MID/RIGHT lalu disusun ulang dengan DATE."),
("Harga teks jadi angka","=IF(ISNUMBER(F2),F2,VALUE(SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(F2,\"Rp\",\"\"),\".\",\"\"),\" \",\"\")))","Jika sudah angka biarkan. Jika teks 'Rp 1.250.000', hapus 'Rp', titik, spasi lalu VALUE mengubahnya jadi angka."),
("Ambil harga resmi","=INDEX(Master_Produk!$D$2:$D$37,MATCH(L2,Master_Produk!$A$2:$A$37,0))","MATCH mencari posisi product_id di master, INDEX mengambil harga pada posisi itu (alternatif VLOOKUP)."),
("Tandai harga anomali","=IF(O2<>P2,\"ANOMALI\",\"OK\")","Bandingkan harga transaksi dengan harga master. Beda = nol / salah ketik x10 -> diganti harga master."),
("Tandai qty tidak valid","=IF(E2<=0,\"INVALID\",IF(AND(P2>=1000000,E2>5),\"INVALID\",\"OK\"))","Qty nol/negatif tidak mungkin sebagai penjualan. Barang >= Rp1 juta yang terjual >5 unit sekaligus dianggap salah input."),
("Status akhir baris","=IF(M2>1,\"HAPUS-DUPLIKAT\",IF(R2=\"INVALID\",\"HAPUS-QTY\",\"SIMPAN\"))","Ringkasan keputusan: duplikat dibuang, qty invalid dibuang, sisanya disimpan ke Clean_Sales."),
("Hitung sel kosong","=COUNTBLANK(A2:J2)","Berapa sel kosong dalam satu baris. Filter >0 untuk melihat missing values."),
("Seragamkan channel/payment","=IF(TRIM(I2)=\"\",\"Tidak Diketahui\",INDEX(Ref_Mapping!$B$2:$B$14,MATCH(TRIM(I2),Ref_Mapping!$A$2:$A$14,0)))","Kosong -> 'Tidak Diketahui'. Selain itu dicari di tabel Ref_Mapping untuk mendapat penulisan baku."),
("Rapikan kategori produk","=PROPER(TRIM(SUBSTITUTE(SUBSTITUTE(LOWER(C2),\" & \",\"&\"),\"&\",\" & \")))","LOWER lalu rapikan tanda '&', TRIM buang spasi, PROPER kapital tiap kata -> 'Makanan&Minuman' jadi 'Makanan & Minuman'."),
("Diskon kosong jadi 0","=IF(G2=\"\",0,G2)","Asumsi: diskon kosong = tidak ada diskon."),
("Net Sales","=ROUND(Q2*R2*S2/100,0) -> Gross - Diskon","Net = Qty x Harga x (1 - Diskon%). Dipecah jadi Gross, Diskon_Rp, Net_Sales."),
("Total per kategori/wilayah","=SUMIFS(Net_Sales, Kategori, A32)","Menjumlahkan Net_Sales hanya untuk baris yang kategorinya sama dengan sel A32.")]
for i,x in enumerate(FX,start=2):
    for c,v in enumerate(x,start=1): fx.cell(i,c,v).font=fB if c!=2 else Font(name="Courier New",size=9); fx.cell(i,c).alignment=Alignment(wrap_text=True,vertical="top"); fx.cell(i,c).border=box
    fx.cell(i,2).data_type="s"
for c,w in zip("ABC",[26,70,80]): fx.column_dimensions[c].width=w
va=wb.create_sheet("Validasi"); va.sheet_view.showGridLines=False
va["A1"]="Validasi & Rekonsiliasi"; va["A1"].font=fT
hdr(va,3,1,["Pemeriksaan","Nilai","Pembanding","Hasil"])
S=f"Raw_Sales!$S$2:$S${LR}"
V=[("Jumlah baris data mentah",f"=COUNTA(Raw_Sales!A2:A{LR})",None),
("Baris duplikat (dihapus)",f'=COUNTIF({S},"HAPUS-DUPLIKAT")',None),
("Baris qty tidak valid (dihapus)",f'=COUNTIF({S},"HAPUS-QTY")',None),
("Baris SIMPAN menurut rumus cleaning",f'=COUNTIF({S},"SIMPAN")',f"=COUNTA(Clean_Sales!A2:A{LC})"),
("Raw - duplikat - invalid = baris Clean_Sales","=B4-B5-B6",f"=COUNTA(Clean_Sales!A2:A{LC})"),
("Baris dengan harga anomali (diganti harga master)",f'=COUNTIFS({S},"<>HAPUS*",Raw_Sales!$Q$2:$Q${LR},"ANOMALI")',None),
("Total Net Sales dihitung ulang dari RAW via rumus",f'=SUMPRODUCT((Raw_Sales!$S$2:$S${LR}="SIMPAN")*Raw_Sales!$P$2:$P${LR}*Raw_Sales!$E$2:$E${LR}*(1-Raw_Sales!$W$2:$W${LR}/100))',"=SUM(Clean_Sales!W2:W%d)"%LC),
("Total Net Sales Clean_Sales vs hasil pipeline Python (input)","=SUM(Clean_Sales!W2:W%d)"%LC,int(flat.net_sales.sum())),
("Total Profit Clean_Sales vs hasil pipeline Python (input)","=SUM(Clean_Sales!Y2:Y%d)"%LC,int(flat.profit.sum())),
("Tidak ada Net_Sales <= 0",f'=COUNTIF(Clean_Sales!W2:W{LC},"<=0")',0),
("Jumlah kategori unik = 6","=SUMPRODUCT(1/COUNTIF(Clean_Sales!L2:L%d,Clean_Sales!L2:L%d))"%(LC,LC),6)]
for i,(a,b,c) in enumerate(V,start=4):
    va.cell(i,1,a); va.cell(i,2,b); va.cell(i,3,c)
    if c is not None:
        va.cell(i,4,f'=IF(ROUND(B{i},0)=ROUND(C{i},0),"OK","CEK")')
    style_range(va,f"A{i}:D{i}")
    for cc_ in "BC": va[f"{cc_}{i}"].number_format="#,##0"
    if isinstance(c,int): va.cell(i,3).font=Font(name=F,size=10,color="0000FF")
va["A16"]="Sel biru di kolom Pembanding = angka dari pipeline Python (input, dipakai sebagai pembanding independen)."; va["A16"].font=Font(name=F,size=9,italic=True)
for c,w in zip("ABCD",[62,18,18,10]): va.column_dimensions[c].width=w
from openpyxl.worksheet.properties import PageSetupProperties
for w_ in (db,an,ws):
    w_.page_setup.orientation="landscape"; w_.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True); w_.page_setup.fitToWidth=1; w_.page_setup.fitToHeight=1
order=["Petunjuk","Dashboard","Analisis","Dash_Data","Clean_Sales","Raw_Sales","Master_Produk","Ref_Mapping","Log_Cleaning","Rumus_Cleaning","Validasi"]
wb._sheets=[wb[n] for n in order]
wb.save("03_Excel_Analysis/Sales_Performance_Analysis.xlsx"); print("saved",NR,NC)
