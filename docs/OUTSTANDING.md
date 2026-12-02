# Outstanding: Pantau Bencana (per 25 Okt 2026, diperiksa ulang 1 Des 2026)

Daftar pekerjaan yang masih terbuka. Coret atau hapus baris saat selesai. Bagian C belum diverifikasi ulang
(dari catatan sesi lama); cek dulu sebelum dikerjakan.

## 0. Pemeriksaan ulang 1 Des 2026 (Claude, tanpa sesi pemilik)

Cara: dicek dari berkas di folder kerja (kode, migrasi, paket dokumen). `git` tidak bisa dipakai: `.git/objects/pack` berisi 5.933 pack
(clone parsial `blob:none`), sehingga git di VM gagal "Too many open files". Di Mac jalankan `git maintenance run --task=gc` atau
`git repack -a -d`, lalu B1 dan B3 bisa dicek dengan `git log origin/main..` dan `git status`.

Dikerjakan hari ini (belum di-commit, tinjau dulu):

| # | Perubahan | Bukti |
|---|---|---|
| G1 | `tests/agen/fixtures/peta-data-utang.json`: utang yatim `public/banjir/data/model_bahaya.json` sudah lunas, dihapus (ratchet hanya menyusut) | `node --test tests/agen/gerbang-peta-data.test.mjs` 6/6 |
| G2 | `public/bnpb/pantau_kabar.js` dan `.css`: legenda di atas peta bisa digeser lewat kepala "Status" (pola `geserPanel` /bnpb/data-bencana; klik ganda mengembalikan; hanya layar lebar) | `gerbang-panel-geser` 2/2, `gerbang-token-warna` 3/3, `node --check`. Belum dilihat di layar: tinjau di localhost:8800 |
| G3 | `tests/agen/fixtures/peta_situs_nyata.mjs`: berkas yang ditahan `public/.assetsignore` bukan halaman nyata (prototipe Pantau Kabar KB-01 tidak lagi menggagalkan gerbang sebelum KB-05) | `gerbang-peta-situs` 7/7, `tests/warga/peta_situs.test.mjs` 17/17 |
| G4 | `wrangler.warga.jsonc`: blok `assets` disamakan dengan produksi (`run_worker_first`) dan pesan "salin ke wrangler.jsonc" dibuang; gerbang baru di `tests/agen/gerbang-wrangler.test.mjs` | `gerbang-wrangler` 4/4 |
| G5 | `rangler.jsonc` (salinan salah ketik) dan berkas kosong `no` dipindah ke `_to_delete/` (masuk `.gitignore`); hapus sendiri bila setuju | - |
| G5b | `.claude/ilmu-agent/KATALOG.md` basi terhadap roster, dibangun ulang dengan `npm run agents:build` | `gerbang-ilmu-agent` 8/8 |

Temuan baru yang perlu keputusan pemilik:

| # | Temuan | Usulan |
|---|---|---|
| G6 | Repo publik memuat `.claude/cadangan-akun/` (memori 10 proyek, termasuk repo lain) dan `.claude/ilmu-agent/prompt/*.jsonl` (prompt pemilik). `samarkan()` hanya menyamarkan email, nomor HP, NIK | Pindah ke repo privat atau `.gitignore`, lalu bersihkan riwayat |
| G7 | Staging (`terbit.yml`, `--preview-alias staging`) memakai D1 dan R2 produksi | D1/R2 terpisah untuk staging, atau staging hanya baca |
| G8 | Sandi staf `sha256(garam + sandi)` satu putaran; aman untuk sandi acak 16 huruf, lemah untuk sandi yang diganti staf | PBKDF2 (WebCrypto) dengan migrasi saat masuk berikutnya |
| G9 | `npm run uji` di VM Cowork gagal massal karena batas berkas terbuka di folder tersambung (EMFILE), bukan karena kode | Jalankan uji penuh di Mac |

