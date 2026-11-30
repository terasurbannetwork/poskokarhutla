/* Cakupan wilayah akun BPBD di layar (paket cakupan-wilayah, CW-05; ALGORITMA 3, 4, 5a; DESIGN-SYSTEM 1).
   Satu modul untuk semua halaman: baca atribut atau jawaban /api/instansi/saya, cocokkan butir ke wilayah, saring titik ke poligon,
   pil wilayah, terbang ke daerah. Ini TAMPILAN, bukan penjaga hak: hak sebenarnya dijaga Worker. Tanpa penyimpanan lokal, tanpa nama, id, atau token.
   Fungsi murni tidak menyentuh DOM supaya bisa diuji di Node (tests/inti/wilayah_bpbd.test.mjs). */

/* Cermin PERSIS bakuKab di src/lapor_meja_hak.js. Hasil keduanya diuji sama oleh gerbang GC-1
   (tests/inti/wilayah_bpbd.test.mjs); bila Worker mengubah aturan, ubah di sini pada commit yang sama. */
const ALIAS_KAB = {"lima puluh": "lima puluh kota", "limapuluh": "lima puluh kota", "maluku tenggara barat": "kepulauan tanimbar", "bireun": "bireuen",
  "kutai kertanegara": "kutai kartanegara", "mamuju utara": "pasangkayu", "siau tagulandang biaro": "kepulauan siau tagulandang biaro", "sangihe": "kepulauan sangihe",
  "grobongan": "grobogan", "toba samosir": "toba", "kota makasar": "kota makassar", "purwerejo": "purworejo", "puworejo": "purworejo"};
export const bakuKab = t => {
  const b = String(t || "").toLowerCase().replace(/\s+/g, " ").trim().replace(/^kota administrasi\s+/, "kota ").replace(/^(kabupaten\s+|kab\.\s*)/, "").replace(/^administrasi\s+/, "").trim();
  return Object.hasOwn(ALIAS_KAB, b) ? ALIAS_KAB[b] : b;
};

/* Validasi bentuk {tingkat, prov, kab, label}; isi rusak = null (diperlakukan sama dengan tanpa sesi).
   Hanya empat kunci itu yang dibawa (GC-2). */
export function periksa(o) {
  if (!o || typeof o !== "object") return null;
  const {tingkat, prov, kab, label} = o;
  if (tingkat !== "prov" && tingkat !== "kab") return null;
  if (typeof prov !== "string" || !/^\d{2}$/.test(prov)) return null;
  if (kab != null && typeof kab !== "string") return null;
  const kabBaku = kab == null ? null : bakuKab(kab) || null;
  if (tingkat === "kab" && !kabBaku) return null;   // tanpa nama kab tidak ada yang bisa dicocokkan, jangan menebak
  return {tingkat, prov, kab: tingkat === "kab" ? kabBaku : null, label: typeof label === "string" ? label : ""};
}

/* dari atribut data-bpbd-wilayah di <html> (halaman peta dan /lapor) */
export function baca(akar) {
  const el = akar === undefined ? (typeof document !== "undefined" ? document.documentElement : null) : akar;
  const mentah = el?.dataset?.bpbdWilayah;
  if (!mentah) return null;
  try { return periksa(JSON.parse(mentah)); } catch { return null; }
}

/* dari jawaban GET /api/instansi/saya (layar /instansi/*); hanya ada bila sesi profil aktif */
export const dariSaya = json => periksa(json?.wilayah_bpbd);

/* aturan tampilan sama dengan ALGORITMA 2: provinsi sama; tingkat kab juga nama baku sama; butir tanpa provinsi tidak tampil */
export function cocok(w, prov, namaKab) {
  if (!w) return false;
  const p = String(prov ?? "").slice(0, 2);
  if (!/^\d{2}$/.test(p) || p !== w.prov) return false;
  if (w.tingkat === "prov") return true;
  const k = bakuKab(namaKab);
  return !!k && k === bakuKab(w.kab);
}

