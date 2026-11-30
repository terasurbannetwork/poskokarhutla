import csv, json
from pathlib import Path
P=Path('data/kajian-bnpb/keluaran/rakor-hidrometeorologi-301126')
(P/'data').mkdir(exist_ok=True)

def write_csv(name, headers, rows):
    with (P/'data'/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(rows)

write_csv('curah-hujan.csv',['wilayah','mm'],[
 ['Bali',253],['Sulawesi Tengah',221],['Jawa Timur',215.6],['Sumatera Barat',175.5],['Sumatera Utara',157],['Jawa Barat',124.8],['Sumatera Selatan',116.2]])
write_csv('kejadian.csv',['lokasi','kejadian','dampak','tindak_lanjut'],[
 ['Kab. Banjarnegara, Jawa Tengah','Longsor, 27 Nov','5 jiwa ditemukan meninggal; 2 masih dicari; 4 luka; 55 KK atau 170 jiwa mengungsi','Operasi SAR hari kedua; status tanggap darurat kabupaten 28 Nov–4 Des'],
 ['Kab. Subang, Jawa Barat','Rob, dilaporkan 28 Nov','103 KK atau 412 jiwa terdampak; 83 rumah terdampak','BPBD melakukan asesmen dan koordinasi'],
 ['Kab. Cilacap, Jawa Tengah','Banjir, dilaporkan 28 Nov','1 sekolah dan 3 unit toko terdampak; genangan Kroya tersisa sekitar 5 cm','2 ekskavator dikerahkan; sekolah daring saat penanganan'],
 ['Kab. Labuhanbatu Utara, Sumatera Utara','Banjir Sungai Kualuh, dilaporkan 28 Nov','Tinggi muka air sekitar 10–35 cm','Pemantauan dan penanganan BPBD'],
 ['Kab. Bima, Nusa Tenggara Barat','Rob, dilaporkan 28 Nov','6 tambak ikan seluas lebih dari 2 ha; genangan 20–80 cm','Pemantauan kondisi pesisir']])
write_csv('operasi.csv',['operasi','cakupan','bukti'],[
 ['Surat Edaran BNPB 4/2026','Seluruh gubernur dan bupati/wali kota','Pemetaan risiko, kesiapan personel dan logistik, pemantauan peringatan, posko 24 jam, edukasi dan pelaporan BPBD'],
 ['OMC Aceh','Aceh Besar dan Medan','17 sortie kumulatif sampai 25 Nov; 15.000 kg NaCl'],
 ['Operasi banjir Cilacap','Jeruklegi dan Kroya','2 ekskavator dikerahkan; penanganan BPBD'],
 ['Operasi SAR Banjarnegara','Susukan','Pencarian dan pertolongan hari kedua; status darurat kabupaten']])

provinces=['Aceh','Sumatera Utara','Sumatera Barat','Riau','Jambi','Sumatera Selatan','Bengkulu','Lampung','Kepulauan Bangka Belitung','Kepulauan Riau','DKI Jakarta','Jawa Barat','Jawa Tengah','DI Yogyakarta','Jawa Timur','Banten','Bali','Nusa Tenggara Barat','Nusa Tenggara Timur','Kalimantan Barat','Kalimantan Tengah','Kalimantan Selatan','Kalimantan Timur','Kalimantan Utara','Sulawesi Utara','Gorontalo','Sulawesi Tengah','Sulawesi Barat','Sulawesi Selatan','Sulawesi Tenggara','Maluku','Maluku Utara','Papua Barat Daya','Papua Barat','Papua Tengah','Papua Pegunungan','Papua Selatan','Papua']
alert=set(['Aceh','Sumatera Utara','Sumatera Barat','Jawa Barat','Jawa Timur','Bali','Kalimantan Timur','Papua Tengah','Papua Pegunungan'])
moderate=set(['Riau','Jambi','Sumatera Selatan','Kepulauan Bangka Belitung','Bengkulu','Lampung','Banten','DKI Jakarta','Jawa Tengah','DI Yogyakarta','Nusa Tenggara Barat','Nusa Tenggara Timur','Kalimantan Barat','Kalimantan Tengah','Kalimantan Utara','Sulawesi Utara','Sulawesi Tengah','Sulawesi Barat','Sulawesi Selatan','Sulawesi Tenggara','Maluku Utara','Papua Barat Daya','Papua Barat','Papua','Papua Selatan'])
write_csv('provinsi-bmkg.csv',['kategori','provinsi','kejadian_terbaru'],[
 ['Siaga hujan lebat, 30 Nov–3 Des',p, 'Banjarnegara/Cilacap' if p=='Jawa Tengah' else ('Subang' if p=='Jawa Barat' else 'Belum tercantum dalam ringkasan kejadian yang dihimpun') ] for p in provinces if p in alert]+[
 ['Hujan sedang, 30 Nov–3 Des',p,'Banjarnegara/Cilacap' if p=='Jawa Tengah' else ('Subang' if p=='Jawa Barat' else 'Belum tercantum dalam ringkasan kejadian yang dihimpun')] for p in provinces if p in moderate]+[
 ['Tidak disebut dalam daftar peningkatan hujan sedang/Siaga',p,'Belum tercantum dalam ringkasan kejadian yang dihimpun'] for p in provinces if p not in alert and p not in moderate])

# Registry entries preserve each displayed numeric claim and its source URL via pustaka.json.
urls={
 'bmkg':'https://www.bmkg.go.id/cuaca/potensi-hujan-sepekan/prakiraan-cuaca-indonesia-sepekan-periode-27-november-03-desember-2026-musim-hujan-mulai-mendominasi-sejumlah-wilayah-kondisi-kering-masih-bertahan-di-sebagian-wilayah-indonesia-timur',
 'bnpb28':'https://www.bnpb.go.id/index.php/berita/perkembangan-situasi-dan-penanganan-bencana-di-tanah-air-28-november-2026',
 'bnpb29':'https://bnpb.go.id/berita/update-operasi-sar-hari-kedua-longsor-banjarnegara-temukan-empat-korban-dua-warga-masih-dicari',
 'omc':'https://www.bnpb.go.id/berita/bnpb-intensifkan-operasi-modifikasi-cuaca-tekan-potensi-hujan-di-aceh',
 'se':'https://bnpb.go.id/berita/bnpb-terbitkan-delapan-langkah-kesiapsiagaan-hadapi-musim-hujan-2026-2027',
 'org':'https://bnpb.go.id/index.php/struktur-organisasi-bnpb'
}
pustaka={k:{'judul':v,'url':urls[k],'lembaga':'BMKG' if k=='bmkg' else 'BNPB','tanggal':'2026-11-26' if k=='bmkg' else ('2026-11-29' if k=='bnpb29' else ('2026-11-25' if k=='omc' else ('2026-10-30' if k=='se' else '2026-11-28')))} for k,v in {'bmkg':'Prakiraan cuaca Indonesia sepekan 27 November–3 Desember 2026','bnpb28':'Perkembangan situasi dan penanganan bencana di Tanah Air, 28 November 2026','bnpb29':'Update operasi SAR hari kedua longsor Banjarnegara, 29 November 2026','omc':'BNPB intensifkan OMC tekan potensi hujan di Aceh','se':'BNPB terbitkan delapan langkah kesiapsiagaan hadapi musim hujan 2026/2027','org':'Struktur organisasi BNPB'}.items()}
(P/'pustaka.json').write_text(json.dumps(pustaka,ensure_ascii=False,indent=2),encoding='utf-8')

def ent(value, source, pub, unit=''):
 return {'nilai':value,'pustaka':pub,'keyakinan':'resmi','sumber':source,'satuan':unit}
angka={'_catatan':['Angka deck rakor 30 November 2026; klaim cuaca dan kejadian dibatasi pada sumber resmi dan tanggal publikasi.']}
for idx,(loc,val) in enumerate([('Bali',253),('Sulawesi Tengah',221),('Jawa Timur',215.6),('Sumatera Barat',175.5),('Sumatera Utara',157),('Jawa Barat',124.8),('Sumatera Selatan',116.2)]):
 angka[f'hujan.h{idx+1}']=ent(val,'BMKG, 26 Nov 2026; curah hujan maksimum teramati 22–25 Nov 2026','bmkg','mm/24 jam')
for key,val,unit,source,pub in [
 ('banjar.meninggal',5,'jiwa','BNPB, 29 Nov 2026, 10.37 WIB','bnpb29'),('banjar.hilang',2,'jiwa','BNPB, 29 Nov 2026, 10.37 WIB','bnpb29'),('banjar.luka',4,'jiwa','BNPB, 29 Nov 2026, 10.37 WIB','bnpb29'),('banjar.kk',55,'KK','BNPB, 29 Nov 2026, 10.37 WIB','bnpb29'),('banjar.jiwa',170,'jiwa','BNPB, 29 Nov 2026, 10.37 WIB','bnpb29'),('banjar.rumah_rusak_berat',8,'rumah rusak berat','BNPB, 29 Nov 2026, 10.37 WIB','bnpb29'),('subang.kk',103,'KK','BNPB, 28 Nov 2026','bnpb28'),('subang.jiwa',412,'jiwa','BNPB, 28 Nov 2026','bnpb28'),('subang.rumah',83,'rumah','BNPB, 28 Nov 2026','bnpb28'),('cilacap.sekolah',1,'sekolah','BNPB, 28 Nov 2026','bnpb28'),('cilacap.toko',3,'unit toko','BNPB, 28 Nov 2026','bnpb28'),('cilacap.ekskavator',2,'unit ekskavator','BNPB, 28 Nov 2026','bnpb28'),('omc.sortie',17,'sortie','BNPB, 25 Nov 2026; akumulasi s.d. 25 Nov','omc'),('omc.nacl',15000,'kg NaCl','BNPB, 25 Nov 2026; akumulasi s.d. 25 Nov','omc'),('bmkg.siaga',9,'provinsi','BMKG, 26 Nov 2026; berlaku 30 Nov–3 Des','bmkg'),('bmkg.sedang',25,'provinsi','BMKG, 26 Nov 2026; berlaku 30 Nov–3 Des','bmkg'),('bmkg.total',38,'provinsi','Daftar administrasi provinsi Indonesia','org')]:
 angka[key]=ent(val,source,pub,unit)
(P/'data'/'angka.json').write_text(json.dumps(angka,ensure_ascii=False,indent=2),encoding='utf-8')
# Keep a fully sourced research record with evidence, inference, and gaps separated.
riset={'proyek':'rakor-hidrometeorologi-301126','jenis_deck':'rakor','pertanyaan':'Situasi hidrometeorologi basah menjelang 30 November 2026 dan kesiapan BNPB serta pemerintah daerah.',
 'temuan':[
 {'teks':'BMKG menetapkan potensi hujan lebat kategori Siaga pada 9 provinsi untuk 30 November–3 Desember; 25 provinsi unik masuk prakiraan hujan sedang; Sulawesi Utara tercantum dua kali pada rilis BMKG.','angka':['9','26'],'url':urls['bmkg'],'lembaga':'BMKG','tanggal':'2026-11-26','status':'temuan'},
 {'teks':'BMKG melaporkan curah hujan harian maksimum 253 mm di Bali, 221 mm di Sulawesi Tengah, dan 215,6 mm di Jawa Timur pada 22–25 November.','angka':['253','221','215,6'],'url':urls['bmkg'],'lembaga':'BMKG','tanggal':'2026-11-26','status':'temuan'},
 {'teks':'Pada longsor Banjarnegara, 5 korban meninggal ditemukan, 2 orang masih dicari, 4 luka, dan 170 jiwa mengungsi.','angka':['5','2','4','170'],'url':urls['bnpb29'],'lembaga':'BNPB','tanggal':'2026-11-29','status':'temuan'},
 {'teks':'Subang: 103 KK/412 jiwa terdampak rob dan 83 rumah; Cilacap: 1 sekolah dan 3 unit toko terdampak banjir.','angka':['103','412','83','1','3'],'url':urls['bnpb28'],'lembaga':'BNPB','tanggal':'2026-11-28','status':'temuan'},
 {'teks':'BNPB mencatat OMC Aceh dengan 17 sortie kumulatif dan 15.000 kg NaCl hingga 25 November.','angka':['17','15.000'],'url':urls['omc'],'lembaga':'BNPB','tanggal':'2026-11-25','status':'temuan'},
 {'teks':'BNPB menerbitkan Surat Edaran 4/2026 untuk kesiapsiagaan musim hujan kepada gubernur dan bupati/wali kota.','angka':['4/2026'],'url':urls['se'],'lembaga':'BNPB','tanggal':'2026-10-30','status':'temuan'},
 {'teks':'Pembagian fungsi BNPB mencakup lima kedeputian: sistem dan strategi, pencegahan, penanganan darurat, rehabilitasi dan rekonstruksi, serta logistik dan peralatan.','angka':['lima'],'url':urls['org'],'lembaga':'BNPB','tanggal':'2026-11-28','status':'temuan'}],
 'inferensi':['Banyak provinsi menerima risiko prakiraan dalam jendela rapat; validasi kesiapan di level provinsi menjadi keluaran paling berguna untuk rapat.','Rekap publik per deputi dan per provinsi belum ditemukan; jangan mengubah ketiadaan publikasi menjadi status tidak siap.'],
 'celah':['Data stok logistik, kesiapan personel, cakupan EWS, rencana evakuasi, dan kebutuhan peralatan per provinsi untuk seluruh lima deputi belum tersedia pada sumber publik yang dihimpun.','Status kejadian kabupaten yang tidak disebut di ringkasan BNPB yang ditelusuri tidak disimpulkan sebagai nihil.']}
(P/'riset.json').write_text(json.dumps(riset,ensure_ascii=False,indent=2),encoding='utf-8')
