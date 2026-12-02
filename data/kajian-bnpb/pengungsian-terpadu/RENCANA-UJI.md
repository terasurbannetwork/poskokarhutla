# RENCANA-UJI: Pengungsian Terpadu

Perilaku yang tinggal di luar TypeScript (migrasi, CHECK, indeks unik, rute, R2, kuki, cron) diuji dengan menjalankannya: Miniflare dengan D1 dan R2 sungguhan dan migrasi apa adanya, pola `tests/lapor/lanjut_rute.test.mjs` (`siapkan` dari `tests/warga/_bnpb.mjs`). Tanpa mock untuk D1. Fixture hanya nomor, nama, dan kode rekaan yang jelas fiktif.

## 1. Uji murni (`tests/lapor/pengungsian_murni.test.mjs`)

| Kriteria | Kasus |
| --- | --- |
| `aktif(tp, t)` di batas tanggal | keluar = t tidak dihitung; masuk = t dihitung |
| Pindah menghasilkan satu baris tertutup dan satu terbuka; jumlah jiwa total tidak berubah | 5 jiwa pindah A ke B |
| Pindah ke titik yang sama tidak berefek | tanpa baris baru |
| Pindah dengan tanggal sebelum `masuk` ditolak | satu kasus |
| Kelompok `bayi_baduta` = umur 0 dan 1 | umur 0, 1, 2 |
| Kebutuhan tiap butir sesuai rumus ALGORITMA 3 | 100 jiwa, 28 keluarga: hunian 300 m2, beras 40 kg, air minum 250 l, jamban 5, sampah 3, cuci 1 |
| Air bersih membagi 7 liter dan 15 liter menurut hari ke-1 sampai ke-3 | 20 jiwa baru + 80 lama = 20x7 + 80x15 |
| Pindah posko tidak mengulang hitungan hari ke-1 sampai ke-3 | masuk pertama sama |
| Pembulatan unit ke atas | 21 jiwa jamban 2; 20 jiwa jamban 1 |
| Butir tanpa angka standar ditulis "angka standar belum ada", tidak 0 | rentan lansia |
| Selisih `null` bila tersedia kosong; 0 hanya bila tersedia terisi 0 | dua kasus |
| `STANDAR` memuat letak sumber untuk tiap butir | tiap entri punya `sumber` tak kosong |
| Distribusi: rekap menjumlah `catat` tidak dibatalkan, tidak menjumlah lintas hari | tiga baris, satu batal |
| Peringatan ganda menyala untuk penerima, butir, tanggal sama | dua catat |
| Kode kartu: panjang, alfabet, `normalKode` memetakan O ke 0 dan I, L ke 1 | tiga masukan |

## 2. Uji rute dan migrasi (`tests/lapor/pengungsian_rute.test.mjs`)