Yang menunggu pemilik atau pihak luar (tidak bisa dikerjakan agent): A1-A5, A7 (keputusan), A0.1 (unduh BIG ±1,8 GB),
B1, B3, C1-C3, C5 (token Earthdata, habis ~11 Des), D3-D9 (jawaban sesi lama), E5-E8, PB-65.3 (masuk dulu), PB-65.4 (lisensi sumber).
C7 dan C8: tab registry dan kamus `public/i18n/en.json` (9.659 entri) sudah ada; audit kebocoran bahasa terakhir 15 Okt
(`scripts/i18n/laporan.json`) perlu crawl ulang; arsip nowcast per jam dan cache kekeringan di `data.yml` belum ada.

## A. Metode karhutla (titik panas, luas, belum padam)

| # | Pekerjaan | Status / menunggu | Rujukan |
|---|---|---|---|
| A1 | Bukti luas kebakaran resmi terdahulu (sampling berlapis 2023, lalu 2019/2015) + deck bukti dan usulan | DITAHAN, pemilik lanjut ~akhir Nov 2026. Hasil 2023 belum konklusif: 1,96 jt ha (0,51-3,40) vs resmi 1,16 jt | `data/riset/luas_resmi/LANJUT.md` |
| A2 | Lokasi tertutup awan/asap jangan dianggap padam; Himawari 10 menit sebagai bukti api masih menyala | Tidak dipasang: belum bisa diukur tanpa data padam lapangan; Himawari tanpa arsip | peta_karhutla.py `bertahan()` |
| A3 | Kalibrasi jendela belum padam 12-36 jam, padam 48 jam (gambut kandidat 72 jam) | Data lapangan cuma ~7 kejadian. Minta: laphar BNPB Agu-Okt mentah (koordinat, tgl mulai/padam), log 100-200 insiden Manggala Agni/Daops (>= 30 gambut), definisi "sisa belum padam" BPBD | laporan validasi-model 25 Okt |
| A4 | Banding langsung dengan SIPANTAU Kemenhut per provinsi per hari | Menunggu balasan surat permohonan data GIS (23 Okt) | |
| A5 | Faktor luas per jenis lahan atau pulau | Butuh luas resmi per provinsi per tahun; dNBR belum menunjukkan beda gambut/mineral | `public/data/ujiluas_kab.json` |
| A6 | ~~Cek layar setelah `data.yml`~~ SELESAI 5 Nov 2026: live `peta_karhutla.json` vs `hotspot.json` 3-4 Nov selisih 0,0-0,1%; keduanya lokasi unik | | |
| A7 | Lokasi hanya-MODIS yang bersebelahan dengan sel VIIRS (4,7% lokasi 23 Okt) kemungkinan api yang sama dihitung dua kali | Perlu keputusan: gabung 3x3 untuk MODIS atau biarkan | validasi-model 25 Okt |
| A8 | Selisih hot `hotspot.json` vs `peta_karhutla.json` +0,3-0,6% per hari | Dugaan NRT vs arsip SP dan jam tarik, belum dibuktikan | |
| A9 | ~~Komentar basi "setara SiPongi/BNPB"~~ SELESAI 5 Nov 2026 | | |

## A0. Batas wilayah BIG harus tally dengan Kemendagri (pemilik 31 Okt 2026)

Paparan Papua Selatan menulis "dari 80 kecamatan" padahal Kemendagri 82: Tomor Birip dan Sor Ep (Asmat) belum berbatas
di BIG, wilayahnya ikut distrik induk. Nasional: BIG 7.182 kecamatan, Kemendagri 7.268, 25 kab/kota tidak tally.

| # | Pekerjaan | Status / menunggu | Rujukan |
|---|---|---|---|
| A0.1 | Perbarui data batas BIG (`batas.py ambil`, `cocok`, `bangun`) ke edisi terbaru, lalu `batas.py selisih` | Terbuka. Gerbang `batas.py uji` (data.yml) menolak selisih baru atau yang membesar | `scripts/geo/batas.py`, `scripts/geo/selisih_kemendagri.json` |
| A0.2 | ~~Kab/kota bernilai BIG 0~~ SELESAI 5 Nov 2026: beda ejaan saja (Muko Muko, Toli Toli, Pare Pare, dll.), `hitung_selisih` kini lewat `norm()` + alias; utang turun 25 -> 18 kab/kota | | |
| A0.3 | Distrik baru yang belum ada di BIG (mis. Tomor Birip, Sor Ep): bila BIG belum terbit, deck wajib mencatat jumlah Kemendagri dan kecamatan yang belum berbatas | Aturan deck | |

