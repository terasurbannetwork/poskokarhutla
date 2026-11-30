/* Cakupan wilayah akun BPBD di /kekeringan (cakupan-wilayah CW-07; KEPUTUSAN-CAKUPAN K9, D9, D16; ALGORITMA 4, 5a). Dimuat mulai.js HANYA bila <html data-bpbd-wilayah> ada:
   tanpa atribut window.CwSaring, CwRingkas, CwKosong tidak ada dan halaman persis seperti biasa. TAMPILAN, bukan penjaga hak (data halaman ini publik).
   Mesin pil, batas, dan terbang: public/inti/wilayah_bpbd.js (pasangPeta); berkas ini hanya kait halaman. Global S, Peta, peta, kiriPad, BB_ID, Berita, tepat, nanti, esc milik halaman.
   Penilaian per tab (dicatat juga di ilmu gunungapi-kering):
   peta       DISARING  S.jalur = [provinsi] (kode provinsi, tidak butuh poligon, jadi tetap tersaring walau batas gagal dimuat); akun kab/kota: baris daftar
                        hanya kab/kotanya (kode provinsi + nama kab baku) dan hitungan per tingkat dihitung dari baris itu; peta terbang ke kab/kotanya.
                        Provinsi tanpa hitungan kab_n di berkas: "Belum terukur", bukan 0 (hanya mode BPBD; perilaku pengunjung lain tidak diubah).
   berita     DISARING  artikel dan cerita per provinsi atau kab/kota; deret harian, topik, media dihitung ulang (inti/wilayah_bpbd.js).
   simulasi, metode, tentang, informasi  DIBIARKAN (skenario dan cara baca).
   insight, tren, dampak  DISEMBUNYIKAN (kartu, seri, dan paparan nasional yang tidak dipecah).
   foto       DISEMBUNYIKAN (galeri nasional; mesinnya public/foto.js bukan milik halaman ini). posko tetap tersembunyi (TAB_SEMBUNYI halaman).
   "Seluruh Indonesia" melepas saringan peta dan berita sampai halaman dimuat ulang; daftar tab tetap (D9). */
import {baca, kunciTab, pasangBerita, pasangPeta, pasangCss, kosong, cocok} from "/inti/wilayah_bpbd.js";

export const TAB_BPBD = ["peta", "berita", "simulasi", "tentang", "informasi", "metode"];

const w = baca();
let nyala = true;
const diDaerah = j => nyala && j?.[0] === w.prov;

/* baris kab/kota daftar (kunci "PP|Nama"): akun kab/kota hanya kab/kotanya */
window.CwSaring = (i, j) => !diDaerah(j) || w.tingkat === "prov" || cocok(w, String(i.kunci).slice(0, 2), i.nama);
/* hitungan [Waspada, Siaga, Awas] di atas daftar; undefined = pakai hitungan halaman; null = belum terukur */
window.CwRingkas = (item, j) => {
  if (!diDaerah(j)) return undefined;
  if (w.tingkat === "prov") { const kn = S.wil?.prov?.[w.prov]?.kab_n; return kn ? tepat(kn) : null; }
  return item.length ? [1, 2, 3].map(l => item.filter(i => i.a.lv === l).length) : null;
};
window.CwKosong = () => diDaerah(S.jalur) ? `<div class="kosong">${esc(kosong(w, "status kekeringan kab/kota"))}.</div>` : null;

async function saringPeta() { S.jalur = [w.prov]; await Peta.aturWilayah(false); }

export async function pasang({lewatiSaring = false} = {}) {
  if (!w) return;
  pasangCss();
  kunciTab(TAB_BPBD, {kini: () => document.querySelector(".page.on")?.id?.slice(2)});
  const berita = pasangBerita(Berita, w, {url: "../banjir/data/berita_kekeringan.json", benda: "berita kekeringan", kalimatKosong: b => kosong(w, b)});
  if (!lewatiSaring) await saringPeta();
  const cari = document.querySelector("#cari")?.closest(".cari"); if (!cari) return;
  const wadah = document.createElement("div"); wadah.className = "cw-wadah"; cari.after(wadah);
  let lewati = lewatiSaring;
  const petaKait = {fitBounds: (b, o) => { if (lewati) return; peta.fitBounds(b, o); }};
  await pasangPeta({peta: petaKait, wadahPil: wadah, bbNasional: BB_ID, padding: kiriPad(),
    lepas: () => { nyala = false; S.jalur = []; nanti(() => Peta.aturWilayah(false)); berita?.aktif(false); },
    keDaerah: () => { lewati = false; nyala = true; nanti(saringPeta); berita?.aktif(true); }});
  lewati = false;
}
