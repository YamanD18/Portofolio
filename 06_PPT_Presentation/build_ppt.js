const pptxgen=require("pptxgenjs"); const fs=require("fs");
const {applyTheme}=require("/mnt/skills/public/pptx/scripts/apply_theme.js");
const M=JSON.parse(fs.readFileSync("../07_Project_Documentation/metrics.json","utf8"));
const THEME={name:"SalesBlue",headFontFace:"Arial",bodyFontFace:"Calibri",colors:{dk1:"111827",lt1:"FFFFFF",dk2:"0B1F3A",lt2:"EEF4FE",accent1:"1F6FEB",accent2:"0B1F3A",accent3:"6FA8FF",accent4:"B9D3FA",accent5:"F59E0B",accent6:"6B7280",hlink:"1F6FEB",folHlink:"6B7280"}};
const pres=new pptxgen(); pres.layout="LAYOUT_WIDE"; pres.theme={headFontFace:THEME.headFontFace,bodyFontFace:THEME.bodyFontFace};
pres.title="Sales Performance Analysis"; pres.author="M. Yaman Darmawan"; pres.subject="Data Analyst Portfolio Project";
const C=pres.SchemeColor;
const grp=n=>Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g,".");
const dec=(n,d=1)=>n.toFixed(d).replace(".",",");
const pc=(x,d=1)=>dec(x*100,d)+"%";
const jt=n=>"Rp "+dec(n/1e6,1)+" jt";
const mi=n=>"Rp "+dec(n/1e9,2)+" miliar";
pres.defineSlideMaster({title:"DARK",background:{color:C.text2},objects:[
 {placeholder:{options:{name:"title",type:"title",x:0.8,y:2.0,w:7.2,h:1.9,fontFace:"Arial",fontSize:50,bold:true,color:C.background1,valign:"top",align:"left",margin:0},text:""}}]});
pres.defineSlideMaster({title:"CONTENT",background:{color:C.background1},slideNumber:{x:12.1,y:7.0,w:0.65,h:0.3,fontSize:10,color:C.accent6,align:"right"},objects:[
 {placeholder:{options:{name:"title",type:"title",x:0.6,y:0.4,w:12.1,h:0.85,fontFace:"Arial",fontSize:32,bold:true,color:C.text2,valign:"middle",align:"left",margin:0},text:""}},
 {text:{text:"M. Yaman Darmawan  |  Sales Performance Analysis",options:{x:0.6,y:7.0,w:4.8,h:0.3,fontSize:10,color:C.accent6,margin:0,isTextBox:true}}}]});
["Pembuka","Konteks","Data","Analisis","Penutup"].forEach(x=>pres.addSection({title:x}));
const NOTES=[]; let N=0;
function slide(sec,layout,title,notes){N++; const s=pres.addSlide({masterName:layout,sectionTitle:sec}); s.addText(title,{placeholder:"title"}); s.addNotes(notes); NOTES.push({no:N,title,notes}); return s;}
const NAV=[["Ringkasan",2],["Data",6],["EDA",8],["Dashboard",10],["Insight",12],["Rekomendasi",13]];
function nav(s){let x=5.6; NAV.forEach(([t,n])=>{s.addText(t,{x,y:7.0,w:1.1,h:0.3,fontSize:10,color:C.accent1,margin:0,hyperlink:{slide:n,tooltip:"Ke slide "+n},isTextBox:true}); x+=1.0+0.0;});}
function card(s,x,y,w,h,fill=C.background2,name="card"){s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y,w,h,fill:{color:fill},line:{color:fill,width:0},rectRadius:0.12,objectName:name});}
function T(s,t,o){s.addText(t,Object.assign({isTextBox:true,margin:0,color:C.text1,fontSize:14,valign:"top"},o));}
const HX={blue:"1F6FEB",navy:"0B1F3A",lb:"6FA8FF",pale:"B9D3FA",grid:"E5E7EB",ax:"4B5563"};
const chartBase=(o)=>Object.assign({catAxisLabelFontFace:"+mn-lt",valAxisLabelFontFace:"+mn-lt",dataLabelFontFace:"+mn-lt",titleFontFace:"+mn-lt",legendFontFace:"+mn-lt",catAxisLabelColor:HX.ax,valAxisLabelColor:HX.ax,catAxisLabelFontSize:11,valAxisLabelFontSize:10,dataLabelFontSize:10,dataLabelColor:HX.navy,valGridLine:{color:HX.grid,size:0.5},catGridLine:{style:"none"},showLegend:false,showTitle:true,titleFontSize:14,titleColor:HX.navy,valAxisLineShow:false},o);
const tot=M.total, prof=M.profit;
const nd=(M.months.profit[10]+M.months.profit[11])/(M.months.sales[10]+M.months.sales[11]);
const jo=M.months.profit.slice(0,10).reduce((a,b)=>a+b,0)/M.months.sales.slice(0,10).reduce((a,b)=>a+b,0);

