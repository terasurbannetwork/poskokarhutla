/* Cakupan wilayah akun BPBD di /gunungapi (cakupan-wilayah CW-07; KEPUTUSAN-CAKUPAN K9, D9, D16; ALGORITMA 4, 5a). Dimuat mulai.js HANYA bila <html data-bpbd-wilayah> ada:
   tanpa atribut window.CwSaring tidak ada dan halaman persis seperti biasa. TAMPILAN, bukan penjaga hak (data halaman ini publik). Mesin pil, batas, dan terbang:
   public/inti/wilayah_bpbd.js (pasangPeta); berkas ini hanya kait halaman. Global S, peta, kiriPad, BB_ID, renderDaftar, Kejadian, Berita, nanti, esc milik halaman.
   Penilaian per tab (dicatat juga di ilmu gunungapi-kering):
   peta       DISARING  daftar gunung = puncak di dalam poligon batas akun (dihitung sekali sesudah data dimuat; nama provinsi di data gunung berupa teks, jadi
                        tidak dipakai). Batas gagal dimuat = daftar belum bisa disaring (kalimat belumTermuat), bukan "belum ada". Penanda peta dibiarkan supaya
                        gunung tetangga yang zona bahayanya melewati batas tetap terlihat. Level tetap pernyataan resmi PVMBG.
   kejadian   DISARING  kejadian V lewat prov dan "PP|Nama kab" kejadian (scripts/umum/kejadian.py).
   berita     DISARING  artikel dan cerita per provinsi atau kab/kota; deret harian, topik, media dihitung ulang (inti/wilayah_bpbd.js).
   simulasi, metode, tentang, informasi  DIBIARKAN (skenario per gunung dan cara baca).
   insight, tren, dampak  DISEMBUNYIKAN (kartu dan seri nasional; Dampak mencampur paparan nasional, tidak dipecah).
   foto       DISEMBUNYIKAN (galeri nasional; mesinnya public/foto.js bukan milik halaman ini).
   operasi    DISEMBUNYIKAN (rute /api/pb/titik belum menyaring per wilayah akun BPBD).
   "Seluruh Indonesia" melepas saringan daftar, kejadian, dan berita sampai halaman dimuat ulang; daftar tab tetap (D9). */
import {baca, kunciTab, pasangBerita, pasangPeta, pasangCss, kosong, belumTermuat, cocok, muatBatas, saringTitik} from "/inti/wilayah_bpbd.js";

export const TAB_BPBD = ["peta", "kejadian", "berita", "simulasi", "tentang", "informasi", "metode"];

const w = baca();
let nyala = true;
const milikKej = k => w.tingkat === "prov" ? (k.prov || []).includes(w.prov)
  : (k.kab || []).some(s => { const i = String(s).indexOf("|"); return i > 0 && cocok(w, s.slice(0, i), s.slice(i + 1)); });

/* tabel kejadian disaring tanpa mengubah Kejadian.K (laci dan tombol bagikan gunung tetangga tetap tahu kodenya) */
function pasangKejadian() {
  const tabel = Kejadian.tabel;
  Kejadian.tabel = function (...a) {
    if (!nyala || !Array.isArray(this.K)) return tabel.apply(this, a);
    const K = this.K, kita = K.filter(milikKej);
    if (!kita.length) return `<div class="kosong">${esc(kosong(w, "kejadian gunung api"))}.</div>`;
    this.K = kita; try { return tabel.apply(this, a); } finally { this.K = K; }
  };
}
const segarKejadian = () => { if (document.querySelector("#p-kejadian")?.classList.contains("on") && Array.isArray(Kejadian.K)) nanti(() => Kejadian.gambarTabel()); };

export async function pasang({lewatiTerbang = false} = {}) {
  if (!w) return;
  pasangCss();
  kunciTab(TAB_BPBD, {kini: () => document.querySelector(".page.on")?.id?.slice(2)});
  pasangKejadian(); segarKejadian();
  const berita = pasangBerita(Berita, w, {url: "../banjir/data/berita_gunungapi.json", benda: "berita gunung api", kalimatKosong: b => kosong(w, b)});
  /* daftar gunung: tanpa batas tidak ada yang bisa diperiksa (D23), jadi kosong berkalimat "belum termuat", bukan "belum ada" */
  const batas = await muatBatas(w), gagal = !batas.length;
  const dalam = new Set(saringTitik(w, S.st?.gunung || [], batas).map(g => g.nama));
  window.CwKosong = benda => `<div class="kosong">${esc(gagal ? belumTermuat(w) : kosong(w, benda))}.</div>`;
  const saringDaftar = () => { window.CwSaring = g => dalam.has(g.nama); renderDaftar(); };
  saringDaftar();
  const cari = document.querySelector("#cari")?.closest(".cari"); if (!cari) return;
  const wadah = document.createElement("div"); wadah.className = "cw-wadah"; cari.after(wadah);
  let lewati = lewatiTerbang;   // tautan langsung ke satu kejadian (/gunungapi/k/...) tetap di kejadiannya
  const petaKait = {fitBounds: (b, o) => { if (lewati) return; peta.fitBounds(b, o); }};
  await pasangPeta({peta: petaKait, wadahPil: wadah, bbNasional: BB_ID, padding: kiriPad(),
    lepas: () => { nyala = false; window.CwSaring = null; nanti(renderDaftar); berita?.aktif(false); segarKejadian(); },
    keDaerah: () => { lewati = false; nyala = true; nanti(saringDaftar); berita?.aktif(true); segarKejadian(); }});
  lewati = false;
}
