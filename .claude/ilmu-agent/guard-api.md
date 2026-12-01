# Ilmu guard-api

> Kelas: pemeriksa · Model: haiku · Definisi: `.claude/agents/guard-api.md`
> Dibaca SEBELUM kerja (`node scripts/agents/ilmu.mjs baca guard-api`). Kasus baru
> ditambah SESUDAH kerja lewat `node scripts/agents/ilmu.mjs kasus guard-api "..."`.

## Peta berkas & tabel

Read-only. Periksa gerbang tiap rute di:
- `src/worker.js`: `fetch` (443), `rute()` (384) untuk tabel `RUTE` (364), cabang `/api/warga*` (451-476), `admin()` (292), `adminOK` (284), `cekLaju` (93), `turnstileOK` (121), `bacaBody` (112).
- `src/foto.js`: `RUTE_FOTO` (320), `laju` (25), `adminDaftar` (212), `adminAksi` (224), `dummy` (259).
- `src/statistik.js`: `jejak` (109), `statistik` (159), `masuk` (224), `kirimPesan` (246), `daftarPesan` (281), `ubahPesan` (297).
- `src/publik.js`: `publik` (159).

**Gerbang yang ADA hari ini (urutan eksekusi nyata):**
1. CSRF: tiap `POST` di tabel `RUTE` menolak `Origin` beda host (403), menerima `"null"` (`rute()` 388-391). `POST` tanpa `IP_SALT` -> 503 (kecuali `/api/jejak`).
2. Admin: `adminOK` menerima header `x-admin-token`, `Authorization: Bearer`, atau cookie `sesi_admin` (HMAC, 12 jam, `HttpOnly; Secure; SameSite=Strict`). Perbandingan lewat hash SHA-256, bukan string mentah.
3. Batas laju per hash IP (/64 untuk IPv6) di tabel `jejak` (`BATAS` worker.js:16), `laju` (`masuk`,`pesan`), `foto_laju` (`BATAS_FOTO` foto.js:16).
4. Turnstile aktif hanya bila `TURNSTILE_SECRET` DAN `TURNSTILE_SITEKEY` diset.
5. Ukuran body: 4096 B (`bacaBody`), 8192 B (`kirimPesan`), 4096 B (`jejak`), multipart unggah <= 30 MB + 360 KB.

**Matriks rute -> gerbang:**

| Rute | Admin | Laju | Validasi | Catatan |
| --- | --- | --- | --- | --- |
| `GET /api/warga`, `/konfig`, `/:id` | - | cache tepi | filter `disembunyikan`; kolom tanpa ip_hash/kontak | rincian 404 bila disembunyikan |
| `POST /api/warga` | - | 10/jam, 30/hari + global 600/jam | katalog jenis, bbox, `bersihTeks`, `bersihDetail`, WA | + Turnstile |
| `POST /:id/konfirmasi`, `/lapor` | - | 60/jam, 20/jam | nilai whitelist; id 16 hex | satu suara per IP (PK) |
| `POST /:id/kontak` | - | 5/jam, 15/hari | id hex | laju DIHITUNG sebelum cek keberadaan |
| `POST /:id/selesai` | token pelapor | 30/jam | hash token | 403 bila salah |
| `GET /api/warga/admin`, `POST /:id/admin` | `adminOK` pertama | - | aksi whitelist, `konfirmasi` utk hapus_pengirim | audit dalam batch |
| `GET /api/titik`, `/api/status`, `/api/publik`, `/api/foto`, `/api/foto/konfig`, `/api/foto/:id` | - | cache tepi | - | `?dummy=1` dan foto belum tayang butuh admin |
| `GET /api/foto/media/:id`, `/thumb/:id` | admin bila belum tayang | - | - | 404 bukan 403 |
| `POST /api/foto` | - | 5/jam, 20/hari | magic bytes, ukuran, GPS, EXIF, email | + Turnstile |
| `POST /api/foto/suka/:id`, `/komentar/:id`, `/aduan/:id` | - | 120/jam, 10/jam+50/hari, 20/jam | teks `bersihTeks`, alasan whitelist | komentar + Turnstile; suka/aduan tanpa Turnstile |
| `GET /api/foto/admin`, `POST /api/foto/admin/:id`, `POST /api/foto/dummy` | `adminOK` pertama | - | aksi whitelist | audit_foto |
| `POST /api/jejak` | - | memori 6/mnt per `v` (per isolat) | skema ketat, UA bukan bot, <= 50 peristiwa | tanpa Turnstile, tanpa IP_SALT |
| `GET /api/statistik`, `GET /api/pesan`, `POST /api/pesan/:id` | `adminOK` pertama (401) | - | status/kategori whitelist | |
| `POST /api/pesan` | - | 5/jam, 20/hari | email regex, honeypot `situs`, panjang | + Turnstile |
| `GET/POST /admin/masuk` | - | 8/15 mnt, 40/hari | body <= 2048 | POST salah 401, terlalu sering 429 |
| `GET /admin/{statistik,pesan,foto}` | `halamanAdmin` -> 303 ke masuk | - | - | CSP ketat + `x-frame-options: DENY` |
| `POST /admin/keluar` | - | - | - | hapus cookie |