/* titik di dalam Polygon/MultiPolygon (ray casting; lubang dihormati). fitur: Feature atau geometri. */
function dalamCincin(x, y, c) {
  let dalam = false;
  for (let i = 0, j = c.length - 1; i < c.length; j = i++) {
    const [xi, yi] = c[i], [xj, yj] = c[j];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) dalam = !dalam;
  }
  return dalam;
}
const dalamPoli = (x, y, cincin) => !!cincin?.length && dalamCincin(x, y, cincin[0]) && !cincin.slice(1).some(l => dalamCincin(x, y, l));
const KOTAK = new WeakMap();   // kotak tiap geometri dihitung sekali; titik di luar kotak tidak perlu ray casting
const kotakGeo = g => { let k = KOTAK.get(g); if (k === undefined) { k = kotak(g); KOTAK.set(g, k); } return k; };
export function dalamPoligon(w, lon, lat, fitur) {
  if (!w || !Number.isFinite(lon) || !Number.isFinite(lat)) return false;
  const g = fitur?.geometry || fitur;
  if (g && typeof g === "object") { const k = kotakGeo(g); if (k && (lon < k[0][0] || lon > k[1][0] || lat < k[0][1] || lat > k[1][1])) return false; }
  if (g?.type === "Polygon") return dalamPoli(lon, lat, g.coordinates);
  if (g?.type === "MultiPolygon") return (g.coordinates || []).some(p => dalamPoli(lon, lat, p));
  return false;
}

/* kotak [[w, s], [e, n]] dari satu atau banyak fitur; null bila tanpa koordinat */
export function kotak(fitur) {
  let w = 180, s = 90, e = -180, n = -90, ada = false;
  const jalan = k => { if (typeof k[0] === "number") { w = Math.min(w, k[0]); e = Math.max(e, k[0]); s = Math.min(s, k[1]); n = Math.max(n, k[1]); ada = true; } else k.forEach(jalan); };
  for (const f of [].concat(fitur || [])) { const g = f?.geometry || f; if (g?.coordinates) jalan(g.coordinates); }
  return ada ? [[w, s], [e, n]] : null;
}

const sifat = f => f?.properties || {};
const provFitur = f => { const p = sifat(f); const v = p.prov ?? p.kode_prov ?? p.provKode ?? String(p.kode ?? p.kab_kode ?? "").slice(0, 2); return String(v ?? "").slice(0, 2); };
const namaFitur = f => { const p = sifat(f); return p.kab ?? p.nama ?? p.name ?? p.NAME_2 ?? ""; };

/* fitur batas daerah dari daftar fitur (kab/kota atau provinsi). Tingkat prov: semua fitur provinsi itu. Tingkat kab: nama baku sama. */
export function cariBatas(w, fiturBatas, opsi = {}) {
  if (!w) return [];
  const pv = opsi.prov || provFitur, nm = opsi.nama || namaFitur;
  return (fiturBatas || []).filter(f => pv(f) === w.prov && (w.tingkat === "prov" || bakuKab(nm(f)) === w.kab));
}

/* batas daerah dari berkas publik: provinsi dari /geo/provinsi.json, kab/kota dari /geo/kabupaten/<prov>.json (properti kab tanpa kode provinsi).
   Mengembalikan [] bila gagal dimuat: pemanggil tidak menampilkan titik yang tidak bisa diperiksa (KEPUTUSAN-CAKUPAN D23). */
export const urlBatas = w => w.tingkat === "prov" ? "/geo/provinsi.json" : `/geo/kabupaten/${w.prov}.json`;
const BATAS = new Map();
export function muatBatas(w) {
  if (!w) return Promise.resolve([]);
  const u = urlBatas(w);
  if (!BATAS.has(u)) BATAS.set(u, fetch(u).then(r => r.ok ? r.json() : null).catch(() => null));
  return BATAS.get(u).then(gj => gj ? cariBatas(w, gj.features, w.tingkat === "kab" ? {prov: () => w.prov} : {}) : []);
}
/* baris berkoordinat (lat, lon) yang jatuh di dalam salah satu fitur batas; tanpa batas = tidak ada yang lolos */
export const saringTitik = (w, baris, fitur) => !w ? baris : !fitur?.length ? [] : (baris || []).filter(x => fitur.some(f => dalamPoligon(w, +x.lon, +x.lat, f)));

/* terbang ke daerah: tanpa animasi (muat pertama), maxZoom 10; fitur tidak ketemu = tidak menebak, mengembalikan false */
export function terbang(peta, w, fiturBatas, opsi = {}) {
  const k = kotak(cariBatas(w, fiturBatas, opsi));
  if (!k || !peta?.fitBounds) return false;
  peta.fitBounds(k, {padding: opsi.padding ?? 40, duration: 0, maxZoom: opsi.maxZoom ?? 10});
  return true;
}

/* pil wilayah (DESIGN-SYSTEM 1). Mengembalikan {el, nasional(bool), batasHilang(bool)}.
   saatNasional: klik "Seluruh Indonesia"; saatDaerah: klik "Kembali ke BPBD <nama>". */
