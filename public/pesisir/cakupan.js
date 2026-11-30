/* Cakupan wilayah akun BPBD di /pesisir (cakupan-wilayah CW-07; ALGORITMA 4, 5a; D9, D16, K9). Dimuat pesisir.js HANYA bila <html data-bpbd-wilayah> ada:
   tanpa atribut window.CwSaring, CwBaris, dan CwProv tidak ada dan halaman persis seperti biasa. Ini TAMPILAN, bukan penjaga hak (data halaman ini publik).
   Batas, terbang, pil, cocok, dan teks kosong dari mesin bersama public/inti/wilayah_bpbd.js; berkas ini hanya kait halaman. Penilaian per tab (D16; ilmu pesisir):
   DISARING Peta (panel kiri per mode: Abrasi dan Rob lewat provinsi dan kab/kota butir, karena titik tengah situs dan titik kecamatan pesisir bisa jatuh di laut;
   Pasang stasiun = titik ke batas daerah; Ombak dan peringatan BMKG Maritim per kode provinsi perairan, jadi akun kab/kota melihat perairan provinsinya;
   hanya Pasang yang menunggu poligon, sisanya tetap jalan bila batas gagal dimuat), Dampak (baris kab/kota
   dan situs daerahnya), Operasi (pilihan provinsi hanya provinsi akun; Worker tetap penjaga hak). DIBIARKAN Metode (cara baca). DISEMBUNYIKAN Insight dan Tren
   (peringkat 10 teratas se-Indonesia, seri DIBI dan logbook nasional), Foto (galeri nasional; public/foto.js tidak punya kait saringan), Lapor Warga.
   Daftar tab dari data-bpbd-tab bila Worker menulisnya, selain itu TAB_BPBD di bawah. "Seluruh Indonesia" melepas saringan dan zoom sampai halaman dimuat ulang;
   daftar tab tetap. Global peta, kiriPad, BB_ID, renderPanel, bukaTab, TABS, TAB_SEMBUNYI, esc milik halaman. */
import {baca, cocok, cocokProv, dalamPoligon, kosong, belumTermuat, pasangPeta, buangTab} from "/inti/wilayah_bpbd.js";

export const TAB_BPBD = ["peta", "dampak", "metode", "operasi"];
const w = baca();
const BENDA = {abrasi: "situs abrasi", rob: "titik rob", pasang: "stasiun pasang surut", ombak: "peringatan atau titik gelombang"};
const TITIK = new Set(["pasang"]);   // mode yang butuh poligon daerah
/* nama provinsi (S.meta.prov kode -> nama) ke kode; butir tanpa provinsi atau kab tidak tampil (D16) */
const kodeProv = n => Object.entries(S.meta?.prov || {}).find(([, v]) => v === n)?.[0];
let batas = [], batasGagal = false;
const ingat = new Map();   // titik ke poligon dihitung sekali per koordinat, bukan per gerak peta
const C = {
  titik(lon, lat) { const k = lon + "," + lat; if (!ingat.has(k)) ingat.set(k, batas.some(f => dalamPoligon(w, +lon, +lat, f))); return ingat.get(k); },
  prov: k => cocokProv(w, k),
  kab: (provNama, kab) => cocok(w, kodeProv(provNama), kab),
  kosong: mode => `<p class="kosong">${esc(batasGagal && TITIK.has(mode) ? belumTermuat(w) : kosong(w, BENDA[mode] || "data"))}.</p>`};
/* Dampak: baris berprovinsi nama (S.meta.prov) dan kab/kota; tanpa provinsi atau kab tidak tampil (D16) */
const Bar = {cocok: (kode, kab) => cocok(w, kode, kab), kosong: benda => kosong(w, benda), prov: () => w.prov};
function saringIsi(ya) { window.CwSaring = ya ? C : null; window.CwBaris = ya ? Bar : null; window.CwProv = ya ? C.prov : null; const d = $("#dampak"); if (d) d._ok = 0; }

/* tab di luar daftar: tombol dibuang, tidak masuk menu lagi, dan jalurnya jatuh ke Peta. Dipanggil pesisir.js sebelum tab pertama dibuka. */
export function saringTab() {
  if (!w) return;
  buangTab(TAB_BPBD, {tabs: TABS, sembunyi: TAB_SEMBUNYI});
  window.CwBaris = Bar; window.CwProv = C.prov;   // tanpa poligon; panel kiri menunggu batas di pasang()
}

export async function pasang() {
  if (!w) return;
  const cari = document.querySelector("#cari")?.closest(".cari"), wadah = document.createElement("div"); wadah.className = "cw-wadah"; cari?.after(wadah);
  const r = await pasangPeta({peta, wadahPil: cari ? wadah : null, bbNasional: BB_ID, padding: kiriPad(),
    keDaerah: () => { saringIsi(true); nanti(renderPanel); }, lepas: () => { saringIsi(false); nanti(renderPanel); }});
  batas = r?.batas || []; batasGagal = !!r?.batasGagal; ingat.clear();
  saringIsi(true); renderPanel();
}
