/* Kartu Gempa Terbaru di beranda /lapor (paket data/kajian-bnpb/lapor-prabencana, F-D, D29-D32, tiket PI-01).
   - Data: GET /api/gempa/terbaru?jam=24 (src/gempa.js). Tampil hanya bila ada gempa BMKG M 5,0 atau lebih dalam 24 jam, atau gempa BMKG
     yang memicu baris /api/peringatan/aktif untuk kab/kota pengguna (D29). Selain itu slot disembunyikan.
   - Isi resmi BMKG diteruskan apa adanya (D4, D30): magnitudo, kedalaman, waktu, wilayah, teks potensi tsunami BMKG. tsunami.kode kosong = kartu
     tidak menulis apa pun tentang tsunami (BMKG tidak menyebut tsunami; tidak dibaca sebagai pernyataan apa pun).
   - Perkiraan guncangan di lokasi pengguna dihitung di peramban dengan public/gempa/guncangan.js (dimuat sebagai skrip klasik, tidak diubah, D32),
     lewat jalur yang meneruskan lat/lon pusat gempa ke tebakJenis (D31), berpil Hipotesis. Tanpa anjuran tindakan dari angka MMI.
   - Titik pengguna: desa tersimpan F-A (localStorage KUNCI_DESA, tanpa GPS), GPS bila izin sudah diberikan, atau tombol. GPS tidak disimpan,
     tidak dikirim ke server, tidak masuk URL (D5).
   Fungsi murni diekspor bernama untuk uji Node (tests/lapor/prabencana_kartu.test.mjs); bagian DOM hanya jalan di peramban.
   Pasang: <div id="lp-gempa" hidden></div> di beranda, <link rel="stylesheet" href="/lapor/gempa_kartu.css">, <script type="module" src="/lapor/gempa_kartu.js"></script>. */

/* ---------------- fungsi murni ---------------- */
export const KUNCI_DESA = "lapor-risiko-desa";   // F-A (public/lapor/risiko.js): {kode, kab, kabKode, provKode, lat?, lon?} atau kode desa saja
export const M_AMBANG = 5, JAM_MAKS = 24;
export const JUDUL_HIPOTESIS = "Perkiraan model guncangan Centurisk97, belum diuji pada laporan Dirasakan BMKG";
export const DI_LUAR = "Perkiraan di lokasi ini di luar rentang model.";
/* deskripsi skala MMI baku (ALGORITMA.md §6); tidak ada anjuran tindakan */
export const KALIMAT_MMI = {
  3: "Dirasakan di dalam rumah, seperti ada truk lewat.",
  4: "Dirasakan banyak orang di dalam rumah; jendela dan pintu bergetar.",
  5: "Dirasakan hampir semua orang; benda kecil bergeser.",
  6: "Dirasakan semua orang; plester dinding bisa retak.",
  7: "Bangunan lemah rusak.",
  8: "Bangunan biasa rusak sebagian."};