export function pil(wadah, w, {saatNasional, saatDaerah} = {}) {
  if (!w || typeof document === "undefined") return null;
  pasangCss();
  const label = w.label || (w.tingkat === "prov" ? "BPBD provinsi" : "BPBD kabupaten/kota");
  const el = document.createElement("div"); el.className = "cw-pil"; el.dataset.keadaan = "tersaring"; el.setAttribute("role", "group"); el.setAttribute("aria-label", "Cakupan wilayah");
  const ns = "http://www.w3.org/2000/svg", ik = document.createElementNS(ns, "svg");
  ik.setAttribute("viewBox", "0 0 24 24"); ik.setAttribute("width", "16"); ik.setAttribute("height", "16"); ik.setAttribute("aria-hidden", "true"); ik.setAttribute("class", "cw-ikon");
  const d = document.createElementNS(ns, "path"); d.setAttribute("d", "M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"); d.setAttribute("fill", "currentColor"); ik.append(d);
  const teks = document.createElement("span"); teks.className = "cw-label"; teks.textContent = label;
  const cat = document.createElement("span"); cat.className = "cw-cat"; cat.hidden = true;
  const tb = document.createElement("button"); tb.type = "button"; tb.className = "cw-tombol"; tb.setAttribute("aria-pressed", "false");
  const tulis = () => { const nas = el.dataset.keadaan === "nasional"; tb.textContent = nas ? "Kembali ke " + label : "Seluruh Indonesia"; tb.setAttribute("aria-pressed", String(nas)); };
  tb.addEventListener("click", () => { const nas = el.dataset.keadaan !== "nasional"; el.dataset.keadaan = nas ? "nasional" : "tersaring"; tulis(); (nas ? saatNasional : saatDaerah)?.(); });
  el.append(ik, teks, cat, tb); tulis(); wadah?.append(el);
  return {
    el,
    nasional(ya) { el.dataset.keadaan = ya ? "nasional" : "tersaring"; tulis(); },
    batasHilang(ya) { cat.hidden = !ya; cat.textContent = ya ? "batas belum ketemu, peta menampilkan seluruh Indonesia" : ""; }
  };
}

/* teks bersama (D3, D10, D16): satu tempat untuk kalimat daerah kosong dan batas belum termuat */
export const namaDaerah = w => String(w?.label || "").replace(/^BPBD\s+/i, "").trim() || "daerah ini";
export const kosong = (w, benda) => `Belum ada ${benda} tercatat untuk ${namaDaerah(w)}`;
export const belumTermuat = w => `Batas ${namaDaerah(w)} belum termuat, daftar belum bisa disaring`;
/* data tingkat provinsi: provinsi sama saja */
export const cocokProv = (w, prov) => !!w && /^\d{2}$/.test(String(prov ?? "").slice(0, 2)) && String(prov).slice(0, 2) === w.prov;

/* sisipkan CSS pil sekali (idempoten) */
export function pasangCss() {
  if (typeof document === "undefined" || document.querySelector('link[href="/inti/wilayah_bpbd.css"]')) return;
  const l = document.createElement("link"); l.rel = "stylesheet"; l.href = "/inti/wilayah_bpbd.css"; document.head.append(l);
}

/* halaman di bawah /instansi/: wilayah dari GET /api/instansi/saya (satu janji, memo); gagal atau tanpa sesi profil = null */
let SAYA = null;
export function dariInstansi() {
  if (!SAYA) SAYA = fetch("/api/instansi/saya", {credentials: "same-origin"}).then(r => r.ok ? r.json() : null).then(dariSaya).catch(() => null);
  return SAYA;
}

/* saring d.temuan (larik berlat/lon) ke batas daerah bila atribut ada; batas gagal = temuan kosong + batasGagal (belum bisa diperiksa, bukan kosong) */
export async function saringTemuan(d) {
  const w = baca();
  if (!w || !Array.isArray(d?.temuan)) return d;
  const batas = await muatBatas(w);
  return batas.length ? {...d, temuan: saringTitik(w, d.temuan, batas)} : {...d, temuan: [], batasGagal: true};
}

