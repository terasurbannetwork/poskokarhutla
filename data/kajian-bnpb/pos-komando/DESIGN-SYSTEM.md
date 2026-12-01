# DESIGN-SYSTEM: Pos Komando Digital

Mengikuti AGENTS.md 3.5 dan 3.9: kepala kartu nama seksi berikon (tanpa kalimat temuan, tanpa kesimpulan), tanpa kaki sumber, kepala tabel navy bertulisan putih, kartu berjarak 20 px dan tidak menempel, tanpa huruf kapital semua, tanpa pemisah titik tengah, tombol ikon polos, deretan pilihan sama lebar. Token dari `public/inti/tema.css`; tidak ada literal warna baru (gerbang `gerbang-token-warna`). Kolom berdampingan berakhir rata. Teks Indonesia lewat skill `bahasa-indonesia-plain`; kode web lewat `modern-web-guidance`. Meniru tata letak `public/siklus/kaji_ulang.*`.

## Halaman

| Alamat | Isi |
| --- | --- |
| `/siklus/kejadian/<KJ>` (kartu baru "Pos komando") | daftar pos kejadian itu, tombol Buka pos, tautan ke papan |
| `/siklus/posko` | daftar pos aktif lintas kejadian (F-12) |
| `/siklus/posko/<id>` | papan pos |

Alamat anak `/siklus` ditambahkan ke `RE_HAL` di `src/siklus.js`. Entri `src/peta_situs.js` mengikuti keputusan paket kaji ulang (anak `/siklus` tidak didaftarkan karena gerbang peta situs menolaknya sebagai hantu); PO-10 memeriksanya.

## Papan pos (`/siklus/posko/<id>`)

| Kartu | Isi |
| --- | --- |
| Struktur komando | bagan: komandan di atas, staf komando, staf umum; tiap kotak jabatan memuat pemegang atau "belum diisi"; tombol ikon serah terima; pil "hipotesis" selama Q2 terbuka |
| Periode dan rencana | pemilih periode (deretan pilihan sama lebar), form ROP, status (pil Draf, Disahkan, Ditutup), tombol Sahkan, Cetak |
| Tugas per seksi | tabel: seksi, tugas, penanggung, tenggat, status (pil dengan ikon dan teks); baris lewat tenggat bertanda `--bad` dan teks "lewat n jam"; klik baris membuka laci riwayat dan form status |
| Rapat dan notulen | tabel rapat: jadwal, jenis, status, "notulen belum"; klik membuka notulen: tiga kolom pil bahasan, keputusan, tugas |
| Riwayat serah terima | tabel jabatan, mulai, pemegang (peran saja untuk Pimpinan) |

Sel kosong tertulis "belum diisi" atau "tidak ada data" dengan `--ink2`, tidak pernah 0. Hitungan seksi tampil "3 dari 7 selesai" atau "belum ada tugas".

## Kartu di halaman kejadian

Satu kartu "Pos komando": daftar pos (tingkat, wilayah, periode berjalan, tugas lewat tenggat), tombol Buka pos bila boleh, tautan Buka papan. Tanpa ikon status warna tunggal: pil memuat ikon dan teks.

## Interaksi dan INP

Klik baris membuka laci seketika; chrome kontrol urgent, isi berat (riwayat, notulen panjang) dimuat tertunda dan dibagi per bagian. Pemilih periode dan filter seksi tidak membekukan layar. Dihitung tanpa render ulang seluruh papan. Direview `inp-reviewer`.

## Cetak A4

`@media print`: kepala dokumen (judul pos, kejadian, periode, nomor versi, tanggal pengesahan, kode segel dan QR dari `public/inti/segel.js`), tanpa tombol, kepala tabel tetap navy. Jabatan dan pemegang tampil; hanya dari versi beku. Draf dicetak bertanda "belum disahkan".

## Teks

Tanpa "aman". Tanpa nama orang contoh di fixture layar. Teks galat polos: "Periode ini bertumpang tindih dengan periode 2." Tinjau di `http://localhost:8800/siklus/posko`.
