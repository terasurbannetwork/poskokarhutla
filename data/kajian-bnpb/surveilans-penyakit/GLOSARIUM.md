# GLOSARIUM: Surveilans penyakit pascabencana

| Istilah | Arti di dokumen ini |
| --- | --- |
| Surveilans | Pengumpulan hitungan kasus yang berkelanjutan untuk melihat perubahan dari waktu ke waktu. Di sini hanya hitungan, tanpa data perorangan. |
| Sinyal | Hasil mesin berupa saran "perlu dicek". Bukan diagnosis, bukan penetapan, bukan status resmi. |
| KLB (kejadian luar biasa) | Status yang ditetapkan pejabat kesehatan menurut peraturan. Tidak pernah disimpan atau ditulis oleh sistem ini. |
| Pos | Tempat pelaporan di pengungsian (pos kesehatan, tenda layanan), dikenali lewat kode titik `TP-` meja pengungsi atau nama. |
| Faskes sekitar | Puskesmas, rumah sakit, atau klinik di kab terdampak yang rekapnya dimasukkan sebagai sumber `faskes`. |
| Sumber | `pos`, `faskes`, atau `skdr`. Tidak pernah dijumlah atau disamakan. |
| SKDR | Sistem Kewaspadaan Dini dan Respons milik Kemenkes. Aksesnya butuh izin dan belum diasumsikan (Q2). |
| Diare akut | Buang air besar cair berulang; satu dari empat penyakit. Definisi kasus yang dipakai penginput ditulis di layar sesudah SV-00. |
| ISPA | Infeksi saluran pernapasan akut. |
| DBD | Demam berdarah dengue. |
| Leptospirosis | Penyakit akibat bakteri dari air atau tanah yang tercemar urine hewan, relevan pascabanjir. |
| Kasus baru | Kasus yang pertama kali dilaporkan pada hari itu di pos itu. |
| Nihil | Pelaporan sengaja bernilai nol. Berbeda dari belum lapor. |
| Belum lapor | Tidak ada baris untuk pos dan hari itu. Tidak dihitung nol. |
| Cakupan | Pos yang melapor dibanding pos terbuka pada hari itu. |
| Jendela pantau | Rentang sejak tanggal mulai kejadian (bawaan delapan minggu, Q4). |
| B3 | Jumlah kasus tiga hari terakhir untuk satu kab, penyakit, dan sumber. |
| D3 | Dasar: rata-rata harian pada tujuh hari sebelum jendela baru, dikali tiga. |
| S7 | Jumlah kasus tujuh hari terakhir untuk penyakit jarang. |
| Penyamaran sel kecil | Angka 1 sampai 4 tampil "kurang dari 5". |
| Laju per 1.000 jiwa | Kasus tujuh hari dibagi jumlah jiwa pos kali seribu; hanya bila jumlah jiwa ada. |
| Hipotesis | Label bahwa ambang atau sinyal belum bersumber resmi dan belum lolos uji balik. |
| Gerbang tampil | Aturan `scripts/umum/gerbang.py`: sinyal tampil tanpa pil hipotesis hanya bila menang lawan pembanding sederhana. |
| Persistensi dan klimatologi | Dua pembanding sederhana di `scripts/umum/pembanding.py`: minggu sebelumnya, dan rata-rata historis. |
| Lifeline faskes | Status layanan fasilitas kesehatan per kab per kejadian di `data/kajian-bnpb/lifeline/`. Hanya dibaca. |
| Diteruskan | Catatan staf bahwa angka telah disampaikan ke dinas kesehatan di luar sistem. |
| Append-only | Baris tidak diubah atau dihapus; koreksi menambah baris. |
