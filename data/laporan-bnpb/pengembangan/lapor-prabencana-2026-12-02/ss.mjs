// Tangkapan layar laporan pengembangan Lapor Bencana pra-bencana (paket data/kajian-bnpb/lapor-prabencana).
// Sumber: server tinjau lokal http://localhost:8800 (kode folder kerja, data publik dari centurisk97.id, /api/lapor/* dijawab mesin lokal).
// Jalankan: node data/laporan-bnpb/pengembangan/lapor-prabencana-2026-12-02/ss.mjs   -> folder ss/ di sebelah berkas ini.
// Data laporan kegiatan di tangkapan adalah isian uji yang ditandai "Uji coba tampilan", tersimpan hanya di mesin lokal.
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
import {luncur} from "../../generator/pw.mjs";

const DI = path.dirname(fileURLToPath(import.meta.url)), KELUAR = path.join(DI, "ss"), ASAL = "http://localhost:8800";
fs.mkdirSync(KELUAR, {recursive: true});
const NAMA_UJI = "Uji Coba", NOMOR_UJI = "81346271958";   // nomor rekaan, lolos pola nomor seluler; bukan nomor siapa pun yang diketahui

const b = await luncur();
async function halaman({lebar = 1280, tinggi = 900, hp = false, desa = null} = {}) {
  const ctx = await b.newContext({viewport: {width: lebar, height: tinggi}, deviceScaleFactor: 2, isMobile: hp, hasTouch: hp, locale: "id-ID", timezoneId: "Asia/Jakarta"});
  await ctx.addInitScript(([d]) => {
    localStorage.setItem("pk-tema", JSON.stringify("light")); localStorage.setItem("lapor-tur", "1");
    if (d) localStorage.setItem("lapor-risiko-desa", JSON.stringify(d));
  }, [desa]);
  const p = await ctx.newPage();
  return p;
}
const tunggu = ms => new Promise(r => setTimeout(r, ms));
async function buka(p, jalur = "/lapor/") { await p.goto(ASAL + jalur, {waitUntil: "networkidle"}); await tunggu(2500); await p.evaluate(() => document.querySelectorAll(".lp-pembuka").forEach(x => x.remove())); }
/* nomor uji disamarkan di tangkapan (repo publik): tiap teks yang memuat nomor diganti titik */
const samarNomor = p => p.evaluate(n => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); const re = new RegExp("[+]?(62)?[ ]?0?" + n.split("").join("[ ]?"), "g");
  for (let t; (t = w.nextNode());) if (re.test(t.nodeValue)) { re.lastIndex = 0; t.nodeValue = t.nodeValue.replace(re, "+62 8xx xxxx xxxx"); } }, NOMOR_UJI);
async function ss(p, nama, sel, pad = 0) {
  const e = typeof sel === "string" ? p.locator(sel).first() : sel;
  await e.scrollIntoViewIfNeeded(); await tunggu(400);
  if (!pad) return e.screenshot({path: path.join(KELUAR, nama + ".png")});
  const k = await e.boundingBox();
  return p.screenshot({path: path.join(KELUAR, nama + ".png"), clip: {x: Math.max(0, k.x - pad), y: Math.max(0, k.y - pad), width: k.width + pad * 2, height: k.height + pad * 2}});
}
async function cariDesa(teks) {
  const r = await fetch(ASAL + "/api/lapor/risiko", {method: "POST", headers: {"content-type": "application/json", "x-pb": "1"}, body: JSON.stringify({cari: teks})});
  return (await r.json()).hasil?.[0];
}
async function desaTitik(lat, lon) {
  const r = await fetch(ASAL + "/api/lapor/risiko", {method: "POST", headers: {"content-type": "application/json", "x-pb": "1"}, body: JSON.stringify({lat, lon})});
  const j = await r.json(); const d = j.desa;
  return d ? {kode: d.kode, desa: d.nama, kab: d.kab, kabKode: d.kabKode, provKode: d.provKode, lat: d.lat ?? null, lon: d.lon ?? null} : null;
}

const cibiuk = await cariDesa("Cibiuk Kaler");
const DESA = {kode: cibiuk.kode, desa: cibiuk.desa, kab: cibiuk.kab, kabKode: cibiuk.kabKode ?? null, provKode: cibiuk.kode.slice(0, 2), lat: null, lon: null};

