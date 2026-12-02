# RENCANA-UJI: Lapor Bencana tahap pra-bencana

## Uji otomatis

| Kode | Yang diuji | Perintah bukti |
| --- | --- | --- |
| U1 | `risikoTitik`: titik di dalam desa, titik di laut dekat pantai (pusat desa terdekat 3 km), titik di luar Indonesia, desa tanpa baris kelas (semua belum terukur), digit 0 jadi belum terukur bukan rendah, kode kab `11.06` dinormalisasi `1106` | `node --test tests/lapor/prabencana_risiko.test.mjs` |
| U2 | Bagian desa dan bagian IRBI kab terpisah; kelas IRBI sama dengan `InariskHitung.kelas` untuk skor yang sama; gunung api lebih dari 50 km tidak tampil; radius kosong ditulis "belum tercantum"; status gunung api basi ditulis tidak terbaca | sama |
| U3 | Tindakan kosong bila `PI_TINDAKAN` mati; bila menyala, butir dari `sebelum[]` topik yang benar dan membawa sumber topik; bahaya rendah tidak membawa tindakan | sama |
| U4 | Rute risiko: tanpa `x-pb` ditolak, koordinat di URL diabaikan, badan tidak tercatat (mata-mata `console`), permintaan ke-61 dalam satu jam dijawab 429 | `node --test tests/lapor/prabencana_rute.test.mjs` |
| U5 | Gempa: baris `peringatan` BMKG memicu, baris `Deteksi Pantau Bencana` (USGS) tidak; penerima sama dengan `nilaiGempa` untuk 10 lokasi; tsunami menjangkau sesuai `TSUNAMI_KM`; perangkat dengan tiga kecamatan dikirim sekali; peristiwa terlambat 31 menit dilewati; baris tanpa lat atau lon dilewati | `node --test tests/lapor/prabencana_resmi.test.mjs` |
| U6 | Teks: judul dan teks dari baris `peringatan` apa adanya; tsunami berjudul "Info Tsunami BMKG"; isi paling panjang 300 karakter dan dipotong pada batas kata | sama |
| U7 | Erupsi: `gunungapi_ubah` naik memicu, turun tidak; radius 5 km memberi jangkauan 15 km, radius 20 km memberi 30 km, radius kosong memberi 15 km; gunung tanpa koordinat dilewati | sama |
| U8 | Kabar: `dibuat` sama tidak memicu; `dibuat` 31 jam lalu tidak memicu; `"35\|Pacitan"` dipetakan ke `3501`; nama tak dikenal dicatat dan tidak dikirim; satu perangkat dua kab tetap satu pesan per hari; jam tenang menahan | sama |
| U9 | Anggaran: tsunami didahulukan; tidak lebih dari 20 kiriman per menit; anggaran turun bila subrequest invokasi sudah banyak terpakai; jeda per jenis dan jeda global menghentikan kiriman dan mencatat; antrean tidak dipindai ulang (satu kueri penerima per peristiwa) | sama |
| U9a | Simulasi invokasi `CRON_GEMPA` lengkap (gempa, gunung api, peringatan, email EWS tiruan, kiriman resmi) tidak melewati 50 subrequest | `node --test tests/lapor/prabencana_anggaran.test.mjs` |
| U10 | Migrasi 0196 dan 0197 di SQLite di atas semua migrasi sebelumnya, dijalankan dua kali; `jenis_resmi` 8 ditolak; nomor `KG-` salah pola ditolak; hapus `pw_langganan` menghapus baris `pw_langganan_resmi` | `node --test tests/lapor/prabencana_migrasi.test.mjs` |
| U11 | Mode kegiatan: kata "lapor kegiatan" membuka mode, urutan isian, kategori dari berkas beku, "Lainnya", nama orang disamarkan sebelum simpan dan sebelum AI, tidak ada isian korban atau rumah, nomor `KG-` urut harian | `node --test tests/lapor/prabencana_kegiatan.test.mjs` |
| U12 | Meja: daftar memuat `KG-`, saringan Kegiatan, BPBD hanya melihat kab-nya lewat `cakupanMeja` | sama |
| U13 | Kartu gempa: gempa M 7,2 kedalaman 30 km tidak melempar galat (jalur ber-lat/lon); MMI di luar 3 sampai 8 ditulis di luar rentang model; pil hipotesis selalu ada | `node --test tests/lapor/prabencana_kartu.test.mjs` |
| U14 | Syarat tampil kartu: M 5,0 atau gempa yang memicu `peringatan` untuk kab pengguna; tsunami kosong tidak ditulis; halaman `/gempa` tetap memuat `guncangan.js` tanpa galat | sama, dan `python scripts/gempa/uji_js_guncangan.py` |
| U15 | Langganan hanya-resmi (`prakiraan` 0): `jenis` tetap lolos CHECK lama, tidak menerima prakiraan, menerima gempa | `node --test tests/lapor/prabencana_langganan.test.mjs` |
| U16 | Pusat kecamatan: rata-rata pusat desa berawalan kode; kecamatan tanpa desa memberi null dan tidak menerima gempa | sama |
| U17 | Gerbang: tidak ada kata "aman", "bebas bencana", "tidak berisiko", "pelaku", "penyebab", "Pantau Bencana" di berkas layar baru dan teks notifikasi; tidak ada `lat=` di rute baru; tindakan tanpa sumber ditolak | `npm run uji:agen` |
| U18 | Uji lama tetap hijau | `npm run uji:warga`, `node --test tests/lapor/`, `node --test tests/warga/push.test.mjs` |

## Uji manual

| Kode | Langkah | Lulus bila |
| --- | --- | --- |
| M1 | Buka `http://localhost:8800/lapor/` di 360 px, ketuk Pakai lokasi saya, izinkan | Kartu tampil di bawah 3 detik, tanpa geser horizontal, desa benar |
| M2 | Tolak izin GPS, pilih desa lewat pencarian | Pencarian memunculkan desa yang diketik (keluhan InaRISK: pilihan desa tidak muncul) |
| M3 | Ketuk Bukan desa ini | Pencarian terbuka, hasil diganti |
| M4 | Kelola peringatan: centang gempa dan erupsi, matikan prakiraan, simpan, muat ulang | Pilihan tetap |
| M5 | Tiruan lokal baris `peringatan` gempa M 6 dekat kecamatan langganan (`PW_UJI`) | Notifikasi masuk ke perangkat uji dalam 2 menit, klik membuka kartu gempa |
| M6 | Lapor kegiatan dari web dan dari WA uji | Nomor `KG-` diterima, tiket muncul di meja |
| M7 | Kartu gempa saat ada gempa nyata M 5 atau lebih | Teks BMKG sama dengan halaman BMKG |

## Kriteria rilis

- F1: U1 sampai U4, U13, U14, U18 hijau; M1 sampai M3 dan M7 ditinjau pemilik.
- F2: U10 sampai U12 hijau; M6 ditinjau pemilik.
- F3: U5 sampai U9a, U15, U16 hijau; M4, M5 di perangkat uji.
- F4: jawaban Q1 dan Q10; kebijakan privasi diperbarui.
