# Ringkasan untuk Pimpinan

:::kalimat
Sistem ini menerima data curah hujan, lalu langsung menghitung peluang banjir dan status peringatan untuk setiap kecamatan di Indonesia. Cara hitungnya dipelajari dari catatan banjir 2016 sampai 2021, dengan memperhatikan curah hujan, ketinggian tanah, jarak ke sungai, tutupan lahan, dan kondisi lain di tiap kecamatan.
:::

:::kartu
7.270 | kecamatan yang dihitung peluang banjir dan statusnya setiap hari
18 dari 100 | banjir 2022 sampai 2025 terjadi di kecamatan yang hari itu diberi status Siaga oleh sistem ini
10 dari 100 | banjir yang terjadi di kecamatan berstatus Siaga, bila status hanya ditentukan dari jumlah hujan
30 lawan 8 | banjir per 100 kali hujan sangat lebat, di kecamatan dekat sungai dibanding kecamatan yang jauh lebih tinggi dari sungai
:::

## Jawaban singkat

:::temuan
#### 1. Bisa: dari curah hujan langsung keluar peluang dan status
Setiap hari sistem mengambil curah hujan, menggabungkannya dengan kondisi tiap kecamatan, lalu memberi peluang banjir dalam persen dan status Normal, Waspada, Siaga, atau Awas.
#### 2. Lebih tepat daripada melihat hujan saja
Dari 100 banjir, 18 terjadi di kecamatan yang sudah diberi status Siaga oleh sistem ini. Kalau status hanya dari jumlah hujan, hanya 10. Keduanya diuji dengan jumlah kecamatan Siaga yang sama setiap hari, sekitar 180 kecamatan.
#### 3. Hujan sama, risiko berbeda
Kecamatan yang rendah dan dekat sungai jauh lebih mudah banjir. Saat hujan tiga hari lebih dari 200 mm, kecamatan seperti ini banjir 30 kali dari 100, sedangkan kecamatan yang jauh lebih tinggi dari sungai hanya 8 kali.
#### 4. Sudah tampil di dashboard
Peta peluang banjir per kecamatan, status empat hari ke depan, dan grafik peluang banjir tiap kecamatan sudah ada di dashboard prototipe.
:::

## Yang perlu diketahui sebelum dipakai

- Pengujian memakai hujan yang benar-benar turun. Saat dipakai sehari-hari, yang dimasukkan adalah ramalan hujan, jadi hasilnya bisa sedikit kurang tepat.
- Catatan banjir yang dipakai berasal dari berita. Banjir yang tidak diberitakan dianggap tidak terjadi. Karena itu banyak status Siaga terlihat "tidak terbukti", padahal bisa saja banjirnya ada tetapi tidak masuk berita.
- Angka peluang paling tepat dipakai untuk mengurutkan kecamatan mana yang perlu diperhatikan lebih dulu, bukan sebagai angka pasti.

## Langkah berikutnya

:::keputusan
#### Sambungkan ke ramalan hujan harian
Sistem dijalankan otomatis setiap pagi memakai ramalan hujan yang sudah ada di platform, untuk hari ini sampai tiga hari ke depan.
#### Tampilkan berdampingan dengan status yang berlaku
Selama tiga sampai enam bulan, hasil sistem ini tampil di samping status yang sekarang dipakai, lalu dicocokkan dengan banjir yang benar-benar terjadi.
#### Lengkapi catatan banjir
Tambahkan catatan genangan dari citra satelit dan laporan BPBD supaya sistem belajar dari catatan banjir yang lebih lengkap.
:::