## B. Git dan kebersihan repo

| # | Pekerjaan | Status |
|---|---|---|
| B1 | Commit belum di-push | `c1451791` (deck Penanganan Karhutla, sesi lain), `7db7591c` (riset luas resmi) |
| B2 | ~~Salinan nyasar sinkronisasi~~ SELESAI (dicek 1 Des 2026: `migrations/0053_kontak 2.sql` sudah tidak ada) | |
| B3 | Berkas kajian BNPB mitigasi belum di-commit | `data/kajian-bnpb/naskah/mitigasi/*`, `keluaran/qa/*`, `rehab/` (milik sesi kajian) |

## D. Sesi yang mungkin mati di tengah (koneksi putus) atau berhenti di pertanyaan yang belum dijawab

Dari pencarian transkrip sesi 25 Okt 2026. "Putus" = transkrip memuat galat API ENOTFOUND/ECONNREFUSED/koneksi
hilang; belum dicek apakah pekerjaannya sempat dilanjutkan sesi lain.

| # | Sesi | Keadaan |
|---|---|---|
| D1 | Sistem bisnis karbon dengan satelit (23 Okt) | Putus. Kerja otonom MRV karbon 15 jam; rancangan di `docs/karbon/RANCANGAN.md`. Hasil belum pernah ditinjau pemilik. 1 Des 2026: `docs/karbon/` tidak ada di repo ini; rancangan hilang atau di repo lain |
| D2 | BNPB regulations knowledge system (22-23 Okt) | Putus. Pustaka Hukum `/bnpb/hukum`; cek migrasi D1 remote 0052. Dicek 1 Des 2026: `src/hukum.js` dan `migrations/0052_hukum.sql` ada; tinggal C3 |
| D3 | Buat ID dalops (22 Okt) | Koneksi hilang di tengah jawaban; akun pemirsa dalops sudah dibuat menurut catatan |
| D4 | Dashboard Karhutla dengan export otomatis (20 Okt) | Putus; terakhir bertanya "jalankan migrasi dan git push sekarang?" |
| D5 | Laporan konsesi Kalimantan Selatan dan Tengah (19 Okt) | Putus (ECONNREFUSED); PDF konsesi semua PT Kalsel/Kalteng belum pernah ditinjau pemilik |
| D6 | Laporan konsesi lahan Karhutla 2026 (18 Okt) | Berhenti di pertanyaan "Mau saya jalankan yang mana?" |
| D7 | Pengaruh data karhutla (21 Okt) | Usulan belum dijawab: uji `vapour_pressure_deficit` sebagai fitur model sebaran |
| D8 | API untuk koneksi data eksternal (23 Okt) | Putus; pertanyaan "poin 3 dibereskan sekalian?" belum dijawab |
| D9 | Banjir, rob & longsor (18 Okt) | Putus; usulan "catat temuan untuk ketiganya" belum dijawab |
| D10 | TERAS GIZ INMOTION komunikasi (12 Okt, ethtj) | Versi Indonesia untuk 13-15 Nov: "commit dan push ke main?" belum dijawab. Tenggat ETH4D 13-15 Nov 2026. 1 Des 2026: tenggat lewat; hapus bila tidak dipakai lagi |
| D11 | Kenapa ga bisa (worth-it, 21 Okt) | Putus; spec tur denah 3D belum di-push. Repo worth-it, bukan repo ini |
| D12 | Sesi pangantara / mbg-kdmp (Sep 2026) | Berhenti di usulan (cek-kelengkapan pangantara, `notification_feed()` dan `cermin-e2e` mbg-kdmp). Repo lain, bukan repo ini |

Hasil kerja yang sudah dibuat tapi belum pernah dikomentari pemilik (menurut catatan): kajian AIR final (DOCX/PDF 211 hlm +
PPTX, 24 Okt), paparan Karhutla Jambi 241026, deck metode 25 Okt, laporan PDF konsesi semua PT Kalsel/Kalteng, rancangan
bisnis karbon, catatan prospektif mingguan model risiko 7 hari.

