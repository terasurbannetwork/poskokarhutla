import csv, json
from pathlib import Path

P=Path('data/kajian-bnpb/keluaran/rakor-hidrometeorologi-301126')
def table(name, headers, rows):
    with (P/'data'/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f); w.writerow(headers); w.writerows(rows)

provinces=['Aceh','Sumatera Utara','Sumatera Barat','Riau','Jambi','Sumatera Selatan','Bengkulu','Lampung','Kepulauan Bangka Belitung','Kepulauan Riau','DKI Jakarta','Jawa Barat','Jawa Tengah','DI Yogyakarta','Jawa Timur','Banten','Bali','Nusa Tenggara Barat','Nusa Tenggara Timur','Kalimantan Barat','Kalimantan Tengah','Kalimantan Selatan','Kalimantan Timur','Kalimantan Utara','Sulawesi Utara','Gorontalo','Sulawesi Tengah','Sulawesi Barat','Sulawesi Selatan','Sulawesi Tenggara','Maluku','Maluku Utara','Papua Barat Daya','Papua Barat','Papua Tengah','Papua Pegunungan','Papua Selatan','Papua']
siaga={'Aceh','Sumatera Utara','Sumatera Barat','Jawa Barat','Jawa Timur','Bali','Kalimantan Timur','Papua Tengah','Papua Pegunungan'}
sedang={'Riau','Jambi','Sumatera Selatan','Kepulauan Bangka Belitung','Bengkulu','Lampung','Banten','DKI Jakarta','Jawa Tengah','DI Yogyakarta','Nusa Tenggara Barat','Nusa Tenggara Timur','Kalimantan Barat','Kalimantan Tengah','Kalimantan Utara','Sulawesi Utara','Sulawesi Tengah','Sulawesi Barat','Sulawesi Selatan','Sulawesi Tenggara','Maluku Utara','Papua Barat Daya','Papua Barat','Papua','Papua Selatan'}
forecast={p:('Siaga hujan lebat' if p in siaga else 'Hujan sedang' if p in sedang else 'Tidak disebut pada daftar peningkatan') for p in provinces}
for page,subset in [(1,provinces[:19]),(2,provinces[19:])]:
    table(f'provinsi-deputi-{page}.csv',['provinsi','bmkg','deputi'],[[p,forecast[p],'BT'] for p in subset])
table('curah-hujan.csv',['wilayah','mm'],[['Bali',253],['Sulawesi Tengah',221],['Jawa Timur',215.6],['Sumatera Barat',175.5],['Sumatera Utara',157],['Jawa Barat',124.8],['Sumatera Selatan',116.2]])
table('kejadian.csv',['lokasi','kejadian','dampak','tindak_lanjut'],[
 ['Banjarnegara, Jawa Tengah','Longsor, 27 Nov','5 jiwa meninggal ditemukan; 2 masih dicari; 4 luka; 55 KK atau 170 jiwa mengungsi','Operasi SAR hari kedua; status tanggap darurat kabupaten 28 Nov–4 Des'],
 ['Subang, Jawa Barat','Rob, 28 Nov','103 KK atau 412 jiwa terdampak; 83 rumah terdampak','BPBD melakukan asesmen dan koordinasi'],
 ['Cilacap, Jawa Tengah','Banjir, 28 Nov','1 sekolah dan 3 unit toko terdampak; Kroya tersisa sekitar 5 cm','2 ekskavator dikerahkan; sekolah daring saat penanganan'],
 ['Labuhanbatu Utara, Sumatera Utara','Banjir Sungai Kualuh, 28 Nov','Tinggi muka air sekitar 10–35 cm','Pemantauan dan penanganan BPBD'],
 ['Bima, Nusa Tenggara Barat','Rob, 28 Nov','6 tambak ikan seluas lebih dari 2 ha; genangan 20–80 cm','Pemantauan kondisi pesisir'],
 ['Sumatera Barat','Banjir di 8 kabupaten/kota, 9–23 Nov','1.630 KK; 2.189 jiwa terdampak; 86 mengungsi; rumah dan prasarana terdampak','Rakor BNPB dan pemda; kebutuhan diselaraskan dengan BPBD']])
