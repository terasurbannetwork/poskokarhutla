/* Cakupan wilayah akun BPBD di /udara (cakupan-wilayah CW-07; ALGORITMA 4, 5a; D9, D16, K9). Dimuat mulai.js HANYA bila <html data-bpbd-wilayah> ada:
   tanpa atribut window.CwSaring, CwKosong, CwBerita, CwKej, dan CwProv tidak ada dan halaman persis seperti biasa. Ini TAMPILAN, bukan penjaga hak (data halaman ini publik).
   Batas, terbang, pil, cocok, dan teks kosong dari mesin bersama public/inti/wilayah_bpbd.js; berkas ini hanya kait halaman. Penilaian per tab (D16; ilmu cuaca-udara):
   DISARING Peta (daftar provinsi panel kiri: baris provinsi akun; akun kab/kota melihat baris provinsinya, rincian kab/kota di laci; per kode provinsi, jadi tetap
   jalan bila batas gagal dimuat), Kejadian (gugus yang menyebut provinsi, atau kab/kota akun di daftar kab-nya), Berita (artikel daerahnya; kartu Volume dan Topik
   berangka nasional tidak dirakit), Operasi (pilihan provinsi hanya provinsi akun; Worker tetap penjaga hak). DIBIARKAN Metode (cara baca). DISEMBUNYIKAN Insight,
   Tren, Dampak (kartu, peringkat, dan seri dirakit se-Indonesia), Simulasi (skenario nasional), Foto (galeri nasional; public/foto.js tidak punya kait saringan).
   Daftar tab dari data-bpbd-tab bila Worker menulisnya, selain itu TAB_BPBD di bawah. "Seluruh Indonesia" melepas saringan dan zoom sampai halaman dimuat ulang;
   daftar tab tetap. Global peta, kiriPad, BB_ID, renderDaftar, bukaTab, TABS, TAB_SEMBUNYI, esc milik halaman. */
import {baca, cocok, cocokProv, kosong, pasangPeta, buangTab, beritaKab} from "/inti/wilayah_bpbd.js";

export const TAB_BPBD = ["peta", "kejadian", "berita", "metode", "operasi"];
const w = baca();
const saring = k => cocokProv(w, k);   // baris per provinsi: kode provinsi sama
/* butir ber-"prov|kab": tingkat provinsi lewat kode provinsi, tingkat kab/kota lewat nama baku; tanpa wilayah lengkap tidak tampil (D16) */
const diKab = (prov, kab) => w?.tingkat === "prov" ? (prov || []).some(p => cocokProv(w, p)) : (kab || []).some(k => cocok(w, ...String(k).split("|")));
const Cb = beritaKab(w, "berita kualitas udara");
const Ck = {cocok: k => diKab(k.prov, k.kab), kosong: kosong(w, "kejadian udara tidak sehat")};
function saringIsi(ya) { window.CwSaring = ya ? saring : null; window.CwBerita = ya ? Cb : null; window.CwKej = ya ? Ck : null; window.CwProv = ya ? saring : null; }

/* tab di luar daftar: tidak masuk menu (isiTab membaca TAB_SEMBUNYI) dan jalurnya jatuh ke Peta. Dipanggil mulai.js sebelum tab pertama dibuka. */
export function saringTab() {
  if (!w) return;
  buangTab(TAB_BPBD, {tabs: TABS, sembunyi: TAB_SEMBUNYI});
  window.CwKosong = benda => `<div class="kosong">${esc(kosong(w, benda))}.</div>`;
  saringIsi(true); renderDaftar();   // saringan per kode provinsi tidak menunggu batas
}

export async function pasang({lewatiTerbang = false} = {}) {
  if (!w) return;
  const cari = document.querySelector("#cari")?.closest(".cari"), wadah = document.createElement("div"); wadah.className = "cw-wadah"; cari?.after(wadah);
  let lewat = lewatiTerbang;   // tautan langsung ke satu kejadian (/udara/k/...) tetap di kejadiannya
  await pasangPeta({peta: {fitBounds: (b, o) => lewat || peta.fitBounds(b, o)}, wadahPil: cari ? wadah : null, bbNasional: BB_ID, padding: kiriPad(),
    keDaerah: () => { saringIsi(true); nanti(renderDaftar); }, lepas: () => { saringIsi(false); nanti(renderDaftar); }});
  lewat = false;
}
