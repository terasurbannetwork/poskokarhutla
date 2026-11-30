/* Cakupan wilayah akun BPBD di /banjir (cakupan-wilayah CW-07; ALGORITMA 4, 5a; D9, D16, K9). Dimuat mulai.js HANYA bila <html data-bpbd-wilayah> ada:
   tanpa atribut halaman persis seperti biasa. Ini TAMPILAN, bukan penjaga hak (data halaman ini publik). Batas, terbang, pil, cocok, dan teks kosong dari
   mesin bersama public/inti/wilayah_bpbd.js; berkas ini hanya kait halaman. Penilaian per tab (D16; dicatat di ilmu banjir):
   DISARING Peta (panel kiri lewat tingkat wilayah halaman sendiri: S.jalur provinsi, atau provinsi dan kab/kota), Berita (artikel berprovinsi atau berkab/kota
   daerahnya; kartu Volume dan Topik berangka nasional tidak dirakit), Tren (provinsi akun terpilih, kartu dihitung per provinsi), Simulasi (mulai di provinsi
   dan kab/kota akun). DIBIARKAN Metode (cara baca). DISEMBUNYIKAN Insight dan Longsor (status dan peringkat kecamatan se-Indonesia), Dampak (penduduk terpapar
   dan seri tahunan dirakit nasional), Foto (galeri nasional; saringan provinsinya di public/foto.js tidak punya kait), dan tab tautan saja.
   Daftar tab dari data-bpbd-tab bila Worker menulisnya, selain itu TAB_BPBD di bawah. "Seluruh Indonesia" di pil melepas saringan dan zoom sampai halaman
   dimuat ulang; daftar tab tetap. Global S, Peta, peta, kiriPad, BB_ID (peta.js), bukaTab, ID_JADI, TABS, TAB_SEMBUNYI (index.html), Berita, Tren, Simulasi milik halaman. */
import {baca, bakuKab, kosong, pasangPeta, buangTab, beritaKab} from "/inti/wilayah_bpbd.js";

export const TAB_BPBD = ["peta", "berita", "tren", "sim", "metode"];
const w = baca();
/* nama kab/kota di data status ("prov|kab|kec") yang baku sama dengan akun; null = tidak ketemu, tidak ditebak */
const kabData = () => { for (const k of Object.keys(S.st?.kec || {})) { const [p, kb] = k.split("|"); if (p === w.prov && bakuKab(kb) === w.kab) return kb; } return null; };

/* Berita: artikel berprovinsi (akun prov) atau berkab/kota (akun kab); tanpa wilayah lengkap tidak tampil (D16); penyaring di inti */
const Cb = beritaKab(w, "berita banjir");

let batas = [];
const jalur = () => { if (w.tingkat === "prov") return [w.prov]; const kb = batas[0]?.properties?.kab || kabData(); return kb ? [w.prov, kb] : [w.prov]; };
function saringIsi(ya) { window.CwBerita = ya ? Cb : null; Tren.prov = ya ? w.prov : ""; Tren.reset(); }

/* tab di luar daftar: tombol dibuang, tidak masuk menu lagi, dan jalurnya jatuh ke Peta. Dipanggil mulai.js sebelum tab pertama dibuka. */
export function saringTab() {
  if (!w) return;
  buangTab(TAB_BPBD, {tabs: TABS, sembunyi: TAB_SEMBUNYI, jadi: ID_JADI});
  saringIsi(true);
  Simulasi.prov = w.prov; Simulasi.kab = w.tingkat === "kab" ? kabData() || "" : ""; Simulasi._awal = Promise.resolve();   // titik awal = daerah akun, bukan kejadian paling genting se-Indonesia
}

async function keDaerah() { saringIsi(true); S.jalur = jalur(); await Peta.aturWilayah(false); }
export async function pasang({lewatiSaring = false} = {}) {
  if (!w) return;
  const cari = document.querySelector("#cari")?.closest(".cari"), wadah = document.createElement("div"); wadah.className = "cw-wadah"; cari?.after(wadah);
  let lewat = lewatiSaring;   // tautan langsung ke kab lain atau kejadian (?wil=, /k/...) didahulukan: muat pertama tidak terbang; pil tetap tampil
  const r = await pasangPeta({peta: {fitBounds: (b, o) => lewat || peta.fitBounds(b, o)}, wadahPil: cari ? wadah : null, bbNasional: BB_ID, padding: kiriPad(),
    keDaerah: () => nanti(keDaerah), lepas: () => { saringIsi(false); nanti(() => { S.jalur = []; Peta.aturWilayah(false); }); }});
  lewat = false; batas = r?.batas || [];
  if (w.tingkat === "kab" && !Simulasi.kab && !Simulasi.dom) Simulasi.kab = batas[0]?.properties?.kab || "";   // data status hanya memuat kecamatan berstatus; nama batas dipakai bila ada
  if (!lewatiSaring) await keDaerah();   // saringan provinsi tidak butuh poligon: tetap jalan bila batas gagal dimuat
}