// 1 COVER
let s=slide("Pembuka","DARK","Sales Performance Analysis","Selamat datang. Saya M. Yaman Darmawan. Ini project portofolio Data Analyst: menganalisis kinerja penjualan PT Nusantara Retail Sejahtera sepanjang 2025, dari data mentah sampai rekomendasi bisnis.");
T(s,"DATA ANALYST PORTFOLIO PROJECT",{x:0.8,y:1.35,w:7,h:0.4,fontSize:14,bold:true,color:C.accent3});
T(s,"Analisis kinerja penjualan PT Nusantara Retail Sejahtera, Januari - Desember 2025",{x:0.8,y:4.1,w:6.8,h:0.9,fontSize:18,color:C.accent4});
T(s,"M. Yaman Darmawan",{x:0.8,y:5.9,w:6,h:0.5,fontSize:20,bold:true,color:C.background1});
card(s,8.5,1.4,4.0,4.6,C.accent1,"hero card");
T(s,"TOTAL PENJUALAN 2025",{x:8.9,y:1.85,w:3.3,h:0.3,fontSize:12,bold:true,color:C.accent4});
T(s,mi(tot),{x:8.9,y:2.2,w:3.3,h:0.9,fontSize:30,bold:true,color:C.background1});
T(s,"MARGIN PROFIT",{x:8.9,y:3.5,w:3.3,h:0.3,fontSize:12,bold:true,color:C.accent4});
T(s,pc(M.margin),{x:8.9,y:3.85,w:3.3,h:0.8,fontSize:36,bold:true,color:C.background1});
T(s,grp(M.orders)+" transaksi  |  "+grp(M.customers)+" pelanggan",{x:8.9,y:5.15,w:3.3,h:0.5,fontSize:14,color:C.background1});

// 2 OVERVIEW
s=slide("Pembuka","CONTENT","Project Overview","Project ini menjawab satu pertanyaan besar: apa yang mendorong dan menghambat penjualan, dan apa yang harus dilakukan. Alurnya lima tahap: data, cleaning, eksplorasi, dashboard, rekomendasi. Kotak alur bisa diklik untuk loncat ke slide terkait.");
T(s,"Menganalisis 3.873 baris transaksi penjualan 2025 dari 9 cabang untuk menemukan sumber pertumbuhan, kebocoran margin, dan peluang yang bisa ditindaklanjuti.",{x:0.6,y:1.5,w:5.6,h:1.6,fontSize:18});
const flow=[["1","Data & skema",6],["2","Cleaning",7],["3","EDA & KPI",8],["4","Dashboard",10],["5","Insight & rekomendasi",12]];
flow.forEach(([n,t,l],i)=>{const y=3.3+i*0.72; card(s,0.6,y,5.6,0.6,C.background2,"flow "+n); s.addShape(pres.shapes.OVAL,{x:0.72,y:y+0.1,w:0.4,h:0.4,fill:{color:C.accent1},line:{color:C.accent1,width:0}}); T(s,n,{x:0.72,y:y+0.1,w:0.4,h:0.4,fontSize:14,bold:true,color:C.background1,align:"center",valign:"middle"}); T(s,t,{x:1.3,y:y+0.1,w:4.7,h:0.4,fontSize:15,valign:"middle",hyperlink:{slide:l,tooltip:"Ke slide "+l}});});
[["3.929 > 3.873","baris data mentah > data bersih"],["5","tabel (1 fakta + 4 dimensi)"],["17","query SQL (JOIN, CTE, window)"],["21","pertanyaan bisnis berbasis data"]].forEach(([a,b],i)=>{const x=7.0+(i%2)*2.95,y=1.6+Math.floor(i/2)*2.4; card(s,x,y,2.75,2.15,i==0?C.text2:C.background2,"stat "+i); T(s,a,{x:x+0.2,y:y+0.35,w:2.4,h:0.8,fontSize:i==0?24:34,bold:true,color:i==0?C.background1:C.accent1,valign:"middle"}); T(s,b,{x:x+0.2,y:y+1.25,w:2.4,h:0.7,fontSize:14,color:i==0?C.accent4:C.text1});});
nav(s);

