# KEAMANAN-PRIVASI: Lapor Bencana tahap pra-bencana

## Data yang diproses

| Data | Asal | Disimpan | Siapa melihat |
| --- | --- | --- | --- |
| Koordinat GPS untuk F-A | perangkat warga | **Tidak**. Dipakai sekali di memori Worker, tidak dicatat | tidak ada |
| Kode desa hasil F-A | Worker | localStorage perangkat saja | warga itu |
| Endpoint push, kecamatan, `jenis` | perangkat | D1 `pw_langganan` (ada) | sistem; staf hanya angka per kab |
| `jenis_resmi`, `prakiraan`, pusat kecamatan | Worker (pusat dihitung dari kode kecamatan, bukan dari GPS) | D1 `pw_langganan_resmi`, terhapus bersama langganannya | sistem |
| Hash perangkat per peristiwa | Worker | D1 `pw_resmi_kirim` | sistem |
| Laporan kegiatan: lokasi, uraian, foto | pelapor | D1 `lapor_kegiatan`, foto di R2 `lapor/` | staf BNPB, BPBD bila diteruskan |
| Identitas pelapor kegiatan | sesi lapor (ada) | seperti laporan kejadian (D12 induk) | staf |

## Matriks hak

| Aksi | Warga | BPBD | Staf BNPB |
| --- | --- | --- | --- |
| Lihat risiko di lokasi | ya | ya | ya |
| Ubah langganan sendiri | ya | ya | ya |
| Lihat angka langganan per kab | tidak | tidak | ya |
| Jeda kiriman per jenis | tidak | tidak | ya (peran Pusdalops, `src/hak.js`) |
| Kirim laporan kegiatan | ya | ya | ya |
| Lihat laporan kegiatan | hanya miliknya lewat nomor | kab-nya bila diteruskan (`cakupanMeja`) | semua |
| Ubah status laporan kegiatan | tidak | tidak | ya |

## Ancaman dan penangkal

| Ancaman | Penangkal |
| --- | --- |
| Rute risiko dipakai untuk melacak lokasi orang | Tidak ada penyimpanan atau log koordinat; tidak ada kunci perangkat di permintaan; jawaban hanya data publik |
| Koordinat bocor lewat URL, referer, atau log tepi | Koordinat hanya di badan POST; uji gerbang menolak `lat=` di URL rute baru |
| Banjir permintaan rute risiko | `lajuIP` 60 per jam, header `x-pb: 1`, berkas provinsi ditembolok |
| Notifikasi palsu atau salah kirim | Peristiwa hanya dari data yang ditarik Worker sendiri (D1 `peringatan`, `gunungapi_ubah`, aset statis); tidak ada rute yang membuat peristiwa dari masukan luar; jeda staf per jenis |
| Teks notifikasi berisi isi laporan warga | Teks dirakit dari kolom sumber resmi saja; uji teks memeriksa tidak ada kolom laporan |
| Laporan kegiatan memfitnah orang atau badan usaha | Nama orang disamarkan; laporan tidak publik; mesin tidak menulis "pelaku" atau "penyebab"; staf menilai sebelum meneruskan |
| Foto berisi wajah atau pelat kendaraan | Foto hanya untuk staf (Q11 induk); tidak masuk galeri publik |
| Laporan kegiatan dipakai sebagai bukti penegakan hukum tanpa verifikasi | Kalimat tetap di tiket: laporan warga belum terverifikasi |

## Retensi

- `pw_resmi_kirim`: 30 hari, dibersihkan di `bersihSemua` (menit 17).
- `pw_resmi_peristiwa`: 180 hari (kolom `antre` dikosongkan begitu peristiwa selesai).
- `lapor_kegiatan`: **[BAWAAN SEMENTARA]** sama dengan transkrip dan foto laporan warga di paket induk (2 tahun, menunggu pemilik). Sesudah 2 tahun cron menit 17 (`bersihkanLapor`) menghapus foto dari R2 lalu mengosongkan `uraian` dan `foto`; nomor, arah, kategori, wilayah, status, dan waktu tetap. Riwayat status `lapor_kegiatan_riwayat` tidak memuat data pribadi dan tidak dihapus.
- Langganan: aturan PWA (180 hari tanpa kunjungan, 404 dan 410 dihapus).

## Kebijakan privasi

PW-13 (kebijakan privasi peringatan) diperluas dengan: jenis kabar resmi yang bisa dilanggani, bahwa lokasi untuk Risiko di Lokasi Saya tidak disimpan, dan bahwa laporan kegiatan hanya dibaca petugas.

## Repo publik

Tidak ada nomor, kontak, atau data laporan di repo. Uji memakai data rekaan yang ditandai jelas di folder `tests/`, bukan data dummy di layar (aturan pemilik 11 Nov 2026).