## C. Dari catatan lama (perlu dicek ulang)

| # | Pekerjaan | Menunggu |
|---|---|---|
| C1 | Peringatan dini email `/peringatan` | Domain Resend terverifikasi (EMAIL_FROM), Turnstile sitekey+secret, secret EWS_KUNCI, migrasi D1 0008 remote |
| C2 | Secret `SUPER_ADMIN` di produksi | API v1 / kunci mitra |
| C3 | Migrasi D1 remote | 0052 hukum, 0053 kontak, 0054 kunci_api_konsesi: cek sudah jalan di D1 produksi |
| C4 | Model risiko api 7 hari | Hanya akun login (eksperimental); publik setelah lolos catatan prospektif mingguan |
| C5 | Token Earthdata | Habis sekitar 11 Des 2026, perpanjang |
| C6 | Banjir | Rute `/banjir/laporan.html` dan `/banjir/laporan-das.html` SUDAH ada di `src/peta_situs.js` (jalur .html sama dengan laporan bencana lain; dicek 1 Des 2026). Sisa: keputusan nama PT (pemilik) |
| C7 | Cuaca ekstrem | Tab registry, en.json, arsip nowcast per jam |
| C8 | Kekeringan | Cache data.yml, tab simulasi di registry, i18n |
| C9 | Kajian BNPB mitigasi dan GD pipa / SIPPA | Dikerjakan sesi lain |

## E. Fitur pilihan pemilik 5 Nov 2026 (belum dibangun)

Dasar: D1 produksi 5 Nov, hampir semua tabel isian manusia 0 baris (akun, meja, km_*, riset_*), pengunjung ~20 orang/hari, 0 dari mesin pencari. Fitur dipilih supaya orang bisa masuk dan data terisi tanpa form panjang.

| No | Fitur | Bergantung pada | Pengerja |
| -- | ----- | --------------- | -------- |
| E1 | (DIBANGUN, dicek 1 Des 2026: `src/masuk*.js`, migrasi 0133 dst., paket `data/kajian-bnpb/pintu-masuk/`) Satu akun lewat nomor WA + OTP; enam tabel akun lama (staf, pemirsa, instansi_akun, km_akun, pdt_akun, orang) dipetakan ke satu identitas + peran | gateway WA hidup | warga-api (+ guard-api, security-reviewer, migrasi-idempoten) |
| E2 | (DIBANGUN, dicek 1 Des 2026: `public/admin/aktivasi.js`) Papan aktivasi 514 kab/kota: punya akun, terakhir aktif, tombol undangan WA dari tabel kontak | E1 | warga-api + layar-peta |
| E3 | Isi awal km_kampus + pakar dari /direktori, /akademisi, kontak_pt (R2) | - | kampus |
| E4 | (tabel `km_perjanjian` sudah ada di migrasi 0080; unggah PDF dan pengingat H-60 belum dicek) Pelacak MoU/PKS di km_perjanjian: unggah PDF, tanggal berakhir, kewajiban, pengingat H-60 | E1 | kampus + warga-api |
| E5 | Undang 5 pakar teratas lewat WA per masalah; nomor diisi kampus, pakar setuju dulu (PDP) | E1, E3 | kampus + wa-bot |
| E6 | Laporan triwulan TA ke Ka BNPB (PPTX+PDF lewat ppt-konsultan): kunjungan, MoU, soal, skor, dana luar | E3, E4 | sesi induk |
| E7 | Bahan kunjungan kerja satu klik: pilih kab, briefing 2 halaman (riwayat bencana, status hari ini, kapasitas BPBD, isu terbuka, kampus mitra) | E3 untuk kampus mitra | ruang-bnpb |
| E8 | Cadangan air tanah GRACE-FO untuk kekeringan; resolusi asli ~300 km bulanan, telat 2-3 bulan: tampil per pulau/provinsi, bukan per kab | token Earthdata (habis ~11 Des) | gunungapi-kering |

## F. Fitur strategis pilihan pemilik 15 Nov 2026 (benchmark luar negeri, belum dibangun)