table('operasi.csv',['operasi','cakupan','bukti'],[
 ['Surat edaran kesiapsiagaan BNPB','Gubernur dan bupati/wali kota','Pemetaan risiko, personel dan logistik, pemantauan peringatan, posko, edukasi dan pelaporan'],
 ['OMC Aceh','Aceh Besar dan Medan','17 sortie kumulatif hingga 25 Nov; 15.000 kg NaCl'],
 ['Dukungan penanganan banjir','Cilacap','2 ekskavator dikerahkan; BPBD menangani'],
 ['Operasi SAR','Banjarnegara','Pencarian hari kedua; status darurat kabupaten']])
table('deputi.csv',['deputi','data','bukti'],[
 ['Sistem & Strategi','Peta risiko dan prioritas kabupaten/kota.','Peta terakhir dan dasar data.'],
 ['Sistem & Strategi','Skenario musim hujan dan usulan dukungan.','Wilayah prioritas dan pejabat penghubung.'],
 ['Pencegahan','Cakupan peringatan dini sampai desa.','Peta cakupan dan hasil uji pesan.'],
 ['Pencegahan','Evakuasi warga rentan dan tempat aman.','Daftar jalur dan kebutuhan pendampingan.'],
 ['Darurat','Status posko dan komando.','Nama jabatan piket dan kontak posko.'],
 ['Darurat','Kapasitas regu SAR serta kebutuhan respons.','Personel dan akses ke titik operasi.'],
 ['RR','Gangguan pada layanan dasar.','Daftar dampak dan layanan terganggu.'],
 ['RR','Pemulihan awal dan kesinambungan layanan.','Penanggung jawab serta progres awal.'],
 ['Logistik','Inventaris logistik darurat yang tersedia.','Inventaris dan lokasi penyimpanan.'],
 ['Logistik','Akses untuk mobilisasi logistik.','Jalur gerak dan kebutuhan tambahan.']])

flat=json.loads((P/'data/angka.json').read_text(encoding='utf-8'))
if 'angka' in flat and isinstance(flat['angka'],dict) and isinstance(flat['angka'].get('angka'),dict):
    data={'_catatan':flat.get('_catatan',[]),'angka':{**flat['angka']['angka'],**{k:v for k,v in flat['angka'].items() if k!='angka'}}}
else:
    data=flat if 'angka' in flat else {'_catatan':flat.get('_catatan',[]),'angka':{k:v for k,v in flat.items() if k!='_catatan'}}
data['angka']['bmkg.rainmax']={'nilai':253,'pustaka':'bmkg','keyakinan':'resmi','sumber':'BMKG, 26 Nov 2026; pengamatan 22–25 Nov 2026','satuan':'mm/24 jam'}
data['angka']['kejadian.terlapor']={'nilai':5,'pustaka':'bnpb29','keyakinan':'resmi','sumber':'BNPB, ringkasan kejadian 28–29 Nov 2026','satuan':'kabupaten'}
data['angka']['bnpb.dukung.ekskavator']={'nilai':2,'pustaka':'bnpb28','keyakinan':'resmi','sumber':'BNPB, 28 Nov 2026; penanganan Cilacap','satuan':'unit ekskavator'}
data['angka']['deputi.count']={'nilai':5,'pustaka':'org','keyakinan':'resmi','sumber':'Struktur Organisasi BNPB, diakses untuk rapat 30 Nov 2026','satuan':'deputi'}
data['angka']['arahan.count']={'nilai':6,'pustaka':'se','keyakinan':'asumsi-kebijakan','sumber':'Usulan arahan untuk rapat koordinasi, 30 Nov 2026','satuan':'langkah'}
def fact(value,ref,source,unit): return {'nilai':value,'pustaka':ref,'keyakinan':'resmi','sumber':source,'satuan':unit}
for i,(place,value) in enumerate([('Bali',253),('Sulawesi Tengah',221),('Jawa Timur',215.6),('Sumatera Barat',175.5),('Sumatera Utara',157),('Jawa Barat',124.8),('Sumatera Selatan',116.2)],1):
    data['angka'][f'hujan.h{i}']=fact(value,'bmkg','BMKG, 26 Nov 2026; maksimum teramati 22–25 Nov 2026','mm/24 jam')