/* pemasang umum halaman peta: baca atribut, muat batas, terbang, pasang pil. null = bukan akun BPBD (halaman tampil seperti biasa) */
export async function pasangPeta({peta, wadahPil, bbNasional, padding, maxZoom, keDaerah, lepas} = {}) {
  const w = baca();
  if (!w) return null;
  const batas = await muatBatas(w);
  const batasGagal = !batas.length;
  const ke = () => !batasGagal && terbang(peta, w, batas, w.tingkat === "kab" ? {padding, maxZoom, prov: () => w.prov} : {padding, maxZoom});
  ke();
  let nas = false;
  const p = pil(wadahPil, w, {
    saatNasional: () => { nas = true; lepas?.(); if (bbNasional) peta?.fitBounds?.(bbNasional, {padding: padding ?? 40, duration: 0, maxZoom: maxZoom ?? 10}); },
    saatDaerah: () => { nas = false; keDaerah?.(); ke(); }
  });
  p?.batasHilang(batasGagal);
  return {w, batas, batasGagal, nama: namaDaerah(w), kosong: b => kosong(w, b), nasional: () => nas};
}

/* ---- tab mode BPBD (K9, D13, D16): satu implementasi untuk semua halaman bencana (KEPUTUSAN-CAKUPAN D3, D10) ---- */
/* Daftar izin: <html data-bpbd-tab> bila Worker menulisnya, selain itu cadangan (TAB_BPBD halaman); "alih" selalu ikut. Tanpa DOM bila akar diberikan. */
export function tabIzin(cadangan, alih = ["peta"], akar) {
  const el = akar === undefined ? (typeof document !== "undefined" ? document.documentElement : null) : akar;
  const atr = el?.dataset?.bpbdTab;
  return new Set([...(atr ? atr.split(",").map(t => t.trim()).filter(Boolean) : cadangan), ...alih]);
}

/* Tab terlarang ditandai .cw-kunci (wilayah_bpbd.css); fungsi buka tab halaman dibungkus supaya jalur atau tautan ke tab itu jatuh ke tab alih.
   Tab yang disembunyikan pemilik tidak pernah dirakit halaman, jadi tetap tersembunyi (D13). "Seluruh Indonesia" tidak mengubah daftar (D9). */
export function kunciTab(cadangan, {tombol = "#tabs button[data-t]", data = "t", fungsi = "bukaTab", alih = "peta", kini = null} = {}) {
  const izin = tabIzin(cadangan, [alih]);
  const tandai = () => document.querySelectorAll(tombol).forEach(b => b.classList.toggle("cw-kunci", !izin.has(b.dataset[data])));
  tandai();
  /* tombol yang disisipkan belakangan (tab Operasi dari operasi.js) ikut ditandai */
  for (const ind of new Set([...document.querySelectorAll(tombol)].map(b => b.parentElement).filter(Boolean))) new MutationObserver(tandai).observe(ind, {childList: true});
  const asli = window[fungsi];
  if (typeof asli === "function") window[fungsi] = (id, ...sisa) => asli(izin.has(id) ? id : alih, ...sisa);
  const k = kini?.();
  if (k && !izin.has(k)) window[fungsi](alih);
  return izin;
}

/* Varian halaman peta bersama (banjir, cuaca, udara, pesisir): tab terlarang dibuang dari menu (TAB_SEMBUNYI + tombol), jalurnya jatuh ke tab alih.
   tabs = TABS halaman ([[id, ...]]), sembunyi = TAB_SEMBUNYI (Set), jadi = pemetaan id tautan ke id tab bila ada (ID_JADI banjir). Dipanggil sebelum tab pertama dibuka. */
export function buangTab(cadangan, {tabs, sembunyi, tombol = "#tabs button[data-t]", data = "t", fungsi = "bukaTab", alih = "peta", jadi = x => x} = {}) {
  const izin = tabIzin(cadangan, [alih]), asli = window[fungsi];
  for (const [id] of tabs || []) if (!izin.has(id)) sembunyi?.add(id);
  document.querySelectorAll(tombol).forEach(b => { if (!izin.has(b.dataset[data])) b.remove(); });
  window[fungsi] = (id, dorong = true) => izin.has(jadi(id)) ? asli(id, dorong) : asli(alih, true);
  return izin;
}

/* ---- berita per daerah (D16) ---- */
/* butir ber-prov (kode) dan kab ("PP|Nama"): tingkat prov lewat kode provinsi, tingkat kab lewat nama baku; tanpa wilayah lengkap tidak tampil */
export const diWilayah = (w, prov, kab) => !w ? false : w.tingkat === "prov" ? (prov || []).some(p => cocokProv(w, p))
  : (kab || []).some(k => { const i = String(k).indexOf("|"); return i > 0 && cocok(w, String(k).slice(0, i), String(k).slice(i + 1)); });