Dasar: riset sesi 15 Nov 2026 yang mencocokkan sistem bencana luar negeri ke isi repo. Tiap baris fitur besar: paket dokumen dulu (AGENTS 3.7), baru kode.
Yang tidak dipilih pemilik pada putaran itu: aksi antisipatif berpemicu dana, zona evakuasi hidup, hub tukar data antarlembaga, feed publik terkurasi, kewaspadaan wabah di pengungsian, perpindahan penduduk dari data seluler, daftar warga rentan, satu pintu WA masuk (ditolak tegas: "jangan").

| No | Fitur | Benchmark | Catatan repo | Paket |
| -- | ----- | --------- | ------------ | ----- |
| F1 | (paket + kode ADA, dicek 1 Des 2026: `src/lifeline.js`, `public/siklus/lifeline.js`; lampu malam tetap belum layak terbit; sisa per TIKET paketnya) (PAKET 15 Nov: data/kajian-bnpb/lifeline/) Status Lifeline per kab/kota (listrik, sinyal, air, jalan, BBM, faskes, pangan, pengungsian), tiap warna wajib bukti | FEMA Community Lifelines, DHS CLSS | Listrik dari lampu malam: `scripts/umum/lampu_malam.py` ada tapi BELUM LAYAK TERBIT (uji balik Palu 2018 dan Bali 2025 gagal); butuh VNP46A2 asli + EARTHDATA_TOKEN (habis ~11 Des 2026) | belum |
| F2 | (paket + kode ADA, dicek 1 Des 2026: `scripts/siklus/kerusakan.py`; sisa per TIKET paketnya) Peta kerusakan bangunan dari satelit sesudah kejadian, masuk Jitupasna `/siklus` | Copernicus EMS, xBD-S12, Microsoft AI for Good | Sentinel 10 m kuat untuk banjir/kebakaran, lemah untuk gempa; pakai ulang radar genangan `scripts/banjir/citra_banjir.py` | belum |
| F3 | (paket + kode ADA, dicek 1 Des 2026: `src/tiga_w.js`, `public/siklus/tiga_w.js`; sisa per TIKET paketnya) Siapa mengerjakan apa di mana (3W) per kejadian dan kab, per klaster PB nasional | OCHA 3W/4W | Meja `klaster` hanya dokumen, bukan kehadiran lapangan | belum |
| F4 | (paket + kode ADA, dicek 1 Des 2026: `/bantu` di `src/tiga_w.js`; sisa per TIKET paketnya) Pintu bantuan internasional dan dunia usaha: tawaran dicocokkan ke kebutuhan dan 3W | AHA Centre, Palu 2018 | Pelengkap F3, bisa satu paket | belum |
| F5 | (paket + kode ADA, dicek 1 Des 2026: paket `pembiayaan-risiko/`, migrasi 0148; sisa per TIKET paketnya) Pembiayaan risiko: perkiraan kerugian (PAGER, paparan) lawan sisa DSP dan PFB, pemantau ambang parametrik | PFB Kemenkeu, asuransi BMN 2026 | `scripts/gempa/pager.py` ada | belum |
| F6 | (paket + kode ADA, dicek 1 Des 2026: `src/kaji_ulang.js`, migrasi 0147; sisa per TIKET paketnya) Kaji ulang pasca-kejadian: draf otomatis dari linimasa, rekomendasi dilacak sampai tertutup | after-action review | Pakai ulang mesin `src/dalops_tindak.js` | belum |
| F7 | (paket + kode ADA, dicek 1 Des 2026: `scripts/banjir/subsiden.py`; sisa per TIKET paketnya) Penurunan tanah dari radar satelit masuk proyeksi rob 10-20 tahun | Copernicus EGMS | Model rob mengecualikan penurunan tanah (`public/banjir/lapis_air.js:122`); olah InSAR di luar GitHub Actions | belum |
| F8 | (paket + kode ADA, dicek 1 Des 2026: `scripts/pemetaan/`, migrasi 0149; sisa per TIKET paketnya) Pemetaan bangunan oleh relawan (HOT Tasking Manager), pemeta dari kampus mitra `/kemitraan` | HOT OSM | Bahan bakar F2 dan paparan per bangunan | belum |
| F9 | (DIBANGUN 15 Nov, KP-01..KP-24; tinggal KP-25 pemilik) Keterpaduan: satu nomor kejadian (KJ- dari `sk_kejadian` + GLIDE) di semua modul | IRWIN, GLIDE | Hanya `/siklus` dan `src/hak.js` yang menyentuh `sk_kejadian` | `data/kajian-bnpb/keterpaduan/` |
| F10 | (paket + kode ADA, dicek 1 Des 2026: `public/inti/antre.js`; sisa per TIKET paketnya) Keterpaduan: satu antrean luring bersama di `public/inti/` | - | Enam antrean IndexedDB terpisah | sama dengan F9 |
| F11 | (paket + kode ADA, dicek 1 Des 2026: `public/inti/spek.js`; sisa per TIKET paketnya) Keterpaduan: formulir lapangan dari satu definisi (WA, web, luring, ekspor) | ODK/KoboToolbox XLSForm | Berkas spek terpisah per modul | sama dengan F9 |
| F12 | (paket + kode ADA, dicek 1 Des 2026: migrasi 0134, 0135; sisa per TIKET paketnya) Keterpaduan: kaji titik pengungsian per putaran dengan kode tetap per titik | IOM DTM | Meja pengungsi mencatat rekap | sama dengan F9 |
| F13 | (paket + kode ADA, dicek 1 Des 2026: `scripts/agents/cocok_orang.mjs`, migrasi 0138, 0139; sisa per TIKET paketnya) Keterpaduan: satu orang satu catatan (tujuh tabel identitas dipetakan ke `orang`) | - | Bukan soal login, soal jejak per orang | sama dengan F9 |

