# DESAIN-TEKNIS: Dalops v2

## Yang berlaku (K4-K7)

| Berkas | Pemilik | Perubahan |
| --- | --- | --- |
| `src/dalops.js` | warga-api | `GET /bnpb/dalops-v2` menyajikan `dalops.html` (opsi sama dengan v1) |
| `src/peta_situs.js` | warga-api | entri "Pantau Dalops v2", `RINGKAS` (12 butir), `HALAMAN_KEMBAR`, `ringkas` di entri staf |
| `src/worker.js` | warga-api | `petaSitus` meneruskan `ringkas` hanya di pintu staf |
| `src/gerbang_halaman.js` | warga-api | `dalops-v2` ikut gerbang halaman Pusdalops dan tab pemirsa `pusdalops` |
| `public/bnpb/menu_pusdalops.js` | ruang-bnpb | mode v2 (`mp-versi`), `gambarRingkas`, "Halaman lain", menu atas ringkas |
| `scripts/agents/tinjau_lokal.mjs` | mekanik-mesin | `tempelMenuLokal`, berkas HTML halaman kembar |
| `tests/agen/gerbang-peta-situs.test.mjs`, `tests/agen/gerbang-tinjau-lokal.test.mjs`, `tests/warga/peta_situs_api.test.mjs` | penulis-gerbang, warga-api | batas 12 butir, kunci `ringkas`, penempel menu lokal |

Penyimpanan peramban: `localStorage` `mp-versi` ("2" atau tidak ada), `sessionStorage` `mp-lain` (lipatan "Halaman lain"). Tanpa rute API baru, tanpa D1, tanpa tulisan.

Berkas layar peta tunggal (`dalops-v2.html`, `dalops_v2.js`, `dalops_v2_hitung.js`, `dalops_v2.css`, `tests/bnpb/dalops_v2.test.mjs`) tidak dimuat siapa pun dan menunggu Q8.

## Arsip: rancangan layar peta tunggal (ditolak pemilik K4, tidak berlaku)


## Berkas

| Berkas | Isi | Pemilik |
| --- | --- | --- |
| `public/bnpb/dalops-v2.html` | kerangka halaman, urutan skrip | `ruang-bnpb` |
| `public/bnpb/dalops_v2.js` | kerangka, muat data, peta, panel, rincian | `ruang-bnpb` |
| `public/bnpb/dalops_v2_hitung.js` | fungsi murni: baris lintas jenis, urut, ubin, antrean, prakiraan, saring, alamat | `ruang-bnpb` |
| `public/bnpb/dalops_v2.css` | gaya `dv-*` dari token | `ruang-bnpb` |
| `tests/bnpb/dalops_v2.test.mjs` | uji node fungsi murni | `ruang-bnpb` |
| `src/dalops.js` | satu rute `GET /bnpb/dalops-v2` lewat `halamanBnpbPublik` | `warga-api` |
| `src/peta_situs.js` | satu entri registri grup pantau | `warga-api` |

Berkas Dalops lama (`dalops.html`, `dalops.js`, `dalops.css`, modul `dalops_*`) tidak diubah, kecuali satu ekspor tambahan `pesanWA` di `window.DalopsKarhutla` supaya v2 memakai pesan karhutla yang sama (perilaku lama tetap).

## Skrip yang dimuat (urutan)

`menu_pusdalops.js`, `maplibre-gl.js`, `inti/tarik_lebar.js` (`TarikLebar.pasang`, kunci `dalops-v2`), `inti/format.js`, `inti/tip.js`, `bnpb/wilayah.js` (`h`, `ikon`, `F`, `PROV`), `prediksi/besok_inti.js` (`Besok.levelSel`), `bnpb/dalops_hitung.js`, `bnpb/dalops_prakiraan.js` (`prediksi()`), `bnpb/dalops_karhutla.js` (`rakit`, `perluDitanya`, `pesanWA`), `bnpb/dalops_v2_hitung.js`, `bnpb/dalops_v2.js`.

## Data (semua GET, sudah dipakai Dalops lama)

| Sumber | Dipakai untuk |
| --- | --- |
| `/api/dalops/<jenis>` x 9 (staf, R2) | baris logbook dan kabar BPBD karhutla |
| `/data/peta_karhutla_kab.json` | baris karhutla satelit |
| `/banjir/data/gunungapi_status.json` | baris gunung api |
| `/prediksi/data/prediksi.json` | tab Prakiraan |
| `/data/bpbd.json` | kontak Pusdalops BPBD di rincian |
| `/geo/provinsi.json`, `/geo/kabupaten/<prov>.json` | batas wilayah peta |

## Kunci wilayah

`kab_kode` = `"<kode prov>|<nama kab>"`, sama untuk logbook, karhutla satelit, prakiraan, dan peta (`prov + "|" + properties.kab`).
- Kejadian logbook yang menyebut beberapa kab/kota memakai kode pertama dari `H.kelompok` untuk peta dan rincian, sama dengan Dalops lama.
- Baris tingkat provinsi (`"<kode>|(provinsi)"`) dan baris tanpa kode tidak dihitung di ubin Kab/kota berlangsung dan tidak diwarnai di peta (`kabSah`); barisnya tetap tampil di daftar.
- Kunci baris daftar = `"<jenis>|<kunci kelompok atau kab_kode>"`, unik lintas jenis (banjir dan longsor di kab yang sama tidak bertabrakan).

## Berkas di luar layar yang ikut berubah

| Berkas | Perubahan | Pemilik |
| --- | --- | --- |
| `src/dalops.js` | rute `GET /bnpb/dalops-v2` | `warga-api` |
| `src/peta_situs.js` | entri registri "Pantau Dalops v2" (ikon `pin`, grup pantau) | `warga-api` |
| `src/gerbang_halaman.js` | `MENU_PUSDALOPS` dan `HALAMAN_PUSDALOPS` menerima `dalops-v2`, hak sama dengan `dalops` | `warga-api` |
| `tests/warga/command_center.test.mjs`, `tests/warga/pemirsa_pusdalops.test.mjs` | hak buka `/bnpb/dalops-v2` per peran | `warga-api` |
| `tests/agen/gerbang-kartu-std.test.mjs`, `tests/agen/fixtures/kartu_std.mjs` | layar v2 masuk `LAYAR` dan `WAJIB_BERSIH` | `penulis-gerbang` |
| `public/bnpb/dalops_karhutla.js` | ekspor `pesanWA` | `ruang-bnpb` |

## Salinan sementara

`kurangBaris` (daftar data yang belum ada per baris) dan `kontak` (Pusdalops BPBD dari `/data/bpbd.json`) di `dalops_v2_hitung.js` adalah salinan aturan dari `dalops.js`, karena `dalops.js` tidak mengekspornya. Saat Q1 dijawab dan Dalops lama pensiun, salinan ini menjadi satu-satunya; bila Dalops lama tetap, keduanya dipindah ke `dalops_hitung.js` di tiket tersendiri.

## Kartu rincian

Rincian kab memakai kartu standar `.ex.ex-std` (`public/inti/kartu.css`) lewat `kartu({ey, ik, judul, isi})`: kepala nama seksi berikon, tanpa kaki sumber dan tanpa kalimat kesimpulan (AGENTS 3.5). Layar ini terdaftar di `LAYAR` dan `WAJIB_BERSIH` gerbang kartu standar.

## Rute dan CSP

`GET /bnpb/dalops-v2` -> `halamanBnpbPublik(env, url, "dalops-v2", {pribadi: true})`: CSP `script-src 'self'`, tanpa skrip atau gaya sebaris, tanpa atribut `on*`. Teks data lewat `textContent`.
