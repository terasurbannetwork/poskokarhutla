/* Cakupan wilayah akun BPBD di /cuaca (cakupan-wilayah CW-07; ALGORITMA 4, 5a; D9, D16, K9). Dimuat mulai.js HANYA bila <html data-bpbd-wilayah> ada:
   tanpa atribut window.CwSaring, CwKosong, CwBerita, dan CwKej tidak ada dan halaman persis seperti biasa. Ini TAMPILAN, bukan penjaga hak (data halaman ini publik).
   Batas, terbang, pil, cocok, dan teks kosong dari mesin bersama public/inti/wilayah_bpbd.js; berkas ini hanya kait halaman. Penilaian per tab (D16; ilmu cuaca-udara):
   DISARING Peta (Nowcast BMKG yang menyebut kode provinsi akun, Gelombang perairan provinsinya, Status masuk tingkat provinsi lalu kab/kota akun lewat
   S.stJalur; semua per kode provinsi atau nama kab data, jadi tetap jalan bila batas gagal dimuat), Kejadian (kejadian yang menyebut provinsi, atau kab/kota akun
   di daftar kab-nya), Berita (artikel daerahnya; kartu Volume dan Topik berangka nasional tidak dirakit). DIBIARKAN Metode (cara baca). DISEMBUNYIKAN Insight,
   Tren, Dampak (kartu dan seri dirakit se-Indonesia), Simulasi (skenario nasional), Foto (galeri nasional; public/foto.js tidak punya kait saringan).
   Status resmi BMKG tetap terpisah dari deteksi kita. Daftar tab dari data-bpbd-tab bila Worker menulisnya, selain itu TAB_BPBD di bawah. "Seluruh Indonesia"
   melepas saringan dan zoom sampai halaman dimuat ulang; daftar tab tetap. Global S, peta, kiriPad, BB_ID, renderPanel, renderCrumb, bukaTab, TABS, TAB_SEMBUNYI, esc milik halaman. */
import {baca, cocok, cocokProv, bakuKab, kosong, pasangPeta, buangTab, beritaKab} from "/inti/wilayah_bpbd.js";

export const TAB_BPBD = ["peta", "kejadian", "berita", "metode"];
const w = baca();
const saring = k => cocokProv(w, k);   // baris per provinsi: kode provinsi sama
/* butir ber-"prov|kab": tingkat provinsi lewat kode provinsi, tingkat kab/kota lewat nama baku; tanpa wilayah lengkap tidak tampil (D16) */
const diKab = (prov, kab) => w?.tingkat === "prov" ? (prov || []).some(p => cocokProv(w, p)) : (kab || []).some(k => cocok(w, ...String(k).split("|")));
const Cb = beritaKab(w, "berita cuaca ekstrem");
const Ck = {cocok: k => diKab(k.prov, k.kab), kosong: kosong(w, "kejadian cuaca")};
/* Status: nama kab/kota di data status ("prov|kab|kec") yang baku sama dengan akun; tidak ketemu = tingkat provinsi, tidak ditebak */
const stJalur = () => { if (w.tingkat === "kab") for (const x of S.kecKunci || []) { const [p, kb] = x.split("|"); if (p === w.prov && bakuKab(kb) === w.kab) return [w.prov, kb]; } return [w.prov]; };
function saringIsi(ya) { window.CwSaring = ya ? saring : null; window.CwBerita = ya ? Cb : null; window.CwKej = ya ? Ck : null; S.stJalur = ya ? stJalur() : []; renderCrumb(); }

/* tab di luar daftar: tidak masuk menu (isiTab membaca TAB_SEMBUNYI) dan jalurnya jatuh ke Peta. Dipanggil mulai.js sebelum tab pertama dibuka. */
export function saringTab() {
  if (!w) return;
  buangTab(TAB_BPBD, {tabs: TABS, sembunyi: TAB_SEMBUNYI});
  window.CwKosong = benda => `<div class="kosong">${esc(kosong(w, benda))}.</div>`;
  saringIsi(true); renderPanel();   // saringan per kode provinsi tidak menunggu batas
}

export async function pasang({lewatiTerbang = false} = {}) {
  if (!w) return;
  const cari = document.querySelector("#cari")?.closest(".cari"), wadah = document.createElement("div"); wadah.className = "cw-wadah"; cari?.after(wadah);
  let lewat = lewatiTerbang;   // tautan langsung ke satu kejadian (/cuaca/k/...) tetap di kejadiannya
  await pasangPeta({peta: {fitBounds: (b, o) => lewat || peta.fitBounds(b, o)}, wadahPil: cari ? wadah : null, bbNasional: BB_ID, padding: kiriPad(),
    keDaerah: () => { saringIsi(true); nanti(renderPanel); }, lepas: () => { saringIsi(false); nanti(renderPanel); }});
  lewat = false;
}
