# DESIGN-SYSTEM: Pantau Kabar

Dashboard `/bnpb/pantau-kabar` tidak membawa palet, token, atau komponen baru. Kerangka dasbor sama dengan `/bnpb/data-bencana` (`public/bnpb/data_bencana.css`, `dibi_tren.css`), dan kepala serta menu sama dengan `/bnpb` dan `/bnpb/dalops` (`index.html`, `dalops.html`). Isi dokumen ini ditulis dari prototipe nyata `public/bnpb/pantau_kabar.html`, `.css`, `.js`. Warna hanya dari `public/inti/tema.css`; literal warna baru di CSS ditolak `tests/agen/gerbang-token-warna.test.mjs` (AGENTS 3.9). Pemilik meminta prototipe yang mengikuti layar poles, bukan halaman polos (KEPUTUSAN K8).

## Berkas prototipe (D13)

| Berkas | Isi |
| --- | --- |
| `public/bnpb/pantau_kabar.html` | kerangka berdiri sendiri (K10): kepala `header.ad-top` dengan label `.ad-sep` "Pantau Kabar", tanpa menu Pusdalops, `main.db-halaman` berisi `section.dt-wadah.db-app.pk-app`, pemuat skrip (MapLibre, `wilayah.js`, data contoh, `pantau_kabar.js`) |
| `public/bnpb/pantau_kabar.css` | kelas tambahan berawalan `pk-` (daftar di bagian Kelas tambahan); seluruh warna lewat token dan `color-mix` |
| `public/bnpb/pantau_kabar.js` | gambar layar dari data; fungsi hitung murni dipisah supaya bisa diuji tanpa DOM |
| `public/bnpb/pantau_kabar_contoh.js` | data contoh rekaan; dimuat prototipe sebagai pengganti API |

Prototipe tidak memanggil API. Label "Pratinjau, data contoh" selalu tampil di kepala halaman. Kabupaten dan kejadian rekaan, tanpa nama orang atau akun. Prototipe ditahan dari terbit lewat `public/.assetsignore` sampai rute dan hak Worker siap (tiket KB-05). Prototipe sudah berupa berkas tetapi belum di-commit; menunggu tinjauan pemilik.

## Token yang dipakai (nama variabel nyata di `public/inti/tema.css` dan `public/admin/admin.css`)

| Kelompok | Variabel | Dipakai untuk |
| --- | --- | --- |
| Permukaan | `--paper`, `--card`, `--surface`, `--line` | latar halaman, kartu, kepala kartu, garis pemisah |
| Teks | `--ink`, `--ink2`, `--ink3` | teks utama, keterangan, teks redup |
| Merek | `--brand`, `--brand2`, `--accent`, `--head-bg`, `--on-head`, `--on-head-2`, `--head-hl`, `--brand-accent`, `--on-brand` | kepala kartu navy, tombol utama, pil terpilih |
| Status | `--ok`, `--warn`, `--bad`, `--info` dan padanan teks `--ok-tx`, `--warn-tx`, `--bad-tx`, `--info-tx` | pil dan titik status sinyal |
| Tangga | `--f0`, `--f1`, `--f2`, `--f3`, `--dp-belum` | nada bertingkat; `--dp-belum` untuk "belum ada data" |
| Kategori bencana | `--kat-banjir`, `--kat-cuaca`, `--kat-longsor`, `--kat-karhutla`, `--kat-kering`, `--kat-gelombang`, `--kat-gempa`, `--kat-erupsi`, `--kat-tsunami`, `--kat-lain` | titik jenis bencana di peta dan baris daftar |
| Bentuk | `--r`, `--r-sm`, `--r-xs`, `--r-pill`, `--shadow`, `--shadow-lg`, `--bayang`, `--ring`, `--h-ctl` | radius, bayang, tinggi kontrol |
| Ukuran huruf dan jarak | `--fs-1` sampai `--fs-8`, `--jr-1` sampai `--jr-7`, `--font`, `--display` | tipografi dan jarak (gerbang tipografi) |
| Gerak | `--dur-1`, `--dur-2`, `--ease` | transisi; hormati `prefers-reduced-motion` |
| Alias admin | `--c1` (bad), `--c4` (ok), `--c5` (info), `--soft`, `--navy`, `--navy2` | dipakai `bnpb.css` dan `dibi_tren.css` |

Tema gelap ikut otomatis lewat `:root[data-theme="dark"]` dan `prefers-color-scheme`; kunci tema bersama `pk-tema` sudah dipasang `menu_pusdalops.js`.

## Komponen yang dipakai ulang (kelas nyata)

