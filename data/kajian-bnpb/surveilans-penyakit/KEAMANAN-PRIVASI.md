# KEAMANAN-PRIVASI: Surveilans penyakit pascabencana

## Klasifikasi data

Hitungan kasus per pos per hari per penyakit per kelompok umur tidak memuat identitas orang, tetapi data kesehatan adalah data spesifik menurut UU 27/2022 (RISET bagian 3, kutipan pasal diverifikasi di SV-00). Di pos kecil, hitungan satu atau dua kasus bisa membuat orang dikenali oleh sesama pengungsi atau petugas. Karena itu kolom dan tampilan dirancang supaya identifikasi tidak mungkin dari sistem ini sendiri, dan risiko sisanya dikurangi dengan hak dan penyamaran.

## Yang tidak pernah disimpan

Nama, NIK, nomor HP, alamat rumah, nomor rekam medis, foto, tanggal lahir, diagnosis per orang, nama dokter atau petugas pelapor (hanya `oleh` identitas akun sistem, tidak tampil ke Pimpinan dan BPBD). Catatan bebas hanya di `sv_diteruskan`, panjang 20 sampai 300, ditolak bila memuat rangkaian angka yang lolos `normalWA` (`src/lifeline.js:17`) dan dibersihkan `bersihNama`.

## Matriks hak

| Peran | Baca kab | Baca pos dan sel kecil asli | Tulis | Catat diteruskan |
| --- | --- | --- | --- | --- |
| Super Admin | semua | ya | ya | ya |
| Pusdalops, Koordalops | semua | ya | ya | ya |
| BPBD | wilayahnya | tidak, "kurang dari 5" (hanya sel yang ia input sendiri tampil asli) | ya, wilayahnya (Q1) | tidak |
| Pimpinan | semua, rincian pos tidak | tidak, "kurang dari 5" | tidak | tidak |
| Publik, mitra, pemirsa, instansi lain | tidak | tidak | tidak | tidak |

Di luar wilayah BPBD dan kejadian yang tidak ada dijawab 404 yang sama byte demi byte (`NO()`). Akun dummy (bila ada) tidak menyentuh baris nyata (`lihatTulis`). Hak ditegakkan di Worker (`src/hak.js`), bukan di tampilan.

## Lokasi dan jalur

D1 saja. Tidak ada R2, tidak ada `public/data`, tidak ada berkas statis, tidak ada ekspor CSV hitungan per pos, tidak ada isi di URL atau di log. Tidak ada kunci API baru. Tidak ada pengiriman ke AI (hitungan dan teks catatan tidak masuk panggilan model apa pun). Tidak ada WA keluar.

## Penyamaran

Satu aturan (ALGORITMA 6, Q7): sel 1 sampai 4 tampil "kurang dari 5" untuk semua peran selain penginput baris itu, Pusdalops, Koordalops, dan Super Admin; BPBD dan Pimpinan ikut disamarkan; 0 tampil 0. Tampilan tidak menghitung dan tidak menampilkan selisih antar sel tersamar (mencegah pengurangan). Hitungan kab berjumlah kurang dari 5 tampil "kurang dari 5". Sinyal dihitung dari angka asli di server tetapi pada peran tersamar label sinyal tampil tanpa angka dasar.

## Penyalahgunaan dan integritas

- Batas laju tulis per akun per jam (pola `ujiLaju`); batas baris per permintaan baca.
- Angka tulis dibatasi 0 sampai 9.999 per sel; tanggal tidak boleh di masa depan.
- Append-only: tidak ada rute ubah atau hapus; koreksi menambah baris; migrasi uji T3 memastikan tidak ada pemicu pengubah.
- `oleh` hanya dari sesi, tidak dari badan.
- Sinyal berlabel perlu dicek, tidak pernah KLB, supaya laporan keliru atau sengaja tidak dapat memicu klaim resmi.
- Ancaman: penginput sah memasukkan angka palsu menaikkan sinyal. Mitigasi: riwayat koreksi dan `oleh` terlihat staf; sinyal hanya saran; tidak ada tindakan otomatis.

## Privasi pelaporan luring

Butir di antrean peramban (`public/inti/antre.js`) berisi hitungan saja dan dihapus dari perangkat setelah terkirim. Perangkat bersama di pos: antrean hanya terbaca lewat sesi penginput; bila sesi habis butir tertahan sampai masuk lagi.

## Retensi

Hitungan agregat tanpa data pribadi disimpan selama kejadian dan arsipnya (Q14). Tinjau ulang sesudah pemilik menilai risiko hitungan per pos kecil.

## Pemeriksa

`security-reviewer` dan `guard-api` pada SV-05 dan SV-06; `migrasi-idempoten` pada SV-01.