// 3 BACKGROUND
s=slide("Konteks","CONTENT","Business Background","PT Nusantara Retail Sejahtera adalah ritel multi-kategori fiktif yang saya modelkan agar realistis. Perusahaan punya 9 cabang di 6 wilayah, 36 produk, dan 4 kanal penjualan. Manajemen ingin tahu apa yang menggerakkan penjualan agar bisa memutuskan promosi, stok, dan ekspansi.");
[["9","cabang di 6 wilayah","Jakarta, Tangerang, Bandung, Surabaya, Medan, Palembang, Makassar, Balikpapan, Denpasar"],["36","produk, 6 kategori","Elektronik, Fashion, Rumah Tangga, Makanan & Minuman, Kecantikan & Perawatan, Olahraga"],["4","kanal penjualan","Toko Fisik, Marketplace, Website/App, WhatsApp/Reseller"]].forEach(([a,b,c],i)=>{const x=0.6+i*4.1; card(s,x,1.6,3.9,3.5,C.background2,"bg "+i); T(s,a,{x:x+0.35,y:1.9,w:3.2,h:1.0,fontSize:54,bold:true,color:C.accent1}); T(s,b,{x:x+0.35,y:3.0,w:3.2,h:0.45,fontSize:18,bold:true,color:C.text2}); T(s,c,{x:x+0.35,y:3.55,w:3.2,h:1.4,fontSize:14,color:C.accent6});});
card(s,0.6,5.4,12.1,1.2,C.text2,"question"); T(s,"Pertanyaan manajemen: apa yang mendorong penjualan, di mana keuntungan bocor, dan ke mana bisnis harus bertumbuh?",{x:0.95,y:5.55,w:11.4,h:0.9,fontSize:20,bold:true,color:C.background1,valign:"middle"}); nav(s);

// 4 PROBLEMS
s=slide("Konteks","CONTENT","Business Problems","Dari data saya menemukan empat masalah. Pertama margin turun saat Nov-Des karena diskon besar. Kedua penjualan menumpuk di akhir tahun. Ketiga ketergantungan pada sedikit pelanggan. Keempat sepertiga pelanggan tidak aktif. Setiap masalah ada angkanya.");
[[dec((jo-nd)*100,1)+" poin","Margin tergerus diskon",`Margin Nov-Des ${pc(nd)} vs ${pc(jo)} pada Jan-Okt`],[pc(M.nd_share),"Penjualan menumpuk di 2 bulan","Nov-Des menyumbang hampir seperempat omzet setahun"],[pc(M.top20),"Bergantung pada sedikit pelanggan","20% pelanggan teratas menghasilkan penjualan sebesar ini"],[grp(M.dormant),"Pelanggan 'tidur'","Tidak belanja sejak sebelum Okt; nilai historis "+jt(M.dormant_val)]].forEach(([a,b,c],i)=>{const x=0.6+(i%2)*6.15,y=1.55+Math.floor(i/2)*2.6; card(s,x,y,5.95,2.4,C.background2,"prob "+i); T(s,a,{x:x+0.35,y:y+0.3,w:2.6,h:1.0,fontSize:36,bold:true,color:C.accent1,valign:"middle"}); T(s,b,{x:x+3.0,y:y+0.35,w:2.7,h:0.9,fontSize:17,bold:true,color:C.text2,valign:"middle"}); T(s,c,{x:x+0.35,y:y+1.4,w:5.3,h:0.8,fontSize:15,color:C.accent6});}); nav(s);

// 5 OBJECTIVES
s=slide("Konteks","CONTENT","Project Objectives","Ada enam tujuan analisis. Tiap tujuan dijawab oleh pertanyaan bisnis pada dokumen Q&A, sehingga tidak ada analisis tanpa tujuan.");
[["Ukur performa","Total penjualan, transaksi, profit"],["Produk","Terlaris dan terendah"],["Waktu","Tren dan musiman bulanan"],["Wilayah","Kinerja 6 wilayah dan 9 cabang"],["Kategori","Kontribusi omzet dan profit"],["Pelanggan","Pola belanja, loyalitas, risiko"]].forEach(([a,b],i)=>{const x=0.6+(i%3)*4.1,y=1.6+Math.floor(i/3)*2.55; card(s,x,y,3.9,2.3,C.background2,"obj "+i); s.addShape(pres.shapes.OVAL,{x:x+0.3,y:y+0.3,w:0.65,h:0.65,fill:{color:C.accent1},line:{color:C.accent1,width:0}}); T(s,String(i+1),{x:x+0.3,y:y+0.3,w:0.65,h:0.65,fontSize:20,bold:true,color:C.background1,align:"center",valign:"middle"}); T(s,a,{x:x+0.3,y:y+1.1,w:3.3,h:0.45,fontSize:20,bold:true,color:C.text2}); T(s,b,{x:x+0.3,y:y+1.6,w:3.3,h:0.55,fontSize:14,color:C.accent6});});
T(s,"Tujuan ketujuh: menyusun rekomendasi bisnis dari temuan data (slide 13).",{x:0.6,y:6.55,w:9,h:0.35,fontSize:14,color:C.accent6,hyperlink:{slide:13}}); nav(s);