Definisi kerangka dasbor ada di `public/bnpb/dibi_tren.css` (mulai sekitar baris 306: `.db-*`, `.dt-*`) dan `public/bnpb/data_bencana.css` (`.bd-rk-*`, ringkasan kanan). Tidak ada kerangka lain.

| Komponen | Kelas | Asal |
| --- | --- | --- |
| Kepala situs | `header.ad-top`, `a.ad-logo`, `span.ad-sep` | `public/admin/admin.css`; kerangka sama dengan `public/bnpb/index.html` |
| Menu Pusdalops | Tidak dipakai (K10): halaman berdiri sendiri seperti `/bnpb/data-bencana`; pindah halaman lewat logo ke beranda | tidak dimuat |
| Halaman dan wadah dasbor | `main.db-halaman > section.dt-wadah.db-app.pk-app` | `dibi_tren.css` |
| Sisi kiri | Sidebar kiri 248 px di layar lebar (pemilik 26 Nov 2026: "pake sidebar dong jangan di atas"; deret atas hanya di layar 1024 px ke bawah): `.db-sisi` berisi grup "Tampilan" (`.db-grup-j`, `.db-tabs[role=tablist]` dengan `button.dbt-nav` per tab), grup "Sumber kabar" (`.pk-sb-daftar`, satu baris per sumber: titik warna status, ikon, nama, jam tarik terakhir atau Gagal/Izin/Ditunda), dan `.db-segar` (putaran penarik terakhir) di bawah | `dibi_tren.css`, `pantau_kabar.css` (blok sidebar `@media (min-width:1025px)`) |
| Bagian utama | `.db-utama` berisi `.db-atas` dan `.db-isi` | `dibi_tren.css` |
| Bilah atas | `.db-atas` berisi `.db-saring` (`.db-kotak` pemilih jenis dan wilayah), `.db-periode` (Hari ini, 3 hari, 7 hari), dan `.db-aksi` | `dibi_tren.css` |
| Isi | `.db-isi` = `.db-panel` (panel tab) ditambah `aside.db-ringkas` (Ringkasan kanan, selalu tampil) | `dibi_tren.css` |
| Ringkasan kanan | `.db-rk-j` (judul), `.db-rk-kepala` (`.db-rk-kecil`, `.db-rk-besar`, `.db-rk-rata`, `.db-rk-wil`), daftar status dan jenis berpola `.bd-rk-baris` di dalam `.bd-saring` (`.bd-rk-grup`, `.bd-rk-ik`), angka `.db-rk-b` | `data_bencana.css`, `dibi_tren.css` |
| Kartu | `section.dt-kartu` dengan `.dt-k-kepala > h3` (ikon dan nama seksi); tanpa kalimat kesimpulan | `dibi_tren.css` |
| KPI | `.dt-kpi` berisi `.dt-kpi-k` (`.dt-kpi-l`, angka `b`, keterangan `small`) | `dibi_tren.css` |
| Daftar batang | `.dt-hb-daftar`, `.dt-hb-baris` (`.dt-hb-no`, `.dt-hb-nama`, `.dt-hb-jalur`, `.dt-hb-bar`) | `dibi_tren.css` |
| Tabel | `.dt-tabel` (kepala navy, rata tengah) | `dibi_tren.css` |
| Pil | `.dt-pil`, `.dt-pil-netral` | `dibi_tren.css` |
| Muat dan galat | `.dt-muat`, `.dt-galat`; teks pembaca layar `.dt-sr` | `dibi_tren.css` |
| Tooltip | `.dt-tip` (satu elemen `#pkTip`) | `dibi_tren.css` |
| Peta | MapLibre, gaya dasar sama dengan `data_bencana.js` | `/vendor/maplibre/` |

### Kelas tambahan `.pk-*` (`public/bnpb/pantau_kabar.css`)