## Aturan & invarian

- Route admin: `adminOK` (atau `Pub/St.halamanAdmin`) HARUS dipanggil sebelum `bacaBody`/D1. Pola benar: `foto.js:225`, `worker.js:293`, `statistik.js:160`.
- Route publik penulis: validasi + batas laju + (Turnstile bila form terbuka) sebelum INSERT. `cekLaju` mencatat percobaan DAN menolak; jangan dipanggil dua kali.
- Kunci tabel `RUTE` itu `METODE /jalur`; metode lain pada jalur yang sama tidak ada kuncinya, jadi `rute()` mengembalikan `null` dan jatuh ke `layaniHTML`/`ASSETS`/cabang `/api/warga` (404 "rute tidak ada"), BUKAN 405. Aturan roster "405 untuk metode tak dikenal" belum terpenuhi.
- Respons publik tak boleh memuat: `ip_hash`, `token_hash`, `email`, `wa`/kontak, `dummy`. Admin boleh melihat `ip_hash` laporan (`worker.js` admin GET) dan `pengirim` = 8 hex awal hash foto; admin foto membuang `ip_hash` dari baris (`adminDaftar`).
- Kegagalan = `gagal(status, pesan)` dengan JSON `{galat}`; 500 hanya dari `catch` terakhir, jangan membocorkan `e.message`.
- Rute baru: tambah ke `cakupan.json` (gerbang `gerbang.test.mjs` membaca tabel `RUTE`, `p[0] ===`, `p[1] ===`, `url.pathname ===`).

## Ranjau yang pernah meledak