// 6 DATASET
s=slide("Data","CONTENT","Dataset Overview","Data berbentuk star schema: satu tabel fakta penjualan dan empat tabel dimensi. Data mentah 3.929 baris sengaja mengandung masalah kualitas yang wajar; data bersih 3.873 baris dipakai untuk semua analisis. Dataset ini sintetis tetapi dibuat realistis dan konsisten.");
const rows=[["Tabel","Baris","Isi"],["raw_sales","3.929","Data mentah (ada masalah)"],["fact_sales","3.873","Transaksi bersih"],["dim_product","36","Produk, kategori, harga, HPP"],["dim_customer","700","Pelanggan dan tipe"],["dim_branch","9","Cabang, kota, wilayah"],["dim_date","365","Kalender 2025"]];
s.addTable(rows.map((r,i)=>r.map((c,j)=>({text:c,options:{bold:i==0,color:i==0?C.background1:C.text1,fill:{color:i==0?C.text2:(i%2?C.background1:C.background2)},fontSize:14,align:j==1?"right":"left",valign:"middle"}}))),{x:0.6,y:1.6,w:6.6,colW:[2.0,1.0,3.6],rowH:0.55,border:{type:"solid",pt:0.5,color:"DCE3EF"}});
const bx=(t,x,y,w,h,f,tc)=>{s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y,w,h,fill:{color:f},line:{color:f,width:0},rectRadius:0.1}); T(s,t,{x,y,w,h,fontSize:13,bold:true,color:tc,align:"center",valign:"middle"});};
[[8.6,1.8,"dim_product"],[8.6,5.0,"dim_customer"],[11.0,3.4,"dim_branch"],[7.3,3.4,"dim_date"]].forEach(([x,y,t])=>{});
s.addShape(pres.shapes.LINE,{x:9.9,y:2.55,w:0,h:0.85,line:{color:HX.lb,width:1.5}}); s.addShape(pres.shapes.LINE,{x:9.9,y:4.3,w:0,h:0.7,line:{color:HX.lb,width:1.5}});
s.addShape(pres.shapes.LINE,{x:9.0,y:3.85,w:0.9,h:0,line:{color:HX.lb,width:1.5}}); s.addShape(pres.shapes.LINE,{x:11.0,y:3.85,w:0.0,h:0,line:{color:HX.lb,width:1.5}});
bx("fact_sales",8.7,3.4,2.4,0.9,C.accent1,C.background1); bx("dim_product",8.7,1.8,2.4,0.75,C.background2,C.text2); bx("dim_customer",8.7,5.0,2.4,0.75,C.background2,C.text2); bx("dim_date",6.4,3.5,1.8,0.7,C.background2,C.text2); bx("dim_branch",11.5,3.5,1.7,0.7,C.background2,C.text2);
s.addShape(pres.shapes.LINE,{x:8.2,y:3.85,w:0.5,h:0,line:{color:HX.lb,width:1.5}}); s.addShape(pres.shapes.LINE,{x:11.1,y:3.85,w:0.4,h:0,line:{color:HX.lb,width:1.5}});
T(s,"Skema bintang: fakta di tengah, dimensi di sekelilingnya",{x:6.4,y:6.1,w:6.6,h:0.4,fontSize:13,color:C.accent6}); nav(s);