| Kelas | Gunanya |
| --- | --- |
| `pk-app`, `pk-panel`, `pk-tab-n` | penyesuaian kerangka: panel tersembunyi, badge jumlah kandidat baru di tab Antrean periksa |
| `pk-pil` | pil status sinyal berwarna token (teks selalu menyertai warna) |
| `pk-contoh` | pil "Pratinjau, data contoh" di `.db-aksi` |
| `pk-peta-kotak`, `pk-peta`, `pk-leg`, `pk-leg-b` | kotak peta, kanvas, legenda status yang dapat diklik (`aria-pressed`) |
| `pk-titik` | penanda MapLibre berupa elemen HTML berwarna status; kandidat baru berdenyut (`pk-denyut`, mati pada `prefers-reduced-motion`); salah dan ganda meredup |
| `pk-pop`, `pk-pop-kep`, `pk-pop-ik`, `pk-pop-ang`, `pk-pop-b` | pop-up klik titik peta |
| `pk-antre-tata`, `pk-antre`, `pk-antre-b`, `pk-antre-ik`, `pk-antre-isi`, `pk-antre-atas` | antrean periksa: baris beraksen kiri warna status, baris terpilih `aria-selected` |
| `pk-rinci-kartu`, `pk-rinci`, `pk-rinci-kep`, `pk-rinci-ik` | kartu rincian sinyal |
| `pk-angka`, `pk-angka-k`, `pk-blok`, `pk-blok-j`, `pk-ringkas` | angka dan blok isi rincian |
| `pk-kabar-daftar`, `pk-kabar`, `pk-kabar-ik`, `pk-kabar-atas`, `pk-kabar-t`, `pk-kabar-a`, `pk-mini`, `pk-alam` | daftar kabar dan data alam di rincian |
| `pk-putus-baris`, `pk-putus` | empat tombol keputusan; warna menurut `data-k`: Benar `--ok`, Salah `--bad`, Ganda `--ink2`, Hubungi BPBD `--brand` |
| `pk-kosong` | keadaan kosong |
| `pk-kpi4`, `pk-gulir`, `pk-tabel`, `pk-th`, `pk-kiri`, `pk-galat`, `pk-sb-nama` | KPI empat kolom, tabel rapor sumber yang dapat digulir di dalam kartu |
| `pk-lapis-daftar`, `pk-lapis`, `pk-lapis-no` | daftar lapis penggolongan |
| `pk-saldo`, `pk-saldo-isi`, `pk-saldo-ket` | kartu saldo model (hanya peran yang berhak) |
| `pk-hb`, `pk-rk-daftar` | penyesuaian daftar batang dan daftar ringkasan |
| `pk-toast` | pesan sementara sesudah aksi |

Aturan CSS: tidak ada literal warna dan tidak ada properti kustom bernada baru; warna lewat `var(--token)` dan `color-mix(in oklab, ...)`. Penanda peta dan batang membaca warna dari token lewat `getComputedStyle` atau `var()`, bukan literal.

## Tata letak

Kerangka dua bagian seperti `/bnpb/data-bencana`: sisi kiri `.db-sisi` dan bagian utama `.db-utama`. Di dalam bagian utama, `.db-atas` di atas, lalu `.db-isi` yang membagi `.db-panel` (kiri, berganti menurut tab) dan Ringkasan kanan (`aside.db-ringkas`, selalu tampil). Di bawah 1100 px Ringkasan turun ke bawah panel; di bawah 640 px satu kolom.

| No | Bagian | Bentuk | Isi |
| --- | --- | --- | --- |
| 1 | Sisi kiri | `.db-sisi` | deret tab `.db-tabs button.dbt-nav`: Peta sinyal, Antrean periksa (berbadge jumlah kandidat baru), Rapor sumber, Ketepatan; di bawahnya `.db-segar` memuat waktu putaran penarik terakhir dan jumlah sumber berhasil |
| 2 | Bilah atas | `.db-atas` | `.db-saring` dengan `.db-kotak` pemilih jenis bencana dan pemilih wilayah; `.db-periode` Hari ini, 3 hari, 7 hari; `.db-aksi` berisi pil "Pratinjau, data contoh" (`pk-contoh`) selama prototipe |
| 3 | Panel Peta sinyal | `.db-panel` | `.pk-peta-kotak` dengan peta MapLibre, legenda `.pk-leg` yang dapat diklik, penanda `.pk-titik` per kabupaten sinyal, pop-up `.pk-pop` |
| 4 | Panel Antrean periksa | `.db-panel` | kartu `.dt-kartu` "Antrean periksa" (`.pk-antre-b` per sinyal) di samping kartu "Rincian sinyal" (`.pk-rinci-kartu`): ringkasan, kabar asli, data alam, empat tombol keputusan |
| 5 | Panel Rapor sumber | `.db-panel` | KPI `.dt-kpi.pk-kpi4`, kartu "Status per sumber" (`.dt-tabel.pk-tabel`), kartu "Lapis penggolongan", kartu "Saldo model" untuk peran yang berhak |
| 6 | Panel Ketepatan | `.db-panel` | KPI, kartu "Sinyal benar per sumber" (`.dt-hb-daftar`), kartu "Uji balik model bahasa"; pil `Hipotesis` pada nilai belum teruji |
| 7 | Ringkasan kanan | `aside.db-ringkas` | `.db-rk-kepala` (jumlah sinyal hari ini, kandidat baru menunggu), daftar status (`.bd-rk-baris`, dapat dipilih ganda) dan daftar jenis bencana di `.bd-saring`, angka kabar 24 jam `.db-rk-b` |

