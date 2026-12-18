/* Dashboard Bencana Sosial Tanah Papua (/bnpb/konflik-papua), berdiri sendiri tanpa menu Pusdalops (pemilik 18 Des 2026).
   Data: /bnpb/data/konflik_papua.json (scripts/bnpb/konflik_papua.py, dari angka harian deck Laporan Penanganan); peta: /geo/kabupaten/9x.json.
   Pemilih tanggal mengganti isi semua kartu. Peta dan grafik SVG buatan sendiri: path dibangun sekali, ganti tanggal hanya mengganti kelas (INP).
   Teks dari data selalu di-escape; tanpa gaya inline selain properti kustom (CSP). null = tidak tercantum di sumber, ditulis "–", tidak pernah 0. */
(() => {
  "use strict";
  const $ = s => document.querySelector(s);
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
  const ribu = v => v == null ? "–" : Number(v).toLocaleString("id-ID");
  const ton = kg => (kg / 1000).toLocaleString("id-ID", {minimumFractionDigits: 1, maximumFractionDigits: 1});
  const BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"];
  /* sumbu tanggal yang memanjang tiap hari: paling banyak `maks` label, tanggal terpilih selalu tampil, tetangganya mengalah */
  const labelTampil = (n, k, kTerpilih, maks) => { const lk = Math.max(1, Math.ceil(n / maks)); return k === kTerpilih || (k % lk === 0 && (lk === 1 || Math.abs(k - kTerpilih) >= lk)); };
  const tglSumbu = (iso, sebelum) => !sebelum || sebelum.slice(5, 7) !== iso.slice(5, 7) ? tgl(iso, true) : String(+iso.slice(8));
  const tgl = (s, pendek) => { const [, m, d] = s.split("-").map(Number); return pendek ? `${d} ${BULAN[m - 1].slice(0, 3)}` : `${d} ${BULAN[m - 1]}`; };
  const kosong = '<span class="ps-nil" title="tidak tercantum di sumber">–</span>';
  const n = v => v == null ? kosong : ribu(v);
  const IK = {
    peta: '<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>',
    tren: '<path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 5-6"/>',
    tabel: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M9 10v10"/>',
    status: '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
    truk: '<path d="M3 6h11v10H3zM14 10h4l3 3v3h-7"/><circle cx="7" cy="17" r="2"/><circle cx="17" cy="17" r="2"/>',
    layanan: '<path d="M12 21s-7-4.5-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 5.5-7 10-7 10z"/>',
    surat: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    pesawat: '<path d="M2 16l20-6-20-6 4 6z"/><path d="M6 10h8"/>',
    md: '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-7 8-7s8 3 8 7"/>',
    luka: '<path d="M12 21s-7-4.5-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 5.5-7 10-7 10z"/><path d="M12 10v5M9.5 12.5h5"/>',
    tenda: '<path d="M3 20 12 4l9 16z"/><path d="M12 4v16M9 20l3-5 3 5"/>',
    rumah: '<path d="M4 11 12 4l8 7v9H4z"/><path d="M10 20v-6h4v6"/>',
    kotak: '<path d="M12 3 20 7.5v9L12 21 4 16.5v-9z"/><path d="M12 12 20 7.5M12 12v9M12 12 4 7.5"/>',
    kal: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    medis: '<rect x="3" y="3" width="18" height="18" rx="4"/><path d="M12 8v8M8 12h8"/>',
    dapur: '<path d="M4 10h16v3a6 6 0 0 1-6 6h-4a6 6 0 0 1-6-6z"/><path d="M2 10h20M9 6c0-1 1-1 1-2M14 6c0-1 1-1 1-2"/>',
    pangan: '<path d="M4 9h16l-1.5 11h-13z"/><path d="M9 9 12 3l3 6M9 13v4M15 13v4"/>',
    transisi: '<path d="M4 12h13M13 7l5 5-5 5"/><path d="M20 5v14"/>',
    rapat: '<circle cx="8" cy="8" r="3"/><circle cx="16" cy="8" r="3"/><path d="M2 20c0-3 2.7-5 6-5s6 2 6 5M14 15.5c.6-.3 1.3-.5 2-.5 3.3 0 6 2 6 5"/>',
    foto: '<path d="M4 7h3l2-3h6l2 3h3v13H4z"/><circle cx="12" cy="13" r="4"/>',
    laporan: '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h5"/>',
    masjid: '<path d="M12 3c-3 2.5-5 4.5-5 7h10c0-2.5-2-4.5-5-7z"/><path d="M5 21V10M19 21V10M3 21h18M7 21v-6h10v6M10 21v-3a2 2 0 0 1 4 0v3"/>',
    unduh: '<path d="M12 4v11M7 10l5 5 5-5"/><path d="M5 20h14"/>'};
  /* ikon kartu layanan dari kata di judulnya */
  const IK_LAYANAN = [[/sehat|medis|rumah sakit|rsud/i, "medis"], [/dapur|makan/i, "dapur"], [/pangan|sembako|beras/i, "pangan"], [/transisi|pemulihan/i, "transisi"],
    [/koordinasi|rapat/i, "rapat"], [/air|sanitasi|mck/i, "layanan"], [/tenda|hunian|pengungsian/i, "tenda"]];
  const ikLayanan = j => (IK_LAYANAN.find(([re]) => re.test(j)) || [, "layanan"])[1];
  const svg = (k, c = "") => `<svg class="${c}" viewBox="0 0 24 24" aria-hidden="true">${IK[k]}</svg>`;
  /* warna provinsi = token kategori tema (urutan tetap), kelas .ps-p0..p4 di CSS */
  const PROV = ["Papua Pegunungan", "Papua", "Papua Tengah", "Papua Barat", "Papua Barat Daya"];
  const STATUS = {td: "Tanggap darurat", konflik: "Keadaan konflik", akhir: "Berakhir", belum: "Belum ada data", verif: "Perlu verifikasi", nihil: "Tidak ada kejadian"};
  const BARANG = [["tenda_p", "Tenda pengungsi", "set"], ["matras", "Matras", "lembar"], ["kasur", "Kasur", "lembar"], ["velbed", "Velbed", "unit"], ["pakaian", "Pakaian", "potong"],
    ["handuk", "Handuk", "potong"], ["kelambu", "Kelambu", "potong"], ["obat", "Obat", "paket"], ["pembalut", "Pembalut", "pak"], ["susu", "Susu bubuk", "pak"]];
  const TAHAP = {tiba: "Tiba di tujuan", wamena: "Dalam perjalanan", jpr: "Di Jayapura", padang: "Menunggu dijemput di Padang"};
  const UKUR = {
    pengungsi: {nama: "Pengungsi", satuan: "jiwa", batas: [1, 100, 500, 1000, 3000]},
    md: {nama: "Meninggal dunia", satuan: "orang", batas: [1, 3, 5, 10, 30]},
    bangunan: {nama: "Bangunan rusak", satuan: "unit", batas: [1, 10, 50, 100, 200]}};

  let D, H, iH = 0, ukur = "pengungsi", pilih = null, GEO = [], LAMBANG = null;

  /* ---------- lambang daerah (public/lambang): provinsi per kode, kab/kota per "kode|nama" ---------- */
  function lambangSrc(nama) {
    if (!LAMBANG) return null;
    const t = String(nama).replace(/^(BPBD|Bupati|Gubernur|Wali Kota|Sekretariat Daerah)\s+/i, "").replace(/^Provinsi\s+/i, "").trim();
    if (D.kode_prov[t]) return `/lambang/provinsi/${D.kode_prov[t]}.png`;
    const k = t.replace(/^Kabupaten\s+/i, "");
    for (const kode of Object.values(D.kode_prov)) { const slug = LAMBANG[`${kode}|${k}`]; if (slug) return `/lambang/kabkota/${slug}.png`; }
    return null;
  }
  const lambang = (nama, c = "") => { const src = lambangSrc(nama); return src ? `<img class="ps-lambang ${c}" src="${src}" alt="" loading="lazy" decoding="async">` : `<span class="ps-lambang ps-lambang-kosong ${c}" aria-hidden="true"></span>`; };
  const lambangWil = w => `<span class="ps-lambang-grup">${w.kab.slice(0, 3).map(k => lambang(k)).join("")}</span>`;

  /* ---------- nilai per kab/kota pada satu hari ---------- */
  function perKab(h) {
    const m = new Map();
    for (const w of h.wilayah) {
      for (const k of w.kab) {
        const pk = w.per_kab[k], rk = w.rusak.find(r => r.kab === k), gab = w.kab.length > 1;
        m.set(k, {w, kab: k, gab,
          pengungsi: pk ? pk.pengungsi : w.pengungsi, pengungsiGab: gab && !pk,
          md: w.md, mdGab: gab, bangunan: rk ? rk.bangunan : w.bangunan, bangunanGab: gab && !rk,
          penampungan: pk ? pk.penampungan : w.penampungan, rusak: rk});
      }
    }
    return m;
  }
  const jumlah = (h, f) => h.wilayah.reduce((a, w) => a + (w[f] || 0), 0);
  const kelas = (v, batas) => v == null || v === 0 ? 0 : batas.reduce((a, b, i) => v >= b ? i + 1 : a, 0);

  /* ---------- kerangka ---------- */
  /* grup isi halaman (pemilik 18 Des 2026): situasi kejadian, penanganan, arsip */
  const GRUP = {"s-peta": "Situasi", "s-tren": "Situasi", "s-wilayah": "Situasi", "s-status": "Situasi", "s-logistik": "Penanganan", "s-layanan": "Penanganan",
    "s-evakuasi": "Penanganan", "s-permohonan": "Penanganan", "s-dokumentasi": "Arsip", "s-laporan": "Arsip"};
  const kartu = (id, ik, nama, isi, aksi = "") => `<section class="ex ex-std db-std ps-kartu" id="${id}" data-db-grup="${GRUP[id] || ""}"><header class="ex-hd"><span class="ex-ey">${svg(ik)}${nama}</span>
    <div class="ex-jd"><h3>${nama}</h3>${aksi}</div></header><div class="ex-bd">${isi}</div></section>`;
  function kerangka() {
    const seg = Object.entries(UKUR).map(([k, u]) => `<button type="button" data-ukur="${k}" aria-pressed="${k === ukur}">${u.nama}</button>`).join("");
    $("#isi").innerHTML = `
      <div class="ps-tgl-baris" id="pilih-utama"></div>
      <div class="db-ubin-grid db-ubin-baris ps-ubin" id="ubin"></div>
      ${kartu("s-peta", "peta", "Peta sebaran", `<div class="ps-peta-grid"><div class="ps-peta"><svg id="peta" role="img" aria-label="Peta kab/kota terdampak di Tanah Papua"></svg>
        <div class="ps-tip" id="ps-tip-peta" hidden></div><div class="ps-leg" id="leg"></div></div><aside class="ps-detail" id="detail" aria-live="polite"></aside></div>`,
        `<div class="ps-seg" role="group" aria-label="Ukuran peta">${seg}</div>`)}
      ${kartu("s-tren", "tren", "Tren pengungsi", `<div class="ps-grafik"><svg id="tren" role="img" aria-label="Jumlah pengungsi per hari per provinsi"></svg><div class="ps-tip" id="ps-tip-tren" hidden></div></div><div class="ps-leg" id="leg2"></div>`)}
      ${kartu("s-wilayah", "tabel", "Rincian per kab/kota", `<div class="db-tabel-wadah"><table class="db-tabel ps-tabel" id="tabel"></table></div>`)}
      ${kartu("s-status", "status", "Status darurat", `<div id="garis-waktu" class="ps-gw"></div>`)}
      ${kartu("s-logistik", "truk", "Logistik BNPB", `<div id="logistik"></div>`)}
      ${kartu("s-layanan", "layanan", "Layanan pengungsi", `<div id="layanan"></div>`)}
      ${kartu("s-evakuasi", "pesawat", "Evakuasi udara", `<div class="db-tabel-wadah"><table class="db-tabel ps-tabel" id="evakuasi"></table></div>`)}
      ${kartu("s-permohonan", "surat", "Permohonan bantuan", `<div class="ps-mohon" id="permohonan"></div>`)}
      ${kartu("s-dokumentasi", "foto", "Dokumentasi", `<div class="ps-dok-baris" id="dok-pilih"><button type="button" class="ps-dok-semua" data-dok="semua" aria-pressed="false"><b>Semua</b><small></small></button></div><div id="dokumentasi"></div>`)}
      ${kartu("s-laporan", "laporan", "Laporan harian", `<div class="db-tabel-wadah"><table class="db-tabel ps-tabel ps-unduh" id="laporan"></table></div>`)}
      <dialog class="ps-lihat" id="lihat" aria-label="Foto dokumentasi"><form method="dialog"><button class="ps-tutup" aria-label="Tutup">×</button></form><figure><img id="lihat-img" alt=""><figcaption id="lihat-ket"></figcaption></figure>
        <button type="button" class="ps-geser ps-geser-kiri" data-arah="-1" aria-label="Foto sebelumnya">‹</button><button type="button" class="ps-geser ps-geser-kanan" data-arah="1" aria-label="Foto berikutnya">›</button></dialog>
      <p class="ps-sumber">Sumber: ${esc(D.sumber)}. Angka antarsumber tidak dijumlahkan; tanda – berarti tidak tercantum di sumber.</p>`;
    $("#isi").hidden = false;
    pilihUtama = pemilihTanggal($("#pilih-utama"), {label: "Tanggal data", daftar: () => D.hari.map(h => h.tanggal), terpilih: () => H.tanggal,
      pilih: t => setel(D.hari.findIndex(h => h.tanggal === t))});
    $(".ps-seg").addEventListener("click", e => { const b = e.target.closest("button[data-ukur]"); if (!b) return; ukur = b.dataset.ukur;
      document.querySelectorAll(".ps-seg button").forEach(x => x.setAttribute("aria-pressed", String(x === b))); warnaiPeta(); });
    $("#tabel").addEventListener("click", e => { const r = e.target.closest("tr[data-kab]"); if (!r) return; pilih = r.dataset.kab; warnaiPeta(); $("#s-peta").scrollIntoView({behavior: "smooth", block: "start"}); });
    $("#tabel").addEventListener("keydown", e => { if (e.key === "Enter" && e.target.matches("tr[data-kab]")) e.target.click(); });
    $("#dokumentasi").addEventListener("click", e => { const b = e.target.closest("button[data-f]"); if (b) return lihat(+b.dataset.f);
});
    $(".ps-dok-semua").addEventListener("click", () => { dokPilih = "semua"; dokumentasi(); });
    const dokAda = () => D.hari.filter(h => h.dokumentasi?.foto.length).map(h => h.tanggal);
    pilihDok = pemilihTanggal($("#dok-pilih"), {label: "Tanggal foto", daftar: dokAda, terpilih: () => dokPilih === "semua" ? null : dokPilih || H.tanggal,
      pilih: t => { dokPilih = t; dokumentasi(); }});
    $("#logistik").addEventListener("click", e => { const b = e.target.closest("button[data-tahap]"); if (b) { tujuanBuka = !(tujuanBuka && b.dataset.tahap === tabTujuan); tabTujuan = b.dataset.tahap; logistik(); $(`#logistik [data-tahap="${tabTujuan}"]`)?.focus(); } });
    $("#lihat").addEventListener("click", e => { const b = e.target.closest("button[data-arah]"); if (b) lihat(iF + +b.dataset.arah); else if (e.target === e.currentTarget) e.currentTarget.close(); });
    $("#lihat").addEventListener("keydown", e => { if (e.key === "ArrowRight") lihat(iF + 1); if (e.key === "ArrowLeft") lihat(iF - 1); });
    $("#laporan").addEventListener("click", e => { const b = e.target.closest("button[data-i]"); if (b) { setel(+b.dataset.i); $("#s-peta").scrollIntoView({behavior: "smooth", block: "start"}); } });
    $("#detail").addEventListener("pointermove", e => tunjukGaris(e));
    $("#logistik").addEventListener("pointermove", tunjukTon);
    $("#logistik").addEventListener("pointerleave", () => document.querySelectorAll("#logistik .ps-tip-garis").forEach(t => { t.hidden = true; }));
    $("#detail").addEventListener("pointerleave", () => { const t = $("#detail .ps-tip-garis"); if (t) t.hidden = true; document.querySelectorAll("#detail .ps-garis circle.aktif").forEach(c => c.classList.remove("aktif")); });
    statis();
  }

  /* ---------- peta (SVG, proyeksi ekuirektangular berkoreksi lintang) ---------- */
  function bangunPeta(fitur) {
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    const cos = Math.cos(-4 * Math.PI / 180);
    for (const f of fitur) for (const poli of f.poli) for (const cincin of poli) for (const [x, y] of cincin) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const W = 1000, s = W / ((x1 - x0) * cos), Ht = (y1 - y0) * s;
    const px = (x, y) => [((x - x0) * cos * s).toFixed(1), ((y1 - y) * s).toFixed(1)];
    const peta = $("#peta"); peta.setAttribute("viewBox", `0 0 ${W} ${Ht.toFixed(0)}`);
    let isi = "", label = "";
    GEO = fitur.map((f, i) => {
      let d = "", besar = null, luas = 0;
      for (const poli of f.poli) {
        for (const cincin of poli) { if (cincin.length < 4) continue; d += "M" + cincin.map(([x, y]) => px(x, y).join(",")).join("L") + "Z"; }
        let a = 0; const c = poli[0]; for (let j = 0; j < c.length - 1; j++) a += c[j][0] * c[j + 1][1] - c[j + 1][0] * c[j][1];
        if (Math.abs(a) > luas) { luas = Math.abs(a); besar = c; }
      }
      let cx = 0, cy = 0; for (const [x, y] of besar) { cx += x; cy += y; } cx /= besar.length; cy /= besar.length;
      const [lx, ly] = px(cx, cy);
      isi += `<path d="${d}" data-g="${i}" class="ps-kab" tabindex="-1"/>`;
      label += `<text x="${lx}" y="${ly}" data-g="${i}" class="ps-lbl">${esc(f.kab)}</text>`;
      return {...f, lx: +lx, ly: +ly};
    });
    peta.innerHTML = `<g>${isi}</g><g class="ps-lbls">${label}</g>`;
    const tip = $("#ps-tip-peta"), wadah = peta.parentElement;
    const tunjuk = (e, g) => {
      const f = GEO[g], v = perKab(H).get(f.kab), k = PROV.indexOf(f.prov);
      const lalu = iH > 0 ? perKab(D.hari[iH - 1]).get(f.kab) : null;
      const baris = (kunci, nama, nilai, gab) => `<div class="ps-tip-b${kunci === ukur ? " ini" : ""}"><span>${nama}</span><b>${nilai == null ? "–" : ribu(nilai)}</b>${gab ? `<em>gabungan</em>` : ""}</div>`;
      let isi = `<header class="ps-tip-k">${lambang(f.kab)}<div><b>${esc(f.kab)}</b><small><i class="ps-p${k < 0 ? 0 : k}"></i>${esc(f.prov)}</small></div></header>`;
      if (v) {
        const beda = lalu && v.pengungsi != null && lalu.pengungsi != null ? v.pengungsi - lalu.pengungsi : null;
        isi += `<div class="ps-tip-isi">${baris("pengungsi", "Pengungsi", v.pengungsi, v.pengungsiGab)}`
          + (beda ? `<p class="ps-beda ${beda < 0 ? "turun" : "naik"}">${beda < 0 ? "turun " + ribu(-beda) : "naik " + ribu(beda)} dari ${tgl(D.hari[iH - 1].tanggal)}</p>` : "")
          + baris("md", "Meninggal", v.md, v.mdGab) + baris("luka", "Luka", v.w.luka, v.gab) + baris("bangunan", "Bangunan rusak", v.bangunan, v.bangunanGab) + `</div>`
          + batangMini(f.kab)
          + (v.gab ? `<small class="ps-tip-cat">Gabungan: angka laporan untuk ${esc(v.w.nama)}</small>` : "")
          + `<small class="ps-tip-aksi">Klik untuk rincian</small>`;
      } else isi += `<small class="ps-tip-cat">Tidak ada laporan dampak di wilayah ini</small>`;
      tip.innerHTML = isi; tip.hidden = false;
      const r = wadah.getBoundingClientRect(), tw = tip.offsetWidth, th = tip.offsetHeight;
      let x = e.clientX - r.left + 16, y = e.clientY - r.top + 16;
      if (x + tw > r.width) x = e.clientX - r.left - tw - 16;   // dekat tepi kanan: pindah ke kiri kursor
      if (y + th > r.height) y = Math.max(0, e.clientY - r.top - th - 16);
      tip.style.setProperty("--x", Math.max(0, x) + "px"); tip.style.setProperty("--y", y + "px");
    };
    peta.addEventListener("pointermove", e => { const p = e.target.closest("[data-g]"); if (p) tunjuk(e, +p.dataset.g); else tip.hidden = true; });
    peta.addEventListener("pointerleave", () => { tip.hidden = true; });
    peta.addEventListener("click", e => { const p = e.target.closest("[data-g]"); if (!p) return; const f = GEO[+p.dataset.g]; if (perKab(H).has(f.kab)) { pilih = f.kab; warnaiPeta(); } });
  }
  function warnaiPeta() {
    if (!GEO.length) return;
    const m = perKab(H), u = UKUR[ukur];
    if (!pilih || !m.has(pilih)) pilih = [...m.values()].sort((a, b) => (b.pengungsi || 0) - (a.pengungsi || 0))[0]?.kab;
    document.querySelectorAll("#peta path").forEach(p => {
      const f = GEO[+p.dataset.g], v = m.get(f.kab);
      p.setAttribute("class", "ps-kab " + (v ? (v[ukur] == null ? "ps-kx" : "ps-k" + kelas(v[ukur], u.batas)) + " ps-kena" : "ps-luar") + (f.kab === pilih ? " ps-pilih" : ""));
    });
    document.querySelectorAll("#peta text").forEach(t => t.classList.toggle("ps-tampil", m.has(GEO[+t.dataset.g].kab)));
    const b = u.batas;
    $("#leg").innerHTML = `<span class="ps-leg-j">${u.nama} (${u.satuan})</span>` + [["ps-k0", "0"], ...b.map((x, i) => ["ps-k" + (i + 1), i < b.length - 1 ? `${ribu(x)}–${ribu(b[i + 1] - 1)}` : `≥ ${ribu(x)}`])]
      .map(([k, t]) => `<span><i class="${k}"></i>${t}</span>`).join("") + `<span><i class="ps-kx"></i>Tidak tercantum</span><span><i class="ps-luar"></i>Tanpa laporan</span>`;
    detail(m.get(pilih));
  }
  function detail(v) {
    const el = $("#detail");
    if (!v) { el.innerHTML = `<p class="ps-nil">Pilih kab/kota berwarna di peta.</p>`; return; }
    const w = v.w, seri = D.hari.map(h => { const x = perKab(h).get(v.kab); return x ? x.pengungsi : null; });
    const kemarin = iH > 0 ? seri[iH - 1] : null, beda = v.pengungsi != null && kemarin != null ? v.pengungsi - kemarin : null;
    const ang = (lbl, val, gab, cls = "") => `<div class="${cls}"><small>${lbl}</small><b>${n(val)}</b>${gab ? `<em>gabungan ${esc(w.nama)}</em>` : ""}</div>`;
    el.innerHTML = `<header class="ps-det-kepala">${lambang(v.kab, "ps-lambang-besar")}<div><small>${esc(w.prov)}</small><h4>${esc(v.kab)}</h4></div></header>
      <div class="ps-det-angka">${ang("Pengungsi (jiwa)", v.pengungsi, v.pengungsiGab, "ps-utama")}${ang("Meninggal", w.md, v.mdGab)}${ang("Luka", w.luka, v.mdGab)}${ang("Bangunan rusak", v.bangunan, v.bangunanGab)}</div>
      ${beda != null && beda !== 0 ? `<p class="ps-beda ${beda < 0 ? "turun" : "naik"}">${beda < 0 ? "Turun" : "Naik"} ${ribu(Math.abs(beda))} jiwa dari ${tgl(D.hari[iH - 1].tanggal)}</p>` : ""}
      ${garis(seri)}
      ${v.penampungan ? `<dl><dt>Lokasi penampungan</dt><dd>${esc(v.penampungan)}</dd></dl>` : ""}
      ${v.rusak?.ket ? `<dl><dt>Kerusakan</dt><dd>${esc(v.rusak.ket)}${v.rusak.mobil != null ? `, ${ribu(v.rusak.mobil)} mobil dan ${ribu(v.rusak.motor)} motor` : ""}</dd></dl>` : ""}
      ${w.penanganan ? `<dl><dt>Penanganan</dt><dd>${esc(w.penanganan)}</dd></dl>` : ""}`;
  }
  /* grafik pengungsi per hari kab terpilih: area + garis, poros jumlah dan tanggal, titik bisa disorot (popup tanggal dan jumlah) */
  let SERI = [];
  function garis(seri) {
    const ada = seri.map((v, i) => [i, v]).filter(([, v]) => v != null);
    if (ada.length < 2) return "";
    SERI = seri;
    const W = 300, Hh = 150, ki = 40, ka = 10, at = 10, bw = 24, n = seri.length;
    const top = Math.max(...ada.map(([, v]) => v), 1), langkah = [1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 2500, 5000, 10000].find(l => top / l <= 4) || 10000;
    const mx = Math.ceil(top / langkah) * langkah || 1;
    const x = i => ki + i * (W - ki - ka) / (n - 1), y = v => at + (Hh - at - bw) * (1 - v / mx);
    let g = "";
    for (let t = 0; t <= mx; t += langkah) g += `<line x1="${ki}" x2="${W - ka}" y1="${y(t).toFixed(1)}" y2="${y(t).toFixed(1)}" class="ps-sumbu"/><text x="${ki - 6}" y="${(y(t) + 3.5).toFixed(1)}" class="ps-ylbl">${ribu(t)}</text>`;
    let sblm = null; seri.forEach((_, i) => { if (labelTampil(n, i, iH, 7)) g += `<text x="${x(i).toFixed(1)}" y="${Hh - 8}" class="ps-xlbl${i === iH ? " ini" : ""}">${n > 20 ? tglSumbu(D.hari[i].tanggal, sblm) : +D.hari[i].tanggal.slice(8)}</text>`, sblm = D.hari[i].tanggal; });
    const d = ada.map(([i, v], j) => (j ? "L" : "M") + x(i).toFixed(1) + "," + y(v).toFixed(1)).join("");
    const area = d + `L${x(ada.at(-1)[0]).toFixed(1)},${y(0).toFixed(1)}L${x(ada[0][0]).toFixed(1)},${y(0).toFixed(1)}Z`;
    return `<figure class="ps-garis"><figcaption>Pengungsi per hari (jiwa), ${tgl(D.hari[0].tanggal, true)} sampai ${tgl(D.hari.at(-1).tanggal, true)}</figcaption>
      <div class="ps-garis-wadah"><svg viewBox="0 0 ${W} ${Hh}" role="img" aria-label="Pengungsi per hari">${g}<line class="ps-garis-ini" x1="${x(iH).toFixed(1)}" x2="${x(iH).toFixed(1)}" y1="${at}" y2="${y(0).toFixed(1)}"/>
      <path class="ps-garis-area" d="${area}"/><path class="ps-garis-jalur" d="${d}"/>
      ${ada.map(([i, v]) => `<circle data-i="${i}" cx="${x(i).toFixed(1)}" cy="${y(v).toFixed(1)}" r="${i === iH ? 4.5 : 3}" class="${i === iH ? "ini" : ""}"/>`).join("")}</svg>
      <div class="ps-tip ps-tip-garis" hidden></div></div></figure>`;
  }
  function tunjukGaris(e) {
    const svgEl = $("#detail .ps-garis svg"); if (!svgEl) return;
    const r = svgEl.getBoundingClientRect(), vb = svgEl.viewBox.baseVal, px = (e.clientX - r.left) * vb.width / r.width;
    const titik = [...svgEl.querySelectorAll("circle[data-i]")];
    if (!titik.length || e.clientY < r.top || e.clientY > r.bottom) return;
    const c = titik.reduce((a, b) => Math.abs(+b.getAttribute("cx") - px) < Math.abs(+a.getAttribute("cx") - px) ? b : a);
    titik.forEach(t => t.classList.toggle("aktif", t === c));
    const i = +c.dataset.i, v = SERI[i], lalu = i > 0 ? SERI[i - 1] : null, beda = v != null && lalu != null ? v - lalu : null;
    const tip = $("#detail .ps-tip-garis"), wadah = tip.parentElement, rw = wadah.getBoundingClientRect();
    tip.innerHTML = `<b>${tgl(D.hari[i].tanggal)}</b><span>Pengungsi<b>${ribu(v)} jiwa</b></span>${beda ? `<p class="ps-beda ${beda < 0 ? "turun" : "naik"}">${beda < 0 ? "turun " + ribu(-beda) : "naik " + ribu(beda)} dari hari sebelumnya</p>` : ""}`;
    tip.hidden = false;
    const cx = +c.getAttribute("cx") * r.width / vb.width + (r.left - rw.left), cy = +c.getAttribute("cy") * r.height / vb.height + (r.top - rw.top);
    tip.style.setProperty("--x", Math.min(Math.max(0, cx - tip.offsetWidth / 2), rw.width - tip.offsetWidth) + "px");
    tip.style.setProperty("--y", Math.max(0, cy - tip.offsetHeight - 12) + "px");
  }
  /* batang mini pengungsi per hari di tooltip peta */
  function batangMini(kab) {
    const seri = D.hari.map(h => perKab(h).get(kab)?.pengungsi ?? null);
    if (seri.filter(v => v != null).length < 2) return "";
    const W = 200, Hh = 44, mx = Math.max(...seri.map(v => v || 0), 1), lb = W / seri.length;
    return `<figure class="ps-mini"><figcaption>Pengungsi per hari</figcaption><svg viewBox="0 0 ${W} ${Hh + 12}" aria-hidden="true">${seri.map((v, i) => v == null
      ? `<rect x="${(i * lb + 1).toFixed(1)}" y="${Hh - 2}" width="${(lb - 2).toFixed(1)}" height="2" class="ps-mini-kosong"/>`
      : `<rect x="${(i * lb + 1).toFixed(1)}" y="${(Hh - Math.max(2, v / mx * Hh)).toFixed(1)}" width="${(lb - 2).toFixed(1)}" height="${Math.max(2, v / mx * Hh).toFixed(1)}" class="${i === iH ? "ini" : ""}"/>`).join("")}
      <text x="0" y="${Hh + 11}" class="ps-mini-lbl">${tgl(D.hari[0].tanggal, true)}</text><text x="${W}" y="${Hh + 11}" class="ps-mini-lbl ujung">${tgl(D.hari.at(-1).tanggal, true)}</text></svg></figure>`;
  }

  /* ---------- grafik tren: batang bertumpuk per provinsi per hari ---------- */
  function tren() {
    const W = 1000, Hh = 300, kiri = 56, bawah = 34, atas = 14, n = D.hari.length;
    const tot = D.hari.map(h => jumlah(h, "pengungsi")), mx = Math.ceil(Math.max(...tot) / 5000) * 5000;
    const lb = (W - kiri - 10) / n, bw = lb * 0.62, y = v => atas + (Hh - atas - bawah) * (1 - v / mx);
    let g = "";
    for (let t = 0; t <= mx; t += 5000) g += `<line x1="${kiri}" x2="${W - 10}" y1="${y(t)}" y2="${y(t)}" class="ps-sumbu"/><text x="${kiri - 8}" y="${y(t) + 4}" class="ps-ylbl">${ribu(t)}</text>`;
    D.hari.forEach((h, i) => {
      let alas = 0; const x = kiri + i * lb + (lb - bw) / 2;
      g += `<g data-i="${i}" class="ps-kol${i === iH ? " ini" : ""}"><rect x="${kiri + i * lb}" y="${atas}" width="${lb}" height="${Hh - atas - bawah}" class="ps-latar"/>`;
      PROV.forEach((p, k) => {
        const v = h.wilayah.filter(w => w.prov === p).reduce((a, w) => a + (w.pengungsi || 0), 0); if (!v) return;
        g += `<rect x="${x.toFixed(1)}" y="${y(alas + v).toFixed(1)}" width="${bw.toFixed(1)}" height="${(y(alas) - y(alas + v)).toFixed(1)}" class="ps-p${k}"/>`; alas += v;
      });
      g += `${n <= 16 || i === iH ? `<text x="${(x + bw / 2).toFixed(1)}" y="${(y(alas) - 6).toFixed(1)}" class="ps-tot">${ribu(alas)}</text>` : ""}${labelTampil(n, i, iH, 16) ? `<text x="${(x + bw / 2).toFixed(1)}" y="${Hh - 12}" class="ps-xlbl">${tgl(h.tanggal, true)}</text>` : ""}</g>`;
    });
    const s = $("#tren"); s.setAttribute("viewBox", `0 0 ${W} ${Hh}`); s.innerHTML = g;
    $("#leg2").innerHTML = PROV.map((p, k) => `<span><i class="ps-p${k}"></i>${p}</span>`).join("");
  }
  function pasangTren() {
    const s = $("#tren"), tip = $("#ps-tip-tren"), wadah = s.parentElement;
    s.addEventListener("pointermove", e => {
      const g = e.target.closest("g[data-i]"); if (!g) { tip.hidden = true; return; }
      const h = D.hari[+g.dataset.i], baris = PROV.map((p, k) => [p, k, h.wilayah.filter(w => w.prov === p).reduce((a, w) => a + (w.pengungsi || 0), 0)]).filter(x => x[2]);
      tip.innerHTML = `<b>${tgl(h.tanggal)}</b>` + baris.map(([p, k, v]) => `<span><i class="ps-p${k}"></i>${p}<b>${ribu(v)}</b></span>`).join("") + `<span class="ps-tip-tot">Jumlah<b>${ribu(jumlah(h, "pengungsi"))}</b></span>`;
      const r = wadah.getBoundingClientRect(); tip.hidden = false;
      tip.style.setProperty("--x", Math.min(e.clientX - r.left + 14, r.width - 240) + "px"); tip.style.setProperty("--y", Math.max(e.clientY - r.top - 120, 0) + "px");
    });
    s.addEventListener("pointerleave", () => { tip.hidden = true; });
    s.addEventListener("click", e => { const g = e.target.closest("g[data-i]"); if (g) setel(+g.dataset.i); });
  }

  /* ---------- ubin angka utama ---------- */
  function ubin() {
    const kemarin = iH > 0 ? D.hari[iH - 1] : null, png = jumlah(H, "pengungsi"), bk = kemarin ? png - jumlah(kemarin, "pengungsi") : 0;
    const ka = D.korban_aparat || {}, ts = H.tonase;
    const u = (ik, judul, nilai, ket, cls = "") => `<div class="db-ubin ${cls}"><header><i>${svg(ik)}</i>${judul}</header><b>${nilai}</b><small>${ket}</small></div>`;
    $("#ubin").innerHTML = u("md", "Meninggal dunia", ribu(jumlah(H, "md")), ka.md ? "termasuk " + esc(ka.md) : "orang", "merah")
      + u("luka", "Luka-luka", ribu(jumlah(H, "luka")), ka.luka ? "termasuk " + esc(ka.luka) : "orang")
      + u("tenda", "Mengungsi", ribu(png), kemarin && bk ? `${bk < 0 ? "turun" : "naik"} ${ribu(Math.abs(bk))} dari ${tgl(kemarin.tanggal, true)}` : "jiwa di tempat pengungsian", "oranye")
      + u("rumah", "Bangunan rusak", ribu(jumlah(H, "bangunan")), `dan ${ribu(jumlah(H, "kendaraan"))} kendaraan rusak`)
      + u("kotak", "Bantuan BNPB tiba", ts ? ton(ts.tiba_kg) + " ton" : "–", ts ? `di ${ts.tiba_prov} provinsi, ${ton(ts.kirim_kg)} ton masih dikirim` : "belum ada catatan berat");
  }

  /* ---------- tabel per kab/kota ---------- */
  function tabel() {
    const kemarin = iH > 0 ? D.hari[iH - 1] : null, lama = new Map((kemarin?.wilayah || []).map(w => [w.nama, w.pengungsi]));
    let b = "";
    for (const [k, p] of PROV.entries()) {
      const ws = H.wilayah.filter(w => w.prov === p); if (!ws.length) continue;
      const s = f => ws.some(w => w[f] != null) ? ws.reduce((a, w) => a + (w[f] || 0), 0) : null;
      b += `<tr class="ps-grup ps-induk"><td><span class="ps-nama"><i class="ps-p${k}"></i>${p}</span></td><td class="n">${n(s("md"))}</td><td class="n">${n(s("luka"))}</td><td class="n">${n(s("pengungsi"))}</td><td></td><td class="n">${n(s("bangunan"))}</td><td class="n">${n(s("kendaraan"))}</td></tr>`;
      for (const w of ws) {
        const l = lama.get(w.nama), d = w.pengungsi != null && l != null ? w.pengungsi - l : null;
        b += `<tr class="ps-anak" data-kab="${esc(w.kab[0])}" tabindex="0" title="Lihat di peta"><td><span class="ps-nama">${lambangWil(w)}<span>${esc(w.nama)}${w.penampungan ? `<small>${esc(w.penampungan)}</small>` : ""}</span></span></td>
          <td class="n">${n(w.md)}</td><td class="n">${n(w.luka)}</td><td class="n"><b>${n(w.pengungsi)}</b></td>
          <td class="n">${d ? `<span class="ps-beda ${d < 0 ? "turun" : "naik"}">${d < 0 ? "−" : "+"}${ribu(Math.abs(d))}</span>` : kemarin ? '<span class="ps-nil">tetap</span>' : ""}</td>
          <td class="n">${n(w.bangunan)}</td><td class="n">${n(w.kendaraan)}</td></tr>`;
      }
    }
    for (const [p, ket] of Object.entries(H.nihil || {})) b += `<tr class="ps-grup ps-induk"><td><span class="ps-nama"><i class="ps-p-nihil"></i>${esc(p)}</span></td><td colspan="6" class="ps-nihil">${esc(ket)}</td></tr>`;
    const t = jumlah;
    $("#tabel").innerHTML = `<thead><tr><th>Kab/kota</th><th title="orang">Meninggal</th><th title="orang">Luka</th><th title="jiwa di tempat pengungsian">Mengungsi</th>
      <th title="perubahan pengungsi dibanding hari sebelumnya">Perubahan</th><th title="unit">Bangunan rusak</th><th title="unit">Kendaraan rusak</th></tr></thead><tbody>${b}</tbody>
      <tfoot><tr><td>Jumlah</td><td class="n">${ribu(t(H, "md"))}</td><td class="n">${ribu(t(H, "luka"))}</td><td class="n">${ribu(t(H, "pengungsi"))}</td><td></td><td class="n">${ribu(t(H, "bangunan"))}</td><td class="n">${ribu(t(H, "kendaraan"))}</td></tr></tfoot>`;
  }

  /* ---------- status darurat ---------- */


  /* timeline status: batang dari tanggal mulai SK; akhir dari periode SK, atau (bila SK tanpa tanggal akhir) antara laporan
     terakhir yang masih tanggap darurat dan laporan pertama yang mencatat berakhir (ruas putus-putus, tanggal pasti tidak tercantum) */
  function garisWaktu() {
    const el = $("#garis-waktu");
    if (!H.status.length) { el.innerHTML = `<p class="ps-nil">Belum ada catatan status pada tanggal ini.</p>`; return; }
    const dasar = Date.parse(D.hari[0].tanggal.slice(0, 8) + "01T00:00:00Z"), blnDasar = +D.hari[0].tanggal.slice(5, 7) - 1, thDasar = +D.hari[0].tanggal.slice(0, 4);
    const hariKe = t => Math.round((Date.parse(t + "T00:00:00Z") - dasar) / 864e5) + 1, isoKe = d => new Date(dasar + (d - 1) * 864e5).toISOString().slice(0, 10);
    const keHari = (hr, bln) => { const b = bln ? BULAN.findIndex(x => x.slice(0, 3).toLowerCase() === bln.slice(0, 3).toLowerCase()) : blnDasar, bb = b < 0 ? blnDasar : b;
      return hariKe(`${thDasar + (bb < blnDasar ? 1 : 0)}-${String(bb + 1).padStart(2, "0")}-${String(hr).padStart(2, "0")}`); };
    const awal = 1, akhirSumbu = hariKe(D.hari.at(-1).tanggal) + 1, rentang = akhirSumbu - awal;
    const pos = d => ((d - awal) / rentang * 100).toFixed(2);
    const sampai = hariKe(H.tanggal);
    const riwayat = nama => D.hari.slice(0, iH + 1).map(h => [hariKe(h.tanggal), h.status.find(x => x.wilayah === nama)?.status]);
    const baris = H.status.map(st => {
      const m = /(\d+)(?:\s+([A-Za-z]+))?\s*(?:[–-]|sampai)\s*(\d+)(?:\s+([A-Za-z]+))?/.exec(st.periode || ""), mm = /mulai\s+(\d+)(?:\s+([A-Za-z]+))?/.exec(st.periode || "");
      const a = m ? keHari(+m[1], m[2] || m[4]) : mm ? keHari(+mm[1], mm[2]) : null;
      let isi = "", ket = st.periode || "periode tidak tercantum";
      if (a != null) {
        if (m) { const b = keHari(+m[3], m[4]) + 1; isi = `<i class="ps-gw-bar ps-st-${st.status === "akhir" ? "td" : esc(st.status)}" data-a="${pos(a)}" data-b="${pos(Math.min(b, akhirSumbu))}"></i>`; }
        else if (st.status === "akhir") {
          const rw = riwayat(st.wilayah), pertama = rw.find(([, x]) => x === "akhir")?.[0] ?? sampai, aktif = rw.filter(([d, x]) => x !== "akhir" && d < pertama).map(([d]) => d).pop();
          const pasti = aktif ?? a;
          isi = `<i class="ps-gw-bar ps-st-td" data-a="${pos(a)}" data-b="${pos(pasti + 1)}"></i><i class="ps-gw-bar ps-gw-ragu" data-a="${pos(pasti + 1)}" data-b="${pos(pertama + 1)}"></i>`;
          ket = `${st.periode}; laporan harian pertama kali mencatat berakhir pada ${tgl(isoKe(pertama))}${aktif ? `, laporan ${tgl(isoKe(aktif))} masih tanggap darurat` : ""}`;
        } else isi = `<i class="ps-gw-bar ps-st-${esc(st.status)} ps-gw-jalan" data-a="${pos(a)}" data-b="${pos(sampai + 1)}"></i>`;
      }
      return `<div class="ps-gw-baris ${st.tingkat ? "ps-anak" : "ps-induk"}" title="${esc(st.wilayah + ": " + (STATUS[st.status] || st.status) + ", " + ket)}">
        <span class="ps-nama">${lambang(st.wilayah)}<span>${esc(st.wilayah)}</span></span>
        <span class="ps-gw-st"><span class="ps-pil ps-st-${esc(st.status)}">${esc(STATUS[st.status] || st.status)}</span></span>
        <span class="ps-gw-sk">${st.dasar ? `<b>${esc(st.dasar)}</b>` : ""}${st.periode ? `<small>${esc(st.periode)}</small>` : st.dasar ? "" : kosong}</span>
        <div class="ps-gw-lajur">${isi || (st.status === "nihil" ? "" : `<span class="ps-gw-kosong">Belum ada SK tercatat</span>`)}</div></div>`;
    }).join("");
    let sumbu = "", sblm = null; for (let d = awal; d < akhirSumbu; d++) { if (!labelTampil(rentang, d - awal, sampai - awal, 20)) continue; const iso = isoKe(d);
      sumbu += `<span data-a="${pos(d)}" class="${d === sampai ? "ini" : ""}">${rentang > 20 ? tglSumbu(iso, sblm) : +iso.slice(8)}</span>`; sblm = iso; }
    el.innerHTML = `<div class="ps-gw-kepala"><span class="ps-gw-nm">Daerah</span><span class="ps-gw-st">Status</span><span class="ps-gw-sk">SK</span><div class="ps-gw-tgl"><span>Tanggal</span><div class="ps-gw-sumbu">${sumbu}</div></div></div>${baris}
      <div class="ps-gw-garis-ini" data-a="${pos(sampai + 0.5)}" aria-hidden="true"></div>
      <div class="ps-leg"><span><i class="ps-gw-c ps-st-td"></i>Tanggap darurat</span><span><i class="ps-gw-c ps-st-konflik"></i>Keadaan konflik</span><span><i class="ps-gw-c ps-gw-ragu"></i>Berakhir, tanggal pasti tidak tercantum</span><span><i class="ps-gw-c ps-gw-ini-c"></i>Tanggal ditampilkan (${tgl(H.tanggal)})</span></div>`;
    el.querySelectorAll("[data-a]").forEach(x => { x.style.setProperty("--a", x.dataset.a + "%"); if (x.dataset.b) x.style.setProperty("--b", x.dataset.b + "%"); });
    el.style.setProperty("--n", rentang);
    const gi = el.querySelector(".ps-gw-garis-ini"), kp = el.querySelector(".ps-gw-kepala"); if (gi && kp?.offsetHeight) gi.style.top = kp.offsetHeight + "px";
  }

  /* ---------- logistik ---------- */
  let tabTujuan = "tiba", tujuanBuka = false;   // klik tahap yang sedang terbuka = sembunyikan daftarnya
  // logo lembaga penerima: lambang daerah bila wilayah, logo instansi bila satuan/lembaga (diunduh dari Wikimedia Commons)
  const LOGO_LEMBAGA = [[/brimob/i, "brimob"], [/kodim|koramil|batalion|batalyon|yonif|denpom/i, "tni-ad"], [/polres|polsek|polda/i, "polri"],
    [/lapas/i, "pemasyarakatan"], [/\bGKI\b/, "gki-tanah-papua"], [/katolik/i, "kwi"]];
  function logoTujuan(nama) {
    const l = LOGO_LEMBAGA.find(([re]) => re.test(nama));
    if (l) return `<img class="ps-logo-tujuan" src="/img/lembaga/${l[1]}.png" alt="" loading="lazy" decoding="async">`;
    if (/masjid/i.test(nama)) return `<span class="ps-logo-tujuan ps-logo-ikon" aria-hidden="true">${svg("masjid")}</span>`;
    const src = lambangSrc(nama);
    return src ? `<img class="ps-logo-tujuan" src="${src}" alt="" loading="lazy" decoding="async">` : `<span class="ps-logo-tujuan ps-logo-ikon" aria-hidden="true">${svg("pangan")}</span>`;
  }
  /* grafik harian berat bantuan: batang bertumpuk tiba + dalam pengiriman per tanggal laporan (pemilik 18 Des 2026) */
  /* grafik batang bertumpuk harian; seri = [[kelas, label, nilai(h)]] dari bawah ke atas, atas(h) = teks di puncak batang */
  function batangHarian(jenis, judul, hs, seri, atas, satuan) {
    const W = 560, Hh = 250, L = 30, R = 18, T = 22, B = 26, maks = Math.max(...hs.map(([h]) => seri.reduce((a, s) => a + s[2](h), 0)));
    const lang = [1, 2, 5, 10, 20, 25, 50].find(x => maks / x <= 4) || 100, puncak = Math.ceil(maks / lang) * lang;
    const y = v => T + (Hh - T - B) * (1 - v / puncak), lebar = (W - L - R) / hs.length, bw = Math.min(40, lebar * 0.64);
    let g = "";
    for (let v = 0; v <= puncak; v += lang) g += `<line class="ps-sumbu" x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}"/><text class="ps-ylbl" x="${L - 6}" y="${y(v) + 3}" text-anchor="end">${v}</text>`;
    g += hs.map(([h, i], k) => { const x = L + lebar * k + (lebar - bw) / 2; let dasar = 0;
      const rect = seri.map(([kl, , f]) => { const v = f(h); if (!v) return ""; const r = `<rect class="ps-bt-${kl}" x="${x}" y="${y(dasar + v)}" width="${bw}" height="${y(dasar) - y(dasar + v)}"/>`; dasar += v; return r; }).join("");
      return `<g data-i="${i}" data-g="${jenis}" class="${i === iH ? "ini" : ""}"><rect class="ps-bt-hit" x="${L + lebar * k}" y="${T - 18}" width="${lebar}" height="${Hh - T - B + 18}"/>
        <g class="ps-bt-tumpuk">${rect}</g>${hs.length <= 12 || i === iH ? `<text class="ps-bt-atas" x="${x + bw / 2}" y="${y(dasar) - 6}" text-anchor="middle">${atas(h)}</text>` : ""}
        ${labelTampil(hs.length, k, hs.findIndex(([, j]) => j === iH), 9) ? `<text class="ps-xlbl${i === iH ? " ini" : ""}" x="${x + bw / 2}" y="${Hh - 8}" text-anchor="middle">${tgl(h.tanggal, true)}</text>` : ""}</g>`; }).join("");
    return `<figure class="ps-garis ps-ton-grafik" data-satuan="${satuan}"><figcaption>${judul}</figcaption><div class="ps-garis-wadah">
      <svg viewBox="0 0 ${W} ${Hh}" role="img" aria-label="${judul}">${g}</svg><div class="ps-tip ps-tip-garis" hidden></div></div>
      <div class="ps-leg">${seri.map(([kl, nm]) => `<span><i class="ps-bt-c ps-bt-${kl}"></i>${nm}</span>`).join("")}</div></figure>`;
  }
  const SERI_TON = [["tiba", "Sudah tiba", h => h.tonase.tiba_kg / 1000], ["wamena", "Masih dalam pengiriman", h => h.tonase.kirim_kg / 1000]];
  const SERI_TAHAP = () => ["tiba", "wamena", "jpr", "padang"].map(t => [t, TAHAP[t], h => (h.progres || []).filter(b => b.tahap === t).length]);
  function grafikTon() {
    const hsT = D.hari.map((h, i) => [h, i]).filter(([h]) => h.tonase), hsP = D.hari.map((h, i) => [h, i]).filter(([h]) => h.progres?.length);
    const a = hsT.length ? batangHarian("ton", "Berat bantuan per hari laporan (ton)", hsT, SERI_TON, h => ton(h.tonase.tiba_kg + h.tonase.kirim_kg), "ton") : "";
    const b = hsP.length ? batangHarian("tahap", "Tujuan pengiriman per tahap (tiba/jumlah tujuan)", hsP, SERI_TAHAP(), h => `${h.progres.filter(x => x.tahap === "tiba").length}/${h.progres.length}`, "tujuan") : "";
    return a || b ? `<div class="ps-ton-dua">${b}${a}</div>` : "";
  }
  function tunjukTon(e) {
    const g = e.target.closest?.(".ps-ton-grafik g[data-i]");
    document.querySelectorAll("#logistik .ps-ton-grafik .ps-tip-garis").forEach(t => { if (!g || !g.closest("figure").contains(t)) t.hidden = true; });
    if (!g) return;
    const fig = g.closest("figure"), tip = fig.querySelector(".ps-tip-garis"), h = D.hari[+g.dataset.i];
    const seri = g.dataset.g === "ton" ? SERI_TON : SERI_TAHAP(), st = fig.dataset.satuan;
    tip.innerHTML = `<b>${tgl(h.tanggal)}</b>${seri.map(([kl, nm, f]) => { const v = f(h); return v ? `<span>${nm}<b>${st === "ton" ? v.toLocaleString("id-ID", {minimumFractionDigits: 1, maximumFractionDigits: 1}) : ribu(v)} ${st}</b></span>` : ""; }).join("")}`;
    tip.hidden = false;
    const wadah = tip.parentElement, rw = wadah.getBoundingClientRect(), rb = g.querySelector(".ps-bt-tumpuk").getBoundingClientRect();
    tip.style.setProperty("--x", Math.min(Math.max(0, rb.left - rw.left + rb.width / 2 - tip.offsetWidth / 2), rw.width - tip.offsetWidth) + "px");
    tip.style.setProperty("--y", Math.max(0, rb.top - rw.top - tip.offsetHeight - 8) + "px");
  }
  function logistik() {
    const ts = H.tonase, pr = H.progres;
    if (!pr.length) { $("#logistik").innerHTML = `<p class="ps-nil">Belum ada catatan progres pengiriman pada tanggal ini.</p>`; return; }
    const label = {...TAHAP, ...H.progres_label}, ada = Object.keys(TAHAP).filter(t => pr.some(b => b.tahap === t));
    const kol = BARANG.filter(([k]) => pr.some(b => b.barang[k]));
    const baris = PROV.filter(p => pr.some(b => b.prov === p)).map(p => {
      const sel = kol.map(([k]) => { const per = ada.map(t => [t, pr.filter(b => b.prov === p && b.tahap === t).reduce((a, b) => a + (b.barang[k] || 0), 0)]).filter(x => x[1]);
        return `<td class="n">${per.length ? per.map(([t, v]) => `<span class="ps-th-${t}">${ribu(v)}</span>`).join(" + ") : kosong}</td>`; }).join("");
      return `<tr><td><span class="ps-nama">${lambang(p)}${p}</span></td>${sel}</tr>`; }).join("");
    if (!ada.includes(tabTujuan)) tabTujuan = ada[0];
    const tujuan = `<div class="ps-tab-tujuan" role="group" aria-label="Tahap pengiriman, klik untuk tampilkan atau sembunyikan daftar tujuan">${ada.map(t => { const nb = pr.filter(b => b.tahap === t).length;
      return `<button type="button" data-tahap="${t}" aria-expanded="${tujuanBuka && t === tabTujuan}" aria-controls="tujuan-isi" class="ps-th-${t}"><i></i><span>${esc(label[t])}</span><b>${nb}</b><small>tujuan</small><em class="ps-chev" aria-hidden="true"></em></button>`; }).join("")}</div>
      <ul class="ps-tujuan-isi" id="tujuan-isi"${tujuanBuka ? "" : " hidden"}>${pr.filter(b => b.tahap === tabTujuan).map(b => `<li>${logoTujuan(b.tujuan)}<span class="ps-tujuan-teks"><b>${esc(b.tujuan)}</b><small>${esc(b.prov)}</small><span>${
        BARANG.filter(([k]) => b.barang[k]).map(([k, nm, st]) => `${nm} ${ribu(b.barang[k])} ${st}`).join(", ")}</span></span></li>`).join("")}</ul>`;
    $("#logistik").innerHTML = `${ts ? `<div class="ps-ton"><div><small>Sudah tiba</small><b>${ton(ts.tiba_kg)} ton</b><span>di ${ts.tiba_prov} provinsi</span></div>
        <div><small>Masih dalam pengiriman</small><b>${ton(ts.kirim_kg)} ton</b><span>ke ${ts.kirim_prov} provinsi</span></div>
        <div class="ps-ton-bar" title="porsi berat yang sudah tiba"><i></i></div></div>` : ""}${grafikTon()}
      <div class="ps-leg ps-leg-kiri">${ada.map(t => `<span><i class="ps-th-${t}"></i>${esc(label[t])}</span>`).join("")}</div>
      <div class="db-tabel-wadah"><table class="db-tabel ps-tabel"><thead><tr><th>Provinsi</th>${kol.map(([, nm, st]) => `<th title="${st}">${nm}</th>`).join("")}</tr></thead><tbody>${baris}</tbody></table></div>
      ${H.progres_catatan ? `<p class="ps-catat">${esc(H.progres_catatan)}</p>` : ""}<div class="ps-tujuan-wadah">${tujuan}</div>`;
    $(".ps-ton-bar i")?.style.setProperty("--p", (100 * ts.tiba_kg / (ts.tiba_kg + ts.kirim_kg)).toFixed(1) + "%");
  }

  /* ---------- layanan, evakuasi, permohonan ---------- */
  function layanan() {
    $("#layanan").innerHTML = H.layanan.length ? `<dl class="ps-dl">${H.layanan.map(l => `<div><i>${svg(ikLayanan(l.judul + " " + l.isi))}</i><dt>${esc(l.judul)}</dt><dd>${esc(l.isi)}</dd></div>`).join("")}</dl>` : `<p class="ps-nil">Belum ada catatan.</p>`;
  }
  function statis() {
    $("#evakuasi").innerHTML = `<thead><tr><th>Asal</th><th>Tanggal</th><th>Angkutan</th><th>Warga</th><th>Jenazah</th></tr></thead><tbody>${D.evakuasi.map(e =>
      `<tr><td><span class="ps-nama">${lambang(String(e.asal).replace(/\s*\(.*\)\s*$/, ""))}${esc(e.asal)}</span></td><td class="n">${esc(e.tanggal)}</td><td>${esc(e.angkutan)}</td><td class="n">${n(e.warga)}</td><td class="n">${n(e.jenazah)}</td></tr>`).join("")}</tbody>`;
    $("#permohonan").innerHTML = D.permohonan.map(p => {
      const grup = new Map(); for (const e of p.isi) { const [g, x] = e, k = Array.isArray(x) ? g : ""; (grup.get(k) || grup.set(k, []).get(k)).push(Array.isArray(x) ? x : e); }
      return `<details class="ps-mohon-daerah"><summary>${lambang(p.dari, "ps-lambang-besar")}<span><b>${esc(p.dari)}</b><small>${esc(p.tanggal)}, ${p.isi.length} butir permintaan${p.untuk ? ", untuk " + esc(p.untuk) : ""}</small></span><i class="ps-chev" aria-hidden="true"></i></summary>
        <div class="ps-mohon-isi">${[...grup].map(([g, xs]) => `<section>${g ? `<h5>${esc(g)}</h5>` : ""}<ul>${xs.map(x => `<li><span>${esc(x[0])}</span>${x[1] !== "" && x[1] != null ? `<b>${esc(typeof x[1] === "number" ? ribu(x[1]) : x[1])}${x[2] ? " " + esc(x[2]) : ""}</b>` : ""}</li>`).join("")}</ul></section>`).join("")}</div>
        ${p.catatan ? `<p class="ps-catat">${esc(p.catatan)}</p>` : ""}</details>`; }).join("");
  }

  /* ---------- dokumentasi (foto kegiatan Tim BNPB per hari) dan laporan harian ---------- */
  let iF = 0, dokPilih = null, dokFoto = [], pilihDok;   // dokPilih: null = ikut tanggal terpilih, "semua", atau tanggal
  function dokumentasi() {
    const ada = D.hari.filter(h => h.dokumentasi?.foto.length), total = ada.reduce((a, h) => a + h.dokumentasi.foto.length, 0);
    const pilihan = dokPilih || H.tanggal, semua = pilihan === "semua";
    const tampil = semua ? [...ada].reverse() : ada.filter(h => h.tanggal === pilihan);
    dokFoto = tampil.flatMap(h => h.dokumentasi.foto.map(f => ({...f, tanggal: h.tanggal})));
    $(".ps-dok-semua").setAttribute("aria-pressed", String(semua)); $(".ps-dok-semua small").textContent = `${total} foto`;
    pilihDok();
    let k = 0;
    const galeri = h => `<div class="ps-galeri">${h.dokumentasi.foto.map(f => { const i = k++; return `<figure><button type="button" data-f="${i}" aria-label="Perbesar foto: ${esc(f.ket)}">
        <img src="${esc(f.src)}" alt="${esc(f.ket)}" loading="lazy" decoding="async"></button><figcaption>${esc(f.ket)}</figcaption></figure>`; }).join("")}</div>`;
    $("#dokumentasi").innerHTML = (!tampil.length ? `<p class="ps-nil">Belum ada foto kegiatan Tim BNPB pada ${tgl(pilihan)}.</p>`
      : semua ? tampil.map(h => `<section class="ps-dok-hari"><h4>${tgl(h.tanggal)}<small>${h.dokumentasi.foto.length} foto</small></h4>${galeri(h)}</section>`).join("") : galeri(tampil[0]));
  }
  function lihat(i) {
    const fs = dokFoto; if (!fs.length) return;
    iF = (i + fs.length) % fs.length;
    $("#lihat-img").src = fs[iF].src; $("#lihat-img").alt = fs[iF].ket; $("#lihat-ket").textContent = `${fs[iF].ket} (${tgl(fs[iF].tanggal)}, ${iF + 1} dari ${fs.length})`;
    const d = $("#lihat"); if (!d.open) d.showModal();
  }
  function laporan() {
    const unduh = (x, jenis) => x?.[jenis] ? `<a class="ps-btn-unduh ps-unduh-${jenis}" href="${esc(x[jenis].url)}" download="${esc(x[jenis].nama)}">${svg("unduh")}${jenis.toUpperCase()}<small>${(x[jenis].kb / 1024).toLocaleString("id-ID", {maximumFractionDigits: 1})} MB</small></a>` : kosong;
    $("#laporan").innerHTML = `<thead><tr><th>Tanggal</th><th class="ps-lebar">Laporan</th><th class="ps-lebar">Revisi</th><th>Unduh</th><th>Lihat</th></tr></thead><tbody>${D.hari.map((h, i) => [h, i]).reverse().map(([h, i]) =>
      `<tr class="${i === iH ? "ini" : ""}"><td class="n"><b>${tgl(h.tanggal)}</b></td><td class="ps-lebar">Laporan Penanganan Bencana Sosial Tanah Papua</td><td class="n ps-lebar">${h.laporan ? h.laporan.revisi : kosong}</td>
       <td class="n"><span class="ps-unduh-grup">${unduh(h.laporan, "pptx")}${unduh(h.laporan, "pdf")}</span></td>
       <td class="n"><button type="button" class="ps-btn-lihat" data-i="${i}"${i === iH ? ' aria-current="true"' : ""}>${i === iH ? "Sedang ditampilkan" : "Tampilkan"}</button></td></tr>`).join("")}</tbody>`;
  }

  /* ---------- kalender: bulan berjalan, hari berdata bisa dipilih, hari tanpa data redup ---------- */
  const HARI = ["Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"];
  /* pemilih tanggal: deret 7 hari dengan panah kiri kanan + kalender. Dipakai tanggal data dan dokumentasi.
     o.daftar() = tanggal yang punya data (urut naik), o.terpilih() = tanggal terpilih atau null, o.pilih(t). Kembalian: gambar ulang. */
  let pilihUtama, nKal = 0;
  function pemilihTanggal(akar, o) {
    const id = "kal" + nKal++;
    akar.insertAdjacentHTML("beforeend", `<div class="ps-tgl-wadah"><button type="button" class="ps-tgl-panah" data-geser="-1" aria-label="Tanggal sebelumnya"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m15 5-7 7 7 7"/></svg></button>
        <nav class="ps-tgl" aria-label="Pilih ${o.label.toLowerCase()}"></nav>
        <button type="button" class="ps-tgl-panah" data-geser="1" aria-label="Tanggal berikutnya"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg></button></div>
      <div class="ps-kal-wadah"><button type="button" class="ps-kal-tombol" aria-haspopup="dialog" aria-expanded="false" aria-controls="${id}">${svg("kal")}<span><small>${esc(o.label)}</small><b></b></span><i class="ps-chev" aria-hidden="true"></i></button>
        <div class="ps-kal" id="${id}" role="dialog" aria-label="Pilih tanggal" hidden></div></div>`);
    const deret = akar.querySelector(".ps-tgl"), wadah = akar.querySelector(".ps-kal-wadah"), kt = wadah.querySelector(".ps-kal-tombol"), kal = wadah.querySelector(".ps-kal");
    let w0 = 1e9, bulan = "";
    const tutup = () => { kal.hidden = true; kt.setAttribute("aria-expanded", "false"); };
    function gambarKal() {
      const ds = o.daftar(), t0 = o.terpilih(), [y, m] = bulan.split("-").map(Number), ada = new Set(ds);
      const geser = (new Date(y, m - 1, 1).getDay() + 6) % 7, jml = new Date(y, m, 0).getDate();   // minggu mulai Senin
      let sel = "<span></span>".repeat(geser);
      for (let d = 1; d <= jml; d++) {
        const t = `${bulan}-${String(d).padStart(2, "0")}`;
        sel += !ada.has(t) ? `<span class="ps-kal-mati" title="Tidak ada data">${d}</span>`
          : `<button type="button" data-t="${t}" aria-pressed="${t === t0}" class="${t === ds.at(-1) ? "terbaru" : ""}" aria-label="${tgl(t)} ${y}${t === ds.at(-1) ? ", terbaru" : ""}">${d}</button>`;
      }
      kal.innerHTML = `<header><button type="button" data-bulan="-1" aria-label="Bulan sebelumnya"${bulan <= ds[0].slice(0, 7) ? " disabled" : ""}>‹</button><b>${BULAN[m - 1]} ${y}</b>
        <button type="button" data-bulan="1" aria-label="Bulan berikutnya"${bulan >= ds.at(-1).slice(0, 7) ? " disabled" : ""}>›</button></header>
        <div class="ps-kal-grid">${["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"].map(h => `<small>${h}</small>`).join("")}${sel}</div>
        <footer><span><i class="ps-kal-c"></i>Ada data</span><span><button type="button" data-pintas="awal">Awal</button><button type="button" data-pintas="akhir">Terbaru</button></span></footer>`;
    }
    function gambar() {
      const ds = o.daftar(), t0 = o.terpilih(), i = ds.indexOf(t0);
      /* jendela 7 hari bergeser supaya tanggal terpilih selalu di dalamnya; awalnya 7 hari terakhir */
      w0 = Math.min(Math.max(0, ds.length - 7), Math.max(0, i < 0 ? w0 : Math.min(w0, i), i - 6));
      deret.innerHTML = ds.slice(w0, w0 + 7).map(t => `<button type="button" data-t="${t}" aria-pressed="${t === t0}"><small>${HARI[new Date(t + "T00:00:00").getDay()].slice(0, 3)}</small><b>${+t.slice(8)}<span class="ps-tgl-bln"> ${BULAN[+t.slice(5, 7) - 1].slice(0, 3)}</span></b></button>`).join("");
      kt.querySelector("b").textContent = !t0 ? "Semua tanggal" : `${HARI[new Date(t0 + "T00:00:00").getDay()]}, ${tgl(t0)} ${t0.slice(0, 4)}`;
      akar.querySelectorAll(".ps-tgl-panah").forEach(b => { b.disabled = i < 0 ? false : +b.dataset.geser < 0 ? i === 0 : i === ds.length - 1; });
    }
    const pilih = t => { o.pilih(t); };
    deret.addEventListener("click", e => { const b = e.target.closest("button[data-t]"); if (b) pilih(b.dataset.t); });
    akar.querySelector(".ps-tgl-wadah").addEventListener("click", e => { const b = e.target.closest("button[data-geser]"); if (!b) return;
      const ds = o.daftar(), i = ds.indexOf(o.terpilih()); pilih(ds[i < 0 ? ds.length - 1 : Math.min(ds.length - 1, Math.max(0, i + +b.dataset.geser))]); });
    kt.addEventListener("click", () => { if (kal.hidden) { bulan = (o.terpilih() || o.daftar().at(-1)).slice(0, 7); gambarKal(); kal.hidden = false; kt.setAttribute("aria-expanded", "true"); (kal.querySelector("button[aria-pressed=true]") || kal.querySelector(".ps-kal-grid button"))?.focus(); } else tutup(); });
    kal.addEventListener("click", e => {
      const g = e.target.closest("button[data-bulan]"); if (g) { const [y, m] = bulan.split("-").map(Number), d = new Date(y, m - 1 + +g.dataset.bulan, 1); bulan = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`; gambarKal(); return; }
      const b = e.target.closest("button[data-t]"); if (b) { tutup(); kt.focus(); pilih(b.dataset.t); return; }
      const p = e.target.closest("button[data-pintas]"); if (p) { const ds = o.daftar(); tutup(); kt.focus(); pilih(p.dataset.pintas === "akhir" ? ds.at(-1) : ds[0]); } });
    document.addEventListener("click", e => { if (!kal.hidden && !wadah.contains(e.target)) tutup(); });
    document.addEventListener("keydown", e => { if (e.key === "Escape" && !kal.hidden) { tutup(); kt.focus(); } });
    return gambar;
  }

  /* ---------- ganti tanggal ---------- */
  function setel(i) {
    iH = i; H = D.hari[i]; dokPilih = null;
    pilihUtama();
    tren();
    ubin(); warnaiPeta(); tabel(); garisWaktu(); logistik(); layanan(); dokumentasi(); laporan();
    DasborA.kaki([["var(--ok)", "Data terakhir", tgl(D.hari.at(-1).tanggal, true)], ["var(--brand2)", "Ditampilkan", tgl(H.tanggal, true)]]);
  }

  async function mulai() {
    try {
      const r = await fetch("/bnpb/data/konflik_papua.json", {cache: "no-cache"}); if (!r.ok) throw new Error(r.status);
      D = await r.json();
    } catch (e) { $("#pesan").textContent = "Data gagal dimuat. Muat ulang halaman."; $("#pesan").className = "bn-pesan galat"; return; }
    $("#pesan").textContent = "";
    try { LAMBANG = await (await fetch("/lambang/kabkota.json")).json(); } catch (e) { LAMBANG = null; }   // tanpa lambang halaman tetap jalan
    DasborA.pasang({nama: "Bencana Sosial Tanah Papua", sub: "Konflik sosial sejak 2 Desember 2026"});
    kerangka(); tren(); pasangTren();
    setel(D.hari.length - 1);
    /* peta menyusul: 5 berkas batas kab/kota provinsi terdampak + Papua Selatan */
    try {
      const kode = Object.entries(D.kode_prov), fitur = [];
      const geo = await Promise.all(kode.map(([, k]) => fetch(`/geo/kabupaten/${k}.json`).then(r => r.json())));
      geo.forEach((g, j) => { for (const f of g.features) fitur.push({kab: f.properties.kab, prov: kode[j][0],
        poli: f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates}); });
      bangunPeta(fitur); warnaiPeta();
    } catch (e) { $("#peta").outerHTML = `<p class="ps-nil">Peta gagal dimuat.</p>`; }
  }
  mulai();
})();
