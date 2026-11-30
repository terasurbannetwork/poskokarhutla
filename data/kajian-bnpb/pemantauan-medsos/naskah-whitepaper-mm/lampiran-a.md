# Lampiran A. Ringkasan Rencana Anggaran Biaya dan Glosarium

## A.1 Rencana anggaran biaya

Semua angka dalam rupiah, dibulatkan ke ribuan, dengan kurs Rp16.500 per dolar Amerika Serikat. Harga model dibaca dari daftar model OpenRouter pada 26 November 2026 dan wajib diperiksa ulang saat saldo diisi. Hitungan memakai 3.000 kabar per hari yang lolos penyaring kata, yang masih perkiraan.

Tabel A.1. Biaya model bahasa per bulan menurut model

| Model | Biaya per bulan (Rp) | Catatan |
| --- | ---: | --- |
| Qwen3.7 Flash | 24.000 | Termurah; mode nalar dimatikan |
| gpt-oss-120b | 43.000 | Bobot terbuka |
| Gemma 4 26B | 54.000 | Bobot terbuka |
| DeepSeek V4.1 Flash | 95.000 | Dipakai sebagai batas atas anggaran |
| GLM-5.3 Flash | 106.000 | Versi antrean lebih lambat |
| Claude Haiku 5.5 (pembanding) | 79.000 | Dengan cache instruksi |

Sumber: daftar model OpenRouter, dibaca 26 November 2026; perhitungan kajian pendamping.

Tabel A.2. Rencana anggaran biaya

| Butir | Per bulan | Sekali di awal |
| --- | ---: | ---: |
| Penggolongan dengan model murah (batas atas: DeepSeek V4.1 Flash) | 95.000 | 0 |
| Ringkasan kandidat kejadian baru | 3.000 | 0 |
| Biaya isi saldo OpenRouter [BELUM TERVERIFIKASI] | 5.000 | 0 |
| Uji balik lima model pada contoh 50.000 kabar arsip | 0 | 178.000 |
| Mac mini, Cloudflare paket gratis, GitHub Actions, bot WhatsApp, piket | 0 | 0 |
| Cadangan 10 persen | 10.000 | 0 |
| Jumlah | 113.000 | 178.000 |
| Jumlah tahun pertama (12 bulan ditambah biaya sekali) | 1.534.000 | |

Sumber: perhitungan kajian pendamping, Lampiran A.

Pengembangan dikerjakan swakelola oleh Tim Sus IT BNPB. X tidak dianggarkan karena ditunda. Saldo OpenRouter prabayar diisi paling banyak Rp150 ribu per bulan sehingga tagihan tidak dapat melampaui saldo, dan uji balik memakai saldo terpisah.

## A.2 Glosarium

| Istilah | Arti |
| --- | --- |
| API | Pintu akses resmi yang disediakan platform supaya program lain dapat mengambil data secara teratur dan sesuai aturan platform |
| Buku Besar Kejadian | Daftar kejadian bencana bernomor di sistem Centurisk97 yang menjadi rujukan semua modul |
| Cache | Simpanan sementara di penyedia model bahasa untuk instruksi yang sama di tiap permintaan, sehingga ditagih 10 persen dari harga biasa |
| Cek Kabar Luar | Modul sistem Centurisk97 yang memeriksa berita dan data alam untuk kejadian yang belum dilaporkan selesai |
| GDELT | Proyek terbuka yang memantau berita dunia dalam 65 bahasa dan memperbaruinya tiap 15 menit |
| GitHub Actions | Layanan GitHub untuk menjalankan program terjadwal; gratis untuk repositori publik |
| Hoaks | Kabar bohong yang sengaja atau tidak sengaja disebarkan |
| *Hotspot* | Titik panas yang dideteksi satelit, dipakai sebagai petunjuk kebakaran hutan dan lahan |
| Kabar ulang | Kabar yang hanya membagikan ulang kabar orang lain, bukan laporan dari lokasi |
| Laporan langsung | Kabar dari orang yang melihat atau mengalami kejadian, biasanya dengan foto atau video dari lokasi |
| Model bahasa | Program kecerdasan buatan yang membaca teks dan dapat diminta menggolongkan atau meringkasnya |
| Model lokal | Model bahasa yang dijalankan langsung di Mac mini kantor, tanpa mengirim teks ke luar |
| OpenRouter | Layanan perantara yang menyediakan banyak model bahasa dari berbagai pembuat dengan satu akun dan satu saldo prabayar |
| Real time | Bekerja hampir seketika; di sini berarti jeda 15 sampai 30 menit dari kabar terbit sampai muncul di layar piket |
| RSS | Berkas daftar artikel terbaru yang disediakan portal berita untuk dibaca program secara otomatis |
| Sinyal kejadian | Kumpulan kabar dengan jenis bencana dan kabupaten yang sama dalam jendela 3 jam, yang perlu diperiksa piket |
| Tagar | Kata berawalan tanda pagar (#) yang dipakai di media sosial untuk menandai topik |
| Tanda hidup | Catatan singkat yang dikirim penarik tiap putaran untuk menunjukkan bahwa penarik masih berjalan |
| Token | Satuan potongan teks yang dipakai model bahasa untuk menghitung panjang masukan, keluaran, dan biaya |
| Uji balik | Pengujian aturan pada data masa lalu untuk melihat seberapa sering aturan itu benar dan salah |
