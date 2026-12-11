# DESIGN-SYSTEM: Dalops v2

## Yang berlaku (K4-K7)

Tanpa gaya baru. Panel kiri memakai komponen panel Pusdalops yang sudah ada (`public/inti/dasbor.css`, `public/bnpb/menu_pusdalops.css`):

| Bagian | Komponen |
| --- | --- |
| Kepala grup ringkas | `.db-nav-g` (pil biru muda berikon, sama dengan kepala "Pembaruan data") |
| Butir | `.db-nav-b` berikon, aktif `aria-current` navy |
| Halaman lain | `details.mp-g` + `summary.mp-g-kepala` dengan panah, isi `.mp-anak` bergaris kiri; kepala grup di dalamnya `.db-nav-g` |
| Layar sempit | menu atas `.mp-menu` dan deret `.mp-sub` yang sudah ada |

Halaman Pantau Dalops tidak berubah sama sekali (K4).

## Arsip: rancangan layar peta tunggal (ditolak pemilik K4, tidak berlaku)


Token dari `public/inti/tema.css`; gaya halaman di `public/bnpb/dalops_v2.css` berawalan `dv-`, tanpa literal warna (gerbang `tests/agen/gerbang-token-warna.test.mjs`). Warna di MapLibre dibaca dari token lewat kanvas (MapLibre tidak mengurai oklch).

## 1. Tata letak (lebar 901 px ke atas)

```
| menu Pusdalops | bilah kontrol: Periode | Jenis (chip) | Provinsi | Cari | Data Bencana  Unduh |
|                | +-- panel (tarik) --+                                                    |
|                | | ubin 3 x 2        |              PETA PENUH                            |
|                | | Berlangsung | Perlu ditanya | Prakiraan |                           |
|                | | daftar ...        |                                     [legenda]     |
|                | +-------------------+                                                    |
```

- Bilah kontrol di atas peta, tidak berpindah: baris pertama Periode, Provinsi, Cari, Data Bencana, Unduh Excel (melipat bila sempit); baris kedua chip Jenis. Segmen Periode dan chip Jenis penuh lebar bagiannya, rata, berikon (aturan pemilik 30 Okt 2026). Chip Jenis dua baris: nama pendek di atas, hitungan di bawah; nama lengkap di `aria-label` dan `title`.
- Panel mengambang di kiri peta, lebar bawaan `clamp(380px, 46%, 520px)`, bisa ditarik dari 380 px sampai 60 persen lebar peta lewat `inti/tarik_lebar.js` (kunci `dalops-v2`), lebar diingat di `localStorage`.
- Legenda kartu putih di tengah bawah peta (pemilik 1 Des 2026: legenda rata tengah).
- Di bawah 901 px: bilah kontrol melipat (Provinsi dan Cari penuh lebar, chip Jenis dua kolom), peta 55vh, panel di bawah peta penuh lebar. Di bawah 521 px: segmen Periode tanpa ikon, kolom Bencana hanya ikon (nama tetap terbaca pembaca layar).

## 2. Unsur

| Unsur | Bentuk |
| --- | --- |
| Ubin | angka besar, label kecil di bawahnya, ikon polos tanpa kotak; "belum dilaporkan" abu |
| Tab panel | tiga tombol penuh lebar berikon dengan angka hitungan |
| Baris daftar | tabel `.dv-tabel` kepala navy rata tengah, kolom label rata kiri, kolom lain rata tengah |
| Chip jenis | ikon jenis dan nama, warna `--kat-*` |
| Chip alasan | latar pudar warna `--warn`, `--bad`, atau `--info` |
| Rincian | kepala nama kab dan tombol Kembali; kartu-kartu kecil tanpa garis aksen samping atau atas |
| Tombol WA | ikon WhatsApp polos, `aria-label` lengkap |

## 3. Warna peta

- Kab/kota berlangsung: isi warna jenis (`--kat-banjir`, `--kat-longsor`, `--kat-karhutla`, `--kat-gempa`, `--kat-cuaca`, `--kat-kering`, `--kat-gelombang`, `--kat-lain`), kelegapan 0,7.
- Kab/kota selesai: warna jenis kelegapan 0,2, garis tipis.
- Gunung api: lingkaran warna level, lihat tabel skala level di bawah.

| Skala | Level 1 | Level 2 | Level 3 | Level 4 |
| --- | --- | --- | --- | --- |
| Gunung api (PVMBG) | Normal, tidak digambar | Waspada `--f1` | Siaga `--f2` | Awas `--f3` |
| Prakiraan Centurisk97 | Waspada `--f1` | Siaga `--f2` | Awas `--f3` | tidak ada |
- Disorot: garis `--brand` tebal 2.

## 4. Teks

Kalimat utuh, tanpa titik tengah sebagai pemisah, tanpa huruf kapital semua, tanpa kalimat kesimpulan di kepala kartu (AGENTS 3.5). Prakiraan berpil "Prakiraan Centurisk97, bukan pernyataan BMKG".