| Kriteria | Bukti |
| --- | --- |
| Migrasi paket ini dijalankan dua kali tanpa galat dan tanpa menggandakan baris `pg_tempat` hasil isi awal | jumlah baris |
| Isi awal membuat satu baris per jiwa aktif lama; jiwa tanpa titik atau masuk tidak dibuat | tabel |
| Indeks unik `pg_tempat_terbuka`: dua baris terbuka satu objek ditolak | galat CHECK atau UNIQUE |
| Terbit kartu mengembalikan kode sekali; tabel hanya `kode_sha`; jawaban kedua tidak memuat kode | respons, tabel |
| Terbit ulang mencabut kartu lama (UNIQUE aktif per objek); kode lama ditolak | dua permintaan |
| Kartu hanya untuk kepala keluarga (`kk = diri`) | anggota ditolak |
| Pindai: kode salah, dicabut, kedaluwarsa, berkas lain memberi galat seragam | empat respons sama persis |
| Pindai tercatat `lj_akses`; lewat batas laju memberi 429 dan tercatat | baris log |
| Pindah posko: penempatan, `jiwa.titik`, `lj_jejak`, rekap meja `pengungsi` kedua titik benar | tabel |
| Pindah ke titik berkas lain atau titik tidak aktif ditolak 409 | dua permintaan |
| Pindah dengan `klien_id` sama dua kali = satu perpindahan | jumlah baris |
| Rekap titik lama pada tanggal sebelum pindah tidak berubah | meja `pengungsi` |
| Distribusi: `catat` valid, `batal` merujuk, `jumlah` nol atau negatif ditolak, `tgl` masa depan ditolak | CHECK dan rute |
| `pg_distribusi` tidak punya jalan ubah dan hapus | `MATRIKS`, uji coba UPDATE lewat rute |
| Penerima bukan kepala keluarga ditolak | permintaan |
| Berkas tidak `terbuka`: semua tulis `pg_*` kalah di SQL | permintaan sesudah tutup |
| Anggota dicabut ditolak 403; anggota lain tetap | tiga permintaan |
| Respons tanpa kuki atau sesi tidak pernah memuat nama, HP, NIK, id objek | pindai respons |
| `GET /kartu/<kode>` identik untuk kode sah dan tidak sah, tidak membaca D1, `no-store`, `noindex` | tiga permintaan, hitung kueri |
| Versi beku memuat `distribusi` tanpa penerima, dan tanpa pribadi | `lj_beku.isi` |
| Kartu jadi `kedaluwarsa` saat penutupan diterima | tabel |
| Balasan WA `kartu`, `pindah`, `bagi` tanpa nama, HP, NIK | uji mesin |

## 3. Uji terintegrasi (F0, `node scripts/lapor/lokal.mjs berkas-uji`)

Satu berkas rekaan, dua posko, 20 jiwa dalam 6 keluarga, satu kartu, pindah satu keluarga, tiga distribusi, satu batal, tutup, periksa versi beku. Hasilnya dilampirkan sebagai catatan di TIKET PG-15.

## 4. Uji luring (`tests/lapor/pengungsian_luring.test.mjs`)

| Kriteria | Kasus |
| --- | --- |
| Butir antrean tidak memuat nama atau pribadi | pindai isi IndexedDB tiruan |
| Kirim ulang butir sama (jaringan putus setelah server sukses) = satu catatan | `klien_id` |
| Butir untuk kartu yang dicabut sementara itu ditolak server dengan alasan dan ditandai di layar | dua langkah |
| Layar tidak menampilkan nama luring | uji DOM |

## 5. Gerbang (`tests/agen/gerbang-kartu-tanpa-pribadi.test.mjs`)

Gagal bila: fungsi pembuat isi QR menerima argumen selain kode; `src/pengungsian*.js` atau `public/lapor/data/kartu.js` memuat kunci `nama`, `nik`, `hp` pada muatan QR atau URL kartu; `pg_*` muncul di `public/`; atau ada UPDATE atau DELETE pada `pg_distribusi` di `src/`. Mode gagal diuji dengan sumber tiruan yang melanggar.

## 6. Standar sumber

`tests/lapor/pengungsian_standar.test.mjs` membaca `data/raw/hukum/teks/perka-nomor-7-tahun-2008.json` (bila ada di lingkungan uji) dan memastikan tiap angka di `STANDAR` (3, 400 g, 2.100, 7, 15, 2,5, 20, 100 liter per 10 keluarga, 100, 250, 200, 12) muncul di teks halaman yang disebut `sumber`. Bila berkas korpus tidak ada, uji dilewati dengan pesan, bukan lulus diam-diam.

## 7. Bukti siap

- `node --test tests/lapor/pengungsian_*.test.mjs`
- `node --test tests/agen/gerbang-kartu-tanpa-pribadi.test.mjs tests/agen/gerbang-paket-modul.test.mjs tests/agen/gerbang-ilmu-agent.test.mjs`
- `npm run uji:warga` hijau dan `npm run uji:agen` hijau
- tinjau `http://localhost:8800/lapor/data/` dan `http://localhost:8800/lapor/meja` oleh pemilik