Banner kesehatan (tanda hidup basi, penggolongan cadangan, "berita saja, tanpa model", sumber media sosial belum tersambung) tampil di atas panel hanya bila perlu dan tidak digambar bila sehat.

## Peta sinyal

Peta memakai MapLibre dan gaya dasar yang sama dengan `public/bnpb/data_bencana.js` dan `public/bnpb/dalops.js`. MapLibre tidak membaca `var()`, jadi warna titik dibaca dari `getComputedStyle(document.documentElement)` seperti pola di kedua berkas itu, bukan ditulis literal. Titik tanpa koordinat kabupaten tidak digambar, hanya muncul di antrean. Klik titik memilih sinyal yang sama dengan klik baris antrean; keduanya memanggil satu fungsi pilih. Peta tidak disimpan di URL.

## Warna status sinyal

Semua dari token yang ada, lewat `var()` dan `color-mix`; pil teks selalu menyertai warna (warna tidak menjadi satu-satunya pembeda). Kandidat kejadian baru adalah sinyal berstatus `perlu` dengan `n_kandidat = 0`.

| Status | Pil `.pk-pil` | Token | Catatan |
| --- | --- | --- | --- |
| Kandidat kejadian baru | "Kandidat kejadian baru" | `--bad` | lolos ambang perlu dicek segera dan belum ada di Buku Besar Kejadian; titik peta berdenyut |
| Benar, menunggu konfirmasi | "Benar" | `--warn` | piket menilai masuk akal; menunggu konfirmasi BPBD |
| Pantau | "Pantau" | `--kat-lain` | di bawah ambang |
| Pendukung | "Pendukung" | `--info` | cocok dengan kejadian di Buku Besar |
| Terkonfirmasi | "Terkonfirmasi" | `--ok` | dikonfirmasi BPBD atau sumber resmi |
| Salah dan Ganda | "Salah", "Ganda" | `--ink2` | selesai, bahan uji ambang; baris dan titik diredupkan |
| Belum ada data atau belum tersambung | `.dt-pil-netral` | `--dp-belum` | tidak pernah nol |

Hijau tidak pernah berarti tanpa masalah; ia hanya berarti sinyal sudah dikonfirmasi sebagai kejadian. Sinyal dengan `n_kandidat` lebih dari 1 tampil "perlu dipilih piket" dan tidak ditebak.

## Isi per bagian

**Angka ringkas.** Angka ada di KPI `.dt-kpi` per panel dan di Ringkasan kanan (`.db-rk-kepala`, `.db-rk-b`). Angka yang tidak dapat dihitung (sumber data belum tersambung) tampil "belum tersambung" di tempat angka, dengan keterangan di `small` pada `.dt-kpi-k`, bukan 0. Baris status dan jenis di Ringkasan kanan dapat dipilih ganda dan menyaring peta dan antrean.

**Antrean periksa.** Daftar baris `.pk-antre-b` beraksen kiri warna status (kandidat kejadian baru di atas). Baris terpilih ditandai `aria-selected`. Tabel di panel Rapor sumber memakai `.dt-tabel.pk-tabel` dengan kepala navy rata tengah.

**Rincian sinyal.** Empat tombol keputusan berderet penuh dan terbagi rata: Benar, Salah, Ganda, Hubungi BPBD. Tombol berikon memakai `.pk-putus` dengan warna menurut `data-k` (Benar `--ok`, Salah `--bad`, Ganda `--ink2`, Hubungi BPBD `--brand`). "Hubungi BPBD" membuka kontak BPBD kabupaten yang sudah ada di sistem dan tidak menulis keputusan; keputusan Benar menyimpan catatan opsional satu baris. Hanya tombol Benar, Salah, dan Ganda yang menulis keputusan (Terkonfirmasi ditandai piket sesudah kejadian tercatat di Buku Besar). Sesudah keputusan tersimpan, tombol diganti pil status dan jam keputusan; keputusan tidak dapat dibatalkan, hanya ditambah (KEAMANAN-PRIVASI). Akun baca saja (pemirsa) tidak melihat tombol; penyembunyian lewat blok `html[data-baca-saja]` di `menu_pusdalops.css`, dan Worker tetap yang menolak tulis.

**Daftar kabar di rincian.** Teks pendek, nama media atau jenis sumber, jam, tautan. Tautan hanya skema `http:` atau `https:` dengan `target="_blank" rel="noopener noreferrer"`. Teks dari data selalu lewat `textContent`. Tidak ada nama akun, foto akun, atau gambar dari sumber.

