# Ilmu kampus

> Kelas: pengerja · Model: sonnet · Definisi: `.claude/agents/kampus.md`
> Dibaca SEBELUM kerja (`node scripts/agents/ilmu.mjs baca kampus`). Kasus baru
> ditambah SESUDAH kerja lewat `node scripts/agents/ilmu.mjs kasus kampus "..."`.

## Peta berkas & tabel

Modul Kemitraan Kampus (`/kemitraan`) lahir 30 Okt 2026 dari Grand Design Kemitraan
BNPB–Perguruan Tinggi 2027–2029. Dokumen rancangan (urut otoritas, AGENTS.md §2.2):
`data/kajian-bnpb/kampus/` KEPUTUSAN-KAMPUS, PRD, ALUR, ALGORITMA, PROFIL-DAERAH,
DESIGN-SYSTEM, DESAIN-TEKNIS, KEAMANAN-PRIVASI, RENCANA-UJI, TIKET (+ GLOSARIUM).
Status 30 Okt: hanya dokumen; belum ada kode. Kerjakan tiket `KM-*` satu per sesi.

| Berkas | Isi |
| --- | --- |
| `public/kemitraan.html`, `public/kemitraan.css`, `public/kemitraan/*.js` | layar 8 tampilan + halaman buku, panduan, daftar, masuk, saya, sertifikat |
| `public/data/kemitraan/` | kode.json (crosswalk), daerah/<kab4>.json (514), prov/<NN>.json, ringkas.json, pertanyaan.json, kamus.json, uji_cocok.json |
| `scripts/kemitraan/*.py` | konst, kode, profil_daerah, masalah, geo, teks, korpus, indeks_bm25, cocok_pakar, cocok_baru, pertanyaan, uji_cocok |
| `tests/kemitraan/`, `tests/bnpb/kemitraan_*` | fungsi murni, paritas Py/JS, gerbang teks, layar |

Bukan milikku (pakai lewat API): `src/kemitraan*.js`, `migrations/0080–0084` (warga-api);
`.github/workflows/kemitraan*.yml` (mekanik-mesin); `/akademisi` dan R2 `akademisi/*`.

Sumber data dibaca: `public/data/wilayah/NN.json` (profil wilayah IRBI, `scripts/umum/profil_wilayah.py`),
`banjir/data/{bahaya,kejadian,riwayat,risiko_kecamatan,risiko_ujibalik}.json`,
`gempa/data/{risiko,riwayat_m5,inarisk_gempa}.json`, `data/riwayat_wilayah/kab.json`,
`data/dibi_kejadian.json`, kekeringan, gunungapi `paparan.json`, `pesisir/data/abrasi.json`,
`data/neraca_air/kab.json`, `data/sekolah.json`, `data/fasilitas.json`, `data/desa_cari.json`,
`public/geo/kabupaten/<prov>.json`, `gerbang_model.json`.

## Aturan & invarian

- Kunci kab = kode IRBI 4 digit. Empat skema kode di repo (IRBI, BPS, Kemendagri bertitik,
  kunci nama "NN|Nama"); 3171 IRBI = Jakarta Pusat tetapi BPS 3171 = Jakarta Selatan.
  Selalu lewat `kode.json`; yang tak pasti → null + `kode_gagal.json`, jangan menebak.
- Tiap blok profil: sumber + tanggal + yakin; data hilang = null, tampil "Tidak ada data
  untuk wilayah ini", bukan nol.
- Data pakar (nama dosen, email, id OpenAlex, korpus) hanya di R2 privat; tidak pernah di
  `public/` atau git. Gerbang memindai `public/data/kemitraan/**`.
- Bobot/ambang hanya di `scripts/kemitraan/konst.py` = `public/kemitraan/konst.js` (uji identik).
- Rupa tiru `/akademisi`: muat `inti/tema.css`, `gaya.css`, `kepala.css`, TAUTKAN
  `akademisi.css`; kelas baru prefiks `.km-`; bukan `bnpb.css`. Helper disalin ke `window.KM`
  dengan komentar asal baris (akademisi.js IIFE, tak bisa diimpor).