// 7 CLEANING
s=slide("Data","CONTENT","Data Cleaning Process","Cleaning dilakukan sistematis dan tercatat. Dari 3.929 baris, 40 duplikat dan 16 baris qty tidak valid dibuang, sisanya diperbaiki: format tanggal diseragamkan, harga teks diubah ke angka, nilai kosong diisi dengan aturan yang jelas. Semua langkah ada di Excel lengkap dengan rumus, dan 10 pemeriksaan validasi lulus.");
[["3.929","mentah"],["-40","duplikat"],["-16","qty tidak valid"],["3.873","bersih"]].forEach(([a,b],i)=>{const x=0.6+i*3.1; card(s,x,1.5,2.8,1.25,i==3?C.accent1:(i==0?C.text2:C.background2),"funnel "+i); T(s,a,{x:x+0.2,y:1.6,w:2.4,h:0.65,fontSize:30,bold:true,color:i==0||i==3?C.background1:C.text2,valign:"middle"}); T(s,b,{x:x+0.2,y:2.25,w:2.4,h:0.35,fontSize:14,color:i==0?C.accent4:(i==3?C.background1:C.accent6)});});
s.addChart(pres.charts.BAR,[{name:"Jumlah",labels:["Format tanggal tidak seragam","Penulisan channel","Penulisan metode bayar","Harga tersimpan sebagai teks","Diskon kosong","Metode bayar kosong","Customer ID kosong","Duplikat"],values:[1151,450,446,231,112,77,58,40]}],chartBase({x:0.6,y:3.0,w:8.1,h:3.85,barDir:"bar",chartColors:[HX.blue],showValue:true,dataLabelPosition:"outEnd",dataLabelFormatCode:"#,##0",title:"Masalah data yang ditemukan (jumlah baris)",catAxisOrientation:"maxMin",valAxisHidden:true,valGridLine:{style:"none"}}));
card(s,9.0,3.0,3.7,3.85,C.background2,"validation"); T(s,"Validasi",{x:9.3,y:3.2,w:3.1,h:0.4,fontSize:18,bold:true,color:C.text2});
T(s,[{text:"10 dari 10 pemeriksaan lulus",options:{bold:true,breakLine:true}},{text:"Tanpa nilai kosong & duplikat",options:{bullet:true,breakLine:true}},{text:"Qty dan harga selalu > 0",options:{bullet:true,breakLine:true}},{text:"Net sales = qty x harga x (1 - diskon)",options:{bullet:true,breakLine:true}},{text:"Raw - dup - invalid = clean",options:{bullet:true}}],{x:9.3,y:3.75,w:3.2,h:2.9,fontSize:14,paraSpaceAfter:6}); nav(s);

// 8 EDA
s=slide("Analisis","CONTENT","Exploratory Data Analysis","Penjualan naik sepanjang tahun dan memuncak di Desember. Maret naik karena Lebaran dan Juni naik karena pesanan reseller. Di sisi wilayah, Jawa dan Jabodetabek menyumbang 58 persen. Margin antarwilayah hampir sama, jadi perbedaannya ada di volume.");
const mc=M.months.sales.map((v,i)=>[2,5,11].includes(i)?HX.navy:HX.blue);
s.addChart(pres.charts.BAR,[{name:"Penjualan",labels:M.months.labels,values:M.months.sales.map(v=>Math.round(v/1e6))}],chartBase({x:0.6,y:1.45,w:7.4,h:4.3,barDir:"col",chartColors:mc,showValue:true,dataLabelPosition:"outEnd",dataLabelFormatCode:"#,##0",title:"Penjualan bulanan (Rp juta)",valAxisHidden:true,valGridLine:{style:"none"}}));
s.addChart(pres.charts.BAR,[{name:"Penjualan",labels:M.region.labels,values:M.region.sales.map(v=>Math.round(v/1e6))}],chartBase({x:8.2,y:1.45,w:4.6,h:4.3,barDir:"bar",chartColors:[HX.blue],showValue:true,dataLabelPosition:"outEnd",dataLabelFormatCode:"#,##0",title:"Per wilayah (Rp juta)",catAxisOrientation:"maxMin",valAxisHidden:true,valGridLine:{style:"none"},catAxisLabelFontSize:10}));
card(s,0.6,5.9,12.1,0.95,C.background2,"callout"); T(s,[{text:"Desember "+jt(M.dec)+" ",options:{bold:true}},{text:"(+"+Math.round((M.dec/M.jan-1)*100)+"% vs Januari). Semester 2 lebih tinggi "+pc(M.h2/M.h1-1)+" dari semester 1. Bar gelap: Maret (Lebaran), Juni (reseller), Desember (12.12 & akhir tahun)."}],{x:0.9,y:6.0,w:11.5,h:0.75,fontSize:15,valign:"middle"}); nav(s);