/* 1. kisi layanan dengan Lapor kegiatan, dan kartu risiko keadaan awal */
{
  const p = await halaman(); await buka(p);
  await ss(p, "01-beranda-layanan", "section[aria-labelledby=hLayanan]");
  await ss(p, "02-risiko-awal", "#lp-risiko");
  await p.locator("#lp-risiko .lp-rk-tautan").click(); await p.locator("#lp-risiko input[type=search]").fill("Cibiuk"); await tunggu(1800);
  await ss(p, "03-risiko-cari-desa", "#lp-risiko");
  await p.context().close();
}
/* 2. hasil risiko desa (desktop dan HP) */
{
  const p = await halaman({desa: DESA}); await buka(p); await p.locator("#lp-risiko .lp-rk-baris").first().waitFor();
  await ss(p, "04-risiko-hasil", "#lp-risiko");
  await p.context().close();
  const h = await halaman({lebar: 390, tinggi: 844, hp: true, desa: DESA}); await buka(h); await h.locator("#lp-risiko .lp-rk-baris").first().waitFor();
  await ss(h, "05-risiko-hasil-hp", "#lp-risiko");
  await h.context().close();
}
/* 3. kartu gempa terbaru: gempa BMKG terbesar 72 jam terakhir, desa terdekat dari pusat gempa supaya perkiraan guncangan terhitung */
{
  const j = await (await fetch(ASAL + "/api/gempa/terbaru?jam=72")).json();
  const g = (j.gempa || []).filter(x => Number.isFinite(x.m)).sort((a, z) => z.m - a.m)[0];
  let dekat = null;   // desa daratan terdekat dari pusat gempa: coba geser bertahap sampai titik jatuh di wilayah desa
  for (const [dl, dn] of [[0, 0], [0.2, 0], [0.3, -0.1], [0.3, 0.1], [0.4, -0.2], [-0.2, 0], [0, 0.3], [0, -0.3], [0.5, 0]]) { if (dekat || !g) break; dekat = await desaTitik(g.lat + dl, g.lon + dn); }
  for (const [nama, opsi] of [["06-gempa-terbaru", {}], ["07-gempa-terbaru-hp", {lebar: 390, tinggi: 844, hp: true}]]) {
    const p = await halaman({...opsi, desa: dekat}); await buka(p);
    await p.evaluate(async id => { const G = await import("/lapor/gempa_kartu.js?v=5"); const r = await (await fetch("/api/gempa/terbaru?jam=72")).json();
      const x = r.gempa.find(y => y.id === id); const s = document.getElementById("lp-gempa"); s.replaceChildren(G.gambarKartu(x)); s.hidden = false; }, g.id);
    await tunggu(3500);
    await ss(p, nama, "#lp-gempa");
    await p.context().close();
  }
  fs.writeFileSync(path.join(KELUAR, "gempa.json"), JSON.stringify({id: g.id, m: g.m, wilayah: g.wilayah, waktu: g.waktu, desa: dekat?.desa, kab: dekat?.kab}, null, 2));
}
/* 4. kelola peringatan dengan kabar resmi (kartu yang sama dengan layar Info, dipasang lewat window.pbKartuPeringatan) */
{
  const p = await halaman(); await buka(p);
  await p.evaluate(() => { const w = document.createElement("div"); w.id = "ssPw"; w.style.cssText = "grid-column:1/-1;width:100%"; document.querySelector(".lp-isi-beranda").prepend(w); window.pbKartuPeringatan(w); });
  await tunggu(800);
  await ss(p, "08-kelola-peringatan", "#ssPw .lp-pw-kartu");
  await p.context().close();
}
/* 5. Lapor kegiatan lewat obrolan web */
{
  const p = await halaman({lebar: 1280, tinggi: 900}); await buka(p);
  const klik = async (t, boleh = false) => { const x = p.getByRole("button", {name: t, exact: true}).filter({visible: true}).last();
    if (boleh && !(await x.count())) return; await x.click(); await tunggu(1800); };
  await p.locator('#lBeranda .lp-layanan-kartu[data-aksi="kegiatan"]').click(); await tunggu(2000);
  await p.getByPlaceholder("Nama lengkap").last().fill(NAMA_UJI); await p.getByRole("textbox", {name: "Nomor WhatsApp"}).fill(NOMOR_UJI);
  await klik("Lanjut"); await klik("Setuju", true);   // persetujuan hanya ditanya sekali per nomor
  await samarNomor(p); await p.screenshot({path: path.join(KELUAR, "09-kegiatan-arah.png")});
  await p.getByText("Menaikkan risiko", {exact: true}).last().click(); await tunggu(1800);
  await p.getByPlaceholder(/Cari kab\/kota/).last().fill("Cibiuk Kaler"); await tunggu(1800);
  await p.locator(".lp-cari-hasil button, .lp-cari-hasil li").filter({hasText: "Cibiuk Kaler"}).first().click(); await tunggu(1800);
  await p.getByText("Sudah lama berlangsung", {exact: true}).last().click(); await tunggu(1800);
  await p.getByPlaceholder("Ketik di sini").last().fill("Uji coba tampilan: tebing di pinggir jalan desa dikeruk untuk tanah urug, panjang sekitar 20 meter, sudah sebulan.");
  await p.keyboard.press("Enter"); await tunggu(2200);
  await p.getByText("Tidak bisa mengirim foto").last().click(); await tunggu(1800);
  await p.getByText("Belum ke siapa pun").last().click(); await tunggu(2200);
  await samarNomor(p); await p.screenshot({path: path.join(KELUAR, "10-kegiatan-ringkasan.png")});
  await p.locator(".lp-ringkas-aksi button").filter({hasText: "Kirim laporan"}).filter({visible: true}).last().click();
  await p.getByText(/Nomor laporan: KG-/).last().waitFor({timeout: 15000}); await tunggu(1500);
  await samarNomor(p); await p.screenshot({path: path.join(KELUAR, "11-kegiatan-terkirim.png")});
  await p.context().close();
}
/* 6. meja petugas: daftar dan rincian laporan kegiatan */
{
  const p = await halaman({lebar: 1440, tinggi: 900}); await buka(p, "/lapor/meja.html#daftar"); await tunggu(2000);
  await samarNomor(p); await p.screenshot({path: path.join(KELUAR, "12-meja-daftar.png")});
  await p.getByText(/^KG-\d{6}-\d{2}$/).first().click(); await tunggu(2500);
  await samarNomor(p); await p.screenshot({path: path.join(KELUAR, "13-meja-rincian.png")});
  await p.context().close();
}
await b.close();
console.log("selesai", fs.readdirSync(KELUAR).join(", "));