## P. Paritas Bencana: beban baca D1 (PB-32, 15 Nov 2026)

Diukur dengan `npx wrangler d1 insights poskowarga --timePeriod 1d --sort-by reads --limit 500` di produksi.

| Ukuran | Nilai |
| ------ | ----- |
| Baca D1 sehari, semua kueri (270 kueri) | 3.143.797 baris, 63% kuota Free 5 juta |
| Lima terbesar | `hujan_pos` 580.416, `sihka_dasar` 421.721, `hujan_baca` 304.527, `cuaca_sumber` 273.526, hapus `alarm_himawari` 174.836 |
| Kueri `pb_*` dan `peringatan_x` | 2 kueri, 14 baris (belum ada pemakai) |
| Perkiraan per muat dingin `/api/pb/ringkas` atau papan SK | sampai sekitar 1.500 baris; cache isolate 5 menit, hangat 0 baris |

Belum terukur dengan pemakai nyata, karena migrasi 0131 (`pb_dokumen`, `pb_tindakan`) dan 0137 (`peringatan_x`) belum diterapkan pemilik dan semua `kemampuan` masih mati. Aturan DESAIN-TEKNIS 9 tetap: cache naik ke 15 menit bila dashboard dan renlap melewati 1 juta baris sehari. Sisa ruang sekarang sekitar 1,86 juta baris sehari; ukur ulang sesudah bencana pertama dinyalakan (PB-33) dan sebelum PB-48.

## P2. Paritas Bencana: ukur lebar 375 px halaman publik (PB-65, 25 Nov 2026)

Cara ukur: Chromium (Playwright 1.49) dengan layar 375 x 812 px mode ponsel, tunggu 3,5 detik sesudah halaman termuat,
lalu bandingkan lebar gulir halaman (`scrollWidth` dari `html` dan `body`) dengan lebar layar. Halaman gagal bila lebar
gulirnya lebih dari 375 px. Daftar halaman diambil dari semua rute berpintu publik di `public/inti/peta_situs_publik.json`
(42 rute) ditambah `/tentang` dengan semua lipatan dibuka dan `/tentang.html?tertanam=1`.

Server: berkas `public/` disajikan langsung oleh server statis lokal (data dari `public/data` di folder kerja, `/api/*`
menjawab 404), karena server tinjau `http://localhost:8800` mengalihkan hampir semua halaman ke `/admin/masuk` saat
diukur tanpa sesi. `/alun-alun` dan `/daftar-kontak` tidak punya berkas statis dan diukur lewat localhost:8800.