for key,value,ref,source,unit in [
 ('banjar.meninggal',5,'bnpb29','BNPB, 29 Nov 2026, 10.37 WIB','jiwa'),('banjar.hilang',2,'bnpb29','BNPB, 29 Nov 2026, 10.37 WIB','jiwa'),('banjar.luka',4,'bnpb29','BNPB, 29 Nov 2026, 10.37 WIB','jiwa'),('banjar.kk',55,'bnpb29','BNPB, 29 Nov 2026, 10.37 WIB','KK'),('banjar.jiwa',170,'bnpb29','BNPB, 29 Nov 2026, 10.37 WIB','jiwa'),('banjar.rumah_rusak_berat',8,'bnpb29','BNPB, 29 Nov 2026, 10.37 WIB','rumah rusak berat'),('subang.kk',103,'bnpb28','BNPB, 28 Nov 2026','KK'),('subang.jiwa',412,'bnpb28','BNPB, 28 Nov 2026','jiwa'),('subang.rumah',83,'bnpb28','BNPB, 28 Nov 2026','rumah'),('cilacap.sekolah',1,'bnpb28','BNPB, 28 Nov 2026','sekolah'),('cilacap.toko',3,'bnpb28','BNPB, 28 Nov 2026','unit toko'),('cilacap.ekskavator',2,'bnpb28','BNPB, 28 Nov 2026','unit ekskavator'),('omc.sortie',17,'omc','BNPB, 25 Nov 2026; akumulasi hingga 25 Nov','sortie'),('omc.nacl',15000,'omc','BNPB, 25 Nov 2026; akumulasi hingga 25 Nov','kg NaCl'),('bmkg.siaga',9,'bmkg','BMKG, 26 Nov 2026; berlaku 30 Nov–3 Des','provinsi'),('bmkg.sedang',25,'bmkg','BMKG, 26 Nov 2026; berlaku 30 Nov–3 Des','provinsi'),('bmkg.total',38,'org','Daftar provinsi Indonesia','provinsi')]:
    data['angka'][key]=fact(value,ref,source,unit)
(P/'data/angka.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')

base=json.loads(Path.home().joinpath('.claude/skills/ppt-konsultan/bnpb/assets/proyek-rakor/spek/rakor-291026.json').read_text(encoding='utf-8'))
base.update({'_catatan':'Paparan Kepala BNPB untuk Rakor Antisipasi Bencana Hidrometeorologi Basah, 30 November 2026. Kesiapan per deputi dan provinsi belum terhimpun pada sumber publik.','pesan_kunci':'Prakiraan hujan lebat periode 30 November–3 Desember mencakup sembilan provinsi; pemerintah daerah perlu memastikan kesiapan per provinsi, sementara BNPB dan unsur terkait telah memulai langkah kesiapsiagaan dan respons.','judul_dokumen':'Kesiapsiagaan Menghadapi Bencana Hidrometeorologi Basah','subjek_dokumen':'Rakor bersama gubernur dan bupati/wali kota, 30 November 2026','tanggal':'2026-11-30','cut_off':'29 Nov 2026, 10.37 WIB','bagian':[{'judul':'Situasi dan tindak lanjut','label':'Situasi'}]})
tema_path=P/'tema.json'
tema=json.loads(tema_path.read_text(encoding='utf-8'))
tema['kajian']['rakor'].update({'judul':'Siaga Banjir dan Longsor','subjudul':'Rakor BNPB bersama pemerintah daerah','judul_pendek':'Siaga Banjir dan Longsor','nama_berkas':'Paparan Kesiapsiagaan Hidrometeorologi Basah {DDMMYY}','kata_kunci':['BNPB','hidrometeorologi','banjir','kesiapsiagaan'] ,'cakupan_sampul':'Situasi dan kesiapan pemerintah daerah menjelang prakiraan hujan lebat awal Desember 2026.'})
tema_path.write_text(json.dumps(tema,ensure_ascii=False,indent=2),encoding='utf-8')
def data_spec(file,columns,source,key='resmi'):
    return {'csv':f'data/{file}','kolom':columns,'keyakinan':key,'sumber':source}