- Tanpa LLM (keputusan T-C): solusi = kutipan asli abstrak + tautan, berlabel.
- Tanpa kiriman otomatis: wa.me/mailto/salin yang ditekan manusia.
- Skor pakar dan prioritas otomatis berpil "Belum diuji" sampai `uji_cocok.json` lolos.

## Ranjau yang pernah meledak

- (warisan modul lain) `profil_wilayah.py` butuh `DIR_SUMBER` di luar repo; jangan impor
  fungsi yang memicu pembacaannya. Pindahkan fungsi murni nama wilayah ke
  `scripts/umum/nama_wilayah.py` bila perlu (tiket KM-A03).
- `public/data/inarisk.json` per kompleks karhutla (K0001), bukan per kab: jangan dipakai
  untuk profil kab.
- `sekolah.json` hanya 9 provinsi: tandai cakupan, jangan jadikan nol di provinsi lain.
- Grep repo bisa macet (berkas iCloud belum terunduh): batasi ke folder spesifik.

## Gerbang yang menghakimi

- `python3 -I scripts/kemitraan/<x>.py --cek` tiap skrip.
- `node --test tests/kemitraan/*.test.mjs` (paritas, gerbang teks, cakupan).
- `npm run uji:layar` (`tests/bnpb/kemitraan_layar.test.mjs`, 1440/390).
- Pengulas: `selera-angka`, `inp-reviewer`, `validasi-model` (skor/uji relevansi).

