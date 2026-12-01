/* Halaman publik /lapor/hari-ini (LK-06). Satu fetch tanpa parameter; saring jenis dan provinsi di klien.
   Pilihan provinsi diambil dari nama provinsi di kartu yang sedang tampil (lokasi.prov), jadi tanpa kode provinsi dan tanpa daftar tambahan. */
import {kartuPublik, el, ikon, jam} from "/lapor/kartu_publik.js";
import {IKON as IKON_BENCANA} from "/inti/kepala.js";

const $ = id => document.getElementById(id);
const ikonJenis = j => { const t = j.toLowerCase();
  const k = t.includes("banjir") ? "banjir" : t.includes("gempa") ? "gempa" : t.includes("cuaca") ? "cuaca" : t.includes("kering") ? "kekeringan" : t.includes("gunung") ? "gunungapi" : t.includes("gelombang") || t.includes("abrasi") ? "pesisir" : t.includes("kebakaran") || t.includes("karhutla") ? "karhutla" : null;
  return k ? ikon("x", IKON_BENCANA[k]) : ikon("titik"); };
const state = {baris: [], jenis: "", prov: ""};
let peta = null, petaSiap = null;
/* mode BPBD (cakupan-wilayah CW-09, D9, D16): atribut data-bpbd-wilayah hanya ditulis Worker untuk PIC BPBD bersesi profil; tanpa atribut halaman tetap seperti untuk warga.
   Provinsi disaring server (?prov=), kab/kota dicocokkan di klien. "Seluruh Indonesia" melepas saringan dan zoom sampai halaman dimuat ulang.
   Modul wilayah dan saringan hanya dimuat bila atribut ada (INP: warga tidak mengunduhnya); /inti/wilayah_bpbd.js tanpa ?v= seperti pemakai lain, satu instance. */
let CW = null, CWM = null, cwNasional = false, cwPilan = null;   // CWM = {w: /inti/wilayah_bpbd.js, c: /lapor/cakupan.js}
const cwSiap = document.documentElement.dataset.bpbdWilayah
  ? Promise.all([import("/inti/wilayah_bpbd.js"), import("/lapor/cakupan.js?v=2")]).then(([w, c]) => { CWM = {w, c}; CW = w.baca(); }).catch(e => console.warn("wilayah BPBD:", e?.message || e))
  : Promise.resolve();
const cwAktif = () => CW && !cwNasional ? CW : null;
const urlHariIni = w => w && CWM ? CWM.c.urlHariIni(w) : "/api/lapor/hari-ini";
const saringHariIni = (baris, w) => w && CWM ? CWM.c.saringHariIni(baris, w, CWM.w.cocok) : baris;
/* batas daerah untuk terbang: muatBatas inti ([] bila gagal) -> kotak, atau null (tidak menebak) */
const cwBatas = () => cwBatas.j ||= (CW ? CWM.w.muatBatas(CW).then(f => f.length ? CWM.w.kotak(f) : null).catch(() => null) : Promise.resolve(null));
cwSiap.then(() => { if (!CW) return;
  const wd = document.createElement("div"); wd.className = "hi-cw"; $("stempel").before(wd);
  cwPilan = CWM.w.pil(wd, CW, {saatNasional: () => { cwNasional = true; muat(); }, saatDaerah: () => { cwNasional = false; muat(); }}); });