Rute/pola yang KURANG gerbang saat ini (jadikan temuan bila disentuh):
- **`POST /api/jejak` tanpa batas bermakna.** Laju 6/menit dikunci pada `o.v` yang dikirim klien (`statistik.js:99-107`), disimpan di `Map` per isolat; penyerang tinggal mengganti `v` tiap kiriman. Pelindung nyata hanya sampling D1 (`pSampel`) dan cek UA `BOT`. Tidak ada Turnstile, tidak ada hash IP. Ceiling yang sudah disadari (`ponytail:` di berkas).
- **Token admin lewat header tidak dibatasi laju.** `adminOK` (worker.js:284) dipanggil oleh semua rute admin/GET statistik/pesan/foto tanpa `cekLaju`; hanya `/admin/masuk` yang dibatasi (`masuk`). Brute-force `x-admin-token` ke `/api/pesan` dll tak terhitung. Aman bila token acak panjang (`openssl rand -hex 24`), tapi tak ada gerbangnya.
- **Cabang lama `/api/warga` di `fetch` (454-457):** `new URL(origin)` tanpa pengecualian `"null"`, memberi 500. Gerbang CSRF ganda (cabang lama dan `rute()`) rawan menyimpang.
- **`POST /api/foto/suka|aduan` tanpa Turnstile** (hanya laju per IP); `komentar` ber-Turnstile. Aduan palsu terkoordinasi dari 3 hash IP mengembalikan foto ke antrean / menyembunyikan komentar.
- **`POST /:id/kontak` menghitung laju sebelum cek keberadaan,** jadi pemindai id acak menghabiskan jatah 5/jam per IP; 404 tak membocorkan eksistensi. Perilaku dimaksudkan; jangan "perbaiki" menjadi cek dulu.
- **`GET /api/warga/:id` dan `/api/foto/:id` tanpa laju** (hanya baca); `/api/foto/:id` memakai `ipHash` hanya bila `IP_SALT` ada.
- **Tak ada 405** (lihat Aturan). Metode tak terduga pada `/api/foto/...` jatuh ke `ASSETS` (404 statis).
- Riwayat perbaikan gerbang: `dd0f47c` (laju IPv6 per /64), `bb48a42` (audit moderasi, konfirmasi hapus_pengirim, `/api/status`).

## Gerbang yang menghakimi

- `tests/warga/api.test.mjs`: "admin: tanpa token ditolak", "konfirmasi: satu suara per IP", "3 aduan dari 3 IP", "kontak hanya lewat endpoint terpisah", "hapus_pengirim wajib konfirmasi", "origin lain ditolak", "tanpa IP_SALT 503".
- `tests/warga/statistik.test.mjs`: "masuk: percobaan dibatasi", "masuk: token salah ditolak", "pesan: admin wajib masuk", "jejak: masukan salah DITOLAK".
- `tests/warga/foto.test.mjs`: "foto: admin wajib masuk", "foto: batas laju 5 unggahan", "foto: tolak butuh alasan".
- `tests/warga/tepi.test.mjs`: Turnstile diset -> tanpa token DITOLAK.
- `tests/warga/gerbang.test.mjs`: rute baru tanpa uji ditolak. `npm run uji:warga` menjalankan semuanya.
- Perintah cepat: `grep -n "adminOK" src/*.js` (tiap rute admin) dan `grep -n "cekLaju\|laju(" src/*.js` (tiap rute tulis).

## Kasus

