/* Cakupan wilayah akun BPBD di /gempa (cakupan-wilayah CW-07; KEPUTUSAN-CAKUPAN K9, D9, D16; ALGORITMA 4, 5a). Dimuat mulai.js HANYA bila <html data-bpbd-wilayah> ada:
   tanpa atribut halaman persis seperti biasa. TAMPILAN, bukan penjaga hak (data halaman ini publik). Mesin pil, batas, dan terbang: public/inti/wilayah_bpbd.js
   (pasangPeta); berkas ini hanya kait halaman. Global S, peta, kiriPad, BB_ID, renderCrumb, renderDaftar, Sus, Kejadian, Berita, nanti, esc milik halaman.
   Penilaian per tab (dicatat juga di ilmu gempa):
   peta       DISARING  panel kiri lewat S.jalur = [provinsi] (pusat gempa di laut ikut kode provinsinya dari server; tidak butuh poligon, jadi tetap
                        tersaring walau batas gagal dimuat); akun kab/kota melihat daftar se-provinsi karena pusat gempa tidak terikat batas kab, peta terbang ke kab.
   kejadian   DISARING  kejadian G yang gempa utamanya berprovinsi akun (kode provinsi dari daftar gempa 7 hari, selain itu titik utama di dalam poligon
                        provinsi); kejadian yang provinsinya tidak bisa ditentukan (di laut dan lebih lama dari 7 hari) tidak tampil, tidak ditebak.
   berita     DISARING  artikel dan cerita per provinsi atau kab/kota; deret harian, topik, media dihitung ulang (inti/wilayah_bpbd.js).
   sim, metode, tentang, informasi  DIBIARKAN (skenario dan cara baca, tidak terikat data wilayah).
   katalog, insight, tren, dampak  DISEMBUNYIKAN (katalog BMKG nasional, kartu dan seri nasional yang tidak dipecah; status tsunami resmi BMKG tetap di pita peta).
   foto       DISEMBUNYIKAN (galeri nasional; mesinnya public/foto.js bukan milik halaman ini).
   operasi    DISEMBUNYIKAN (rute /api/pb/titik belum menyaring per wilayah akun BPBD).
   "Seluruh Indonesia" melepas saringan peta, kejadian, dan berita sampai halaman dimuat ulang; daftar tab tetap (D9). */
import {baca, kunciTab, pasangBerita, pasangPeta, pasangCss, kosong, cariBatas, dalamPoligon} from "/inti/wilayah_bpbd.js";

export const TAB_BPBD = ["peta", "kejadian", "berita", "sim", "tentang", "informasi", "metode"];

const w = baca();
let nyala = true;

function saringPanel() {
  S.jalur = [w.prov]; S.hal = 0; S.urut = {k: "t", turun: true}; renderCrumb(); renderDaftar();
}
function lepasPanel() {
  S.jalur = []; S.hal = 0; S.urut = {k: "n", turun: true}; renderCrumb(); nanti(renderDaftar);
}

/* kejadian G: provinsi gempa utama dari daftar gempa server, selain itu dari poligon provinsi yang sudah dimuat halaman (S.geo) */
function pasangKejadian() {
  const provGeo = cariBatas({tingkat: "prov", prov: w.prov}, S.geo?.features || []);
  const milik = k => {
    const g = (S.gempa || []).find(x => x.id === k.utama_id);
    if (g) return String(g.prov || "").slice(0, 2) === w.prov;
    return provGeo.some(f => dalamPoligon(w, +k.lon, +k.lat, f));
  };
  const daftar = Sus.daftar.bind(Sus);
  Sus.daftar = async () => { const v = await daftar(); return v && nyala ? v.filter(milik) : v; };
  /* kalimat kosong (D3): daftar daerah kosong bukan "Tidak ada kejadian" nasional */
  const render = Kejadian.render;
  Kejadian.render = async function (...a) {
    await render.apply(this, a);
    if (nyala && Array.isArray(this.K) && !this.K.length) { const el = document.querySelector("#kejadian"); if (el) el.innerHTML = `<div class="kosong">${esc(kosong(w, "kejadian gempa"))} dalam 30 hari terakhir.</div>`; }
  };
}
const segarTab = id => { if (document.querySelector("#p-" + id)?.classList.contains("on")) nanti(() => ({kejadian: () => Kejadian.render()})[id]?.()); };

export async function pasang({lewatiSaring = false} = {}) {
  if (!w) return;
  pasangCss();
  kunciTab(TAB_BPBD, {kini: () => document.querySelector(".page.on")?.id?.slice(2)});
  pasangKejadian(); segarTab("kejadian");
  const berita = pasangBerita(Berita, w, {url: "../banjir/data/berita_gempa.json", benda: "berita gempa dan tsunami", kalimatKosong: b => kosong(w, b)});
  if (!lewatiSaring) saringPanel();   // tautan langsung ke satu kejadian (/gempa/k/...) didahulukan; pil tetap tampil
  const cari = document.querySelector("#cari")?.closest(".cari"); if (!cari) return;
  const wadah = document.createElement("div"); wadah.className = "cw-wadah"; cari.after(wadah);
  /* peta: terbang pertama dilewati bila tautan langsung ke satu kejadian */
  let lewati = lewatiSaring;
  const petaKait = {fitBounds: (b, o) => { if (lewati) return; peta.fitBounds(b, o); }};
  await pasangPeta({peta: petaKait, wadahPil: wadah, bbNasional: BB_ID, padding: kiriPad(),
    lepas: () => { nyala = false; lepasPanel(); berita?.aktif(false); segarTab("kejadian"); },
    keDaerah: () => { lewati = false; nyala = true; saringPanel(); berita?.aktif(true); segarTab("kejadian"); }});
  lewati = false;
}
