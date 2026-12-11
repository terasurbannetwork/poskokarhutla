# RENCANA-UJI: Dalops v2

## Yang berlaku (K4-K7)

| U | Kriteria terima | Perintah bukti |
| --- | --- | --- |
| U11 | Menu ringkas paling banyak 12 butir, tiap butir halaman staf di menu, nama unik, halaman kembar nyata, peran Dalops melihat Pantau Dalops v2 | `node --test tests/agen/gerbang-peta-situs.test.mjs` |
| U12 | API meneruskan `ringkas` hanya di pintu staf, sesuai `RINGKAS` | `node --test tests/warga/peta_situs_api.test.mjs` |
| U13 | Server tinjau menempel nama ringkas dan halaman kembar tanpa menambah hak | `node --test tests/agen/gerbang-tinjau-lokal.test.mjs` |
| U14 | Pantau Dalops tidak berubah | `git diff --stat -- public/bnpb/dalops.html public/bnpb/dalops.js public/bnpb/dalops_*.js public/bnpb/dalops.css` kosong; `node --test tests/bnpb/dalops.test.mjs` |
| U15 | Tinjau: panel ringkas di `/bnpb/dalops-v2`, bertahan di Logbook, "Halaman lain" berisi sisanya, `/bnpb/dalops` kembali ke menu lengkap | `http://localhost:8800/bnpb/dalops-v2` sesudah masuk lewat `/admin/masuk` |

## Arsip: rancangan layar peta tunggal (ditolak pemilik K4, tidak berlaku)

| U | Kriteria terima | Perintah bukti |
| --- | --- | --- |
| U1 | Baris lintas jenis memakai `H.kelompok` dan saringan periode yang sama dengan Dalops lama | `node --test tests/bnpb/dalops_v2.test.mjs` |
| U2 | Urut kegentingan sesuai ALGORITMA 2; nilai kosong di bawah | idem |
| U3 | Ubin: kosong semua = null ("belum dilaporkan"), satelit tidak dijumlah dengan logbook | idem |
| U4 | Antrean menggabungkan logbook dan karhutla dengan urutan ALGORITMA 4 | idem |
| U5 | Prakiraan: min 2 bawaan, 1 bila Waspada; tanda sudah ada kejadian | idem |
| U6 | Alamat halaman pulang-pergi (tulis lalu baca menghasilkan saringan sama) | idem |
| U6b | Kunci baris unik lintas jenis di kab yang sama; data yang belum ada diringkas satu chip | idem |
| U7 | Halaman tercatat di registri dan rutenya nyata | `node --test tests/agen/gerbang-peta-situs.test.mjs` |
| U8 | CSS tanpa literal warna, tabel rata tengah, pilihan ujung ke ujung, panel peta bisa ditarik, JS lolos sintaks | `npm run uji:agen` |
| U9 | Dalops lama tidak berubah perilaku | `node --test tests/bnpb/dalops.test.mjs` |
| U10 | Tinjau layar dengan data produksi | `http://localhost:8800/bnpb/dalops-v2` sesudah masuk lewat `/admin/masuk` |
