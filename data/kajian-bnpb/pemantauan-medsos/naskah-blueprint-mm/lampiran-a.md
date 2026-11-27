# Lampiran A. Glosarium, Contoh Keluaran, dan Ringkasan Biaya

## A.1 Glosarium

Tabel A.1. Istilah yang dipakai dalam blueprint

| Istilah | Arti |
| --- | --- |
| API | Pintu akses resmi yang disediakan platform supaya program lain dapat mengambil data secara teratur dan sesuai aturan platform |
| Basis data berkas (SQLite) | Basis data yang tersimpan sebagai satu berkas di komputer; dipakai di Mac mini untuk kabar dan status sumber |
| Batas belanja | Angka tagihan tertinggi per bulan yang dikunci di akun penyedia; bila tercapai, layanan berhenti sampai bulan berikutnya |
| Buku Besar Kejadian | Daftar kejadian bencana bernomor di sistem Centurisk97 yang menjadi rujukan semua modul |
| Cek Kabar Luar | Modul sistem Centurisk97 yang memeriksa berita dan data alam untuk kejadian yang belum dilaporkan selesai |
| Cloudflare D1 | Basis data yang dipakai Worker sistem Centurisk97; di sini hanya untuk sinyal, keputusan piket, notifikasi, dan ringkasan status sumber |
| Cloudflare R2 | Penyimpanan berkas privat Cloudflare; di sini untuk ringkasan sinyal dan tanda hidup |
| Cloudflare Worker | Program di server Cloudflare yang melayani dashboard dan menerima sinyal dari Mac mini |
| GDELT | Proyek terbuka yang memantau berita dunia dalam 65 bahasa dan memperbaruinya tiap 15 menit |
| GitHub Actions | Layanan GitHub untuk menjalankan program terjadwal; gratis tanpa batas menit untuk repositori publik |
| Hoaks | Kabar bohong yang sengaja atau tidak sengaja disebarkan |
| *Hotspot* | Titik panas yang dideteksi satelit, dipakai sebagai petunjuk kebakaran hutan dan lahan |
| JSON terstruktur | Keluaran model bahasa yang selalu memuat kolom yang sama, sehingga dapat disimpan dan dihitung |
| Kabar ulang | Kabar yang hanya membagikan ulang kabar orang lain, bukan laporan dari lokasi |
| Laporan langsung | Kabar dari orang yang melihat atau mengalami kejadian, biasanya dengan foto atau video dari lokasi |
| launchd | Penjadwal bawaan macOS yang menjalankan penarik di Mac mini tiap 15 atau 30 menit |
| Model bahasa | Program kecerdasan buatan yang membaca teks dan dapat diminta menggolongkan atau meringkasnya |
| Model bobot terbuka | Model bahasa yang berkasnya dibagikan pembuatnya, sehingga dapat dijalankan di komputer sendiri tanpa biaya per token |
| Model lokal | Model bahasa sekitar 8 miliar parameter yang dijalankan langsung di Mac mini kantor, tanpa mengirim teks ke luar |
| OpenRouter | Layanan perantara yang menyediakan ratusan model bahasa dari banyak pembuat dengan satu akun dan satu saldo prabayar |
| Page Public Content Access | Izin Meta untuk membaca post publik dari halaman Facebook yang disebut satu per satu |
| Real time | Bekerja hampir seketika; di blueprint ini berarti jeda 15 sampai 30 menit dari kabar terbit sampai muncul di layar piket |
| RSS | Berkas daftar artikel terbaru yang disediakan portal berita untuk dibaca program secara otomatis |
| Sidik akun | Kode satu arah yang dibuat dari nama akun; dapat membedakan akun tanpa dapat dikembalikan menjadi nama akun |
| Sinyal kejadian | Kumpulan kabar dengan jenis bencana dan kabupaten yang sama dalam jendela 3 jam, yang perlu diperiksa piket |
| Tagar | Kata berawalan tanda pagar (#) yang dipakai di media sosial untuk menandai topik |
| Tanda hidup | Catatan singkat yang dikirim penarik tiap putaran untuk menunjukkan bahwa penarik masih berjalan |
| Token | Satuan potongan teks yang dipakai model bahasa untuk menghitung panjang masukan, keluaran, dan biaya |
| Uji balik | Pengujian aturan pada data masa lalu untuk melihat seberapa sering aturan itu benar dan salah |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

## A.2 Contoh bentuk keluaran penggolongan

Contoh berikut hanya menunjukkan bentuk kolom; isinya ilustrasi dan bukan data nyata. Satu permintaan memuat sampai 20 kabar dan model mengembalikan satu objek per kabar dengan kolom yang sama (Tabel 5.2). Kabar dikirim dengan id kabar, teks, dan wilayah; tanpa nama akun dan tanpa tautan.

```json
{
  "hasil": [
    {
      "id": "a41f09",
      "relevan": true,
      "jenis_bencana": "banjir",
      "laporan_langsung": true,
      "kejadian_baru": "ya",
      "wilayah_teks": "Kabupaten Bekasi",
      "korban_disebut": false,
      "pengungsian_disebut": false,
      "kebutuhan": ["perahu"]
    },
    {
      "id": "c77d2e",
      "relevan": false,
      "jenis_bencana": null,
      "laporan_langsung": false,
      "kejadian_baru": "tidak_jelas",
      "wilayah_teks": null,
      "korban_disebut": false,
      "pengungsian_disebut": false,
      "kebutuhan": []
    }
  ]
}
```

Tabel A.2. Pemeriksaan keluaran sebelum disimpan

| Pemeriksaan | Bila gagal |
| --- | --- |
| Setiap id masukan punya tepat satu objek keluaran | Permintaan diulang sekali; bila tetap gagal, kabar yang kurang diteruskan ke lapis cadangan berikutnya |
| `jenis_bencana` ada di registri bencana sistem atau kosong | Nilai dikosongkan dan kabar ditandai untuk ditinjau |
| `kejadian_baru` salah satu dari ya, tidak, tidak_jelas | Nilai diganti tidak_jelas |
| Kolom angka atau daftar tidak diisi dari luar teks kabar | Nilai dibuang; kolom kosong tidak pernah menjadi nol |

Sumber: rancangan Tim Ahli dan Tim Sus IT BNPB.

## A.3 Ringkasan biaya

Semua angka dalam rupiah, dibulatkan ke ribuan, dengan kurs Rp16.500 per dolar Amerika Serikat dan harga model dari daftar model OpenRouter pada 26 November 2026. Dasar hitung: 3.000 kabar per hari yang lolos penyaring kata (perkiraan), 20 kabar per permintaan, sehingga 4.500 permintaan per bulan, tiap permintaan 5.500 token masukan dan 1.200 token keluaran. Harga wajib diperiksa ulang saat saldo diisi. Rincian lengkap ada di Lampiran A Kajian Pemantauan Kabar Kebencanaan.

Tabel A.3. Biaya penggolongan 3.000 kabar per hari per model

| Model | Biaya per bulan (Rp) | Biaya uji balik pada contoh 50.000 kabar (Rp) |
| --- | ---: | ---: |
| Qwen3.7 Flash | 24.000 | 13.000 |
| gpt-oss-120b | 43.000 | 24.000 |
| Gemma 4 26B | 54.000 | 30.000 |
| DeepSeek V4.1 Flash | 95.000 | 53.000 |
| GLM-5.3 Flash | 106.000 | 59.000 |
| Jumlah uji balik lima model | | 178.000 |

Sumber: perhitungan Kajian Pemantauan Kabar Kebencanaan, Lampiran A.

Tabel A.4. Biaya rutin dan biaya sekali

| Butir | Per bulan | Sekali di awal |
| --- | ---: | ---: |
| Penggolongan dengan model murah (batas atas: DeepSeek V4.1 Flash) | 95.000 | 0 |
| Ringkasan kandidat kejadian baru, model yang sama | 3.000 | 0 |
| Biaya isi saldo OpenRouter | 5.000 | 0 |
| Uji balik lima model pada contoh 50.000 kabar arsip | 0 | 178.000 |
| Mac mini, Cloudflare paket gratis, GitHub Actions, bot WhatsApp, piket | 0 | 0 |
| Cadangan 10 persen | 10.000 | 0 |
| Jumlah | 113.000 | 178.000 |
| Jumlah tahun pertama (12 bulan ditambah biaya sekali) | 1.534.000 | |

Sumber: perhitungan Kajian Pemantauan Kabar Kebencanaan, Lampiran A. Biaya isi saldo sekitar 5,5 persen dari saldo yang dipakai [BELUM TERVERIFIKASI].

Bila uji balik memilih Qwen3.7 Flash, biaya rutin turun menjadi sekitar Rp29 ribu per bulan. Saat bencana besar jumlah kabar dapat naik beberapa kali lipat; bila rata-rata sebulan menjadi 10.000 kabar per hari, biaya penggolongan menjadi sekitar Rp317 ribu. Pengembangan dikerjakan swakelola oleh Tim Sus IT BNPB dan tidak dihitung sebagai biaya tambahan. X tidak dianggarkan karena ditunda (Subbab 3.5).

## A.4 Batas tagihan

1. Saldo OpenRouter prabayar diisi paling banyak Rp150 ribu per bulan, sehingga tagihan tidak dapat melampaui saldo.
2. Bila saldo habis, sistem pindah ke model lokal di Mac mini dan tidak pernah pindah otomatis ke layanan berbayar lain.
3. Uji balik dijalankan dengan saldo terpisah sebesar Tabel A.3, sehingga tidak memakan saldo operasi bulanan.
