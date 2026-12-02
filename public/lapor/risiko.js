/* Kartu Risiko di Lokasi Saya di beranda /lapor (paket data/kajian-bnpb/lapor-prabencana, F-A, tiket PI-03; DESIGN-SYSTEM "Kartu Risiko di Lokasi Saya").
   Memasang diri ke #lp-risiko bila elemen itu ada. Data dari POST /api/lapor/risiko (src/lapor_risiko.js); koordinat GPS hanya di badan POST,
   tidak disimpan di perangkat. Yang disimpan di perangkat hanya kode desa terakhir. Pencarian desa lewat rute yang sama dengan badan {cari}.
   Dua bagian terpisah: kelas bahaya desa BNPB dan risiko kab/kota IRBI, lalu gunung api terdekat. Kelas rendah tidak berwarna peringatan;
   belum terukur abu bergaris putus. Teks kelas dan tindakan hanya dari jawaban server (bersumber), tanpa kalimat buatan layar. */
const el = (tag, kelas, teks) => { const e = document.createElement(tag); if (kelas) e.className = kelas; if (teks != null) e.textContent = teks; return e; };
const ikon = id => { const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"), u = document.createElementNS("http://www.w3.org/2000/svg", "use"); s.setAttribute("aria-hidden", "true"); u.setAttribute("href", `#${id}`); s.append(u); return s; };
const tombol = (kelas, teks, ik) => { const b = el("button", kelas); b.type = "button"; if (ik) b.append(ikon(ik)); b.append(teks); return b; };
/* desa terakhir, dibaca juga kartu gempa (gempa_kartu.js): {kode, desa, kab, kabKode "32.01", provKode, lat, lon}; lat/lon = pusat desa dari server, tidak pernah GPS */
const KUNCI = "lapor-risiko-desa";
const bacaDesa = () => { try { const v = JSON.parse(localStorage.getItem(KUNCI)); return /^\d{2}\.\d{2}\.\d{2}\.\d{4}$/.test(v?.kode || "") ? v.kode : null; } catch { return null; } };
const tulisDesa = d => { try {
  if (!d) { localStorage.removeItem(KUNCI); return; }
  const num = v => (typeof v === "number" && Number.isFinite(v) ? v : null);
  localStorage.setItem(KUNCI, JSON.stringify({kode: d.kode, desa: d.nama, kab: d.kab, kabKode: d.kabKode, provKode: d.provKode, lat: num(d.lat), lon: num(d.lon)}));
} catch {} };
const sesudahFrame = () => new Promise(r => requestAnimationFrame(() => setTimeout(r, 0)));
const LABEL = {tinggi: "Tinggi", sedang: "Sedang", rendah: "Rendah", belum_terukur: "Belum terukur"};
const KELAS_CHIP = {tinggi: "k3", sedang: "k2", rendah: "k1", belum_terukur: "kn"};
const IKON_BAHAYA = {BNJ: "b-banjir", BDG: "b-bandang", LSR: "b-longsor", GEL: "k-terkikis", KHT: "b-api", KEK: "b-matahari", gempabumi: "b-gempa", tsunami: "b-gelombang", gunungapi: "b-gunung"};
const RUAS = {rendah: 1, sedang: 2, tinggi: 3, belum_terukur: 0};
const tipKelas = k => k === "belum_terukur" ? "Belum terukur di sumber BNPB" : `Kelas ${LABEL[k].toLowerCase()} menurut data BNPB`;

async function kirimRisiko(badan) {
  try {
    const r = await fetch("/api/lapor/risiko", {method: "POST", headers: {"content-type": "application/json", "x-pb": "1"}, body: JSON.stringify(badan), signal: AbortSignal.timeout(20000)});
    return {kode: r.status, j: await r.json().catch(() => ({}))};
  } catch { return {kode: 0, j: {}}; }
}

export function pasang(wadah) {
  if (!wadah || wadah.dataset.rkPasang) return; wadah.dataset.rkPasang = "1";
  let k = {tahap: "awal", cari: false, data: null, pesan: ""}, tunda = false, nomor = 0, badanAkhir = null, fokusKe = null;
  const setel = baru => { k = {...k, ...baru}; if (tunda) return; tunda = true; requestAnimationFrame(() => { tunda = false; gambar(); }); };

  async function muat(badan) {
    const n = ++nomor; badanAkhir = badan; setel({tahap: "memuat", cari: false});
    await sesudahFrame();
    const {kode, j} = await kirimRisiko(badan);
    if (n !== nomor) return;
    if (kode === 200 && j.desa) { tulisDesa(j.desa); setel({tahap: "hasil", data: j}); }
    else if (kode === 404 && j.galat === "di_luar_wilayah") setel({tahap: "luar", cari: false});
    else if (kode === 429) setel({tahap: "galat", pesan: "Terlalu banyak permintaan dari jaringan ini. Coba lagi nanti."});
    else setel({tahap: "galat", pesan: "Data risiko belum bisa dimuat. Coba lagi."});
  }
  function pakaiLokasi(b) {
    if (!("geolocation" in navigator)) { setel({tahap: "gps_ditolak", cari: true, pesan: "Perangkat ini tidak membagikan lokasi. Pilih desa Anda."}); return; }
    b.disabled = true; b.setAttribute("aria-busy", "true");
    setel({tahap: "memuat", cari: false});
    let selesai = false;
    const batas = setTimeout(() => { if (!selesai) { selesai = true; setel({tahap: "gps_ditolak", cari: true, pesan: "Lokasi belum terbaca. Pilih desa Anda."}); } }, 20000);   // dialog izin ditutup tanpa jawaban
    navigator.geolocation.getCurrentPosition(
      p => { if (selesai) return; selesai = true; clearTimeout(batas); muat({lat: p.coords.latitude, lon: p.coords.longitude}); },   // koordinat langsung ke badan POST, tidak disimpan
      e => { if (selesai) return; selesai = true; clearTimeout(batas); setel({tahap: "gps_ditolak", cari: true, pesan: e?.code === 1 ? "Izin lokasi tidak diberikan. Pilih desa Anda." : "Lokasi belum terbaca. Pilih desa Anda."}); },
      {enableHighAccuracy: false, timeout: 15000, maximumAge: 300000});
  }

  /* ---- pencarian desa lewat POST /api/lapor/risiko {cari} (tanpa nomor WA) ---- */
  function panelCari() {
    const w = el("div", "lp-rk-cari"), lb = el("label", "lp-cari"), q = el("input"), hasil = el("ul", "lp-cari-hasil lp-rk-hasil"), info = el("p", "lp-redup lp-kecil");
    q.type = "search"; q.placeholder = "Ketik nama desa atau kelurahan"; q.setAttribute("aria-label", "Cari desa"); q.autocomplete = "off"; q.maxLength = 60;
    lb.append(ikon("i-cari"), q); w.append(lb, info, hasil);
    let urut = 0, jeda;
    async function jalankan(v) {
      const n = ++urut; info.textContent = "";
      if (v.length < 2) { hasil.replaceChildren(); return; }
      const {kode, j} = await kirimRisiko({cari: v});
      if (n !== urut) return;
      if (kode !== 200) { info.textContent = kode === 429 ? "Terlalu banyak pencarian dari jaringan ini. Coba lagi nanti." : "Pencarian belum bisa dimuat. Coba lagi."; hasil.replaceChildren(); return; }
      const d = j.hasil || [];
      if (!d.length) { hasil.replaceChildren(el("li", "lp-redup lp-kecil", "Desa tidak ditemukan.")); return; }
      hasil.replaceChildren(...d.map(x => {
        const li = el("li"), b = el("button"); b.type = "button";
        b.append(el("b", null, `Desa/Kel. ${x.desa}`), el("small", null, [x.kec ? `Kec. ${x.kec}` : "", x.kab].filter(Boolean).join(", ")));
        b.addEventListener("click", () => muat({desa: x.kode}));
        li.append(b); return li; }));
    }
    q.addEventListener("input", () => { clearTimeout(jeda); const v = q.value.trim(); jeda = setTimeout(() => jalankan(v), 250); });
    queueMicrotask(() => q.focus({preventScroll: true}));
    return w;
  }

  /* ---- bagian hasil: ubin per bahaya (ikon, nama, meter tiga ruas, pil kelas) ---- */
  function meter(kelas) {
    const m = el("span", `lp-rk-meter ${KELAS_CHIP[kelas] || "kn"}`), n = RUAS[kelas] ?? 0; m.setAttribute("aria-hidden", "true");
    for (let i = 1; i <= 3; i++) m.append(el("i", i <= n ? "isi" : null));
    return m;
  }
  function baris(x, tindakan) {
    const li = el("li", `lp-rk-baris ${KELAS_CHIP[x.kelas] || "kn"}`), ik = el("span", "lp-rk-bik"), teks = el("span", "lp-rk-bteks");
    const chip = el("span", `lp-rk-chip ${KELAS_CHIP[x.kelas] || "kn"}`, LABEL[x.kelas] || LABEL.belum_terukur);
    chip.title = tipKelas(x.kelas); ik.append(ikon(IKON_BAHAYA[x.bahaya] || "i-info"));
    teks.append(el("span", "lp-rk-nama", x.nama), meter(x.kelas));
    const atas = el("div", "lp-rk-atas"); atas.append(ik, teks, chip); li.append(atas);
    const t = tindakan?.find(y => y.bahaya.includes(x.bahaya));
    if (t) {
      const d = el("details", "lp-rk-siap"), s = el("summary", null, "Yang bisa disiapkan"), ul = el("ul");
      for (const b of t.butir) ul.append(el("li", null, b));
      const sb = el("p", "lp-rk-sumber"); sb.append("Sumber: ");
      t.sumber.forEach((s2, i) => { if (i) sb.append("; "); const teks2 = [s2.lembaga, s2.judul].filter(Boolean).join(", ");
        if (/^https:\/\//.test(s2.url)) { const a = el("a", null, teks2); a.href = s2.url; a.target = "_blank"; a.rel = "noopener"; sb.append(a); } else sb.append(teks2); });
      d.append(s, ul, sb); li.append(d);
    }
    return li;
  }
  function bagian(judul, ik, isi, kelas = "") { const s = el("div", `lp-rk-bagian ${kelas}`), h = el("h3"); h.append(ikon(ik), judul); s.append(h, ...isi); return s; }
  function kartuGunung(g) {
    const w = el("div", `lp-rk-gn ${g.gunung?.level ? "lv" + g.gunung.level : "kosong"}`), ik = el("span", "lp-rk-bik"); ik.append(ikon("b-gunung"));
    const teks = el("div", "lp-rk-gn-teks");
    if (g.gunung) {
      const atas = el("div", "lp-rk-gn-atas"); atas.append(el("b", null, `Gunung ${g.gunung.nama}`));
      if (g.gunung.level) { const pil = el("span", `lp-rk-lv lv${g.gunung.level}`, `Level ${["", "I", "II", "III", "IV"][g.gunung.level]} (${g.gunung.namaLevel})`); pil.title = "Status PVMBG"; atas.append(pil); }
      const rad = g.status === "ada" ? (g.gunung.radiusKm ? `Radius rekomendasi PVMBG ${String(g.gunung.radiusKm).replace(".", ",")} km dari kawah.` : "Radius rekomendasi belum tercantum.") : (g.kalimat || "");
      const radEl = el("small", "lp-rk-gn-rad"); radEl.append(ikon("i-lokasi"), rad); teks.append(atas, radEl);
      const jarak = el("div", "lp-rk-gn-jarak"); jarak.append(el("b", null, String(g.gunung.jarakKm).replace(".", ",")), el("small", null, g.gunung.dariDesa ? "km dari tengah desa" : "km dari lokasi ini"));
      w.append(ik, teks, jarak);
    } else { teks.append(el("small", null, g.kalimat || "Status gunung api sedang tidak terbaca.")); w.append(ik, teks); }
    return w;
  }
  function hasilDom(d) {
    const out = [];
    if (!d.tepat) out.push(el("p", "lp-rk-catatan", "Desa terdekat dari titik lokasi Anda."));
    const desa = el("ul", "lp-rk-daftar"); for (const x of d.desaBahaya) desa.append(baris(x, d.tindakan));
    const kiri = bagian("Bahaya di desa ini", "i-lokasi", [...(d.desaAdaData ? [] : [el("p", "lp-rk-catatan", "Data kelas bahaya untuk desa ini belum tersedia.")]), desa], "lp-rk-desa");
    const kab = el("ul", "lp-rk-daftar"); for (const x of d.kabRisiko) kab.append(baris(x, null));
    const kanan = el("div", "lp-rk-kanan");
    kanan.append(bagian(`Risiko kabupaten/kota (IRBI${d.irbiTahun ? " " + d.irbiTahun : ""})`, "k-kantor", [kab]), bagian("Gunung api terdekat", "b-gunung", [kartuGunung(d.gunungapi || {})]));
    const kisi = el("div", "lp-rk-kisi"); kisi.append(kiri, kanan); out.push(kisi);
    const kaki = el("div", "lp-rk-kaki"), leg = el("span", "lp-rk-legenda");
    for (const k2 of ["rendah", "sedang", "tinggi"]) { const x = el("span"); x.append(meter(k2), LABEL[k2]); leg.append(x); }
    kaki.append(leg, (() => { const x = el("p", "lp-rk-sumber"); x.append(ikon("i-info"), `Sumber: kelas bahaya desa InaRISK BNPB, IRBI BNPB${d.irbiTahun ? " " + d.irbiTahun : ""}, PVMBG.`); return x; })());
    out.push(kaki);
    return out;
  }

  function gambar() {
    const kartu = el("section", "lp-pw-kartu lp-rk"), kep = el("div", "lp-pw-kep lp-rk-kep"), ik = el("span", "lp-pw-ik"), t = el("div");
    ik.append(ikon("i-lokasi")); t.append(el("b", null, "Risiko di lokasi saya"));
    if (k.tahap === "awal" || k.tahap === "luar") t.append(el("small", null, "Kelas bahaya desa Anda dari data BNPB. Lokasi hanya dipakai sekali dan tidak disimpan."));
    const d = k.tahap === "hasil" ? k.data : null;
    if (d) { kartu.classList.add("ada"); t.append(el("strong", "lp-rk-desa-nama", `Desa/Kel. ${d.desa.nama}`), el("small", null, [d.desa.kec ? `Kec. ${d.desa.kec}` : "", d.desa.kab, d.desa.prov].filter(Boolean).join(", "))); }
    kep.append(ik, t);
    if (d) { const g = tombol("lp-rk-ganti", "Bukan desa ini", "i-cari"); g.addEventListener("click", () => { fokusKe = "ganti"; setel({cari: !k.cari}); }); g.setAttribute("aria-expanded", String(k.cari)); kep.append(g); }
    kartu.append(kep);
    const isi = el("div", "lp-rk-isi"); kartu.append(isi);
    kartu.setAttribute("aria-busy", String(k.tahap === "memuat"));
    const aksiAwal = () => {
      const a = el("div", "lp-rk-aksi"), gps = tombol("lp-utama", "Pakai lokasi saya", "i-lokasi"), pilih = tombol("lp-rk-tautan", "Pilih desa");
      gps.addEventListener("click", () => pakaiLokasi(gps)); pilih.addEventListener("click", () => setel({cari: true}));
      a.append(gps, pilih); return a;
    };
    if (k.tahap === "memuat") { const s = el("div", "lp-rk-kerangka"); s.append(el("span"), el("span"), el("span")); isi.append(s); }
    else if (k.tahap === "awal") isi.append(aksiAwal());
    else if (k.tahap === "gps_ditolak") isi.append(el("p", "lp-rk-pesan", k.pesan));
    else if (k.tahap === "luar") { isi.append(el("p", "lp-rk-pesan", "Lokasi ini di luar wilayah Indonesia yang kami petakan."), aksiAwal()); }
    else if (k.tahap === "galat") { const ul = tombol("lp-kedua", "Coba lagi"); ul.addEventListener("click", () => { fokusKe = "kartu"; badanAkhir ? muat(badanAkhir) : setel({tahap: "awal"}); }); isi.append(el("p", "lp-rk-pesan", k.pesan), ul); }
    else if (d) isi.append(...hasilDom(d));
    if (k.cari && k.tahap !== "memuat") k.tahap === "hasil" ? isi.prepend(panelCari()) : isi.append(panelCari());   // ganti desa di atas hasil; sesudah pesan GPS ditolak
    wadah.replaceChildren(kartu);
    isi.querySelectorAll(".lp-rk-pesan").forEach(x => x.setAttribute("role", "status"));   // pesan galat dan GPS ditolak diumumkan pembaca layar
    if (fokusKe && k.tahap !== "memuat") { const t = fokusKe === "ganti" ? kartu.querySelector(".lp-rk-ganti") : null; fokusKe = null;   // fokus tidak lepas ke body saat kartu digambar ulang
      if (t) t.focus({preventScroll: true}); else { kartu.tabIndex = -1; kartu.focus({preventScroll: true}); } }
  }

  const kd = bacaDesa();
  if (kd) muat({desa: kd}); else gambar();
}

const w = document.getElementById("lp-risiko");
if (w) pasang(w);