// 9 KPI
s=slide("Analisis","CONTENT","Key Performance Indicators","Delapan KPI utama. Total penjualan Rp 2,32 miliar dengan profit Rp 506 juta, margin 21,8 persen. Rata-rata nilai transaksi sekitar Rp 697 ribu. Diskon yang diberikan total Rp 154,6 juta atau 6,2 persen dari penjualan kotor.");
[["Total Penjualan",mi(tot)],["Total Profit",jt(prof)],["Margin Profit",pc(M.margin)],["Transaksi",grp(M.orders)],["Unit Terjual",grp(M.units)],["Pelanggan Aktif",grp(M.customers)],["Rata-rata Transaksi","Rp "+grp(M.aov)],["Total Diskon",jt(M.discount_total)]].forEach(([a,b],i)=>{const x=0.6+(i%4)*3.05,y=1.6+Math.floor(i/4)*2.6; card(s,x,y,2.85,2.35,i<3?C.text2:C.background2,"kpi "+i); T(s,a.toUpperCase(),{x:x+0.25,y:y+0.3,w:2.4,h:0.4,fontSize:12,bold:true,color:i<3?C.accent4:C.accent6}); T(s,b,{x:x+0.25,y:y+0.95,w:2.4,h:1.0,fontSize:i==0?24:28,bold:true,color:i<3?C.background1:C.accent1,valign:"middle"});}); nav(s);

// 10 DASHBOARD
s=slide("Analisis","CONTENT","Dashboard Overview","Ini halaman Overview dashboard Power BI yang saya bangun: KPI, penjualan per kategori, channel, wilayah, tren bulanan dan pertumbuhan MoM, dengan filter tanggal, wilayah, dan kategori. Dashboard punya 5 halaman: Overview, Products & Categories, Region Analysis, Customer Analysis, dan Profit & Diskon. Angkanya sama dengan Excel, SQL, dan Python: Total Sales Rp 2.324,8 juta, profit Rp 506 juta, margin 21,8 persen. Saya juga membuat dashboard Excel interaktif dengan dropdown filter sebagai pembanding.");
s.addImage({path:"dashboard_powerbi.png",x:0.6,y:1.4,w:8.4,h:8.4*1040/1799,altText:"Dashboard Power BI halaman Overview"});
[["Power BI (5 halaman)","Overview, Produk & Kategori, Wilayah, Pelanggan, Profit & Diskon. Model bintang, ukuran DAX, filter interaktif."],["Excel (.xlsx)","Dashboard dengan dropdown Wilayah & Kategori; angka identik dengan Power BI."]].forEach(([a,b],i)=>{const y=1.4+i*2.5; card(s,9.3,y,3.4,2.3,C.background2,"dash "+i); T(s,a,{x:9.55,y:y+0.2,w:2.9,h:0.4,fontSize:17,bold:true,color:C.text2}); T(s,b,{x:9.55,y:y+0.75,w:2.9,h:1.4,fontSize:14});});
nav(s);

// 11 Q&A
s=slide("Analisis","CONTENT","Business Questions & Answers","Dari 21 pertanyaan bisnis saya tampilkan enam sorotan. Semua jawaban dihitung dari dataset dan sama dengan angka di Excel dan SQL. Setiap pertanyaan lengkap dengan alasan, bukti, insight, dan rekomendasi ada di dokumen Q&A.");
const q=[["Pertanyaan","Jawaban berbasis data"],["Bulan penjualan tertinggi?","Desember, "+jt(M.dec)+" (Januari terendah, "+jt(M.jan)+")"],["Produk penyumbang omzet terbesar?",M.top10.labels[0]+", "+jt(M.top10.sales[0])+", margin hanya "+pc(M.top10.margin[0],0)],["Kategori paling menguntungkan?","Margin: Kecantikan "+pc(M.cat.margin[M.cat.labels.indexOf("Kecantikan & Perawatan")],0)+". Profit terbesar: Fashion"],["Wilayah terbesar?","Jawa "+pc(M.region.share[0])+", Jabodetabek "+pc(M.region.share[1])],["Siapa pelanggan paling bernilai?","Reseller: "+pc(M.seg.cust_share[0],0)+" pelanggan, "+pc(M.seg.sales_share[0],0)+" penjualan"],["Efek diskon 20%?","Margin turun ke "+pc(M.disc.margin[4])+" dari "+pc(M.disc.margin[0])+" (tanpa diskon)"]];
s.addTable(q.map((r,i)=>r.map((c,j)=>({text:c,options:{bold:i==0||j==0,color:i==0?C.background1:C.text1,fill:{color:i==0?C.text2:(i%2?C.background1:C.background2)},fontSize:14,valign:"middle"}}))),{x:0.6,y:1.5,w:12.1,colW:[4.2,7.9],rowH:0.68,border:{type:"solid",pt:0.5,color:"DCE3EF"}}); nav(s);