async function muat() {
  $("daftar").setAttribute("aria-busy", "true"); rangka();
  try {
    const w = cwAktif(), r = await fetch(urlHariIni(w), {headers: {accept: "application/json"}});
    if (r.status === 404) return keadaan("Halaman ini belum dibuka.");
    if (!r.ok) throw new Error(r.status);
    const d = await r.json();
    state.baris = saringHariIni(Array.isArray(d.baris) ? d.baris : [], w);
    $("stempel").textContent = d.dibuat ? `Diperbarui ${jam(d.dibuat)} WIB` : "";
    gambarSaring(); gambarDaftar(); $("daftar").setAttribute("aria-busy", "false");
  } catch { keadaan("Data belum bisa dimuat. Coba lagi.", true); }
}
function rangka() {
  const w = $("daftar"); w.replaceChildren(...[0, 1, 2].map(() => { const s = el("div", "hi-kartu hi-rangka"); s.append(el("i"), el("i"), el("i")); return s; }));
  w.setAttribute("aria-label", "Memuat daftar kejadian");
}
function keadaan(teks, ulang) {
  const b = el("div", "hi-keadaan"); b.setAttribute("role", ulang ? "alert" : "status"); b.append(el("p", null, teks));
  if (ulang) { const t = el("button", "hi-tombol", "Coba lagi"); t.type = "button"; t.addEventListener("click", muat); b.append(t); }
  $("daftar").replaceChildren(b); $("daftar").setAttribute("aria-busy", "false"); $("daftar").setAttribute("aria-label", "Daftar kejadian");
  $("saring").hidden = true; $("kolomPeta").hidden = true; $("stempel").textContent = "";
}
function gambarSaring() {
  const w = $("saring"), jenis = [...new Set(state.baris.map(b => b.jenis))].sort((a, b) => a.localeCompare(b, "id"));
  $("kolomPeta").hidden = false;
  gambarProv();
  if (jenis.length < 2) { w.hidden = true; state.jenis = ""; return; }
  const buat = (nilai, label, ik) => { const b = el("button", "hi-chip"); b.type = "button"; b.dataset.jenis = nilai; b.setAttribute("aria-pressed", String(state.jenis === nilai));
    if (ik) b.append(ik); b.append(el("span", null, label)); return b; };
  w.replaceChildren(buat("", "Semua", null), ...jenis.map(j => buat(j, j, ikonJenis(j)))); w.hidden = false;
}
$("saring").addEventListener("click", e => {
  const b = e.target.closest(".hi-chip"); if (!b) return;
  state.jenis = b.dataset.jenis;
  for (const c of $("saring").children) c.setAttribute("aria-pressed", String(c === b));   // chrome kontrol: langsung
  requestAnimationFrame(() => setTimeout(gambarDaftar));                                    // isi berat: ditunda
});
/* saring provinsi: <select> asli berlabel; tampil hanya bila kartu berasal dari dua provinsi atau lebih */
const provKartu = b => b.lokasi?.prov || "";
function gambarProv() {
  const prov = [...new Set(state.baris.map(provKartu).filter(Boolean))].sort((a, b) => a.localeCompare(b, "id")), s = $("saringProv");
  if (!prov.includes(state.prov)) state.prov = "";
  if (prov.length < 2) { $("kotakProv").hidden = true; state.prov = ""; return; }
  const op = (nilai, label) => { const o = el("option", null, label); o.value = nilai; return o; };
  s.replaceChildren(op("", "Semua provinsi"), ...prov.map(p => op(p, p))); s.value = state.prov; $("kotakProv").hidden = false;
}
$("saringProv").addEventListener("change", e => { state.prov = e.target.value; requestAnimationFrame(() => setTimeout(gambarDaftar)); });   // pilihan tampil langsung, daftar dan peta ditunda
function tampil() { return state.baris.filter(b => (!state.jenis || b.jenis === state.jenis) && (!state.prov || provKartu(b) === state.prov)); }
function gambarDaftar() {
  const w = $("daftar"), t = tampil(); w.setAttribute("aria-label", "Daftar kejadian");
  if (!t.length) { const b = el("div", "hi-keadaan"); b.setAttribute("role", "status");
    b.append(el("p", null, `${cwAktif() ? CWM.w.kosong(CW, "laporan terverifikasi") : "Belum ada laporan terverifikasi"} dalam 24 jam terakhir. Ini bukan berarti tidak ada kejadian. Lihat Situasi bencana atau hubungi BPBD setempat.`)); w.replaceChildren(b); }
  else w.replaceChildren(...t.map(kartuPublik));
  gambarPeta(t);
  const id = location.hash.startsWith("#k-") ? document.getElementById(location.hash.slice(1)) : null; if (id) id.scrollIntoView({block: "nearest"});
}
/* peta: dimuat saat luang, bukan di handler klik */
function muatMaplibre() {
  if (window.maplibregl) return Promise.resolve();
  return muatMaplibre.j ||= new Promise((ok, gagal) => {
    document.head.append(Object.assign(document.createElement("link"), {rel: "stylesheet", href: "/vendor/maplibre/maplibre-gl.css"}));
    document.head.append(Object.assign(document.createElement("script"), {src: "/vendor/maplibre/maplibre-gl.js", onload: ok, onerror: gagal})); });
}
const tok = v => { const c = document.createElement("canvas").getContext("2d"); c.fillStyle = getComputedStyle(document.body).getPropertyValue(v).trim() || "gray"; c.fillRect(0, 0, 1, 1);
  const [r, g, b] = c.getImageData(0, 0, 1, 1).data; return `rgb(${r},${g},${b})`; };