def tab(panel,icon,file,columns,source,key='resmi'):
    return {'judul_panel':panel,'ikon':icon,'peringkat':False,'sel_dua_baris':True,'baris_maks_pt':42,'data':data_spec(file,columns,source,key)}
bmkg='BMKG, 26 Nov 2026; curah hujan maksimum teramati 22–25 Nov 2026'
bnpb='BNPB, Perkembangan Situasi 28 Nov 2026 dan pembaruan Banjarnegara 29 Nov 2026, 10.37 WIB'
slides=[
 {'jenis':'sampul','layout':'putih','judul_penuh':True,'subjudul':'Pukul delapan pagi WIB | Ruang Sasana Bhakti Praja, Gedung C, lantai tiga, Kemendagri','skala_subjudul':0.9,'kota':'Jakarta','penyaji':{'nama':'Kepala Badan Nasional Penanggulangan Bencana','jabatan':'Kepala BNPB'},'kepada':'Pemerintah provinsi dan kabupaten/kota'},
 {'jenis':'daftar-isi'},
 {'jenis':'kesimpulan','jenis_slide':'navigasi','judul_bentuk':'deskriptif','pesan':'Ringkasan situasi dan hasil yang dibutuhkan','cut_off':True,'judul':'Peringatan hujan meluas; kesiapan lapangan perlu dipastikan per provinsi','kartu':[
  {'label':'Prakiraan BMKG','ikon':'peringatan','warna':'merah','judul':'{{angka:bmkg.siaga}} provinsi Siaga hujan lebat','isi':'Berlaku pada awal Desember; {{angka:bmkg.sedang}} provinsi lain diprakirakan mengalami hujan sedang.'},
  {'label':'Kejadian terkini','ikon':'banjir','warna':'oranye','judul':'Operasi SAR longsor masih berjalan','isi':'Dalam pembaruan BNPB, {{angka:banjar.meninggal}} korban meninggal ditemukan, {{angka:banjar.hilang}} masih dicari, {{angka:banjar.luka}} luka dan {{angka:banjar.jiwa}} jiwa mengungsi.'},
  {'label':'Dampak daerah','ikon':'wilayah','warna':'navy','judul':'Dampak pada permukiman','isi':'Lihat tabel kejadian untuk rincian lokasi dan penanganan.'},
  {'label':'Langkah BNPB','ikon':'lembaga','warna':'navy','judul':'Edaran kesiapsiagaan telah disampaikan','isi':'Edaran BNPB meminta pemda memperkuat kesiapsiagaan; pelaksanaan perlu dikonfirmasi per provinsi.'},
  {'label':'Operasi BNPB','ikon':'cuaca-ekstrem','warna':'oranye','judul':'OMC Aceh tercatat berjalan','isi':'Rekap BNPB memuat {{angka:omc.sortie}} sortie kumulatif dan {{angka:omc.nacl|fmt=0}} kg NaCl.'},
  {'label':'Data deputi','ikon':'data','warna':'navy','judul':'Kesiapan per provinsi belum terhimpun','isi':'Sumber publik yang dihimpun belum memuat satu rekap lima deputi untuk seluruh provinsi.'},
  {'label':'Hasil rapat','ikon':'kapasitas','warna':'navy','judul':'Tiap pemda mengunci rencana dan narahubung','isi':'Uji rencana siaga kabupaten/kota dan laporkan kebutuhan logistik.'},
  {'label':'Siklus laporan','ikon':'kalender','warna':'navy','judul':'Pakai satu format pembaruan situasi','isi':'Kirim laporan harian BPBD ke Pusdalops BNPB sesuai format.'}
 ],'arahan':{'label':'Arahan yang diminta','ikon':'peringatan','teks':'Gubernur mengoordinasikan validasi kesiapan seluruh kabupaten/kota dan menyampaikan kebutuhan lintas kementerian/lembaga.'}},
 {'jenis':'temuan-grafik','jenis_slide':'grafik','judul_bentuk':'temuan','pesan':'Kondisi hujan teramati sebelum periode prakiraan rapat','cut_off':True,'judul':'Curah hujan maksimum di Bali mencapai {{angka:hujan.h1|fmt=1}} mm dalam sehari pada akhir November','grafik':{'judul_panel':'Curah hujan maksimum teramati','ikon':'cuaca-ekstrem','judul':'**Hujan maksimum**, mm, akhir November 2026','keluarga':'air','seragam':True,'data':data_spec('curah-hujan.csv',[{'nama':'wilayah','kepala':'Provinsi'},{'nama':'mm','kepala':'mm/24 jam','fmt':'0.0'}],bmkg)},'panel':{'judul':'Cara membaca untuk rapat','ikon':'ringkasan','temuan':[{'kode':'Temuan A.1','keyakinan':'resmi','ikon':'peringatan','teks':'Maksimum berikutnya tercatat di Sulawesi Tengah dan Jawa Timur.'},{'kode':'Temuan A.2','keyakinan':'resmi','ikon':'wilayah','teks':'Angka ini menunjukkan maksimum pengamatan yang dilaporkan BMKG.'},{'kode':'Temuan A.3','keyakinan':'penilaian-pakar','ikon':'kapasitas','teks':'Cocokkan dengan peta risiko dan laporan BPBD setempat.'}]},'sumber':bmkg},
 {'jenis':'tabel-peringkat','jenis_slide':'tabel','judul_bentuk':'deskriptif','pesan':'Kejadian dan respons yang tercantum pada ringkasan resmi terbaru','cut_off':True,'judul':'Kejadian akhir November dan respons BPBD per lokasi','tabel':tab('Lokasi dan penanganan yang dilaporkan','banjir','kejadian.csv',[{'nama':'lokasi','kepala':'Lokasi','bobot':1.2},{'nama':'kejadian','kepala':'Kejadian','rata':'l','bobot':1.2},{'nama':'dampak','kepala':'Dampak tercatat','rata':'l','bobot':2.0},{'nama':'tindak_lanjut','kepala':'Penanganan','rata':'l','bobot':1.6}],bnpb),'sumber':bnpb},
 {'jenis':'tabel-peringkat','jenis_slide':'panel','judul_bentuk':'temuan','pesan':'Langkah pemerintah pusat dan unsur daerah yang telah terdokumentasi','cut_off':True,'judul':'Rekap BNPB memuat {{angka:omc.sortie}} sortie OMC Aceh dan dukungan alat berat di Cilacap','tabel':tab('Tindakan terkonfirmasi pada sumber resmi','kapasitas','operasi.csv',[{'nama':'operasi','kepala':'Tindakan','bobot':1.2},{'nama':'cakupan','kepala':'Cakupan','rata':'l','bobot':1.6},{'nama':'bukti','kepala':'Bukti dan status','rata':'l','bobot':2.0}],'BNPB; tanggal sumber dicantumkan per baris'),'sumber':'BNPB; tanggal sumber dicantumkan per baris'},
 {'jenis':'tabel-peringkat','jenis_slide':'matriks','judul_bentuk':'temuan','pesan':'Data yang perlu dibawa tiap deputi untuk konfirmasi provinsi','judul':'Lima ({{angka:deputi.count}}) fungsi BNPB: data kesiapan per provinsi','tabel':tab('Data ringkas untuk dibawa ke rapat','data','deputi.csv',[{'nama':'deputi','kepala':'Deputi','bobot':1.2},{'nama':'data','kepala':'Data per provinsi','rata':'l','bobot':2.4},{'nama':'bukti','kepala':'Keluaran ringkas','rata':'l','bobot':1.5}],'Struktur Organisasi BNPB; daftar data merupakan agenda konfirmasi rapat','penilaian-pakar')},
 {'jenis':'rekomendasi','jenis_slide':'rekomendasi','judul_bentuk':'temuan','seri':'arahan','pesan':'Arahan yang perlu disepakati pemerintah daerah','judul':'Enam ({{angka:arahan.count}}) arahan kesiapsiagaan perlu disepakati pemerintah daerah','rekomendasi':[
  {'kode':'A-1','jenis':'data','langkah':'Validasi wilayah prioritas','waktu':'segera','rincian':'Gunakan prakiraan BMKG untuk memperbarui prioritas risiko kabupaten/kota.','lembaga':['Gubernur','BPBD provinsi','BMKG']},
  {'kode':'A-2','jenis':'kapasitas','langkah':'Aktifkan komando dan piket','waktu':'segera','rincian':'Pastikan posko beserta rantai komando aktif; tetapkan satu narahubung tiap daerah.','lembaga':['Gubernur','Bupati/Wali Kota','BPBD']},
  {'kode':'A-3','jenis':'regulasi','langkah':'Uji peringatan dan evakuasi','waktu':'segera','rincian':'Sebarkan peringatan sampai desa; uji prosedur evakuasi bagi warga rentan.','lembaga':['Bupati/Wali Kota','BPBD','Camat']},
  {'kode':'A-4','jenis':'infrastruktur','langkah':'Periksa titik rawan dan saluran','waktu':'segera','rincian':'Periksa pengendali banjir dan akses kritis sebelum hujan lebat.','lembaga':['Pemda','PUPR','BPBD']},
  {'kode':'A-5','jenis':'kapasitas','langkah':'Pastikan logistik dan alat dapat digerakkan','waktu':'segera','rincian':'Laporkan ketersediaan logistik dan waktu mobilisasinya per kabupaten/kota.','lembaga':['Pemda','BNPB','PUPR']},
  {'kode':'A-6','jenis':'data','langkah':'Kirim pembaruan situasi','waktu':'segera','rincian':'Kirim laporan harian dengan penanggung jawab dan batas tindak lanjut yang jelas.','lembaga':['BPBD','Pusdalops BNPB']}
 ],'sumber':'Usulan arahan berdasarkan edaran kesiapsiagaan musim hujan BNPB'},
 {'jenis':'lampiran-tabel','jenis_slide':'lampiran','judul_bentuk':'deskriptif','pesan':'Matriks provinsi dan status ringkasan data lima deputi','kode':'A1','judul':'Provinsi Aceh sampai NTT','judul_daftar':'Status lima deputi: BT berarti belum terhimpun','maks_baris':19,'data':data_spec('provinsi-deputi-1.csv',[{'nama':'provinsi','kepala':'Provinsi','bobot':1.0},{'nama':'bmkg','kepala':'Prakiraan BMKG','rata':'l','bobot':1.25},{'nama':'deputi','kepala':'Data lima deputi','rata':'l','bobot':1.5}],'BMKG, 26 Nov 2026; BT berarti rekap data lima deputi per provinsi belum terhimpun')},
 {'jenis':'lampiran-tabel','jenis_slide':'lampiran','judul_bentuk':'deskriptif','pesan':'Matriks provinsi dan status ringkasan data lima deputi','kode':'A2','judul':'Provinsi Kalimantan sampai Papua','judul_daftar':'Status lima deputi: BT berarti belum terhimpun','maks_baris':19,'data':data_spec('provinsi-deputi-2.csv',[{'nama':'provinsi','kepala':'Provinsi','bobot':1.0},{'nama':'bmkg','kepala':'Prakiraan BMKG','rata':'l','bobot':1.25},{'nama':'deputi','kepala':'Data lima deputi','rata':'l','bobot':1.5}],'BMKG, 26 Nov 2026; BT berarti rekap data lima deputi per provinsi belum terhimpun')},
 {'jenis':'penutup','teks':'Terima kasih'}
]
slides[5]={'jenis':'temuan-visual','jenis_slide':'grafik','judul_bentuk':'temuan','pesan':'Tindakan pusat yang sudah terdokumentasi dan konfirmasi yang perlu diminta','cut_off':True,'judul':'Rekap BNPB memuat {{angka:omc.sortie}} sortie OMC Aceh; kesiapan daerah perlu dilaporkan per provinsi','utama':{'judul':'Tindakan terkonfirmasi dan informasi yang dibutuhkan','ikon':'kapasitas','banding':{'kiri':{'judul':'Terdokumentasi'},'kanan':{'judul':'Dikonfirmasi dalam rapat'},'baris':[{'label':'Prabencana','kiri':'Edaran kesiapsiagaan disampaikan kepada pemda. OMC Aceh mencatat {{angka:omc.sortie}} sortie dan {{angka:omc.nacl|fmt=0}} kg NaCl.','kanan':'Pastikan rencana kontinjensi daerah telah diuji.'},{'label':'Tanggap darurat','kiri':'Dukungan BNPB di Cilacap dan operasi SAR Banjarnegara tercatat dalam laporan.','kanan':'Konfirmasi status posko dan kapasitas respons tiap kabupaten/kota.'},{'label':'Pemulihan awal','kiri':'Dampak awal dimuat pada ringkasan kejadian BNPB.','kanan':'Perbarui dampak layanan dasar dan kebutuhan pemulihan.'}]}}}
slides[3]['panel']['temuan'].extend([
 {'kode':'Temuan A.4','keyakinan':'resmi','ikon':'cuaca-ekstrem','teks':'BMKG menyusun prakiraan berbeda dari angka pengamatan; keduanya tidak dicampur dalam satu ukuran.'},
 {'kode':'Temuan A.5','keyakinan':'penilaian-pakar','ikon':'wilayah','teks':'Prioritaskan cek lapangan pada daerah dengan hujan teramati tinggi dan laporan kejadian baru.'},
 {'kode':'Temuan A.6','keyakinan':'penilaian-pakar','ikon':'data','teks':'Ikuti peringatan BMKG dan perbarui peta risiko setempat.'}])