export const ROMAWI = {3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII", 8: "VIII"};
const JAM = 3600e3;

/* "gabung" = BMKG yang digabung dengan USGS; magnitudo, lokasi, dan potensi tetap milik BMKG (src/gempa.js satukan) */
export const dariBmkg = g => g?.sumber === "bmkg" || g?.sumber === "gabung";
export const koma = (x, d = 1) => Number(x).toFixed(d).replace(".", ",");
export const angkaM = g => `M ${koma(g.m)}`;

/* kab pengguna {prov: "32", nama: "Bogor"} memakai nama kab yang sama dengan kolom prov/kab baris peringatan (kunci wilayah "prov|kab") */
export function kabDariDesa(d) {
  if (!d || typeof d !== "object") return null;
  const prov = String(d.provKode || String(d.kode || "").slice(0, 2) || ""), nama = typeof d.kab === "string" ? d.kab.trim() : "";
  return prov && nama ? {prov, nama} : null;
}

/* baris peringatan BMKG jenis gempa untuk kab pengguna yang berasal dari gempa g (kunci "gempa:<kej>:..." atau titik yang sama) */
export function memicuDiKab(g, peringatan, kab) {
  if (!kab || !Array.isArray(peringatan)) return false;
  return peringatan.some(p => p?.jenis === "gempa" && p.sumber === "BMKG" && String(p.prov) === kab.prov && p.kab === kab.nama
    && ((g.kej && String(p.kunci || "").startsWith(`gempa:${g.kej}:`))
      || (p.lat != null && p.lon != null && Math.abs(p.lat - g.lat) < 0.01 && Math.abs(p.lon - g.lon) < 0.01)));
}

/* gempa yang layak tampil (D29): BMKG, paling lama 24 jam, M >= 5,0 atau memicu peringatan di kab pengguna; yang terbaru. null = kartu tidak tampil */
export function pilihGempa(daftar, {kini = Date.now(), kab = null, peringatan = []} = {}) {
  const calon = (Array.isArray(daftar) ? daftar : []).filter(g => {
    const t = Date.parse(g?.waktu);
    if (!dariBmkg(g) || !Number.isFinite(t) || !Number.isFinite(g.m) || !Number.isFinite(g.lat) || !Number.isFinite(g.lon)) return false;
    if (t > kini + 5 * 60e3 || kini - t > JAM_MAKS * JAM) return false;
    return g.m >= M_AMBANG || memicuDiKab(g, peringatan, kab);
  });
  calon.sort((a, b) => Date.parse(b.waktu) - Date.parse(a.waktu));
  return calon[0] || null;
}

/* baris tsunami (D30): null bila kode kosong atau teks kosong; awas = kode 1-3 (tampil tebal di atas magnitudo). Teks BMKG apa adanya. */
export function barisTsunami(g) {
  const k = g?.tsunami?.kode, teks = typeof g?.tsunami?.teks === "string" ? g.tsunami.teks.trim() : "";
  if (k == null || !teks) return null;
  return {teks, awas: k >= 1 && k <= 3};
}

export function waktuRelatif(waktu, kini = Date.now()) {
  const d = Math.max(0, kini - Date.parse(waktu)), mnt = Math.floor(d / 60e3);
  if (mnt < 1) return "baru saja";
  if (mnt < 60) return `${mnt} menit lalu`;
  return `${Math.floor(mnt / 60)} jam lalu`;
}
export const waktuWib = waktu => new Date(Date.parse(waktu) + 7 * JAM).toISOString().replace(/^(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d).*$/, "$3/$2/$1 $4.$5 WIB");

export function jarakKm(la1, lo1, la2, lo2) {   // haversine
  const r = Math.PI / 180, a = Math.sin((la2 - la1) * r / 2) ** 2 + Math.cos(la1 * r) * Math.cos(la2 * r) * Math.sin((lo2 - lo1) * r / 2) ** 2;
  return 2 * 6371.0088 * Math.asin(Math.min(1, Math.sqrt(a)));
}

/* M = GempaGuncangan.pasang(model). Jenis gempa ditebak dengan lat/lon pusat gempa (pola M.kecamatan), lalu diteruskan eksplisit ke M.mmi,
   jadi gempa M >= 7 di kedalaman 15-50 km tidak melempar galat. Galat, MMI < 3, atau MMI > 8 = di luar rentang model. */
export function perkiraanDiLokasi(M, g, titik) {
  const luar = {diLuar: true, kalimat: DI_LUAR};
  try {
    if (!M || !g || !titik || ![g.m, g.lat, g.lon, g.dalam, titik.lat, titik.lon].every(Number.isFinite)) return luar;
    const repi = jarakKm(g.lat, g.lon, titik.lat, titik.lon), jenis = M.tebakJenis(g.dalam, g.m, g.lat, g.lon), v = M.mmi(g.m, repi, g.dalam, jenis);
    if (!Number.isFinite(v) || v < 3 || v > 8) return {...luar, jarak: repi};
    const kelas = Math.round(v);
    return {diLuar: false, mmi: v, kelas, romawi: ROMAWI[kelas], kalimat: `Skala MMI ${ROMAWI[kelas]}: ${KALIMAT_MMI[kelas]}`, jarak: repi, jenis};
  } catch { return luar; }
}

/* nilai localStorage F-A -> {kode, kabKode, kab, provKode, lat, lon} atau null; string = kode desa saja */
export function bacaDesa(nilai) {
  let d = nilai;
  if (typeof d === "string") { try { d = JSON.parse(d); } catch { /* kode polos */ } }
  if (typeof d === "string") d = {kode: d};
  if (!d || typeof d !== "object" || !/^\d\d\.\d\d\.\d\d\.\d{4}$/.test(String(d.kode || ""))) return null;
  const out = {kode: d.kode, kabKode: d.kabKode || d.kode.slice(0, 5), kab: typeof d.kab === "string" ? d.kab : null, provKode: d.provKode || d.kode.slice(0, 2), desa: typeof d.desa === "string" ? d.desa : null};
  if (Number.isFinite(d.lat) && Number.isFinite(d.lon)) { out.lat = d.lat; out.lon = d.lon; }
  return out;
}

/* pusat kotak batas desa: rumus yang sama dengan pusat() di src/lapor_wilayah.js, dari aset publik /geo/desa/<kab>.json */
export function pusatDesaDariGeo(fc, kode) {
  const f = (fc?.features || []).find(x => x?.properties?.kd === kode);
  if (!f) return null;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const r of (f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates).flat())
    for (const [x, y] of r) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  return {lat: (y0 + y1) / 2, lon: (x0 + x1) / 2};
}