const fc = t => ({type: "FeatureCollection", features: t.filter(b => b.titik).map(b => ({type: "Feature", geometry: {type: "Point", coordinates: [b.titik.lon, b.titik.lat]},
  properties: {id: b.id, judul: b.jenis, tempat: [b.lokasi.desa && `Desa/Kel. ${b.lokasi.desa}`, b.lokasi.kab].filter(Boolean).join(", ")}}))});
function pas(data, kb) {
  if (kb) return peta.fitBounds(kb, {padding: 48, maxZoom: 10, duration: 0});   // mode BPBD: terbang ke batas daerah
  if (!data.features.length) return peta.jumpTo({center: [118, -2], zoom: 3.6});
  const b = new maplibregl.LngLatBounds(); for (const f of data.features) b.extend(f.geometry.coordinates);
  peta.fitBounds(b, {padding: 48, maxZoom: 11, duration: 0});
}
function gambarPeta(t) {
  const idle = window.requestIdleCallback ? f => requestIdleCallback(f, {timeout: 3000}) : f => setTimeout(f, 200);
  idle(async () => {
    try { await muatMaplibre(); } catch { return; }
    const data = fc(t), kb = cwAktif() ? await cwBatas() : null;
    cwPilan?.batasHilang(!!cwAktif() && !kb && !data.features.length);
    if (peta) { await petaSiap; peta.getSource("hi")?.setData(data); pas(data, kb); return; }
    try { peta = new maplibregl.Map({container: $("peta"), style: "https://tiles.openfreemap.org/styles/positron", center: [118, -2], zoom: 3.6, attributionControl: {compact: true}}); }
    catch { $("kolomPeta").hidden = true; return; }   // tanpa WebGL: daftar kartu tetap lengkap
    peta.addControl(new maplibregl.NavigationControl({showCompass: false}), "top-right");
    petaSiap = new Promise(ok => peta.on("load", () => {
      peta.addSource("hi", {type: "geojson", data, cluster: true, clusterRadius: 40, clusterMaxZoom: 10});
      peta.addLayer({id: "kelompok", type: "circle", source: "hi", filter: ["has", "point_count"], paint: {"circle-color": tok("--head-bg"), "circle-radius": ["step", ["get", "point_count"], 16, 10, 22, 50, 28], "circle-stroke-width": 3, "circle-stroke-color": tok("--card")}});
      peta.addLayer({id: "kelompok-n", type: "symbol", source: "hi", filter: ["has", "point_count"], layout: {"text-field": ["get", "point_count"], "text-size": 13, "text-font": ["Noto Sans Bold"]}, paint: {"text-color": tok("--on-head")}});
      peta.addLayer({id: "titik", type: "circle", source: "hi", filter: ["!", ["has", "point_count"]], paint: {"circle-color": tok("--warn"), "circle-radius": 8, "circle-stroke-width": 2, "circle-stroke-color": tok("--card")}});
      peta.on("click", "kelompok", e => { const f = e.features[0]; peta.getSource("hi").getClusterExpansionZoom(f.properties.cluster_id).then(z => peta.easeTo({center: f.geometry.coordinates, zoom: z})); });
      peta.on("click", "titik", e => { const p = e.features[0].properties, box = el("div", "hi-pop"); box.append(el("b", null, p.judul), el("small", null, p.tempat));
        const l = el("button", "hi-tombol", "Lihat kartu"); l.type = "button";
        l.addEventListener("click", () => { const k = document.getElementById(`k-${p.id}`); if (!k) return; k.scrollIntoView({behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth", block: "nearest"}); k.focus({preventScroll: true}); k.classList.remove("sorot"); requestAnimationFrame(() => requestAnimationFrame(() => k.classList.add("sorot"))); });
        box.append(l); new maplibregl.Popup({offset: 10, closeButton: false}).setLngLat(e.features[0].geometry.coordinates).setDOMContent(box).addTo(peta); });
      for (const l of ["kelompok", "titik"]) { peta.on("mouseenter", l, () => { peta.getCanvas().style.cursor = "pointer"; }); peta.on("mouseleave", l, () => { peta.getCanvas().style.cursor = ""; }); }
      pas(data, kb); ok(); }));
  });
}
if (document.documentElement.dataset.bpbdWilayah) cwSiap.then(muat); else muat();   // tanpa atribut: persis seperti sebelumnya
