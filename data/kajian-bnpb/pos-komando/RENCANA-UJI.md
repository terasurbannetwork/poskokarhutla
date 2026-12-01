# RENCANA-UJI: Pos Komando Digital

Aturan pemilik: perilaku yang tinggal di luar TypeScript (D1, pemicu, CHECK, rute, alur lintas tabel, R2, antrean WA) diuji dengan Miniflare dan D1 sungguhan, bukan mock. Pola uji: `tests/warga/kaji_ulang_rute.test.mjs`, `tests/warga/dalops_tindak.test.mjs`. Fixture tanpa nama dan nomor nyata.

## Uji integrasi dan kriteria terima

| No | Uji | Kriteria terima |
| --- | --- | --- |
| T1 | Skema: semua CHECK dan pemicu | UPDATE dan DELETE di `po_penugasan`, `po_notulen`, `po_beku` gagal; penugasan tanpa orang dan tanpa unit gagal; `akhir <= mulai` gagal; jenis di luar katalog gagal |
| T2 | Migrasi idempoten | jalan dua kali tanpa galat; sidik di `tests/warga/migrasi_beku.json` cocok |
| T3 | Buka pos | fase terverifikasi, tanggap, transisi boleh; terdeteksi, selesai, dibatalkan, digabung 409; tidak ada baris `sk_kejadian` baru atau perubahan fase |
| T4 | Pemegang jabatan | serah terima: baris lama utuh, baris baru berlaku; tanpa baris = "belum diisi" |
| T5 | Periode | nomor berurutan; tumpang tindih 409; usulan berikutnya tidak tersimpan sebelum disimpan |
| T6 | ROP dan pengesahan | tanpa komandan 409; sahkan membuat `po_beku` v1; sahkan ulang v2 dan v1 utuh; dua sahkan bersamaan: satu 409 |
| T7 | Segel | segel `pb` dengan rujukan `po:<id>`; halaman verifikasi tidak memuat isi dan nama; sidik berkas sama dengan hitungan ulang |
| T8 | Rapat dan notulen | butir koreksi menunjuk butir lama; butir lama tidak berubah; bekukan notulen hanya sesudah rapat selesai; "notulen belum" muncul 24 jam sesudah jadwal |
| T9 | Tugas dan status | tugas membuat kunci `komando|<KJ>|<id>` valid; ubah status menulis `dl_tindak` dan `dl_tindak_log` dalam satu batch; selesai tanpa catatan 400; kunci bentuk lain ditolak |
| T10 | Pengecualian kunci | `dlTindakTerkini` tidak mengembalikan kunci `komando|` dan 2000 baris banjir tetap termuat; rute Dalops tetap menolak kunci `komando|` dan menerima kunci banjir seperti sebelumnya (tanpa regresi `dalops_tindak.test.mjs`) |
| T11 | Hak per peran | pusdalops, koordalops, moderator tulis; pimpinan baca saja; pemirsa, instansi, tamu 403; staf berwilayah di luar provinsinya 403; sahkan hanya Koordalops dan Super Admin |
| T12 | `oleh` dari sesi | body berisi `oleh` palsu diabaikan; jawaban untuk Pimpinan tidak memuat `oleh` |
| T13 | Teks | nomor telepon dan surel ditolak; HTML tidak dieksekusi di layar |
| T14 | Batas laju | tulis ke-121 dalam 10 menit 429 |
| T15 | Pengingat | tugas H-1 dengan orang bersetuju WA membuat satu baris `wa_antre` jenis `posko_tenggat`; jalan dua kali tidak menggandakan; batas 3 per tugas; satu pesan per orang per jam; orang tanpa persetujuan tidak dikirimi dan papan menandai; isi pesan tanpa nama |
| T16 | Cakupan BPBD | akun BPBD hanya melihat pos kab/kota wilayahnya, baca-saja, tanpa `oleh` |
| T17 | Tabel belum ada | rute 503 berpesan migrasi |
| T18 | Tugas dibawa ke periode berikutnya | tautan, bukan salinan; status satu di `dl_tindak` |
| T19 | Kosong bukan nol | pos tanpa tugas: "belum ada tugas"; seksi tanpa pemegang tertanda |
| T20 | Murni | `src/po_hitung.js`: tumpang tindih, lewat tenggat, hitungan papan, kanonik tetap sama pada urutan kunci berbeda, sidik stabil |
| T21 | Layar | `tests/siklus/layar_pos_komando.test.mjs`: kartu standar, tanpa kalimat kesimpulan, tanpa kapital semua, tanpa titik tengah, sel kosong bukan 0, pil memuat ikon dan teks |
| T22 | Gerbang repo | `node --test tests/agen/gerbang-paket-modul.test.mjs`, `gerbang-d1`, `gerbang-token-warna`, `gerbang-kartu-std`, `gerbang-ilmu-agent`, `gerbang-peta-situs` hijau |

## Perintah bukti

- Paket dokumen: `node --test tests/agen/gerbang-paket-modul.test.mjs`
- Worker: `node --test tests/warga/pos_komando*.test.mjs tests/warga/dalops_tindak.test.mjs`
- Layar: `node --test tests/siklus/layar_pos_komando.test.mjs`
- Armada: `npm run uji:agen`
- Tinjau pemilik: `http://localhost:8800/siklus/posko`

## Uji yang sengaja tidak ada

Tidak ada uji balik atau uji prospektif: paket ini tidak memuat model (D14).
