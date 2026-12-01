# Ilmu longsor

> Kelas: pengerja · Model: sonnet · Definisi: `.claude/agents/longsor.md`
> Dibaca SEBELUM kerja (`node scripts/agents/ilmu.mjs baca longsor`). Kasus baru
> ditambah SESUDAH kerja lewat `node scripts/agents/ilmu.mjs kasus longsor "..."`.

## Peta berkas & tabel

Semua di `scripts/longsor/` (stdlib kecuali `lab_*`), keluaran `public/longsor/data/`, uji `tests/longsor/longsor.test.mjs`.

| Berkas | Isi |
| ------ | --- |
| `dasar.py` | jalur, `daftar_kec()` (7.270 kec, urutan id tetap `prov|kab|kec`), `Cari` titik->kec, `titik_sampel`, `sel_hujan` (sel 0,5 derajat). `ambil/simpan` dipakai ulang dari `scripts/banjir/umum.py` lewat importlib. JANGAN dinamai `umum.py` (bentrok modul banjir). |
| `rumus.py` | rumus murni + `uji()`: tekstur USDA -> HSG -> CN -> Q, skor lereng/tanah/sesar, kerentanan S, P95, `jumlah7`, `bahaya`, `auc`, `pod_far` |
| `kejadian.py` | #19: GLC (salinan ArcGIS, Indonesia) + DIBI longsor 2015-kini -> `kejadian.json` (statis.yml) |
| `lab_tanah.py` | #18, lab sekali (numpy+rasterio di venv): SoilGrids WCS pasir/liat 5-15 cm -> `tanah.json` |
| `lab_lereng.py` | lab sekali: DEM Terrarium z10 -> lereng p75 per kec + jarak sesar -> `data/raw/longsor/fitur_statis.json` (gitignored) |
| `hujan_riwayat.py` | lab bertahap: Open-Meteo Archive harian 2017-kini per sel 0,5 derajat -> `data/raw/longsor/hujan.json` (gitignored, BERLANJUT) |
| `pvmbg.py` | #46: `panen` (sigi.pu.go.id Hosted prakiraan_gerakan_tanah_desember_2024 -> data/raw/longsor/pvmbg/, BERLANJUT) lalu `agregat` (~20 mnt, murni Python) -> `pvmbg.json` (zona statis 0-1 per kec). Dasar uji v2 `S_pv` dan pembanding "pvmbg". |
| `model.py` | `kerentanan` (-> `kerentanan.json`), `uji` (-> `uji_balik.json`), `harian` (-> `nowcast.json`, cocok dirantai data.yml setelah hujan banjir), `diri` |

Keluaran: `kejadian.json` 230 KB, `tanah.json` 320 KB, `kerentanan.json` 460 KB, `uji_balik.json` 1 KB, `nowcast.json` ~ <50 KB (bergulir, tetap).
Indeks kec di `nowcast.json` = urutan `kec` di `kerentanan.json`.

## Aturan & invarian

- Bobot S (0,6 lereng, 0,2 tanah, 0,2 sesar) dan ambang kelas TETAP, tidak dilatih pada label. Mengubahnya setelah melihat hasil uji = bocor; naikkan versi dan tulis di Kasus.
- P95 hujan 7 hari dari tahun latih 2017-2021 saat uji; `kerentanan.json` memakai seluruh riwayat (untuk produksi).
- Uji: sasaran kab-hari DIBI "Tanah Longsor"+"Gerakan Tanah" (gab=0), tahun 2022, 2023, 2025. 2024 dibuang (DIBI 2024 tidak lengkap, 221 baris).
- Vonis LOLOS hanya jika AUC model >= pembanding terbaik + 0,02, AUC >= 0,60, dan POD > POD hujan-saja pada laju peringatan sama. Gerbang node mengecek konsistensi vonis dengan angka.
- Nowcast memakai `a7` (hujan 7 hari teramati H-7..H-1) dari `public/banjir/data/hujan.json` (Open-Meteo forecast) dibanding P95 ERA5: dua model hujan berbeda, t bukan ukuran pasti.

## Ranjau yang pernah meledak

- data.nasa.gov Socrata `dd9e-wu2v` mati (404/500) dan `maps.nccs.nasa.gov` tak terpecahkan DNS-nya: GLC diambil dari salinan ArcGIS Online (`services1.arcgis.com/yFGHRCyBneULM8ci`), skema kolom beda antar-salinan (`country_na` vs `ctry_name`). GLC berhenti 2021, Indonesia 431 titik, hanya 2017-2018 beririsan dengan hujan riwayat.
- SoilGrids VRT lewat `/vsicurl` gagal ("Cannot read 5941912 bytes"); REST 5 panggilan/menit. Yang jalan: WCS `maps.isric.org/mapserv?map=/map/sand.map` per jendela 4 derajat, `SCALESIZE` 200x200 (~30 dtk/jendela).
- Open-Meteo Archive: kuota 5.000 bobot/jam; satu lokasi 2017-kini ~ bobot 23, jadi ~225 sel/jam. Harvest berhenti dengan `KuotaHabis`; jalankan ulang tiap jam sampai 948 sel. Tanpa itu `nowcast.json` melaporkan `tanpa_nilai` besar.
- Tanah Indonesia 95% HSG D (clay loam) di SoilGrids: CN hampir konstan 84, faktor tanah nyaris tak membedakan kec.
- Sesar GEM dibuang bila garis keluar kotak Indonesia (sesar.py), jarak sesar kec dekat batas bisa terlalu jauh.