// 12 INSIGHTS
s=slide("Analisis","CONTENT","Key Insights","Insight utama: omzet dan profit tidak sejalan. Elektronik 31 persen penjualan tapi hanya 18 persen profit. Fashion 15 persen penjualan tapi 25 persen profit. Artinya fokus pada rupiah penjualan saja bisa menyesatkan; kualitas penjualan lebih penting.");
const tc=M.cat.profit.reduce((a,b)=>a+b,0);
s.addChart(pres.charts.BAR,[{name:"% penjualan",labels:M.cat.labels,values:M.cat.share.map(v=>Math.round(v*100))},{name:"% profit",labels:M.cat.labels,values:M.cat.profit.map(v=>Math.round(v/tc*100))}],chartBase({x:0.6,y:1.45,w:7.6,h:5.2,barDir:"col",chartColors:[HX.pale,HX.blue],showValue:true,dataLabelPosition:"outEnd",dataLabelFormatCode:'0"%"',title:"Porsi penjualan vs porsi profit per kategori",showLegend:true,legendPos:"b",legendFontSize:11,valAxisHidden:true,valGridLine:{style:"none"},catAxisLabelFontSize:10,barGapWidthPct:60}));
[["Elektronik besar, tipis","31% penjualan, 18% profit, margin hanya "+pc(M.cat.margin[0],0)],["Fashion & Kecantikan efisien","Margin Fashion "+pc(M.cat.margin[M.cat.labels.indexOf("Fashion")],0)+", Kecantikan "+pc(M.cat.margin[M.cat.labels.indexOf("Kecantikan & Perawatan")],0)],["Diskon menggerus margin","Margin Nov-Des "+pc(nd)+" vs "+pc(jo)+" Jan-Okt"]].forEach(([a,b],i)=>{const y=1.5+i*1.75; card(s,8.5,y,4.2,1.6,C.background2,"ins "+i); T(s,a,{x:8.75,y:y+0.2,w:3.7,h:0.4,fontSize:17,bold:true,color:C.text2}); T(s,b,{x:8.75,y:y+0.7,w:3.7,h:0.8,fontSize:14});}); nav(s);

// 13 RECOMMENDATIONS
s=slide("Penutup","CONTENT","Business Recommendations","Lima rekomendasi, masing-masing dengan bukti. Satu: disiplin diskon. Dua: kelola reseller dan pelanggan besar. Tiga: dorong kategori profit tinggi. Empat: win-back pelanggan dormant. Lima: kembangkan wilayah di luar Jawa dan ratakan musiman. Simulasi dampak ada di dokumen insight dan jelas ditandai sebagai asumsi.");
[["Disiplin diskon","Margin turun ke "+pc(M.disc.margin[4])+" pada diskon 20%; batasi diskon >=15% pada produk margin tinggi"],["Kelola reseller & pelanggan besar","Reseller "+pc(M.seg.cust_share[0],0)+" pelanggan = "+pc(M.seg.sales_share[0],0)+" penjualan; buat harga bertingkat & account manager"],["Dorong Fashion & Kecantikan","Profit per rupiah tertinggi; alihkan anggaran promosi dan buat bundling"],["Win-back pelanggan dormant",grp(M.dormant)+" pelanggan tidak aktif, nilai historis "+jt(M.dormant_val)+"; kampanye WhatsApp personal"],["Ekspansi wilayah & ratakan musiman","Kalimantan & Sulawesi hanya "+pc(M.region.share[4]+M.region.share[5],0)+"; Nov-Des "+pc(M.nd_share,0)+" omzet"]].forEach(([a,b],i)=>{const y=1.45+i*1.07; card(s,0.6,y,12.1,0.95,i%2?C.background1:C.background2,"rec "+i); s.addShape(pres.shapes.OVAL,{x:0.8,y:y+0.2,w:0.55,h:0.55,fill:{color:C.accent1},line:{color:C.accent1,width:0}}); T(s,String(i+1),{x:0.8,y:y+0.2,w:0.55,h:0.55,fontSize:18,bold:true,color:C.background1,align:"center",valign:"middle"}); T(s,a,{x:1.6,y:y+0.1,w:3.9,h:0.75,fontSize:16,bold:true,color:C.text2,valign:"middle"}); T(s,b,{x:5.6,y:y+0.1,w:6.9,h:0.75,fontSize:14,valign:"middle"});}); nav(s);

