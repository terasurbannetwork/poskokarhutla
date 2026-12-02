# PRD: Lapor Bencana tahap pra-bencana

## Tujuan

Warga punya alasan membuka Lapor Bencana sebelum kejadian: tahu bahaya di tempatnya, menerima kabar resmi gempa, tsunami, erupsi, dan laporan harian di kab/kotanya, dan bisa melaporkan kegiatan atau kondisi yang menaikkan atau menurunkan risiko.

## Pengguna

| Peran | Bisa |
| --- | --- |
| Warga | Melihat risiko di lokasinya, kartu gempa terbaru, berlangganan notifikasi, melapor kegiatan |
| Petugas BPBD | Seperti warga; menerima laporan kegiatan yang diteruskan staf |
| Staf BNPB (Pusdalops) | Membaca dan menindaklanjuti laporan kegiatan di meja, melihat angka langganan per jenis, menjeda pengiriman per jenis |

## Fitur

| F | Fitur | Kriteria terima |
| --- | --- | --- |
| F-A1 | Kartu "Risiko di lokasi saya" di beranda `/lapor` | Tombol Pakai lokasi saya meminta GPS sesudah ketukan; tanpa izin, pengguna memilih desa lewat pencarian wilayah |
| F-A2 | Bagian "Bahaya di desa ini" | Enam bahaya hidromet: rendah, sedang, tinggi, atau belum terukur; sumber "Kelas bahaya desa, InaRISK BNPB" dan tanggal tarik |
| F-A3 | Bagian "Risiko kabupaten/kota (IRBI)" | Gempa bumi, tsunami, gunung api; kelas dari `InariskHitung.kelas`; terpisah dari bagian desa |
| F-A4 | Gunung api terdekat | Nama, level PVMBG terkini, jarak garis lurus, radius rekomendasi atau "belum tercantum"; hanya bila dalam 50 km |
| F-A5 | Tindakan yang dianjurkan | Butir `sebelum[]` dari `edukasi.json` untuk bahaya desa sedang dan tinggi, satu baris sumber per topik; paling banyak 3 butir per bahaya, sisanya di Lihat semua; di belakang bendera `PI_TINDAKAN` sampai Q13 dijawab |
| F-A6 | Desa yang dikenali | Nama desa, kecamatan, kab ditampilkan; tombol Bukan desa ini membuka pencarian |
| F-B1 | Jenis langganan Gempa dan tsunami, Erupsi gunung api | Kotak centang di kartu kelola peringatan; prakiraan bisa dimatikan sehingga langganan hanya berisi kabar resmi |
| F-B2 | Notifikasi gempa dan tsunami | Dikirim dari baris `peringatan` BMKG atau InaTEWS ke langganan dalam radius `nilaiGempa`; median 2 menit dari baris tertulis sampai layanan push menerima, untuk 20 penerima pertama |
| F-B3 | Notifikasi erupsi | Dikirim saat level naik, ke langganan dalam radius rekomendasi plus 10 km (paling sedikit 15 km) |
| F-B4 | Klik notifikasi | Membuka `/lapor/?dari=gempa&id=<id>` atau `?dari=gunungapi&nama=<nama>` dan kartu terkait |
| F-C1 | Kartu layanan "Lapor kegiatan" di web dan kata "lapor kegiatan" di WA | Membuka mode kegiatan |
| F-C2 | Isian kegiatan | Arah (menaikkan atau menurunkan risiko), kategori dari 20 kategori InaRISK, lokasi, waktu atau "sudah lama", uraian, foto, pihak yang sudah dihubungi |
| F-C3 | Tiket `KG-DDMMYY-NN` | Teks rapi ke pelapor, status tiket, tanpa PDF pada rilis pertama |
| F-C4 | Meja | Saringan Kegiatan, ikon sendiri, rincian, ubah status, teruskan ke BPBD |
| F-D1 | Kartu gempa terbaru | Muncul bila ada gempa BMKG M 5,0 atau lebih dalam 24 jam, atau gempa yang memicu peringatan di kab pengguna |
| F-D2 | Status tsunami | Teks BMKG apa adanya; kosong tidak ditulis |
| F-D3 | Perkiraan guncangan di lokasi | Kalimat skala MMI dan pil hipotesis |
| F-D4 | Tautan peta guncangan BMKG | Membuka gambar BMKG di tab baru |
| F-E1 | Jenis langganan Kabar resmi harian | Mati bawaan; menyala oleh pengguna |
| F-E2 | Notifikasi kabar harian | Satu per hari bila ada kejadian baru di kab langganan, ditahan jam tenang, tidak dikirim dari berkas lebih tua dari 30 jam |
| F-S1 | Kendali staf | Angka langganan per jenis per kab (tanpa identitas), riwayat peristiwa resmi beserta hasil kirim, tombol jeda per jenis |

## Persyaratan mutu

- Kartu F-A tampil paling lama 3 detik sesudah izin GPS di jaringan 4G (rute satu permintaan, berkas provinsi ditembolok di Worker).
- Tidak ada geser horizontal di 360 px; kartu F-A berupa daftar tanpa peta, sehingga tidak ada peta putih seperti keluhan InaRISK.
- Kalimat tanpa negasi ganda.
- Satu invokasi cron gempa tidak melewati 50 subrequest.

## Larangan

- Tidak menulis "aman", "bebas bencana", "tidak berisiko", "pelaku", "penyebab", atau "Pantau Bencana".
- Tidak ada tindakan buatan AI; hanya butir bersumber.
- Tidak menyimpan GPS pengguna; tidak ada koordinat di URL.
- Laporan kegiatan tidak publik, tidak membuat kejadian, tidak masuk Buku Besar.
- Perkiraan guncangan tidak pernah ditulis sebagai pernyataan BMKG dan tidak dipakai memilih penerima notifikasi.
- Status tsunami hanya dari BMKG.
