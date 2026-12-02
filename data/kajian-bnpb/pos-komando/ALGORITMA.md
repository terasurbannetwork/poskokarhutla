# ALGORITMA: Pos Komando Digital

Semua murni dan deterministik. Tidak ada model, skor, atau AI. Waktu dalam milidetik epoch; hari dan jam ditampilkan WIB. Fungsi murni di `src/po_hitung.js` supaya bisa diuji tanpa D1.

## 1. Syarat buka pos

`bisaBuka(kejadian) = fase dalam {terverifikasi, tanggap, transisi}` dan kejadian bukan `digabung` atau `dibatalkan`. Fase lain: 409.

## 2. Pemegang jabatan

Pemegang jabatan J di pos P = baris `po_penugasan` dengan `id` terbesar untuk `(posko_id=P, jabatan=J)`. Tidak ada baris = "belum diisi". Satu baris wajib memuat `orang_id` atau `unit_teks` (CHECK). Pemegang tidak pernah dihitung dari nama.

## 3. Periode

- `nomor = max(nomor) + 1` per pos.
- `akhir = mulai + 24 jam` bawaan (Q6); `mulai` bawaan jam 07.00 WIB di hari yang dipilih.
- Tumpang tindih: ditolak bila `ada periode lain (mulai < akhirBaru) dan (akhir > mulaiBaru)` di pos yang sama.
- Periode berjalan = periode yang `mulai <= kini < akhir` dan status bukan draf kosong; bila lebih dari satu (tidak mungkin berkat aturan di atas), yang bernomor terbesar.
- Usulan periode berikutnya: `mulai = akhir periode terakhir`, nomor +1; tidak disimpan sampai staf menekan simpan.

## 4. Tenggat dan lewat tenggat

`lewat(tugas) = status != selesai dan tenggat < kini`. Tugas tanpa baris di `dl_tindak` berstatus belum. `sisa = tenggat - kini` ditampilkan bulat ke jam; nilai negatif ditulis "lewat n jam".

## 5. Hitungan papan

Per seksi S dan total: `terbuka`, `lewat`, `selesai`, `semua`. Tampil "`selesai` dari `semua` selesai" bila `semua > 0`; bila `semua = 0` tampil "belum ada tugas", tidak pernah 0 persen. Seksi tanpa pemegang jabatan tetap dihitung tugasnya dan diberi tanda "jabatan belum diisi". Tidak ada angka gabungan lintas pos.

## 6. Rapat tanpa notulen

`notulenBelum(rapat) = rapat.status in {terjadwal, berlangsung, selesai} dan jadwal + 24 jam < kini dan tidak ada versi beku notulen`.

## 7. Pembekuan dan sidik

1. Muat isi (ROP: periode, rencana, tugas periode itu, jabatan dan pemegang; notulen: rapat, peserta, butir; struktur: jabatan dan pemegang).
2. Serialisasi kanonik: kunci objek diurut leksikografis, tanpa spasi, UTF-8.
3. `sidik = sha256(kanonik)` heksadesimal; `versi = max(versi) + 1` per `(jenis, ref_id)`.
4. Tulis R2 privat `posko/<jenis>/<posko_id>/<ref_id>/v<versi>.json` dengan `onlyIf etagDoesNotMatch "*"`; baris `po_beku` memuat sidik dan kunci; bila R2 menolak, tidak ada baris.
5. Segel: baris `segel` jenis `pb`, `rujukan = "po:<id po_beku>"`, `dasar = jenis`, memakai `batchBersegel` yang ada. Halaman verifikasi hanya menampilkan sampul (judul, wilayah, periode, versi), tanpa isi dan tanpa nama.
6. Perbaikan = rakit ulang jadi versi + 1.

## 8. Tugas terbuka dibawa ke periode berikutnya

Saat periode N+1 dibuat, daftar "dibawa" = tugas di periode N dengan status bukan selesai. Hanya tautan (kolom `periode_id` tugas tidak diubah; tampilan menggabung `periode_id = N+1` dan "terbuka dari periode sebelumnya"). Status tetap satu di `dl_tindak`.

## 9. Kunci tugas

`kunci = "komando|" + kejadian_id + "|" + tugas_id`; `kejadian_id` 16 karakter (`KJ-YYYY-XXXXXXXX`), `tugas_id` 16 karakter; panjang 41 (`komando|` 8 + kejadian 16 + `|` 1 + tugas 16), dalam batas 10 sampai 120 `dl_tindak.kunci`. Validasi: `^komando\|KJ-\d{4}-[0-9A-HJKMNP-TV-Z]{8}\|[0-9a-f]{16}$` (bentuk id tugas mengikuti pembangkit id repo; PO-03 mencocokkannya).

## 10. Pengingat tenggat

Dijalankan sebagai satu langkah di cron yang sudah ada (satu cron per menit; AGENTS.md peta modul, Worker), pada menit tetap yang dipilih di PO-09 dan hanya bila jam WIB termasuk jam pengingat (Q7).

1. Kandidat: tugas dengan status bukan selesai, pos terbuka, penanggung `orang_id` berstatus aktif dengan `wa` dan persetujuan WA terakhir `setuju = 1` (`orang_setuju`), dan (`tenggat - kini` antara 0 dan 24 jam, atau `tenggat < kini`).
2. Pembatas: paling banyak 3 pengingat per tugas (dihitung dari `wa_antre` berjenis `posko_tenggat` dengan rujukan awalan tugas); paling banyak satu pesan per orang per jam, tugas digabung dalam satu pesan.
3. Penyisipan idempoten: `rujukan = tugas_id + "." + yyyymmdd + hh` (di bawah 40 karakter); dedupe lewat pemeriksaan sebelum sisip.
4. Isi pesan: "Pengingat tugas Pos Komando: <judul terpotong 80>, tenggat <tanggal jam WIB>." Tanpa nama, nomor, wilayah rinci, atau angka korban. Tidak ada balasan yang diproses.
5. Gagal kirim mengikuti mesin `wa_antre` (percobaan, status gagal); papan menampilkan jumlah pengingat gagal.

## 11. Batas laju tulis

120 tulis per 10 menit per pengisi, dihitung dari `dl_tindak_log` untuk status dan dari `sk_jejak` untuk objek lain (sama pola `dlTindakLaju`).
