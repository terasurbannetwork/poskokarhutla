# GLOSARIUM: Pantau Kabar

| Istilah | Arti di modul ini |
| --- | --- |
| Pantau Kabar | nama modul `pantau-kabar`: pemantauan kabar kebencanaan dari portal berita dan media sosial; dashboard di `/bnpb/pantau-kabar`, khusus staf (K1). Bukan Pantau Dalops dan bukan Cek Kabar Luar |
| Kabar | satu butir yang ditarik: judul dan cuplikan berita, atau keterangan satu post; disimpan dalam bentuk kabar seragam |
| Bentuk kabar seragam | satu susunan kolom untuk semua sumber (ALGORITMA 1), tabel `kabar` di Mac mini |
| Kabar mentah dan kabar bersih | mentah = sebelum disaring; bersih = lolos saringan dan penggolongan. Keduanya hanya di Mac mini 30 hari; salinan jam kabar bersih di R2 privat tanpa nama akun |
| Saringan | langkah sebelum model: dobel, kata bencana, pengecualian, wilayah, umur 48 jam (ALGORITMA 2) |
| Sinyal | kumpulan kabar dengan jenis bencana dan kabupaten yang sama dalam jendela 3 jam; satuan yang diperiksa piket |
| Jendela 3 jam | rentang dari kabar paling awal sinyal; kabar sesudahnya membuka sinyal baru, kecuali sinyal lama masih menunggu piket |
| Sumber berdiri sendiri | akun atau domain berbeda (`akun_sidik` berbeda) yang mengabarkan kejadian yang sama, tidak saling menyalin; dasar hitung `n_sumber` |
| Kabar ulang | kabar yang hanya membagikan atau mengutip kabar lain; dihitung satu sumber bersama kabar aslinya |
| Laporan langsung | kabar dari orang di lokasi, biasanya dengan foto atau video; bukan kabar ulang, doa, atau komentar |
| `akun_sidik` | sidik satu arah dari nama akun (HMAC dengan garam rahasia) untuk membedakan akun tanpa menyimpan namanya; untuk berita, sidik domain |
| Kandidat kejadian baru | sinyal berstatus "perlu dicek segera" yang tidak cocok dengan kejadian mana pun di Buku Besar Kejadian; satu-satunya jenis yang memicu notifikasi WA (selain pengecualian korban) |
| Kabar pendukung | sinyal yang cocok dengan kejadian terdaftar; tampil di dashboard sebagai tambahan |
| Perlu dicek segera | status sinyal yang memenuhi ambang D7: sedikitnya tiga sumber berdiri sendiri, atau satu media berita ditambah data alam yang cocok; hipotesis sampai uji balik |
| Pantau | status sinyal yang belum memenuhi ambang |
| Benar, Salah, Ganda, Terkonfirmasi | keputusan atau status yang hanya ditetapkan piket (Terkonfirmasi sesudah BPBD atau sumber resmi mengonfirmasi dan kejadian tercatat di Buku Besar) |
| Skor sinyal | bilangan 0 sampai 4 (jumlah syarat terpenuhi) untuk mengurutkan antrean; bukan peluang dan tidak menentukan status |
| Data alam | pengamatan atau peringatan yang sudah ada di sistem untuk kabupaten dan jenis sama (hujan lebat BMKG, titik panas, status gunung api, gempa); bukan kabar |
| Antrean periksa | bagian dashboard berisi sinyal yang menunggu keputusan piket, kandidat kejadian baru di atas |
| Rapor sumber | bagian dashboard: status tiap sumber, tanda hidup, jumlah kabar 24 jam, persen sinyal benar dengan jumlah keputusan |
| Rapor ketepatan | persen sinyal benar per sumber, jenis bencana, dan model, dihitung dari keputusan piket tanpa pelabelan terpisah |
| Piket Pusdalops | petugas Pusdalops yang bertugas 24 jam dan memeriksa sinyal; tanpa verifikator tambahan (K6) |
| Tanda hidup | catatan `pmk/hidup.json` yang ditimpa Mac mini tiap putaran (waktu selesai, jumlah sumber berhasil); basi lebih dari 30 menit = peringatan |
| Pemeriksa tanda hidup | pekerjaan terjadwal GitHub Actions yang gagal bila tanda hidup basi sehingga GitHub mengirim surel |
| Cadangan berita | penarik berita yang sama dijalankan GitHub Actions tiap jam saat Mac mini mati; sinyalnya berlabel "berita saja" |
| Model utama | model bahasa pertama untuk penggolongan, dipilih lewat uji balik |
| Model kedua | model dari pembuat berbeda yang dipakai bila model utama gagal |
| Model lokal | model bobot terbuka sekitar 8 miliar parameter di Mac mini; cadangan tanpa data keluar dan tanpa biaya |
| Penyaring kata saja | lapis terakhir: golongan kasar dari leksikon, tanda "belum digolongkan model" |
| Lapis cadangan | urutan model utama, model kedua, model lokal, penyaring kata |
| Uji balik | pengujian aturan atau model pada data masa lalu (berita arsip lawan logbook Pusdalops) untuk mengukur tertangkap, salah alarm, dan jam lebih awal |
| Kriteria terkunci | kriteria uji ditulis dan dibekukan sebelum model dijalankan pada data uji |
| Hipotesis | angka atau aturan yang belum lulus uji balik; tampil berpil hipotesis |
| Buku Besar Kejadian | daftar kejadian bernomor `KJ-` yang menjadi rujukan semua modul (program Siklus Bencana); pencocoknya satu, `scripts/siklus/pasang.py` |
| Page Public Content Access | izin Meta untuk membaca post publik halaman Facebook yang disebut satu per satu; perlu tinjauan aplikasi dan verifikasi bisnis |
| Halaman media lokal, halaman info daerah | halaman Facebook koran, portal, radio daerah, dan informasi daerah yang dikelola warga; sasaran Facebook (K4). Halaman BPBD dan pemerintah daerah bukan sasaran |
| Kabupaten aktif | kabupaten yang punya peringatan cuaca, sinyal berstatus Pantau atau lebih, atau kejadian aktif di Buku Besar; halaman Facebook-nya ditarik tiap 15 menit |
| OpenRouter | layanan perantara model bahasa dengan satu akun dan satu saldo prabayar; tempat model utama dan model kedua |
| Saldo prabayar | saldo OpenRouter yang diisi paling banyak Rp150.000 per bulan sehingga tagihan tidak melampaui saldo |
| Biaya isi saldo | biaya tambahan sekitar 5,5 persen dari saldo yang dipakai **[BELUM TERVERIFIKASI]** |
| Mac mini | komputer kantor (M4, memori 16 GB) yang menyala 24 jam; menjalankan penarik, pengolah, bot WA, dan pembuat laporan harian |
| launchd | penjadwal bawaan macOS untuk penarik 15 dan 30 menit |
| `pmk_sinyal`, `pmk_keputusan`, `pmk_notif`, `pmk_sumber` | tabel D1 modul (D9); `pmk_keputusan` hanya menambah |
| `wa_antre` | tabel antrean pesan bot WhatsApp; satu-satunya jalur kirim notifikasi |
| Kosong bukan nol | sumber yang gagal atau belum tersambung tampil "gagal ditarik", "menunggu izin", atau "belum tersambung", tidak pernah angka 0 |
| Belum tersambung | keadaan penarik yang belum berjalan karena menunggu keputusan atau izin (Q2) |
| Prototipe | tampilan awal dashboard dengan data contoh dan label "Pratinjau, data contoh" (K8, D13); tidak memanggil API |
| Pita Media sosial | bagian kartu kejadian Alun-alun `/lapor` (paket `kabar-alun`) yang kelak dipasok modul ini dengan jumlah unggahan dan tautan (D15) |
| [BAWAAN SEMENTARA] | nilai yang dipakai sampai pemilik memutuskan; bukan keputusan |
| [BELUM TERVERIFIKASI] | rincian dari naskah yang belum dicocokkan dengan sumber resmi |