**Rapor sumber.** Satu baris per sumber (rss, gnews, gdelt, threads, instagram, facebook, tiktok). Kolom: status, tarikan terakhir, jumlah kabar 24 jam. Status berupa pil: "berjalan", "gagal ditarik", "menunggu izin", "belum tersambung". Instagram, Threads, dan Facebook tampil "menunggu izin" selama Q2 terbuka. Kartu ini juga memuat waktu tanda hidup terakhir Mac mini dan perkiraan pemakaian saldo model untuk peran staf Pusdatinkom.

**Rapor ketepatan.** Persen sinyal benar per sumber, jenis, dan model, dihitung dari keputusan piket. Selama jumlah keputusan belum cukup, kartu menulis "belum cukup keputusan" dan nilai ambang tampil dengan pil `Hipotesis` (KEPUTUSAN D7, Q4). Tidak ada angka yang tampak terukur bila belum diukur.

## Teks

Mengikuti AGENTS 3.5 yang diperbarui 11 Nov 2026: kepala kartu adalah nama seksi berikon ("Antrean periksa", "Rincian sinyal", "Rapor sumber", "Rapor ketepatan", "Peta sinyal"), bukan kalimat temuan, dan isi kartu tidak memuat kalimat kesimpulan. Tidak ada kaki "Sumber" pada kartu. Definisi kolom masuk atribut `title` kepala tabel. Angka temuan tampil di angka ringkas, bukan di kalimat. Bahasa lugas lewat skill `bahasa-indonesia-plain`, angka berformat Indonesia, tanpa titik tengah dan tanpa tanda pisah panjang. Layar ini tidak pernah menulis kata larangan status yang dijaga gerbang repo, dan tidak menulis "padam" atau "terkendali" dari mesin.

## Keadaan kosong, gagal, belum tersambung

| Keadaan | Tampilan |
| --- | --- |
| Memuat | `.dt-muat` "Memuat sinyal" dengan `role="status"` |
| Belum ada sinyal pada rentang terpilih | satu baris "Belum ada sinyal pada rentang ini", angka ringkas tetap tampil dari data yang ada |
| Sumber gagal ditarik | pil "gagal ditarik" di rapor sumber dan banner kesehatan di atas panel; angka sumber itu "belum ada data" |
| Sumber belum tersambung atau menunggu izin | pil sesuai, keterangan sekali di rapor sumber, tidak diulang di tiap kartu |
| Tanda hidup basi (lebih tua dari 30 menit) | banner kesehatan dengan waktu tanda hidup terakhir (belum ada di prototipe; ditambah di KB-09) |
| Penggolongan memakai model cadangan atau penyaring kata saja | banner dan tanda "belum digolongkan model" pada baris yang terdampak |
| API gagal (galat jaringan atau 5xx) | `.dt-galat` dengan tombol "Coba lagi"; data lama tidak dibuang diam-diam |
| Akses ditolak (bukan staf) | `.dt-galat` "Halaman ini khusus staf"; tanpa data |

Kosong bukan nol di semua keadaan di atas. Hanya hitungan yang benar-benar menghasilkan nol yang menulis 0.

## Aksesibilitas dan kinerja

Semua kontrol dapat dijangkau papan ketik; fokus memakai `outline:2px solid var(--brand2)` seperti `.dt-chip`. Peta punya padanan daftar (antrean) sehingga tidak ada informasi hanya di peta. Pemilih saring tidak merender ulang daftar; hanya mengganti `hidden`. Klik baris antrean menandai terpilih dahulu, lalu merender rincian sesudah satu frame tercat (pola `sesudahFrame` di `dalops_laporan_masuk.js`) supaya tidak membekukan layar. Layar lebar 360 px dapat dipakai tanpa geser horizontal halaman; tabel boleh digulir di dalam kartunya dengan petunjuk panah, bukan pudar.

## Yang tidak dibuat

Tidak ada kepala bagian sendiri berlatar gelap di luar kepala kartu navy (AGENTS 3.5, pembaruan 11 Nov malam). Tidak ada bilah samping berwarna di kartu (aksen kiri hanya pada baris antrean sebagai penanda status, ditinjau pemilik di KB-01). Tidak ada palet atau properti kustom bernada baru. Tidak ada kartu menempel (jarak 20 px, aturan `.ex+.ex`). Tidak ada grafik gaya berbeda dari `dibi_tren.js`; bila grafik tren sinyal ditambah kemudian, memakai fungsi gambar yang sudah ada.