/* ---------------- DOM (peramban saja) ---------------- */
const el = (tag, kelas, teks) => { const e = document.createElement(tag); if (kelas) e.className = kelas; if (teks != null) e.textContent = teks; return e; };
const ikon = id => { const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"), u = document.createElementNS("http://www.w3.org/2000/svg", "use"); s.setAttribute("aria-hidden", "true"); u.setAttribute("href", `#${id}`); s.append(u); return s; };
const ambil = (u, ms = 10000) => fetch(u, {signal: AbortSignal.timeout(ms)}).then(r => r.ok ? r.json() : null).catch(() => null);

let modelJanji = null;
function muatModel() {
  modelJanji ??= new Promise((ok, gagal) => {
    if (window.GempaGuncangan) return ok();
    const s = document.createElement("script"); s.src = "/gempa/guncangan.js"; s.async = true;
    s.onload = () => ok(); s.onerror = () => gagal(new Error("guncangan.js gagal dimuat")); document.head.append(s);
  }).then(() => ambil("/gempa/data/model_guncangan.json", 15000)).then(m => { if (!m || !window.GempaGuncangan) { modelJanji = null; return null; } return window.GempaGuncangan.pasang(m); })   // gagal sesaat tidak ditembolok
    .catch(() => { modelJanji = null; return null; });
  return modelJanji;
}

function desaTersimpan() { try { return bacaDesa(localStorage.getItem(KUNCI_DESA)); } catch { return null; } }
async function titikDesa(d) {
  if (!d) return null;
  if (Number.isFinite(d.lat)) return {lat: d.lat, lon: d.lon, asal: d.desa ? `dari tengah Desa ${d.desa}` : "dari tengah desa tersimpan"};
  const p = pusatDesaDariGeo(await ambil(`/geo/desa/${d.kabKode}.json`, 15000), d.kode);
  return p ? {...p, asal: d.desa ? `dari tengah Desa ${d.desa}` : "dari tengah desa tersimpan"} : null;
}
const posisiGps = () => new Promise(ok => {
  if (!navigator.geolocation) return ok(null);
  setTimeout(() => ok(null), 20000);   // dialog izin ditutup tanpa jawaban: sebagian peramban tidak memanggil callback sama sekali
  navigator.geolocation.getCurrentPosition(p => ok({lat: p.coords.latitude, lon: p.coords.longitude, asal: "dari lokasi perangkat ini"}), () => ok(null), {enableHighAccuracy: false, timeout: 15000, maximumAge: 600000});
});
async function gpsSudahDiizinkan() { try { return (await navigator.permissions?.query({name: "geolocation"}))?.state === "granted"; } catch { return false; } }

function tautanPanduan() {
  const a = el("a", "lp-kedua"); a.href = "/lapor/?edukasi=gempa"; a.append(ikon("i-bantuan"), "Panduan saat gempa");
  a.addEventListener("click", e => {   // pemicu Edukasi di beranda (lapor.js aksi "edukasi"): buka kelompok Edukasi lalu topik Gempa bumi
    const pemicu = document.querySelector('#lBeranda [data-aksi="edukasi"]'); if (!pemicu) return;
    e.preventDefault(); pemicu.click();
    requestAnimationFrame(() => { const d = [...document.querySelectorAll("#daftarBantu details.lp-faq2")].find(x => /^\s*Gempa bumi/.test(x.querySelector(".lp-faq-judul span")?.textContent || ""));
      if (d) { d.open = true; d.scrollIntoView({block: "start", behavior: "smooth"}); } });
  });
  return a;
}

function bagianPerkiraan(g) {
  const w = el("div", "lp-gk-kira"), kep = el("div", "lp-gk-kira-kep"), pil = el("span", "lp-pil lp-gk-hipo", "Hipotesis");
  pil.title = JUDUL_HIPOTESIS; kep.append(el("b", null, "Perkiraan guncangan di lokasi Anda"), pil);
  const isi = el("div", "lp-gk-kira-isi"); isi.setAttribute("aria-live", "polite"); w.append(kep, isi);
  const tulis = async titik => {
    isi.replaceChildren(el("p", "lp-redup lp-kecil", "Menghitung perkiraan..."));
    const M = await muatModel();
    const h = M ? perkiraanDiLokasi(M, g, titik) : {diLuar: true, kalimat: DI_LUAR};
    const teks = el("div", "lp-gk-kira-teks"), p = el("p", "lp-gk-kalimat", h.romawi ? KALIMAT_MMI[h.kelas] : h.kalimat);
    const asal = Number.isFinite(h.jarak) ? el("p", "lp-redup lp-kecil", `Sekitar ${Math.round(h.jarak).toLocaleString("id-ID")} km dari pusat gempa, ${titik.asal}.`) : null;
    teks.append(...[p, asal].filter(Boolean));
    if (h.romawi) { const b = el("span", `lp-gk-mmi ${h.kelas >= 7 ? "k3" : h.kelas >= 5 ? "k2" : "k1"}`); b.append(el("small", null, "MMI"), el("b", null, h.romawi)); b.title = `Skala MMI ${h.romawi}`; isi.replaceChildren(b, teks); isi.classList.add("ada"); }
    else { isi.classList.remove("ada"); isi.replaceChildren(teks); }
  };
  const tombol = () => {
    const b = el("button", "lp-kedua"); b.type = "button"; b.append(ikon("i-lokasi"), "Hitung untuk lokasi saya");
    b.addEventListener("click", async () => { b.disabled = true; const t = await posisiGps();
      if (t) tulis(t); else { b.disabled = false; isi.replaceChildren(el("p", "lp-redup lp-kecil", "Lokasi belum bisa dibaca. Izinkan lokasi untuk situs ini, lalu coba lagi."), b); } });
    isi.replaceChildren(b);
  };
  (async () => {
    const t = await titikDesa(desaTersimpan()) || (await gpsSudahDiizinkan() ? await posisiGps() : null);
    if (t) tulis(t); else tombol();
  })();
  return w;
}

export function gambarKartu(g, kini = Date.now()) {
  const k = el("section", "lp-pw-kartu lp-gk"), kep = el("div", "lp-pw-kep lp-gk-kep"), ik = el("span", "lp-pw-ik"); ik.append(ikon("b-gempa"));
  const t = el("div"); t.append(el("b", null, "Gempa terbaru"));
  const jam = el("time", "lp-gk-waktu", waktuRelatif(g.waktu, kini)); jam.dateTime = g.waktu; jam.title = waktuWib(g.waktu);
  kep.append(ik, t, jam); k.append(kep);
  const resmi = el("div", "lp-gk-resmi"), ts = barisTsunami(g);
  if (ts?.awas) { const x = el("p", "lp-gk-tsunami awas"); x.append(ikon("i-sirene"), ts.teks); resmi.append(x); }
  const utama = el("div", "lp-gk-utama"), mag = el("div", "lp-gk-mag"), m = angkaM(g).replace(/^M\s*/, "");
  mag.append(el("small", null, "Magnitudo"), el("b", null, m)); mag.title = angkaM(g);
  const info = el("div", "lp-gk-info");
  if (g.wilayah) info.append(el("p", "lp-gk-wilayah", g.wilayah));
  const meta = el("div", "lp-gk-meta");
  if (Number.isFinite(g.dalam)) { const x = el("span"); x.append(ikon("k-turun"), `Kedalaman ${Math.round(g.dalam).toLocaleString("id-ID")} km`); meta.append(x); }
  { const x = el("span"); x.append(ikon("k-jam"), waktuWib(g.waktu)); meta.append(x); }
  info.append(meta);
  utama.append(mag, info); resmi.append(utama);
  const kaki = el("p", "lp-gk-sumber");
  if (ts && !ts.awas) { const x = el("span", "lp-gk-ts"); x.append(ikon("b-gelombang"), ts.teks); kaki.append(x); }
  { const x = el("span", "lp-pil lp-gk-bmkg"); x.append(ikon("i-centang"), "Info BMKG"); kaki.append(x); } resmi.append(kaki);
  k.append(resmi, bagianPerkiraan(g));
  const aksi = el("div", "lp-pw-aksi lp-gk-aksi");
  if (g.shakemap) { const a = el("a", "lp-kedua"); a.href = g.shakemap; a.target = "_blank"; a.rel = "noopener"; a.append(ikon("k-peta"), "Peta guncangan BMKG"); aksi.append(a); }
  aksi.append(tautanPanduan()); k.append(aksi);
  return k;
}

let terakhir = 0, idTampil = null, urutKartu = 0;
export async function pasangKartu(slot) {
  terakhir = Date.now(); const n = ++urutKartu;
  const d = desaTersimpan(), kab = kabDariDesa(d);
  const [j, p] = await Promise.all([ambil("/api/gempa/terbaru?jam=24"), kab ? ambil("/api/peringatan/aktif") : null]);
  if (n !== urutKartu) return null;   // jawaban usang dibuang
  slot.dataset.lpSiap = "1";   // kartu gempa sudah diputuskan tampil atau tidak; gulir dari notifikasi erupsi menunggu ini supaya tidak melompat
  if (j === null) return null;        // galat jaringan: kartu yang sudah tampil dibiarkan
  const g = pilihGempa(j?.gempa, {kab, peringatan: p?.peringatan || []});
  if (!g) { slot.replaceChildren(); slot.hidden = true; idTampil = null; return null; }
  if (g.id === idTampil && slot.firstChild) { const w = slot.querySelector(".lp-gk-waktu"); if (w) w.textContent = waktuRelatif(g.waktu); return g; }
  idTampil = g.id; slot.replaceChildren(gambarKartu(g)); slot.hidden = false; return g;
}

if (typeof document !== "undefined") {
  const slot = document.getElementById("lp-gempa");
  if (slot) {
    pasangKartu(slot);
    document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && Date.now() - terakhir > 5 * 60e3) pasangKartu(slot); });
  }
}