slides[4]['pita']={'label':'Pertanyaan konfirmasi pada tiap kejadian','nada':'hujan','kolom':[{'ikon':'peringatan','judul':'Paparan','isi':'Validasi dampak banjir atau longsor dan data warga rentan.'},{'ikon':'kapasitas','judul':'Respons','isi':'Pastikan komando aktif dan akses SAR terbuka.'},{'ikon':'data','judul':'Tindak lanjut','isi':'Tetapkan pejabat penanggung jawab pembaruan situasi.'}]}
slides[4]['pita']['kolom'].append({'ikon':'wilayah','judul':'Prioritas','isi':'Perbarui daftar lokasi dan dampak sebelum laporan berikutnya.'})
slides[6]['sumber']='Struktur Organisasi BNPB; daftar data merupakan agenda konfirmasi rapat'
slides[5]['pita']={'label':'Kesiapan lintas fungsi','nada':'data','kolom':[{'ikon':'data','judul':'Gambaran risiko','isi':'Bandingkan prakiraan BMKG dengan laporan BPBD.'},{'ikon':'kapasitas','judul':'Penanggung jawab','isi':'Tentukan pejabat piket dan jalur eskalasi.'},{'ikon':'peringatan','judul':'Dukungan','isi':'Pastikan logistik dapat tiba di lokasi prioritas.'}]}
risks=['Wilayah prioritas terlewat saat peringatan meningkat.','Komando dan narahubung tidak terhubung saat kejadian.','Warga rentan terlambat menerima peringatan dan evakuasi.','Akses layanan dasar terganggu lebih lama setelah banjir.','Alat tidak tiba tepat waktu karena lokasi dan kondisi tidak diketahui.','Kebutuhan daerah terlambat ditindaklanjuti lintas instansi.']
for i,r in enumerate(slides[7]['rekomendasi']):
    r.update({'tenggat':'Sebelum rapat ditutup','dasar':'slide 5','risiko':risks[i]})
slides.insert(2,{'jenis':'pembatas-seksi','bagian':1})
base['slide']=slides
(P/'spek'/'deck.json').write_text(json.dumps(base,ensure_ascii=False,indent=2),encoding='utf-8')












