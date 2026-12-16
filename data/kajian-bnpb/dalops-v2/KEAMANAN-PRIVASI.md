# KEAMANAN-PRIVASI: Dalops v2

## Yang berlaku (K4-K7)

| Hal | Aturan |
| --- | --- |
| Hak buka | tidak berubah: `/bnpb/dalops-v2` ikut gerbang halaman Pusdalops yang sama dengan `/bnpb/dalops`; data tetap dijaga tiap `/api/*`. |
| Menu | menu bukan penjaga hak; menu ringkas hanya menyaring jawaban `menuUntuk` per sesi, tidak pernah menambah butir. |
| Penyimpanan peramban | `mp-versi` dan `mp-lain`: hanya pilihan tampilan, tanpa identitas. |
| Server tinjau lokal | hanya nama ringkas dan halaman kembar yang aslinya sudah ada di jawaban produksi. |

## Arsip: rancangan layar peta tunggal (ditolak pemilik K4, tidak berlaku)

| Hal | Aturan |
| --- | --- |
| Hak buka | data hanya dari `/api/dalops/*` yang dijaga `PERAN_DALOPS` (pusdalops, koordalops, pimpinan) di Worker; halaman tanpa sesi menampilkan kartu masuk. Halaman bukan penjaga hak. |
| Tulisan | tidak ada. v2 tidak memanggil POST, PUT, atau DELETE. |
| Data pribadi | tidak ada nama pelapor atau nomor warga. Nomor yang tampil hanya nomor Pusdalops BPBD dari `/data/bpbd.json` (publik). |
| WA | tautan `https://wa.me/?text=` tanpa nomor; staf memilih grup sendiri. Isi pesan dari mesin pesan yang sudah ada; isi berita kabar luar tidak diteruskan. |
| Alamat halaman | hanya pilihan saringan (periode, jenis, kode provinsi, teks cari); tanpa token atau identitas. |
| XSS | teks data lewat `textContent`; tautan berita hanya `http` atau `https`. |
| Penyimpanan peramban | hanya lebar panel. |