## Kasus
- 2026-10-30 · indeks.json 548 baris = 514 kab/kota (kode 4 digit) + 34 provinsi; neraca_air/kab.json berkode IRBI dan kekeringan-*.json bernomor urut sumber, keduanya BUKAN BPS, jadi kode.json bps null. Worktree agent dibuat dari origin/main, bukan main lokal: dokumen yang belum ada di origin dibaca dari checkout utama.
- 2026-10-30 · KM-B01: sumber tak bertanggal (sekolah, fasilitas, bahaya, wilayah/NN) diberi tanggal snapshot repo (maks tanggal DIBI/desa_cari/GDACS) + tanggal_arti=snapshot-repo; email BPBD tidak ditulis karena D5 melarang email di public/data/kemitraan; DIBI punya baris kembar (3171 22 meninggal 2x) yang dijumlahkan apa adanya; ray casting ada di profil_daerah.py (B02 boleh memindah ke geo.py).
- 2026-10-30 · KM-A10: layar /kemitraan memuat <script src> sungguhan, jadi tests/warga/kemitraan_gerbang.test.mjs:111 (doesNotMatch /<script|style=|onclick=/) merah beserta 6 uji sesudahnya sampai regex-nya hanya melarang skrip TANPA src (milik warga-api). Peran hakKm AG/PL tidak punya tampilan di halaman utama (KM.HAK), BP hanya daerah+masalah, KK tanpa dasbor. Harness _dunia.mjs menyajikan statis tanpa content-type, jadi /inti/kepala.js (modul) ditolak Chrome di uji layar; difilter KEPALA_MIME. Uji layar peran lain: Page.addScriptToEvaluateOnNewDocument menimpa fetch /api/kemitraan/saya. objek dari vm.runInNewContext beda prototipe: bandingkan lewat JSON, bukan deepStrictEqual.
- 2026-10-30 · KM-B02: blok bahaya+model di profil_daerah.py, geometri murni di geo.py (Peta grid 1 derajat, D-P, siluet). Ambang datar tren (TREN_DATAR_REL 0,05) ditaruh di konst.py=konst.js, bukan lokal. gambut.geojson hanya 8 prov bersel: luar itu null, dalam prov tapi tanpa sel = 0. Geometri gambut bisa MultiPolygon (ambil cincin luar pertama). blok(isi,tanggal,yakin,sumber,arti): jangan *tuple ke posisi yakin (pakai blokt). Fixture B02 pendek di tests/kemitraan/fixtures/profil_mini; harapan/*.json dibangkitkan ulang dengan --akar fixture --kab X. package.json uji:kemitraan belum menjalankan geo.py --cek (milik mekanik-mesin).
- 2026-10-30 · KM-B02 revisi: kejadian.json 2024 berisi nol buatan (DIBI tak lengkap): dikecualikan dari tren dan total_2015_2025 lewat TAHUN_TAK_LENGKAP; median pesisir hanya transek nyata (>=2); yakin blok = terlemah sub-blok; null di luar cakupan dijelaskan di _null_arti tingkat atas; tiap angka B02 wajib punya _satuan (dicek di --cek).
- 2026-10-30 · KM-B02 putaran 3: 2024 hanya dikecualikan untuk jenis DIBI ('semua' CKAN lengkap); tren DIBI mengisi 0 untuk tahun yang ada di sumber (ki[4]) tanpa baris kab; level_kini kekeringan = lv_wilayah (>=30% penduduk), dikunci invarian atas 514 kab; pembulatan pakai bulat() setengah-ke-atas, bukan round() (half-even). Mengisi nol memindahkan ~1800 vonis tren dari null ke datar: label 'datar' pada deret nol berarti tak ada kejadian tercatat.
- 2026-10-30 · KM-B02 putaran 4: tren 'jarang' bila tahun berkejadian (>0) < MASALAH.TREN_MIN_TAHUN_ADA (3, konst.py=konst.js); deret hampir nol tidak boleh berlabel datar. Vonis tren sesudah aturan: jarang 1495, datar 849, naik 740, turun 118, null 0 (dari 3202).
- 2026-11-01 · 2026-11-01 · Permintaan 'silang logbook Pusdalops ke masalah otomatis + pakar + paper' DITAHAN: masalah.py (KM-B03), korpus.py (C06), BM25 (C07) belum ada (hanya profil_daerah blok umum), korpus pakar privat R2 tak ada di repo, ALGORITMA §3.3 tabel aturan masalah tertutup (logbook sumber baru perlu amandemen pemilik). Saran: B03 dulu dengan aturan logbook sebagai tambahan §3.3 setelah pemilik setuju.
- 2026-11-02 · KM-B03 masalah.py: persentil nasional butuh 514 kab, jadi profil_daerah.bangun() selalu membangun semua lalu menyaring --kab (fixture 3 kab berpersentil atas 3). Vonis model gagal bukan masalah (keputusan 2 Nov, butir 25), hanya bukti pada masalah pertama pasangan. D=0 bila DIBI memuat bahaya itu di kab mana pun; JENIS_DIBI_BAHAYA di profil_daerah.py, 'Banjir dan Tanah Longsor' dan 'Gempa Bumi dan Tsunami' dihitung ganda. Celah: A5 mendominasi (1169 dari 2917) karena renkon tercatat hanya 22 kab; kelas hanya P1 554/P2 651 pasangan.
- 2026-11-02 · 2026-11-02 · KM-B04 ringkas/prov: kejadian di ringkas = total 'semua' (CKAN, 2024 lengkap), bukan jumlah DIBI tanpa 2024 (batas bawah); top3 bahaya = masalah_skor urut skor menurun, seri nama menaik, skor null tak ikut, tanpa skor = null (1 kab); kapasitas n/5 = masalah._kap (null bila ada butir tak diketahui); nama prov dari public/data/meta.json 'provinsi'; ringkas 73 KB, 38 prov. Worktree tanpa node_modules: tests/warga/kemitraan_gerbang.test.mjs gagal ERR_MODULE_NOT_FOUND miniflare (bukan kode, ada juga di main).
- 2026-11-02 · 2026-11-02 · KM-B04 revisi: skor agregat dibulatkan 2 desimal hanya di ringkas/prov (_r2), validator membandingkan dengan _r2; j = seri 'semua' berakhir 2024; y (yakin IRBI) + n_estimasi; cek wajib tiap kunci daun angka punya _satuan/_arti (leluhur dihitung, jadi tes tolak harus pop kunci tanpa leluhur, mis. irbi.tinggi_n); total_arti kab berubah jadi fixture harapan dibangkitkan ulang.
- 2026-11-02 · --jaga membandingkan tanggal per berkas (dibangun/tanggal + sumber[].tanggal per nama) dengan git show HEAD; batas byte per jenis (daerah MAKS_BYTE, ringkas MAKS_RINGKAS, prov MAKS_PROV), bukan satu MAKS_BYTE: ringkas.json 77 KB sah. Tanggal baru null padahal lama ada = mundur.
- 2026-11-05 · KM-C01/C02py: acuan.json sudah mendefinisikan kontrak susun_panduan(templat, profil datar) dan syarat(ekspr, profil datar): slot dan kunci syarat satu dict datar, None/kunci hilang = templat dibuang atau syarat salah. Id templat berawalan 1u/2b/3a/4n supaya urut id = umum, bahaya, aspek, narasumber. Teks 'Mengapa?' (sub akar) tidak ditetapkan ALG: ditulis di pertanyaan.json['mengapa'] (3 butir). n_kejadian membawa satuan (kejadian X, titik panas, gempa M5+ radius 100 km) dan periode gempa 2000-2025. py:pertanyaan.py harus didaftarkan di tests/kemitraan/cakupan.json (jalur G) atau gerbang-cakupan merah 2 uji.
- 2026-11-05 · 2026-11-05 · KM-B06: gerbang aturan 5 (tanpa innerHTML sisipan tanpa esc) hanya menerima esc(, builder bernama *Html/ikon, fmt(/angka(; pemanggil htmlPilih/chip harus ditampung di variabel *Html. daerah.js memakai const angka = () => [...] satu baris (uji statis A10 meregex 4 [IK.), jadi pemformat angka dari KM dinamai fmt. /api/kemitraan/saya hanya mengembalikan jenis, tanpa kab4: peran BP belum bisa dibatasi ke kabnya di klien (KM.kab4 kosong). Bab 9 menunggu pertanyaan.json (KM-C01/C02). Uji L2 (<100 ms) pernah gagal sekali saat mesin sibuk lalu hijau 4 kali.
- 2026-11-05 · KM-C06/C07: R2 tidak terjangkau dari agent (wrangler butuh CLOUDFLARE_API_TOKEN), induk.json = {orang:[[id OpenAlex A..., nama, kampus, rumpun[], h, karya, sitasi, orcid, ..., sinta o[10], prodi o[11], sumber o[13], logo o[14], 'asing'|'diaspora' o[15]]]}. Korpus nyata diuji dengan 5 id OpenAlex dicari lewat /authors?search (kunci Keychain kosong: kuota publik cukup). Keputusan algoritma yang ALG biarkan terbuka: Teks = jumlah 3 bm25 teratas /3 lalu / maksimum atas semua pakar berskor di indeks bahaya itu; L hanya dari sebutan eksplisit nama kab (nama <=4 huruf seperti Batu/Palu wajib berawalan kota/kabupaten) atau prov/pulau; indeks worker (potong) membuang token paling sering dulu sehingga skor worker <= pipeline; indeks pakar bahaya b memuat pakar R>0 atau karyanya memuat token kamus b; field r dan h ditambahkan ke pakar[] indeks (DT §5.2 tak menyebut). py:korpus/teks/indeks_bm25/cocok_pakar harus didaftarkan di tests/kemitraan/cakupan.json (jalur G).
- 2026-11-05 · KM-C06/C07 revisi pengulas: R2 'tidak ada' dibedakan dari galat (hanya 'does not exist/NoSuchKey/10007' = kosong; selain itu abort sebelum API); 5xx per pakar = gagal+lanjut, 4 berturut = stop, 401/403/429 menetap/Retry-After>60 = Berhenti global; kamus bahaya difilter (token <4 huruf + GENERIK) dan R=0,5 butuh entri utuh atau >=2 token; penanda solusi = kata utuh bukan substring; L lemah (nama rancu) 0,6; paper relevan >= KARYA_REL(0,5, konst.py=konst.js) x karya terbaik; lereng ditulis 2 desimal ('di bawah 0,01') dan daerah/*.json diregenerasi.
- 2026-11-05 · KM-C02 JS: ICU toLocaleString membulatkan 0,15 jadi 0,2 (desimal terpendek) sedangkan Python format memakai nilai biner tepat (0,1) dan setengah-genap; idn JS dibangun dari toPrecision(60) + BigInt supaya paritas. Berkas klasik di vm butuh module buatan; tests/bnpb/kemitraan_layar.test.mjs menolak js tambahan di public/kemitraan kecuali daftar kecuali (inti, konst, hitung, peta, panduan). Entri cakupan: hitung.js (tanpa module.exports literal), js:panduan.js.
- 2026-11-05 · KM-C10a: label git hanya 3 kolom masalah_id,kode,nilai (nama/kampus pakar terlarang di repo, baca_label menolak); lembar berisi nama hidup di --keluar privat. Pembekuan = hash syarat+rumus (FORMULA) dan hash kunci.json di label/syarat.json; --label menolak bila beda. Hanya verifikasi() (lolos konsisten dengan angka, n_pasangan 900) yang boleh mencabut Belum diuji; sunting tangan lolos=true ditolak. Pool 15 = bergilir skor,h,terdekat (ALG tak merinci); pembanding terdekat dihitung ulang dari induk+kampus+pusat kab (tiru src/akademisi.js terdekat, rumpun gabungan RUMPUN_BAHAYA); item tak terlabel di 10 teratas = gain 0. uji_cocok.py harus didaftarkan di cakupan.json dan --cek di package.json.
- 2026-11-05 · KM-C10a revisi: verifikasi() menghitung ulang dari label/cocok_<penilai>.csv + kunci_anon.json (tanpa peta) lalu membandingkan SEMUA bidang dengan uji_cocok.json; syarat() membekukan hash cocok_pakar/indeks_bm25/teks/kamus, KONST BOBOT/BM25/PAKAR/SOLUSI dan inspect.getsource penghitung, jadi menyunting cocok_pakar.py sesudah beku mengharuskan label baru. Placeholder tanpa label tak memuat hash (agar tak berubah tiap sunting). Konsekuensi: kunci.json privat (dengan peta+benih) tidak masuk verifikasi.
- 2026-11-05 · KM-B08 buku: bab 1-7,9 dipakai ulang dari daerah.js lewat KM.daerahBuku (inti.js mulai() kini keluar tanpa #kmMuat); .ak-tw overflow:visible hanya di print (di layar 390 membuat scroll horizontal); sampul min-height harus < tinggi isi A4 (259mm) atau lahir halaman kosong; break-inside:avoid pada details.km-bahaya menyisakan halaman setengah kosong; bentuk JSON /api/kemitraan/daerah/:kab4/pakar belum ada (C08), bab 8 membaca {masalah:[{judul,kelas,pakar:[{nama,kampus,paper:[{judul,tahun,doi,kutipan[]}]}]}]} defensif; entri cakupan js:buku.js dititip ke penulis-gerbang.
- 2026-11-05 · KM-B08: miskin_ribu BPS tak cocok persen x penduduk IRBI (rasio 0,35-2,2 antar kab, basis penduduk beda) maka dibuang; status BPBD 'Belum Terbentuk' dari atlas BNPB (kota DKI, kab beralamat pun berlabel itu) bukan fakta resmi maka null + status_atlas; blok multi-sumber butuh sumber_rinci per-sumber; fixture harapan 3171/6201/6211 dibangkitkan ulang lewat --akar fixture --kab X
- 2026-11-06 · KM-D02: halaman /kemitraan/daftar dan /masuk dilayani worker dengan CSP src/bnpb.js (script-src 'self', tanpa challenges.cloudflare.com), jadi Turnstile dari /bnpb/turnstile.js diblokir bila TURNSTILE_SITEKEY aktif di produksi dan server menolak 403 tanpa token: perlu keputusan warga-api/pemilik. Uji layar mengisi kampus aktif lewat API nyata (multipart badanPanjang + setujui ADMIN), bukan INSERT D1; input file diisi lewat DataTransfer di eval. kemitraan.css dinaikkan ?v=4 di semua halaman km.
- 2026-11-10 · SS-51: kalender_ancaman.json bmkg[] per kab larik 12 bulan, elemen null = tidak disebut, 3 kab (1273,1276,3371) tanpa bmkg sama sekali; terkini.* null = di luar rentang; kekeringan hanya terkini. Bab baru '10' di TAB daerah.js (bukan 8, dipakai buku untuk pakar); buku.js tidak memanggilnya.
- 2026-11-15 · HR-03 (15 Nov 2026): ohsome tak bisa saring hashtag (400) dan OSM API changesets.json mengabaikan q (dan memuat nama pengguna); jalur baca balik = ohsomeNow stats.now.ohsome.org /api/stats/hashtags/<tag> (agregat, tanpa kunci, tanpa nama, hidup). 40 kueri beruntun tanpa 429; ohsome 3,5 dtk/kueri. scripts/pemetaan dan public/pemetaan belum punya pemilik di roster dan belum disebut di AGENTS.md 2.25, jadi gerbang-paket-modul merah sampai orkestrator/mekanik-mesin menambahkannya.
- 2026-11-15 · HR-04: ohsome metadata toTimestamp berbentuk '2026-07-27T09:00Z' (tanpa detik); fromisoformat Py3.12 menerimanya, dan time= dipakai tanggalnya saja. Jeda 1 dtk dipasang SEBELUM kueri kedua dst (kueri pertama tanpa jeda). 4xx selain 429 tidak diulang. Zona run kecil = seluruh poligon kab (aproksimasi, bukan zona bahaya); 3 kab prov 63 selesai 15 dtk.
- 2026-11-15 · 2026-11-15 · HR-07: paket privat (bukan public/), jadi paket.py menolak --keluar di bawah public/. Ukuran tugas 1 km2 = HIPOTESIS lokal di paket.py (belum di konst.py=konst.js; pindahkan bila disetujui). Python 3.9 lokal lolos. AOI = seluruh kab (aproksimasi), luas dari cincin luar shoelace kasar; tanpa pemetaan_kelengkapan.json paket tetap jadi dengan kelengkapan null.
- 2026-11-24 · 2026-11-24 · KM-I01: ikd.json analisa berkunci 'kab/tahun' dan memuat juga kunci 2 digit (provinsi); rek = [prioritas 1-7, idx indikator, idx aksi]; nilai terendah sering seri (banyak 0,2) jadi seri diputus nomor prioritas. kode.json tak memuat 9707 (dilewati). Butir IKD sengaja di berkas terpisah masalah_ikd.json (B=multi, A=A5), bukan di profil.masalah, karena masalah.periksa menuntut skor/kelas/aturan aspek. Tes tests/kemitraan merah 5 sebab public/kemitraan/data.js (bukan saya): XSS gerbang, js:data.js belum di cakupan, L2 timing.
- 2026-11-25 · PS-07: public/inti/gaya.css memberi main{position:fixed}, jadi <main> di halaman kemitraan (masuk, daftar) melayang menutup kepala dan isi di atasnya; .km-halaman perlu position:static. Server tinjau 8800 hanya menyajikan /kemitraan dari folder kerja; /kemitraan/masuk, /daftar, /buku, /panduan diteruskan ke produksi (303 atau versi lama), tinjau lewat jalur .html. Menu kampus: API dulu (sesi kemitraan/staf), bila tanpa pintu kampus jatuh ke peta_situs_publik.json; CADANGAN dijaga sama dengan registri oleh tests/kemitraan/menu.test.mjs.
- 2026-11-26 · HR-05: kriteria T10 dikunci di RENCANA-UJI dengan sidik SHA-256 dari judul bagian sampai AKHIR berkas (SIDIK_KUNCI di uji_jujur.py), jadi apa pun yang ditambahkan sesudahnya di RENCANA-UJI memerahkan --cek; hasil ditulis di TIKET, bukan RENCANA-UJI. Undian --undi butuh ~10 menit (ohsome lambat untuk poligon kab besar). Kab berkelas mesin memadai bisa berkepadatan Open Buildings sangat rendah (Mentawai 4,9/km2): pembanding kurang di perdesaan. Lembar isian tanpa kelas mesin, kunci terpisah; manusia yang mengisi kelas manual.
- 2026-12-01 · 2026-12-01 · KM-D04: KM.bukaSheet mengisi #kmSTubuh lewat nanti() ~120 ms; menimpa #kmSIsi sesudah fetch menghapus #kmSTubuh dan melempar TypeError. Ambil data DULU lalu panggil bukaSheet dengan kepala+isiFn. Gerbang aturan 5 menolak ${x} tanpa esc( di innerHTML termasuk variabel bernama seg/baris: namai *Html.
- 2026-12-01 · 2026-12-01 · KM-C04: BP tak boleh GET /masalah (izin SA ST PM KK) jadi BP hanya melihat form ajukan; kab4 BP dihilangkan dari body karena server mengisi dari kodenya. Lembar masalah memakai baris dari daftar (tidak ada GET /masalah/:id). Gerbang aturan 5 menolak helper bernama f(...) dalam innerHTML: namai *Html.
