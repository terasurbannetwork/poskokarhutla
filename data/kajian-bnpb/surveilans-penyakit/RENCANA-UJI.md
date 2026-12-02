# RENCANA-UJI: Surveilans penyakit pascabencana

Uji integrasi dengan D1 sungguhan (harness `tests/warga`), tanpa mock D1 (AGENTS global: perilaku di luar TypeScript wajib diuji dengan yang menjalankannya). Berkas: `tests/warga/surveilans.test.mjs` (hak.js, skema), `tests/warga/surveilans_rute.test.mjs` (rute), `tests/warga/surveilans_sinyal.test.mjs` (fungsi murni), `tests/siklus/surveilans_model.test.mjs` (model layar tanpa DOM), `tests/agen/gerbang-surveilans.test.mjs` (gerbang), `python3 -I scripts/umum/surveilans_uji.py uji`.

| Kode | Kriteria terima | Bukti |
| --- | --- | --- |
| T1 | Kejadian baru tanpa laporan: semua sel "belum cukup data", tidak ada angka nol. Laporan nihil menghasilkan angka 0 yang berbeda dari belum lapor. | `node --test tests/warga/surveilans.test.mjs` |
| T2 | Tulis dengan sel di luar 0..9999, tanggal masa depan, tanggal sebelum mulai kejadian, penyakit atau kelompok asing, atau sel duplikat ditolak 400. | `tests/warga/surveilans_rute.test.mjs` |
| T3 | Tidak ada rute atau pemicu yang mengubah atau menghapus `sv_laporan` dan `sv_diteruskan`; koreksi menambah baris dan yang berlaku adalah yang terbaru. | `tests/warga/surveilans.test.mjs` |
| T4 | BPBD kab A tidak melihat dan tidak menulis kab B; jawaban sama dengan kejadian tidak ada. Pimpinan tidak bisa menulis. Peran publik 401 atau 404. | `tests/warga/surveilans_rute.test.mjs` |
| T5 | Penyakit sering: dasar 4 per hari, baru 12 dalam tiga hari (rasio 1 dan B3 12) = tidak meningkat; baru 30 dalam tiga hari (rasio 2,5, B3 30) = meningkat; B3 30 dan rasio 3,5 = melewati ambang; B3 4 rasio 4 = tidak (di bawah minimum kasus). | `tests/warga/surveilans_sinyal.test.mjs` |
| T6 | Penyakit jarang: 1 kasus tujuh hari = tidak terdeteksi; 2 = meningkat; 5 = melewati ambang; dua pos berbeda = melewati ambang. | sama |
| T7 | Data tidak cukup: kurang dari 5 hari dasar berlaporan, satu hari jendela baru bolong, atau cakupan di bawah 50 persen = "belum cukup data" dengan alasan yang benar. Hari bolong tidak pernah diisi nol. | sama |
| T8 | Perubahan cakupan: dasar dilaporkan 6 pos, jendela baru hanya 2 pos (turun lebih dari 20 poin) = "belum cukup data", bukan "tidak terdeteksi peningkatan"; kebalikannya (2 pos ke 6 pos) juga "belum cukup data" sehingga hitungan yang naik karena pos bertambah tidak menjadi sinyal. | sama |
| T9 | Tiga sumber dengan angka berbeda tidak pernah dijumlah; respons kisi memuat tiga blok terpisah dan tidak ada bidang total lintas sumber. | `tests/warga/surveilans_rute.test.mjs` |
| T10 | Penyamaran: sel 1 sampai 4 tampil "kurang dari 5" untuk Pimpinan dan BPBD (BPBD bukan penginput baris itu), asli untuk Koordalops, Pusdalops, Super Admin, dan penginput baris itu; sel bernilai 0 tampil 0 untuk semua peran; tidak ada bidang selisih yang membuka sel tersamar; sinyal dihitung dari angka asli. | sama |
| T11 | Catatan diteruskan memuat nomor telepon (spasi, titik, strip) ditolak; tidak ada kolom nama atau NIK di skema (uji skema membaca `PRAGMA table_info`). | `tests/warga/surveilans.test.mjs` |
| T12 | Tidak ada tulisan ke `lf_*` oleh rute surveilans (jumlah baris `lf_status`, `lf_riwayat`, `lf_usulan` sama sebelum dan sesudah tulis dan baca). Laci kab memuat status faskes dan usulan Lifeline apa adanya. | `tests/warga/surveilans_rute.test.mjs` |
| T13 | Tabel belum ada dijawab 503 berpesan, bukan 500. | sama |
| T14 | EXPLAIN kueri kisi, laci, dan baris-terbaru-per-kunci tidak memindai penuh `sv_laporan`; permintaan melebihi batas baris dijawab 413. | `tests/warga/surveilans.test.mjs` |
| T15 | Kata terlarang tidak pernah muncul di keluaran layar dan rute: aman, bebas penyakit, KLB, wabah, terkendali (uji pada semua teks label dan alasan). Tidak ada label hijau. | `tests/siklus/surveilans_model.test.mjs` |
| T16 | Model layar: warna tak dikenal jatuh ke abu; label sinyal selalu berhuruf; pil hipotesis tampil sampai berkas gerbang menyatakan lolos; berkas gerbang hilang atau rusak = pil hipotesis tetap (gagal-tertutup). | sama |
| T17 | Antrean luring: butir tersimpan tanpa sinyal, terkirim sekali saat ada sinyal, tidak ganda bila dikirim ulang (kunci idempotensi sel). | `tests/siklus/surveilans_model.test.mjs` dan tinjau lokal |
| T18 | Gerbang gerbang-surveilans: konstanta `AMBANG` memuat penanda `HIPOTESIS`; daftar penyakit hanya di `surveilans_konst.js`; tidak ada berkas `sv_*` di `public/data` selain `public/data/gerbang/surveilans.json` tanpa hitungan; tidak ada literal warna baru di CSS. | `node --test tests/agen/gerbang-surveilans.test.mjs` |
| T19 | Kartu: INP, klik sel membuka laci seketika (isi berat sesudahnya); kartu tidak menempel; tinjau di `http://localhost:8800/siklus`. | `inp-reviewer`, tinjau lokal |
| T20 | Swa-uji uji balik: pembanding persistensi dan alarm sama jumlah, selang bootstrap berblok per kejadian, gagal bila label kosong (vonis "tak terukur", bukan lolos). | `python3 -I scripts/umum/surveilans_uji.py uji` |

