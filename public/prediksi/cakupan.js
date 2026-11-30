/* Cakupan wilayah akun BPBD di /prediksi (cakupan-wilayah CW-07; KEPUTUSAN-CAKUPAN K9, D9, D16; ALGORITMA 4, 5a). Dimuat prediksi.js HANYA bila <html data-bpbd-wilayah> ada:
   tanpa atribut window.CwSaring tidak ada dan halaman persis seperti biasa. TAMPILAN, bukan penjaga hak (data halaman ini publik). Pil dan aturan wilayah:
   public/inti/wilayah_bpbd.js; berkas ini hanya kait halaman. Prakiraan kita dan pernyataan BMKG tetap terpisah; model dan ambang tidak berubah.
   Global PR, TG, pilihTab, muatDampak, muatLaporan, muatTangga, gambarPetaBesok, gambarDampak, pilihKabDampak, pasangTg, esc milik halaman.
   Penilaian per tab (dicatat juga di ilmu prediksi):
   besok      DISARING  tabel, hitungan pil, Perlu tindakan lewat daftarKab (kode provinsi + nama kab baku); pemilih provinsi dikunci ke provinsi akun;
                        peta Besok terbang ke provinsi, akun kab/kota ke batas kab/kotanya (geometri yang sudah dimuat peta).
   tangga     DISARING  provinsi dikunci ke provinsi akun; akun kab/kota langsung ke tangga kab/kotanya (pemilih kab dikunci).
   dampak     DISARING  paparan per provinsi dikunci ke provinsi akun; akun kab/kota membuka rincian kab/kotanya.
   laporan    DISARING  hanya akun provinsi, provinsi dikunci (laporan satu provinsi). Akun kab/kota: DISEMBUNYIKAN (angka tingkat provinsi tidak dipecah).
   rapor      DISEMBUNYIKAN (skor ketepatan nasional, tidak dipecah per daerah).
   konfirmasi DISEMBUNYIKAN (alat regu dan staf: rute menerima kode regu atau sesi staf, bukan sesi profil BPBD).
   "Seluruh Indonesia" melepas saringan dan membuka pemilih provinsi sampai halaman dimuat ulang; daftar tab tetap (D9). */
import {baca, pil, cocok, kosong, kotak, pasangCss, kunciTab} from "/inti/wilayah_bpbd.js";

const w = baca();
export const TAB_BPBD = w?.tingkat === "kab" ? ["besok", "tangga", "dampak"] : ["besok", "tangga", "dampak", "laporan"];

let nyala = true;
const kabKita = () => w.tingkat === "kab" ? PR.d?.kab?.find(k => cocok(w, k.prov, k.nama)) || null : null;
const saring = Object.assign(k => cocok(w, k.prov, k.nama), {kosong: () => esc(kosong(w, "prakiraan kab/kota"))});
const kunciPilih = (id, ya) => { const s = document.getElementById(id); if (s) (s.closest(".pc") || s).classList.toggle("cw-kunci", ya); };
const KUNCI = () => ["prov", "tgProv", "dProv", "lpProv", ...(w.tingkat === "kab" ? ["tgKab"] : [])];
const pilihProv = v => { const s = document.getElementById("prov"); if (!s) return; s.value = [...s.options].some(o => o.value === v) ? v : ""; s.dispatchEvent(new Event("change", {bubbles: true})); };

/* tab: daftar izin dari data-bpbd-tab bila ada, selain itu TAB_BPBD; tab lain disembunyikan dan jalurnya jatuh ke Besok */
function kunciTabPrediksi() {
  kunciTab(TAB_BPBD, {tombol: "#tabs button[data-tab], .db-nav-b[data-tab]", data: "tab", fungsi: "pilihTab", alih: "besok", kini: () => PR.tab});   // hash #rapor dan sejenisnya sudah dibuka mulai() sebelum modul ini termuat
}

/* peta Besok: sesudah peta terbang ke provinsi akun, akun kab/kota terbang lagi ke kab/kotanya (sekali tiap provinsi berganti) */
function pasangPetaKab() {
  if (w.tingkat !== "kab") return;
  const asli = window.gambarPetaBesok;
  window.gambarPetaBesok = async (...a) => {
    const pv0 = PR.provPeta; await asli(...a);
    if (!nyala || !PR.peta || PR.provPeta !== w.prov || pv0 === PR.provPeta) return;
    const f = (PR.fc?.features || []).filter(x => { const k = PR.kabId?.get(x.properties.id); return k && cocok(w, k.prov, k.nama); });
    const b = kotak(f); if (b) PR.peta.fitBounds(b, {padding: 24, duration: 0, maxZoom: 10});
  };
}

/* tab Tangga, Dampak, Laporan: provinsi (dan kab) dikunci ke daerah akun sebelum tab digambar */
function pasangTab() {
  const tangga = window.muatTangga;
  window.muatTangga = async (...a) => {
    if (!nyala) return tangga(...a);
    const k = kabKita(); TG.prov = w.prov; TG.kab = k ? k.id : "";
    await tangga(...a); KUNCI().forEach(id => kunciPilih(id, true));
  };
  const dampak = window.muatDampak;
  window.muatDampak = async (...a) => {
    if (!nyala) return dampak(...a);
    if (!PR.dm) history.replaceState(null, "", "#dampak/" + w.prov);   // muatDampak membaca provinsi awal dari hash
    await dampak(...a);
    if (!PR.dm) return;
    if (PR.dm.prov !== w.prov) { PR.dm.prov = w.prov; PR.dm.id = null; const s = document.getElementById("dProv"); if (s) s.value = w.prov; gambarDampak(); }
    /* akun kab/kota: rincian kab/kotanya. gambarDampak masih menunggu geometri saat pertama, dan membaca PR.dm.id sesudahnya */
    const k = kabKita(); if (k && PR.dm.id !== k.id) { if (document.getElementById("dmRinci")) pilihKabDampak(k.id); else PR.dm.id = k.id; }
    kunciPilih("dProv", true);
  };
  const laporan = window.muatLaporan;
  window.muatLaporan = async (...a) => {
    if (!nyala) return laporan(...a);
    const m = location.hash.match(/^#laporan\/(\d{2})(?:\/(\w+))?$/);
    if (m?.[1] !== w.prov) history.replaceState(null, "", "#laporan/" + w.prov + (m?.[2] ? "/" + m[2] : ""));   // muatLaporan membaca provinsi dari hash
    await laporan(...a);
    const s = document.getElementById("lpProv");
    if (s && s.value !== w.prov && [...s.options].some(o => o.value === w.prov)) { s.value = w.prov; s.dispatchEvent(new Event("change", {bubbles: true})); }
    kunciPilih("lpProv", true);
  };
}

export function pasang() {
  if (!w) return;
  pasangCss();
  kunciTabPrediksi(); pasangPetaKab(); pasangTab();
  window.CwSaring = saring; pilihProv(w.prov);   // change memicu gambar ulang tabel, Perlu tindakan, dan peta Besok
  KUNCI().forEach(id => kunciPilih(id, true));
  const s = document.getElementById("prov"); if (!s) return;
  const wadah = document.createElement("div"); wadah.className = "cw-wadah"; (s.closest(".pr-kendali") || s).after(wadah);
  pil(wadah, w, {
    saatNasional: () => { nyala = false; window.CwSaring = null; KUNCI().forEach(id => kunciPilih(id, false)); pilihProv(""); },
    saatDaerah: () => { nyala = true; window.CwSaring = saring; KUNCI().forEach(id => kunciPilih(id, true)); pilihProv(w.prov); }});
}