// 14 CONCLUSION
s=slide("Penutup","CONTENT","Conclusion","Kesimpulan: bisnis tumbuh sehat, semester 2 naik 16,6 persen, tapi kualitas pertumbuhan perlu dijaga. Margin, retensi, dan ketergantungan pada Q4 dan reseller adalah fokus berikutnya. Langkah lanjut: membangun dashboard Power BI, memantau KPI bulanan, dan menguji rekomendasi lewat uji coba kecil.");
card(s,0.6,1.5,6.4,5.2,C.text2,"statement"); T(s,"Pertumbuhan ada. Tantangannya adalah kualitas pertumbuhan.",{x:1.0,y:1.9,w:5.6,h:1.9,fontSize:30,bold:true,color:C.background1});
T(s,"Semester 2 naik "+pc(M.h2/M.h1-1)+" dari semester 1, namun margin turun saat promo dan omzet bergantung pada Q4 serta segelintir pelanggan.",{x:1.0,y:4.1,w:5.6,h:2.0,fontSize:16,color:C.accent4});
[["Fokus ke profit, bukan hanya omzet","Elektronik & diskon besar menekan margin"],["Jaga pelanggan bernilai","Reseller dan top 20% pelanggan"],["Seimbangkan musim dan wilayah","Kurangi ketergantungan Q4 dan Pulau Jawa"]].forEach(([a,b],i)=>{const y=1.5+i*1.45; card(s,7.3,y,5.4,1.3,C.background2,"take "+i); T(s,a,{x:7.55,y:y+0.2,w:4.9,h:0.45,fontSize:17,bold:true,color:C.text2}); T(s,b,{x:7.55,y:y+0.72,w:4.9,h:0.45,fontSize:14,color:C.accent6});});
T(s,"Langkah lanjut: bangun dashboard Power BI > pantau KPI bulanan > uji coba rekomendasi",{x:7.3,y:5.95,w:5.4,h:0.75,fontSize:14,bold:true,color:C.accent1}); nav(s);

// 15 SKILLS
s=slide("Penutup","CONTENT","Skills & Tools Used","Ini keterampilan yang saya tunjukkan: Excel untuk cleaning, rumus, dan dashboard; SQL MySQL untuk JOIN, CTE, dan window function; Power BI untuk pemodelan dan DAX; Python untuk membuat dan memvalidasi data; serta storytelling bisnis lewat PowerPoint.");
[["Excel","IF, TRIM, INDEX/MATCH, SUMIFS, COUNTIFS, dashboard interaktif"],["SQL (MySQL)","JOIN, GROUP BY, CTE, window function (LAG, ROW_NUMBER)"],["Power BI","Model bintang, DAX, tema, desain halaman"],["Python","pandas, matplotlib: pembuatan & validasi data"],["Analisis","Data cleaning, EDA, KPI, segmentasi, Pareto"],["Komunikasi","Insight bisnis, rekomendasi, storytelling"]].forEach(([a,b],i)=>{const x=0.6+(i%3)*4.1,y=1.6+Math.floor(i/3)*2.6; card(s,x,y,3.9,2.4,i<3?C.text2:C.background2,"skill "+i); T(s,a,{x:x+0.3,y:y+0.35,w:3.3,h:0.5,fontSize:22,bold:true,color:i<3?C.background1:C.accent1}); T(s,b,{x:x+0.3,y:y+1.0,w:3.3,h:1.2,fontSize:14,color:i<3?C.accent4:C.text1});}); nav(s);

// 16 THANKS
s=slide("Penutup","DARK","Terima Kasih","Terima kasih. Saya siap menjelaskan detail analisis, menjalankan query SQL, atau mendemokan dashboard. Silakan ajukan pertanyaan.");
T(s,"Sales Performance Analysis  |  Data Analyst Portfolio Project",{x:0.8,y:4.2,w:7.5,h:0.5,fontSize:18,color:C.accent4});
T(s,"M. Yaman Darmawan",{x:0.8,y:5.0,w:7,h:0.5,fontSize:22,bold:true,color:C.background1});
card(s,8.8,1.6,3.6,4.2,C.accent1,"closing card"); T(s,"Siap berdiskusi",{x:9.15,y:2.2,w:2.9,h:0.6,fontSize:22,bold:true,color:C.background1}); T(s,"Data cleaning, SQL, dashboard, dan rekomendasi bisnis",{x:9.15,y:3.0,w:2.9,h:1.6,fontSize:16,color:C.background1});
T(s,"Kembali ke awal",{x:9.15,y:5.0,w:2.9,h:0.4,fontSize:13,color:C.accent4,hyperlink:{slide:1}});

(async()=>{await pres.writeFile({fileName:"Sales_Performance_Analysis.pptx"}); await applyTheme("Sales_Performance_Analysis.pptx",THEME); fs.writeFileSync("slide_notes.json",JSON.stringify(NOTES,null,1)); console.log("ok",N);})();