/* Saring berkas berita {artikel, cerita, harian, media} ke daerah. cerita: "artikel" = cerita yang dirujuk artikel lolos, "sendiri" = cerita ber-prov/kab sendiri.
   harian: hitung ulang deret harian, topik, dan media dari artikel lolos; hari sebelum artikel tertua di berkas dibuang, bukan ditulis 0. Kartu angka nasional tidak dirakit. */
export function saringBerita(w, d, {harian = false, cerita = "artikel"} = {}) {
  if (!d || !w) return d;
  const semua = d.artikel || [], artikel = semua.filter(a => diWilayah(w, a.prov, a.kab));
  let cer;
  if (cerita === "sendiri") cer = (d.cerita || []).filter(c => diWilayah(w, c.prov, c.kab));
  else { const ids = new Set(artikel.map(a => a.cerita)); cer = (d.cerita || []).filter(c => ids.has(c.id)); }
  const media = [...artikel.reduce((m, a) => m.set(a.sumber, (m.get(a.sumber) || 0) + 1), new Map())].map(([sumber, n]) => ({sumber, n})).sort((a, b) => b.n - a.n);
  const hasil = {...d, artikel, cerita: cer, media};
  if (!harian) return hasil;
  const hariArt = a => String(a.tgl || "").slice(0, 10), awal = semua.map(hariArt).filter(Boolean).sort()[0], hr = {}, sc = {};
  for (const t of Object.keys(d.harian || {})) if (awal && t >= awal) hr[t] = {n: 0, cerita: 0, per_topik: {}};
  for (const a of artikel) {
    const t = hariArt(a), h = hr[t]; if (!h) continue;
    h.n++; (sc[t] ||= new Set()).add(a.cerita);
    for (const p of a.topik || []) h.per_topik[p] = (h.per_topik[p] || 0) + 1;
  }
  for (const [t, x] of Object.entries(sc)) hr[t].cerita = x.size;
  return {...hasil, harian: hr};
}

/* pembungkus untuk halaman yang membaca window.CwBerita.saring(d) (banjir, cuaca, udara): hasil di-memo per berkas */
export function beritaKab(w, benda, opsi) {
  const memo = new WeakMap();
  return {kosong: kosong(w, benda), saring(d) { if (!memo.has(d)) memo.set(d, saringBerita(w, d, opsi)); return memo.get(d); }};
}

const OPSI_BERITA = {harian: true, cerita: "sendiri"};
/* Pasang penyaring berita pada objek Berita halaman (global klasik). url = berkas yang dibaca Berita.render; benda = kata untuk kalimat kosong.
   Mengembalikan {aktif(ya)} untuk pil: aktif(false) = "Seluruh Indonesia" (data mentah), aktif(true) = kembali ke daerah. */
export function pasangBerita(B, w, {url, benda, kalimatKosong, wadah = "#berita"}) {
  if (!B || typeof B.render !== "function") return null;
  let mentah = null, nyala = true;
  const asli = B.render;
  B.render = async function (...a) {
    if (nyala && !mentah) {
      try { mentah = await muatJSON(url); } catch (e) { return asli.apply(this, a); }   // gagal dimuat: pesan halaman apa adanya
      this.d = saringBerita(w, mentah, OPSI_BERITA);
    }
    if (nyala && !this.d?.artikel?.length) { const el = document.querySelector(wadah); if (el) el.innerHTML = `<div class="kosong">${esc(kalimatKosong(benda))}.</div>`; return; }
    return asli.apply(this, a);
  };
  const tampil = () => document.querySelector(wadah)?.closest(".page")?.classList.contains("on");
  if (tampil()) nanti(() => B.render());   // tab Berita sudah terbuka sebelum modul ini dimuat: gambar ulang tersaring
  return {
    aktif(ya) {
      nyala = ya; if (!mentah) { if (!ya) B.d = null; return; }
      B.d = ya ? saringBerita(w, mentah, OPSI_BERITA) : mentah;
      if (tampil()) nanti(() => B.render());
    }
  };
}

if (typeof window !== "undefined") window.WilayahBpbd = {bakuKab, periksa, baca, dariSaya, cocok, dalamPoligon, kotak, cariBatas, terbang, pil, urlBatas, muatBatas, saringTitik, namaDaerah, kosong, belumTermuat, cocokProv, pasangCss, dariInstansi, saringTemuan, pasangPeta, tabIzin, kunciTab, buangTab, diWilayah, saringBerita, beritaKab, pasangBerita};