- 2026-10-15 · Ilmu awal diisi dari kode (matriks rute -> gerbang dari src/worker.js, foto.js, statistik.js, publik.js). Rute tanpa gerbang penuh: /api/jejak (laju mudah diakali), token admin via header tanpa laju, suka/aduan foto tanpa Turnstile, metode tak dikenal tidak 405.
- 2026-10-18 · Rute /ubin/*.pmtiles (publik, R2 MEDIA) tanpa laju: tiap GET tak ter-cache = HEAD+GET Class B. Gerbang laju D1 (cekLaju) JANGAN dipakai untuk tile (tulis D1 per request). Pakai WAF rate limit di dasbor atau cache.default untuk meta/200. Verifikasi cf-cache-status setelah deploy.
- 2026-10-19 · 2026-10-19 · Ilmu lama basi: rute jalur-ada-metode-lain sudah dijawab 405 oleh rute() (allow header), bukan jatuh ke aset statis. Gerbang centurisk97.id kini default tertutup untuk semua rute GET halaman (kecuali /api, /admin, /ews, /ubin dan PUBLIK_TANPA_SESI=/lapangan). Tebakan token admin lewat header dihitung per IP di laju_posko (300/jam, hanya bila cf-connecting-ip ada).
- 2026-10-19 · Rute GET yang membangun kunci cache dari url.search mentah bisa dibengkakkan (?dari=X&dari=X...). Bangun kunci dari nilai tervalidasi seperti gempa.js:273.
- 2026-10-19 · Peta lookup literal {a:1}[input] menembus Object.prototype (toString, constructor, __proto__) dan lolos cek undefined; pakai Object.hasOwn sebelum indeks.
- 2026-10-20 · Arsip publik yang menyalin masukan endpoint warga (R2, sekali tulis) mengabadikan laporan yang kemudian disembunyikan: takedown tidak merambat. Cek tiap snapshot publik terhadap moderasi sebelum disimpan atau arsipkan hanya agregat.
- 2026-10-21 · Modul baru yang butuh tabel migrasi: rute() menjadikan 'no such table' jadi 500 generik. Gerbang migrasi (503 'fitur belum diaktifkan') harus dibungkus sekali di tabel modul, dan ada uji yang menjalankan kondisi tabel belum ada.
- 2026-10-22 · Halaman admin dan API-nya harus memakai daftar peran yang sama: halamanAdmin dengan bolehStaf=null menolak staf (303) sementara API mengizinkan semua peran. Uji 'staf 200' lulus karena helper api() mengikuti redirect; untuk gerbang halaman pakai redirect manual dan periksa status 303 serta location.
- 2026-10-22 · Darurat regu dan kabar ke akun instansi: tautan harus menuju halaman yang bisa dibuka penerimanya (instansi: /instansi, staf: /admin/pantau), bukan satu tautan untuk semua penerima; dan panggilan dari penugasan dummy jangan mengirim kabar nyata. Cara tahu: halamanAdmin mengalihkan sesi instansi ke /admin/masuk; kabarDarurat tidak memeriksa p.dummy.
- 2026-10-23 · Gerbang cakupan tests/warga/gerbang.test.mjs temukan() (baris 13-38) memindai daftar berkas tetap; modul RUTE_ baru di luar daftar (src/risiko7.js) tak terdeteksi, jadi rute baru di sana lolos tanpa tercatat di cakupan.json. Cara tahu: grep readFileSync di gerbang dibandingkan dengan export RUTE_ di src; tambah tiap RUTE_ baru ke daftar.
- 2026-10-23 · Rute anonim yang membaca cookie sesi_pemirsa (pemirsa.js:20-27) melakukan satu SELECT D1 per permintaan walau sesinya tak sah; token_sha PRIMARY KEY membuat tiap baca murah, tapi tak ada laju. Sesi admin HMAC (statistik.js:219) tidak menyentuh D1, jadi biaya ini baru. Cara tahu: grep pemirsaSesi di src. Pola yang benar: WAF rate limit, bukan cekLaju (itu menulis D1).
- 2026-10-27 · Validasi alasan opsional: 'alasan !== null' meloloskan JSON null (wajib diabaikan) dan Object.hasOwn(obj, array) lolos karena array dikoersi ke string, lalu D1 menolak tipe objek -> 500. Enum wajib: typeof x === 'string' && Object.hasOwn(...), dan null harus 400 bila wajib. Cara tahu: probe Miniflare token bukan_api alasan null -> 201 tanpa alasan; alasan array -> 500 tanpa tulisan parsial.
- 2026-10-27 · Berkas yang ditinjau bisa berubah di tengah review oleh sesi lain (src/penugasan.js bacaBody 2048 -> 8192 saat review). Vonis dikunci ke blob; sebut nilai yang dibaca dan kapan, dan cek ulang baris kunci sebelum lapor.
- 2026-10-27 · 2026-10-27 · Rute yang mencatat efek (UPDATE tiba_pada) sesudah r.ok mewarisi cakupan laporan: api_ada dari 11 km tidak dicek jarak (instansi.js:581), jadi 201 jauh:true ikut menset tiba. Cara tahu: probe Miniflare, POST /api/lacak/lapor menyala dengan foto 11,1 km lalu tiba_pada terisi; uji baris 141 hanya cek 201.
- 2026-10-27 · Total kumulatif dihitung dari baris terakhir di luar batch D1 lalu ditulis: kiriman paralel membaca basis sama dan kenaikan hilang (8 kabar +1 di atas 10: total 12, rincian 18). Cara tahu: Promise.all 8 kiriman lalu bandingkan max(padam_ha) dengan sum(padam_baru_ha). Perbaikan: syarat CAS di batch, bukan baca-lalu-tulis.
- 2026-10-27 · Pembulatan 0,01 per langkah pada total kumulatif menumpuk: 19 x 0,004 jadi 0 (rincian 0,076); 19 x 0,006 jadi 0,19 (rincian 0,114). Cara tahu: 19 kiriman berurut lalu bandingkan total dengan jumlah rincian. Perbaikan: batasi input 2 desimal dan jumlahkan dalam perseratus bulat.
- 2026-10-27 · CHECK SQLite length() menghitung kode-point, JS .length menghitung UTF-16: desa satu emoji lolos isian lalu gagal CHECK 0063 (500, batch batal). Cara tahu: kirim desa satu emoji ke konfirmasi. Sudah diperbaiki di src/instansi.js:421 selama review (kini 400, terverifikasi).
- 2026-10-27 · 2026-10-27 · Modul RUTE_ baru yang lahir di luar daftar bn gerbang.test.mjs (uji_banjir) tak terdeteksi temukan(); daftar itu harus ikut setiap modul baru. Cara tahu: grep daftar bn di baris 22 terhadap export RUTE_ di src.
- 2026-10-27 · 2026-10-27 · SQL jejak yang memakai CASE ke tabel migrasi baru (sippa_keputusan, 0067) gagal di prepare walau cabang lain tak tersentuh: SQLite menolak seluruh pernyataan 'no such table', jadi GET /api/sippa/jejak 503 untuk semua baris. Cara tahu: python3 sqlite3 prepare pada subquery ke tabel yang belum ada. Pola aman: tabel migrasi baru dibaca lewat pernyataan terpisah atau cabangnya dihapus sampai migrasi diterapkan.
- 2026-10-27 · Batas byte sumber luar harus diukur terhadap anggaran CPU 10 ms: JSON.parse ~9 ms per MB (node); 2 MB = ~18 ms, di atas anggaran. Ambang 2e6 terlalu longgar untuk JSON ~24-34 KB; cek dengan skrip uji probe di scratchpad sesi.
- 2026-10-27 · 2026-10-27 · Medan baru putaran titik_terbaru (terakhir_sensor) dibaca lewat json_extract di periksaStatus: putaran lama tanpa medan memberi NULL, bukan galat, jadi cek p.ts == null sebelum jedaSensor (worker.js:512) menjaga /api/status tak 500. Cara tahu: uji 'putaran lama' di tests/warga/jeda_sensor.test.mjs (9/9 hijau) dan uraiCSV menjamin t terhingga (titik.js:52) sebelum toISOString.
- 2026-10-28 · 2026-10-28 · Rute baca SIPPA baru (lapangan GET/CSV, Meja Pantau sippa_sos) memuat lat/lon penuh untuk peran baca (pimpinan) padahal log, kit, gerak memakai kasar() 0,01 (sippa.js:484-508). Gerbang: setiap rute baca yang memuat koordinat wajib lewat kasar() atau bulat(). Cara tahu: grep 'lat' di data row lalu cek pemanggilan kasar; uji fase2 tidak memeriksa pembulatan.
- 2026-10-28 · 2026-10-28 · Rute yang memicu workflow_dispatch (sippa.js picuRenlap) menunjuk renlap.yml yang TIDAK ada di .github/workflows: GitHub menjawab 404 dan baris renlap berhenti di 'antre' dengan galat. Cara tahu: ls .github/workflows dan bandingkan nama berkas di URL dispatches. Uji tidak menangkap karena fetch dipalsukan di mf2.
- 2026-10-28 · Identitas admin (pelabel, mod) = 12 hex pertama sha256(token), dikembalikan adminOK dan sesiOK (worker.js:431/433). Jangan tulis ke berkas ekspor/respons yang keluar dari sistem: 48 bit prefiks tak bergaram bisa jadi tebakan kamus bila sandi AKUN_SITUS manusiawi. Cara tahu: grep 'return ok ? a.slice(0, 12)'.
- 2026-10-28 · Rute GET publik di balik cacheTepi (per colo, 6 jam): kuota baca D1 bergantung jumlah colo x 4 per hari x baris jendela, bukan jumlah permintaan; miss serentak tidak dikoalesensi. Cara tahu: EXPLAIN QUERY PLAN untuk indeks, hitung baris jendela dari data nyata, lalu kalikan jumlah colo. Pola aman: agregat satu baris ditulis cron.
- 2026-10-30 · Body POST rute staf baru (akademisi/ringkasan) dibaca lewat req.json() tanpa batas; pakai bacaBody (worker.js:186, 4096 B) seperti rute lain. Cara tahu: grep 'req.json()' src/akademisi.js.
- 2026-10-30 · Kontrak klien-server gambar: layar kirim /api/akademisi/gambar/sampul/<x> tapi route hanya menerima satu segmen dan KUNCI_GAMBAR hanya hex; cek kontrak URL klien vs regex server, bukan hanya gerbang.
- 2026-10-30 · Pengisi dummy baru yang masuk tabel RANTAI_DUMMY (src/sippa.js) wajib punya uji yang memanggil POST /dummy/isi untuk layarnya; uji hapus yang menyisipkan baris langsung tidak membuktikan pengisinya. Cara tahu: grep 'isiRenlap' tests/ kosong, sedangkan layar kunjungan/laporan sudah memakainya.
- 2026-11-01 · Penulis xlsx: sel string selalu t=inlineStr jadi formula injection tidak mungkin; yang bocor = NaN ke <v>, U+FFFE lolos esc, dan slice nama setelah esc memotong entitas. Cara tahu: buatXlsx dengan =HYPERLINK, NaN, U+FFFE, nama panjang lalu baca sheet1.xml.
- 2026-11-01 · Halaman staf baru lewat halamanBnpbPublik {pribadi:true}: pribadi hanya mengatur header (no-store, noindex), BUKAN gerbang; gerbang halaman di centurisk97.id ada di worker.js hostTerkunci/halamanTerkunci sebelum rute(). Rute baru wajib masuk tests/warga/cakupan.json, kalau tidak gerbang.test.mjs merah. Cara tahu: node --test tests/warga/gerbang.test.mjs
- 2026-11-01 · Halaman yang gerbangnya diperlonggar untuk satu peran: enumerasi GET non-API di tabelRute lalu baca tiap handler. HTML dari ASSETS aman, /f/:id lewat ogFoto hanya foto tayang dan bukan dummy, halaman bnpb pribadi hanya cangkang statis; data tetap dijaga API-nya. Cara tahu: grep GET di src lalu cek handler.
- 2026-11-01 · Klien memanggil rute 'hanya untuk peran X' untuk semua pengunjung (alarm.js:130 operatorCc): pemanggilan tanpa pemeriksaan peran menyimpang dari spek walau 401 tanpa D1. Cara tahu: grep api/cc di public/inti, cek pemeriksaan peran sebelum fetch.
- 2026-11-01 · Uji Miniflare: --test-name-pattern menggugurkan setup berkas (poisoned stub), jalankan berkas penuh. Galat ECONNRESET sporadis pada DB.batch lulus saat diulang: ulangi sebelum memvonis kode. Kegagalan berantai di _bnpb.mjs = satu sebab, bukan banyak.
- 2026-11-01 · Field operator di respons JSON menyalin oleh mentah; untuk moderator itu hash token 12 hex yang keluar ke peran staf non-admin. Pakai nama tampilan (Admin) seperti namaOleh; simpan hash hanya di DB. Cara tahu: grep operator: r.oleh di src/command_center.js.
- 2026-11-01 · Ekspor CSV rute log (src/command_center.js baris 280 dan 295) memotong 5000 baris lewat pop tanpa penanda, sedangkan JSON membawa terpotong:true. Cara tahu: grep terpotong di src/command_center.js lalu bandingkan header CSV. Ekspor yang dipotong wajib memberi tanda atau menolak.
- 2026-11-01 · Batas laju GET per pelaku: cek dulu pemanggil klien (polling atau ganti filter) sebelum memilih angka. cc log tidak di-poll (muatLog hanya saat tab dibuka atau filter berubah), jadi 120/jam aman. Pesan 429 klien harus sesuai jendela (laju 1 jam, retry-after 3600), bukan 'menit'.
- 2026-11-02 · Peran baru ikut semua gerbang turunan Object.keys(PERAN) dan SEMUA_PERAN (akademisi 15 titik, laporan, sla, pantau) tanpa ditinjau: operator_cc lolos tulis akademisi. Cara tahu: grep -n 'Object.keys(PERAN)' src/*.js lalu probe Miniflare POST dengan sesi peran baru (201 vs 401 tamu).
- 2026-11-02 · Berkas worker.js bergeser saat review (gerbang /prediksi pindah dari HOST_TERKUNCI ke hostTerkunci, +26 baris): cek ulang nomor baris sebelum lapor. Temuan lama tolakOrigin tanpa sesi_staf sudah usang: regex kini memuat sesi_staf dan sesi_kemitraan.
- 2026-11-03 · Rute RUTE_ baru di modul bernama wa_form.js luput dari gerbang.test.mjs: daftar bn memuat 'wa' (wa.js), bukan 'wa_form', dan cakupan.json tidak punya entri /api/wa/form. Cara tahu: grep -c wa_form tests/warga/gerbang.test.mjs = 0 sementara gerbang hijau 3/3.
- 2026-11-09 · tolakOrigin (worker.js rute) mengenali cookie sesi_admin|sesi_pendataan|sesi_staf|sesi_kemitraan, BUKAN sesi_instansi (instansi.js COOKIE). POST akun instansi dengan Origin kosong/null lolos CSRF rute(); pertahanannya tinggal header kustom x-pb per modul. Cara tahu: grep -n sesi_ src/worker.js (baris tolakOrigin) dibanding COOKIE di src/instansi.js:32.
- 2026-11-09 · Fallback pemirsa di shared gate (modAtauStaf) harus dibatasi ke peran yang dibawa pemirsa (pimpinan). Tanpa itu, sesi baca saja lolos pengecekan tulis dan flag boleh_tulis di respons GET salah. Cara tahu: grep pemanggil fungsi gerbang lalu periksa flag yang dikembalikan di GET.
- 2026-11-25 · Modul daun dengan dependensi terinjeksi (pasangTabelRute): muat standalone sukses tapi pemanggilan menu/gerbang throw sampai worker.js dimuat; uji yang merender nav wajib impor worker.js dulu. Cara tahu: node -e import admin_halaman lalu grupNav().
- 2026-11-25 · Rute baru yang berbagi handler dengan rute lama (POST /masuk = POST /admin/masuk via masukSandi) otomatis berbagi laju dan CSRF; yang perlu diperiksa adalah kerja SEBELUM handler bersama (fetch aset, baca body) karena itu lolos batas laju. Cara tahu: baca pembungkus di worker.js sebelum St.masuk.
- 2026-12-01 · Laporan berkala: jejak buka dibatasi laju (BATAS_BUKA 600 per jam) melanggar KEAMANAN-PRIVASI 4 yang mensyaratkan tiap buka dicatat. Cara tahu: baca laporan_berkala.js baris 94 dibanding dokumen; uji I12 memang menguji jejak tidak bertambah. Keputusan audit ada di pemilik: naikkan batas atau catat semua buka.