| Rute | Lebar gulir (px) | Hasil |
|---|---|---|
| `/semua`, `/`, `/desa-waspada` | 375 | lolos |
| `/banjir`, `/banjir/replay`, `/banjir/laporan.html`, `/banjir/laporan-das.html` | 375 | lolos |
| `/cuaca`, `/cuaca/simulasi`, `/cuaca/laporan.html`, `/pesisir` | 375 | lolos |
| `/gempa`, `/gempa/laporan.html`, `/gunungapi`, `/gunungapi/simulasi.html`, `/gunungapi/laporan.html` | 375 | lolos |
| `/kekeringan`, `/kekeringan/simulasi`, `/kekeringan/laporan.html`, `/udara`, `/udara/laporan.html` | 375 | lolos |
| `/prediksi`, `/prediksi/ringkas`, `/peringatan`, `/monitor` | 375 | lolos |
| `/lapor`, `/lapor/hari-ini`, `/kabar`, `/masuk`, `/alun-alun`, `/daftar-kontak` | 375 | lolos |
| `/tentang` (lipatan tertutup dan semua dibuka), `/tentang.html?tertanam=1` | 375 | lolos |
| `/docs`, `/privasi`, `/syarat`, `/verifikasi`, `/laporan`, `/paparan` | 375 | lolos |
| `/lapor/poster.html` | 472, sesudah PB-65.1: 375 | lolos sesudah perbaikan |
| `/api` (juga dengan semua lipatan dibuka) | 798, sesudah PB-65.2: 375 | lolos sesudah perbaikan; tabel lebar tetap bergulir di dalam `.tabel` |
| `/laporan-konsesi`, `/statistik` | belum terukur | halaman dibangun Worker (`src/worker.js`), tanpa berkas statis; di localhost:8800 dialihkan ke `/admin/masuk` |

`/peringatan`, `/monitor`, dan `/syarat` memakai `overflow-x: hidden` di `body`; pada ketiganya tidak ada unsur yang
melewati tepi kanan layar, jadi tidak ada isi yang terpotong.

| # | Pekerjaan | Status / menunggu | Rujukan |
|---|---|---|---|
| PB-65.1 | ~~`/lapor/poster.html` melebar ke 472 px~~ SELESAI 25 Nov 2026, ukur ulang 375 px. Asal: kotak pilih kab/kota (`select`) di formulir `#pilih.ps-pilih` selebar 417 px mengikuti teks pilihan terpanjang, lalu menarik formulir dan `#pratinjau` ikut melebar. Dugaan: lajur grid `.ps-isi` tanpa `minmax(0,1fr)` dan `select` tanpa `max-width:100%`. Perbaikan: `.ps-isi` memakai `minmax(0,1fr)` di layar sempit dan lebar, `select` `width:100%; max-width:100%; min-width:0` | Selesai |  `public/lapor/poster.css` (baris 10-14), `public/lapor/poster.html` |
| PB-65.2 | ~~`/api` melebar ke 798 px~~ SELESAI 25 Nov 2026, ukur ulang 375 px. Asal: lajur `.badan` di bawah 900 px memakai `grid-template-columns:1fr`, sehingga blok kode `pre` (white-space pre) menarik `main` dan semua seksi selebar 752 px. Perbaikan: `.badan` memakai `minmax(0,1fr)` (lebar dan di bawah 900 px); `pre` sudah `overflow-x:auto` | Selesai | `public/api.html` (baris 35, 58, 65) |
| PB-65.3 | Ukur ulang `/laporan-konsesi` dan `/statistik` di localhost:8800 dengan sesi masuk | Terbuka, butuh pemilik masuk dulu | `src/worker.js` |
| PB-65.4 | Kolom lisensi di bagian Kredit data `/tentang` menunggu lisensi tiap sumber tercatat di `docs/multi-bencana/DATA-PUBLIK.md` (bagian C belum punya kolom atau catatan lisensi untuk 116 baris). Sesudah tercatat, tabel `#kredit-data` dibangun ulang dengan kolom Lisensi | Terbuka, pemilik daftar sumber | `public/tentang.html` `#kredit-data` |