## Gerbang yang menghakimi

`node --test tests/longsor/longsor.test.mjs`; `python3 scripts/longsor/{dasar,rumus}.py`, `model.py diri`, `kejadian.py uji`, `hujan_riwayat.py uji`, `lab_lereng.py uji` (butuh numpy). Pemeriksa: `validasi-model`.

## Kasus

- 29 Okt 2026, uji balik pertama: GAGAL. AUC model 0,724, hujan-saja 0,704, kerentanan-saja 0,612, klimatologi kab x bulan 0,779 (325 kab, 2.091 kab-hari positif dari 355.875). Klimatologi menang karena beda laju lapor antar-kabupaten; hujan 7 hari ERA5 0,5 derajat terlalu kasar untuk longsor. Jangan "perbaiki" dengan menyetel bobot pada tahun uji.
- 2026-10-30 · 30 Okt 2026, uji balik ke-2 (v2 = lereng 0,5 + zona PVMBG 0,3 + sesar 0,2, bobot tetap a priori; subset 272 kab bercakupan PVMBG, 170 sel hujan): GAGAL. AUC model 0,736, hujan 0,710, S 0,609, zona PVMBG saja 0,675, klimatologi 0,782. PVMBG sebagai pembanding resmi kalah dari klimatologi dan dari hujan-saja; mengganti tanah dengan zona hanya menaikkan 0,726 ke 0,736. Sumber akses jujur: vsi.esdm.go.id dan geoportal.esdm.go.id robots Disallow /, geologi.esdm.go.id/geomap dilarang, JANGAN disentuh. Yang dipakai: sigi.pu.go.id Hosted/prakiraan_gerakan_tanah_desember_2024 (200.139 poligon, nasional, 7.262/7.270 kec; unsur=zona statis, zona_perki=prakiraan Des 2024 saja). Peta litologi nasional 1:250k TIDAK ada di sigi (hanya klip lokal dan Kaltim), jadi #52 diblokir robots; zona PVMBG jadi pengganti tanah. MapServer Zona_Kerentanan_Gerakan_Tanah tanpa geometri dan tanpa paginasi. #48 DEMNAS: MENUNGGU AKUN. Open-Meteo Archive: kuota HARIAN habis di 170 sel (bukan per jam); data/raw gitignored hilang bila worktree dibuang, simpan salinan.
- 2026-11-02 · 2 Nov 2026, panen hujan ulang dari nol (cache data/raw 170 sel lama hilang bersama worktree): kuota Open-Meteo HARIAN habis di 515/948 sel (urutan kab DIBI terbanyak dulu, 320 sel pertama lancar, hourly limit lalu daily limit). Sisa 433 sel butuh hari berikut; salinan ada hanya jika disimpan di luar worktree. Uji ulang 515 sel dengan aturan sama + bootstrap blok tahun-bulan (36 blok, B=300): GAGAL, AUC model v2 0,7045 (CI 0,684-0,720), klimatologi 0,7772 (CI 0,758-0,799), selisih -0,104..-0,050, 453 kab, 496.035 kab-hari, 2.227 positif. Makin banyak sel, model makin turun (170 sel 0,736, 320 0,727, 515 0,705) sementara klimatologi stabil: GAGAL kokoh, bukan artefak sampel kecil. Bukan vonis data penuh.
- 2026-11-03 · 3 Nov 2026, audit validasi-model: hari DIBI 'Banjir dan Tanah Longsor' (g=1 murni) tadinya jadi negatif uji (294 baris); kini dikeluarkan lewat model.label_dibi (bukan positif). Koreksi bug, bukan penyetelan: AUC model 0,7045->0,7047, klim 0,7772->0,7773, GAGAL tetap. 59 kab bersel hujan tanpa DIBI longsor = nol nyata (kejadian.py memakai Pencocok banjir, nama persis poligon; normal() dasar.py tak dipakai di jalur ini; guard node menjaga). 5 poligon kab bernama 'None' (12,13,35,64) tergabung jadi satu kab per provinsi.
- 2026-11-04 · 4 Nov 2026: PRAREG-LHASA2 (draf) menutup jalur pemulihan longsor: lantai kab x bulan jadi offset (bukan lawan), hujan hari-H/P99 + anteseden terpisah, statis hanya interaksi dengan hujan (efek utama statis mengajari ulang laju lapor). Fakta penentu: cache hujan.json cuma precipitation_sum (tanpa lengas), cache jam_era5 banjir hanya 104 sel 0,25 derajat (SWI longsor belum tercakup), gbdt.py tak punya skor awal (offset), m=10 (8 tatapan longsor di git + 2 kandidat). Cek: scripts/longsor/PRAREG-LHASA2.md bagian 5.1 dan 7A.
- 2026-11-10 · 10 Nov 2026, panen MAGMA tanggapan (izin pemilik): 111 halaman (bukan 140), 1096 kejadian, tanggal kejadian 2016-2023 dengan 96% di 2017-2021 (hanya 39 di 2022-2023 tahun uji), 60% bertipe, 'Belum dilaporkan.' diperlakukan kosong. Cuma 186 dari 988 kab-hari pvmbg sudah ada di DIBI: label tambahan nyata, tapi untuk tahun latih; tidak mengubah uji 2022/2023/2025. Detail via POST json/gertan perlu cookie+csrf dari /v1; mentah di data/raw/longsor/magma (gitignored), nama petugas dibuang.
- 2026-11-06 · 2026-11-06: model_lhasa2.py ditulis. Ranjau: kejadian.py dan umum.py ada di banjir DAN longsor, jadi modul longsor dimuat lewat importlib bernama unik SEBELUM impor model_kab_campur (snapshot model.uji_balik v1 sebelum/sesudah impor = swauji k3). Lantai LOYO dihitung dari agregat kab x tahun x bulan (w=hari, y=laju) lewat KC.lantai_fit supaya persis CAMPUR dan murah; negatif latih disampel NEG_LAJU=0,04 berbobot 25 (pilihan kode, bukan protokol). fitur_statis.json tidak ada: lereng/sesar/PVMBG dibaca BERNAMA dari kerentanan.json. WorldCover: 20 dari 75 ubin menutupi kab longsor, lr_lahan dihapus; sm belum ada, S2/S3 dicoret. Cek: python3 scripts/longsor/model_lhasa2.py uji (sekitar 2 menit CPU) dan pemblokir.
- 2026-11-24 · 24 Nov 2026, lereng-bangunan LT-07: ekstrak Overture bbox via DuckDB httpfs dari jaringan ~0,5 MB/s butuh 79 menit, 4,5+ GB baca, hasil 334 MB (3,54 juta baris bbox, 2,545 juta dalam 4 kab). DuckDB hanya di data/raw/lereng/venv (python 3.9, gitignored). Pembaca titik-dalam-poligon 3,5 juta titik di Python murni 4,8 menit. Jangan ulang tanpa perlu; berkas parquet disimpan. Bandung Barat 687.916 cocok video 687 ribu.
- 2026-11-25 · 25 Nov 2026 KI-26/KI-62: arsip NASA LHASA v2 (CMR Global_Landslide_Nowcast 2.0.0) berakhir 2021-02-09, 444 MB per granule global, unduhan lewat Earthdata: tak beririsan dengan 2022/2023/2025, DITUTUP. Model dampak 17 kab (hujan->peluang->rumah rusak): hujan tak menambah apa pun di atas klimatologi kab x bulan (Brier seri 0,0304), regresi rumah kalah dari median; gerbang longsor tertutup.
- 2026-11-25 · 2026-11-25 PB-49: scripts/longsor/uji_inti.py (ambang ETS dipilih di latih 2017-2021, dibekukan; pembanding alarm sama lewat pembanding.py; AUC rumus.auc karena pembanding.auc O(n*m) lambat di 500 ribu baris). GAGAL: AUC model 0,666, klimatologi 0,781, hujan 0,666, persistensi 0,550; POD model 0,100 vs persistensi 0,157 (23.354 alarm). Lapisan tetap hipotesis; jangan setel ulang di periode uji.
- 2026-11-25 · KI-75: model_lhasa2.py sudah memuat pemicu LHASA2 (rH=hari/P99 sel, a2, a7, a14, statis x rH, beta>=0, offset lantai, LH-W per wilayah); tidak ada pemicu2.py. Lengas tanah (sm) tidak ada di cache. Tidak ada workflow yang menjalankan model_lhasa2 buka/skor prospektif.
- 2026-11-26 · 26 Nov 2026 tarikan bekas longsor: Earth Search S2 COG per ubin MGRS, ~1,8 MB/s, ~70 MB transfer per blok 1024 px (20 adegan), bukan 25 MB; kepala COG 64 KB per berkas ikut. Tetangga uji (6 kab) menambah ~11-15 GB: tarik inti dulu. Piksel berpenyebut <=0 pada MNDWI jadi NaN (air gelap), bukan 'bukan air'. Tanpa sumber sungai OSM dan kunci GFW, dua penyaring D5 belum bisa dibangun.