## Kriteria uji balik (dikunci sebelum label dilihat)

Ditulis sekarang, sebelum ada satu label lonjakan di tangan. Perubahan sesudah label dilihat tidak dihitung lulus.

1. Satuan uji: kejadian x kab x penyakit x sumber `pos` (sumber `skdr` terpisah bila ada).
2. Positif: kab dan penyakit yang dikonfirmasi dinas kesehatan mengalami lonjakan atau KLB dalam jendela pantau, dicatat staf sebagai label (Q12). Negatif: kab-penyakit berpelaporan cukup tanpa label.
3. Syarat jumlah: paling sedikit 10 kejadian berlabel yang punya data cukup dan paling sedikit 15 positif; di bawah itu vonis "tak terukur" dan sinyal tetap hipotesis.
4. Pembanding: persistensi (B3 minggu lalu), alarm dicocokkan jumlahnya (`samakan_alarm`); klimatologi hanya bila data historis ada.
5. Metrik dan putusan: selisih skor (F1 atau Brier sesuai bentuk alarm yang dipilih di SV-12 sebelum label dilihat) dengan selang 95 persen bootstrap per kejadian; lolos bila batas bawah selisih lebih dari nol (`scripts/umum/gerbang.py putusan`). Prospektif: vonis harus `lolos` pada kejadian sesudah pembekuan.
6. Ambang `AMBANG` tidak boleh disetel ulang memakai kejadian uji.

## Bukti siap paket dokumen

`node --test tests/agen/gerbang-paket-modul.test.mjs`
