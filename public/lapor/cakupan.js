/* Cakupan wilayah akun BPBD di /lapor (paket cakupan-wilayah CW-09; ALGORITMA 5a, D16). Fungsi murni tanpa DOM dan tanpa impor:
   `cocok` disuntik dari /inti/wilayah_bpbd.js supaya modul ini bisa diuji di Node (tests/lapor/cakupan_lapor.test.mjs).
   w = WilayahBpbd.baca() atau null. w null (pengunjung tanpa sesi profil, atau "Seluruh Indonesia") = daftar apa adanya.
   Ini saringan TAMPILAN, bukan penjaga hak; data /lapor yang disaring memang sudah publik. */

/* butir Alun-alun hasil gabung() (alun_kabar.js): kabar resmi membawa prov dan kab; klaster warga sisa membawa prov = provKode atau "".
   Butir tanpa kode provinsi (klaster warga yang hanya membawa nama kab, alun_kabar.js gabung) tidak tampil saat tersaring (UT-3). */
export const saringKabar = (item, w, cocok) => w ? item.filter(x => cocok(w, x.prov, x.kab)) : item;

/* baris /api/lapor/alun (laporan warga yang ditindaklanjuti) saat kabar.json belum ada: lokasi {provKode, kab} */
export const saringWarga = (baris, w, cocok) => w ? baris.filter(g => cocok(w, g.lokasi?.provKode, g.lokasi?.kab)) : baris;

/* /lapor/hari-ini: kartu publik tidak membawa kode provinsi (hanya nama), jadi provinsi disaring server lewat ?prov= (src/lapor_ai.js hariIniBuat,
   memakai provKode laporan) dan tingkat kab dicocokkan di sini dengan nama kab kartu terhadap provinsi akun. */
export const urlHariIni = w => w ? `/api/lapor/hari-ini?prov=${encodeURIComponent(w.prov)}` : "/api/lapor/hari-ini";
export const saringHariIni = (baris, w, cocok) => !w || w.tingkat === "prov" ? baris : baris.filter(b => cocok(w, w.prov, b.lokasi?.kab));

/* Alun-alun tampilan Peringatan (D9, D16): status prakiraan berkunci kab 4 angka (kab[k4], nama di ringkas.kab[k4].nama atau status.kab[k4].nama).
   Tingkat prov: semua kab berawalan kode provinsi. Tingkat kab: kab yang namanya cocok; nama tak ketemu = larik kosong (tidak menebak kab lain,
   TIDAK jatuh ke seluruh provinsi: akun kab hanya kab/kotanya (D16), kosong = pemanggil menampilkan kosong(w, "peringatan")). w null = null (tanpa saringan). */
export function kabPeringatan(status, w, cocok, ringkas) {
  if (!w) return null;
  const kab = Object.keys(status?.kab || {}).filter(k => /^\d{4}$/.test(k) && k.slice(0, 2) === w.prov);
  if (w.tingkat === "prov") return kab;
  return kab.filter(k => cocok(w, k, ringkas?.kab?.[k]?.nama || status.kab[k]?.nama));
}

/* batas daerah, nama daerah, dan kalimat kosong/belum termuat ada di /inti/wilayah_bpbd.js (urlBatas, muatBatas, namaDaerah, kosong, belumTermuat): tidak disalin di sini */
