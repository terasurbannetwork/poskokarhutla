/* Prototipe dashboard Pantau Kabar (/bnpb/pantau-kabar), paket data/kajian-bnpb/pantau-kabar (KEPUTUSAN K8, D13, D14).
   Kerangka dan komponen dipinjam dari dasbor /bnpb/data-bencana (public/bnpb/dibi_tren.css: .db-app, .db-sisi, .db-atas, .db-ringkas, .dt-kartu,
   .dt-kpi, .dt-hb-*, .dt-tabel; public/bnpb/data_bencana.css: .bd-rk-*) supaya satu sistem tampilan. Data dari window.PantauKabarContoh
   (pantau_kabar_contoh.js), TANPA panggilan API: keputusan piket hanya mengubah keadaan di peramban. Elemen dibuat lewat DOM dan gaya lewat CSSOM
   (tanpa atribut style di HTML, CSP). Tidak pernah menulis "aman"; sumber putus tampil sebagai status, tidak pernah 0. */
(() => {
  "use strict";
  const D = window.PantauKabarContoh, W = window.Wilayah;
  const wadah = document.getElementById("pkWadah");
  if (!D || !wadah) return;
  const NS = "http://www.w3.org/2000/svg";
  const h = (tag, att, ...anak) => { const e = document.createElement(tag);
    for (const [k, v] of Object.entries(att || {})) { if (v == null || v === false) continue;
      if (k === "class") e.className = v; else if (k === "teks") e.textContent = v; else if (k.startsWith("on")) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v === true ? "" : v); }
    for (const a of anak.flat()) if (a != null && a !== false) e.append(a); return e; };
  const F = n => n == null ? "belum ada" : Number(n).toLocaleString("id-ID", {maximumFractionDigits: 1});
  const P = x => x == null ? "belum terukur" : Math.round(x * 100) + "%";
  const RP = n => "Rp" + Number(n).toLocaleString("id-ID");

  /* ikon garis tambahan (gaya sama dengan Wilayah.IKON: 24x24, garis 1,8) */
  const IK = {
    peta: "M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2z|M9 4v14|M15 6v14",
    antre: "M4 6h16|M4 12h16|M4 18h10|M18 16l2 2 3-3",
    sumber: "M4 11a9 9 0 0 1 9 9|M4 4a16 16 0 0 1 16 16|M5 19h.01",
    tepat: "M12 21a9 9 0 1 1 0-18 9 9 0 0 1 0 18z|M12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8z|M12 12h.01",
    ringkas: "M4 5h16v14H4z|M8 9h8|M8 13h5",
    jam: "M12 21a9 9 0 1 1 0-18 9 9 0 0 1 0 18z|M12 7v5l3 2",
    berita: "M4 5h13v14H6a2 2 0 0 1-2-2V5z|M17 9h3v8a2 2 0 0 1-2 2|M8 9h5|M8 13h5",
    kamera: "M4 8h3l2-3h6l2 3h3v11H4z|M12 16a3 3 0 1 0 0-6 3 3 0 0 0 0 6z",
    video: "M4 6h11v12H4z|M15 10l5-3v10l-5-3",
    pesan: "M4 5h16v11H9l-5 4z",
    halaman: "M5 4h14v16H5z|M9 8h6|M9 12h6|M9 16h3",
    bola: "M12 21a9 9 0 1 1 0-18 9 9 0 0 1 0 18z|M3 12h18|M12 3c3 3 3 15 0 18|M12 3c-3 3-3 15 0 18",
    alam: "M3 18h18|M5 18l5-8 3 4 2-3 4 7",
    centang: "M5 12l4 4 10-10", silang: "M6 6l12 12|M18 6 6 18", salin: "M8 8h11v11H8z|M5 16V5h11",
    telepon: "M5 4h4l2 5-3 2a11 11 0 0 0 5 5l2-3 5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z",
    keluar: "M14 4h6v6|M20 4l-9 9|M18 14v6H4V6h6", lapis: "M12 3 3 8l9 5 9-5-9-5z|M3 13l9 5 9-5", dompet: "M4 7h15v12H4z|M4 7l11-3v3|M15 13h2",
    model: "M7 7h10v10H7z|M10 3v4|M14 3v4|M10 17v4|M14 17v4|M3 10h4|M3 14h4|M17 10h4|M17 14h4",
    perhatian: "M12 4 2 20h20L12 4z|M12 10v4|M12 17h.01", ulang: "M4 12a8 8 0 0 1 14-5l2 2|M20 4v5h-5|M20 12a8 8 0 0 1-14 5l-2-2|M4 20v-5h5"};
  const ikon = (n, kelas) => { const s = document.createElementNS(NS, "svg"); s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("aria-hidden", "true"); if (kelas) s.setAttribute("class", kelas);
    for (const d of (IK[n] || IK.ringkas).split("|")) { const p = document.createElementNS(NS, "path"); p.setAttribute("d", d); s.append(p); } return s; };
  const ikJenis = j => W?.ikon ? W.ikon(j) : ikon("alam");
  const namaJenis = j => W?.namaJenis ? W.namaJenis(j) : j;
  const KAT = {banjir: "--kat-banjir", longsor: "--kat-longsor", cuaca: "--kat-cuaca", karhutla: "--kat-karhutla", gempabumi: "--kat-gempa", gelombang_pasang: "--kat-gelombang"};

  /* status sinyal: nama, token warna, ikon, keterangan (KEPUTUSAN D7) */
  const ST = {
    baru: ["Kandidat kejadian baru", "--bad", "perhatian", "Lolos ambang perlu dicek segera dan belum ada di Buku Besar Kejadian"],
    pantau: ["Pantau", "--kat-lain", "jam", "Di bawah ambang; diperbarui tiap kabar baru masuk"],
    pendukung: ["Pendukung kejadian tercatat", "--info", "lapis", "Cocok dengan kejadian di Buku Besar Kejadian"],
    benar: ["Benar, menunggu konfirmasi", "--warn", "centang", "Piket menilai benar; menunggu konfirmasi BPBD"],
    terkonfirmasi: ["Terkonfirmasi", "--ok", "centang", "Dikonfirmasi BPBD atau sumber resmi"],
    salah: ["Salah", "--ink2", "silang", "Diputuskan salah oleh piket"],
    ganda: ["Ganda", "--ink2", "salin", "Sama dengan sinyal lain"]};
  const URUT_ST = ["baru", "benar", "pantau", "pendukung", "terkonfirmasi", "salah", "ganda"];
  const SUMBER_IK = {berita: "berita", gdelt: "bola", rss: "berita", gnews: "berita", instagram: "kamera", tiktok: "video", threads: "pesan", facebook: "halaman", x: "pesan"};
  const SUMBER_NAMA = {berita: "Berita", instagram: "Instagram", tiktok: "TikTok", threads: "Threads", facebook: "Facebook"};
  const SUMBER_ST = {hidup: ["Berhasil", "--ok"], gagal: ["Gagal ditarik", "--bad"], menunggu: ["Menunggu izin", "--warn"], ditunda: ["Ditunda", "--ink2"]};

  const pil = (teks, token, ik) => { const p = h("span", {class: "pk-pil"}, ik ? ikon(ik) : null, h("span", {teks})); p.style.setProperty("--pk-w", `var(${token})`); return p; };

  /* ---------- keadaan ---------- */
  const S = {tab: (location.hash.slice(1) || "peta"), jenis: "semua", status: new Set(URUT_ST), pilih: D.sinyal.find(s => s.status === "baru")?.id, sinyal: D.sinyal.map(s => ({...s}))};
  const TAB = [["peta", "Peta sinyal", "peta"], ["antrean", "Antrean periksa", "antre"], ["sumber", "Rapor sumber", "sumber"], ["ketepatan", "Ketepatan", "tepat"]];
  if (!TAB.some(t => t[0] === S.tab)) S.tab = "peta";
  const tampak = () => S.sinyal.filter(s => (S.jenis === "semua" || s.jenis === S.jenis) && S.status.has(s.status));
  const jml = st => S.sinyal.filter(s => s.status === st).length;

  /* ---------- kerangka (sama dengan /bnpb/data-bencana) ---------- */
  const tombolTab = TAB.map(([k, t, ik]) => h("button", {type: "button", role: "tab", class: "dbt-nav", id: "pkTab-" + k, "aria-controls": "pkPanel-" + k, "aria-selected": String(k === S.tab), tabindex: k === S.tab ? "0" : "-1",
    onclick: () => pilihTab(k)}, ikon(ik), h("span", {teks: t}), k === "antrean" ? h("b", {class: "pk-tab-n", id: "pkNAntre"}) : null));
  const sisi = h("div", {class: "db-sisi"},
    h("div", {class: "db-grup"}, h("p", {class: "db-grup-j", teks: "Tampilan"}), h("div", {class: "db-tabs", role: "tablist", "aria-label": "Tampilan Pantau Kabar"}, tombolTab)),
    /* status sumber ringkas di sidebar (layar lebar); rincian di tab Rapor sumber */
    h("div", {class: "db-grup pk-sb-grup"}, h("p", {class: "db-grup-j", teks: "Sumber kabar"}),
      h("ul", {class: "pk-sb-daftar"}, D.sumber.map(sb => { const [stn, tk] = SUMBER_ST[sb.status];
        const li = h("li", {class: "pk-sb-baris", title: sb.galat || `${sb.nama}: ${stn}`}, h("i", {"aria-hidden": "true"}), ikon(SUMBER_IK[sb.k]), h("span", {teks: sb.nama}), h("small", {teks: sb.status === "hidup" ? sb.terakhir : {gagal: "Gagal", menunggu: "Izin", ditunda: "Ditunda"}[sb.status]}));
        li.style.setProperty("--pk-w", `var(${tk})`); return li; }))),
    h("p", {class: "db-segar", title: "Putaran penarik terakhir di Mac mini (contoh)"}, h("i", {"aria-hidden": "true"}), h("span", {class: "db-segar-l", teks: "Putaran terakhir"}), h("b", {teks: `${D.jamPutaran} WIB, 5 dari 8 sumber`})));

  const pJenis = h("select", {"aria-label": "Jenis bencana", onchange: e => { S.jenis = e.target.value; segar(); }},
    h("option", {value: "semua", teks: "Semua jenis bencana"}), ...[...new Set(D.sinyal.map(s => s.jenis))].map(j => h("option", {value: j, teks: namaJenis(j)})));
  const periode = h("div", {class: "db-periode", role: "group", "aria-label": "Periode"}, ...[["0", "Hari ini"], ["3", "3 hari"], ["7", "7 hari"]].map(([n, t], i) =>
    h("button", {type: "button", "data-n": n, "aria-pressed": String(i === 0), onclick: e => { periode.querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", String(b === e.currentTarget))); kabar("Pratinjau: periode lain belum berisi data contoh"); }}, t)));
  const atas = h("div", {class: "db-atas"},
    h("div", {class: "db-saring"},
      h("div", {class: "db-kotak"}, ikon("alam"), pJenis),
      h("div", {class: "db-kotak"}, ikon("peta"), h("select", {"aria-label": "Wilayah", disabled: true}, h("option", {teks: "Seluruh Indonesia"}))),
      periode),
    h("div", {class: "db-aksi"}, h("span", {class: "pk-contoh", title: "Semua angka, kabupaten, dan kabar di halaman ini rekaan untuk pratinjau"}, ikon("perhatian"), h("span", {teks: "Pratinjau, data contoh"}))));

  const panel = Object.fromEntries(TAB.map(([k]) => [k, h("div", {class: "dt-panel pk-panel", id: "pkPanel-" + k, role: "tabpanel", "aria-labelledby": "pkTab-" + k, hidden: k !== S.tab})]));
  const ringkas = h("aside", {class: "db-ringkas", "aria-label": "Ringkasan"});
  wadah.replaceChildren(sisi, h("div", {class: "db-utama"}, atas, h("div", {class: "db-isi"}, h("div", {class: "db-panel"}, ...Object.values(panel)), ringkas)));
  wadah.dataset.tab = "pk-" + S.tab;

  /* ---------- kartu (pola .dt-kartu: kepala berikon, nama seksi; AGENTS 3.5) ---------- */
  const kartu = (ik, judul, isi, kanan, kelas) => h("section", {class: "dt-kartu" + (kelas ? " " + kelas : "")},
    h("div", {class: "dt-k-kepala"}, h("h3", null, ikon(ik), h("span", {teks: judul})), kanan || null), ...[isi].flat());

  /* ---------- Ringkasan kanan ---------- */
  function gambarRingkas() {
    const t = tampak(), baru = t.filter(s => s.status === "baru").length;
    const kepala = h("div", {class: "db-rk-kepala"}, h("span", {class: "db-rk-kecil", teks: "Sinyal hari ini"}),
      h("p", {class: "db-rk-besar"}, h("b", {teks: F(t.length)}), h("span", {teks: "sinyal"})),
      h("p", {class: "db-rk-rata"}, h("b", {teks: F(baru)}), " kandidat kejadian baru menunggu diperiksa"),
      h("p", {class: "db-rk-wil"}, h("span", {class: "dt-wil", teks: `${S.jenis === "semua" ? "Semua jenis" : namaJenis(S.jenis)}, Indonesia, 26 November 2026 sampai ${D.jamPutaran} WIB`})),
      h("span", {class: "db-sementara", title: "Prototipe: angka rekaan"}, ikon("perhatian"), h("span", {teks: "Data contoh"})));
    const baris = URUT_ST.map(st => { const [nm, tk, ik, ket] = ST[st], n = S.sinyal.filter(s => s.status === st && (S.jenis === "semua" || s.jenis === S.jenis)).length;
      const b = h("button", {type: "button", class: "bd-rk-baris", "aria-pressed": String(S.status.has(st)), title: ket, disabled: n === 0 && !S.status.has(st),
        onclick: () => { S.status.has(st) ? S.status.delete(st) : S.status.add(st); segar(); }},
        h("span", {class: "bd-rk-ik"}, ikon(ik)), h("span", {teks: nm}), h("b", {teks: F(n)}));
      b.style.setProperty("--jn", `var(${tk})`); return b; });
    const jenis = [...new Set(S.sinyal.map(s => s.jenis))].map(j => { const n = S.sinyal.filter(s => s.jenis === j && S.status.has(s.status)).length;
      const b = h("button", {type: "button", class: "bd-rk-baris", "aria-pressed": String(S.jenis === "semua" || S.jenis === j), onclick: () => { S.jenis = S.jenis === j ? "semua" : j; pJenis.value = S.jenis; segar(); }},
        h("span", {class: "bd-rk-ik"}, ikJenis(j)), h("span", {teks: namaJenis(j)}), h("b", {teks: F(n)}));
      b.style.setProperty("--jn", `var(${KAT[j] || "--kat-lain"})`); return b; });
    const kabar24 = D.sumber.reduce((a, s) => a + (s.kabar || 0), 0), lolos = D.sumber.reduce((a, s) => a + (s.lolos || 0), 0);
    const angka = (ik, t, v) => h("div", {class: "db-rk-b"}, h("span", {class: "db-rk-ik"}, ikon(ik)), h("span", {teks: t}), h("b", {teks: v}));
    ringkas.replaceChildren(h("h2", {class: "db-rk-j"}, ikon("ringkas"), h("span", {teks: "Ringkasan"})),
      h("div", {class: "db-rk-isi"}, kepala,
        h("div", {class: "bd-rk-jenis bd-saring pk-rk-daftar"}, h("div", {class: "bd-rk-grup"}, h("span", {teks: "Status sinyal"}),
          h("button", {type: "button", class: "bd-rk-grup-b", onclick: () => { S.status = new Set(URUT_ST); segar(); }}, "Pilih semua")), ...baris),
        h("div", {class: "bd-rk-jenis bd-saring pk-rk-daftar"}, h("div", {class: "bd-rk-grup"}, h("span", {teks: "Jenis bencana"})), ...jenis),
        h("p", {class: "db-rk-label", teks: "Kabar 24 jam"}),
        angka("sumber", "Kabar ditarik", F(kabar24)), angka("lapis", "Lolos saringan", F(lolos)), angka("tepat", "Jadi sinyal", F(D.sumber.reduce((a, s) => a + (s.sinyal || 0), 0))),
        angka("jam", "Jeda kabar ke piket", D.jeda.kabarKePiket + " menit")));
  }

  /* ---------- Peta sinyal (MapLibre, gaya dasar sama dengan /bnpb/data-bencana) ---------- */
  let peta = null, penanda = [];
  const petaWadah = h("div", {class: "pk-peta", "aria-label": "Peta sinyal per kabupaten"});
  const legendaIsi = h("div", {class: "pk-leg-isi"});
  const legendaKep = h("div", {class: "pk-leg-kep", teks: "Status"});
  const legenda = h("div", {class: "pk-leg", role: "group", "aria-label": "Legenda status"}, legendaKep, legendaIsi);
  const kotakPeta = h("div", {class: "pk-peta-kotak"}, petaWadah, legenda);
  panel.peta.append(kotakPeta);
  /* legenda di atas peta bisa digeser lewat kepalanya (aturan pemilik: panel di atas peta wajib bisa ditarik; pola geserPanel /bnpb/data-bencana),
     hanya layar lebar; tetap di dalam kotak peta, klik ganda kepala mengembalikan ke tempat asal */
  function geserPanel(k, pegang, bingkai) {
    if (pegang.dataset.geser) return; pegang.dataset.geser = "1";
    const LEBAR = matchMedia("(min-width: 1101px)"); let mulai = null;
    pegang.classList.add("bd-pegang"); pegang.title = "Geser legenda; klik ganda untuk mengembalikan";
    pegang.addEventListener("pointerdown", e => { if (!LEBAR.matches || e.button) return; const r = k.getBoundingClientRect(), b = bingkai.getBoundingClientRect();
      mulai = {x: e.clientX, y: e.clientY, l: r.left - b.left, t: r.top - b.top, w: r.width, bw: b.width, bh: b.height, gerak: false}; pegang.setPointerCapture(e.pointerId); });
    pegang.addEventListener("pointermove", e => { if (!mulai) return; if (!mulai.gerak && Math.hypot(e.clientX - mulai.x, e.clientY - mulai.y) < 4) return; mulai.gerak = true;
      const l = Math.max(0, Math.min(mulai.l + e.clientX - mulai.x, mulai.bw - mulai.w)), t = Math.max(0, Math.min(mulai.t + e.clientY - mulai.y, mulai.bh - 40));
      Object.assign(k.style, {insetInlineStart: l + "px", insetBlockStart: t + "px", insetBlockEnd: "auto"}); });
    const lepas = () => { mulai = null; }; pegang.addEventListener("pointerup", lepas); pegang.addEventListener("pointercancel", lepas);
    pegang.addEventListener("dblclick", e => { e.preventDefault(); k.style.insetInlineStart = k.style.insetBlockStart = k.style.insetBlockEnd = ""; });
  }
  geserPanel(legenda, legendaKep, kotakPeta);
  function isiPopup(s) {
    const [nm, tk] = ST[s.status];
    return h("div", {class: "pk-pop"}, h("div", {class: "pk-pop-kep"}, h("span", {class: "pk-pop-ik"}, ikJenis(s.jenis)), h("div", null, h("b", {teks: `${namaJenis(s.jenis)}, ${s.kab}`}), h("small", {teks: s.prov}))),
      pil(nm, tk, ST[s.status][2]),
      h("p", {class: "pk-pop-ang", teks: `${s.n_sumber} sumber berdiri sendiri, ${s.n_kabar} kabar, sejak ${s.awal} WIB`}),
      h("button", {type: "button", class: "dt-btn-teks pk-pop-b", onclick: () => { S.pilih = s.id; pilihTab("antrean"); }}, h("span", {teks: "Buka rincian"}), ikon("keluar")));
  }
  function gambarPenanda() {
    if (!peta) return;
    penanda.forEach(m => m.remove()); penanda = [];
    for (const s of tampak()) {
      const el = h("button", {type: "button", class: "pk-titik", "data-st": s.status, "aria-label": `${namaJenis(s.jenis)}, ${s.kab}: ${ST[s.status][0]}`}, ikJenis(s.jenis));
      el.style.setProperty("--pk-w", `var(${ST[s.status][1]})`); el.style.setProperty("--pk-u", (26 + Math.min(s.n_sumber, 6) * 3) + "px");
      const pop = new maplibregl.Popup({offset: 18, closeButton: false, maxWidth: "280px"}).setDOMContent(isiPopup(s));
      penanda.push(new maplibregl.Marker({element: el}).setLngLat([s.lon, s.lat]).setPopup(pop).addTo(peta));
    }
    legendaIsi.replaceChildren(...URUT_ST.filter(st => jml(st)).map(st => { const b = h("button", {type: "button", class: "pk-leg-b", "aria-pressed": String(S.status.has(st)), title: ST[st][3],
      onclick: () => { S.status.has(st) ? S.status.delete(st) : S.status.add(st); segar(); }}, h("i"), h("span", {teks: ST[st][0]}), h("b", {teks: F(jml(st))}));
      b.style.setProperty("--pk-w", `var(${ST[st][1]})`); return b; }));
  }
  function buatPeta() {
    if (peta || !window.maplibregl) { if (!window.maplibregl) petaWadah.replaceChildren(h("p", {class: "dt-galat", teks: "Peta gagal dimuat. Sinyal tetap ada di Antrean periksa."})); return; }
    peta = new maplibregl.Map({container: petaWadah, style: "https://tiles.openfreemap.org/styles/positron", bounds: [[94.5, -11.2], [141.2, 6.5]], fitBoundsOptions: {padding: 30}, attributionControl: {compact: true}});
    peta.addControl(new maplibregl.NavigationControl({showCompass: false}), "top-right");
    /* bingkai Indonesia mengikuti ukuran kotak peta sampai pengguna menggeser atau memperbesar sendiri */
    const BINGKAI = [[95, -10.5], [141, 5.8]]; let disentuh = false;
    const pas = () => { peta.resize(); if (!disentuh) peta.fitBounds(BINGKAI, {padding: {top: 24, bottom: 24, left: 24, right: 24}, duration: 0}); };
    ["dragstart", "zoomstart"].forEach(ev => peta.on(ev, e => { if (e.originalEvent) disentuh = true; }));
    new ResizeObserver(pas).observe(petaWadah);
    peta.on("load", () => { pas(); gambarPenanda(); });
  }

  /* ---------- Antrean periksa + Rincian sinyal ---------- */
  const daftarAntre = h("div", {class: "pk-antre", role: "listbox", "aria-label": "Antrean sinyal"});
  const rincian = h("div", {class: "pk-rinci"});
  panel.antrean.append(h("div", {class: "pk-antre-tata"},
    kartu("antre", "Antrean periksa", daftarAntre, h("span", {class: "dt-pil dt-pil-netral", id: "pkAntreKet"})),
    kartu("ringkas", "Rincian sinyal", rincian, null, "pk-rinci-kartu")));
  function gambarAntre() {
    const urut = tampak().sort((a, b) => URUT_ST.indexOf(a.status) - URUT_ST.indexOf(b.status) || b.awal.localeCompare(a.awal));
    document.getElementById("pkAntreKet").textContent = `${urut.length} sinyal`;
    if (!urut.length) { daftarAntre.replaceChildren(h("p", {class: "pk-kosong", teks: "Tidak ada sinyal dengan saringan ini."})); rincian.replaceChildren(); return; }
    if (!urut.some(s => s.id === S.pilih)) S.pilih = urut[0].id;
    daftarAntre.replaceChildren(...urut.map(s => { const [nm, tk, ik] = ST[s.status];
      const b = h("button", {type: "button", role: "option", class: "pk-antre-b", "aria-selected": String(s.id === S.pilih), "data-st": s.status, onclick: () => { S.pilih = s.id; gambarAntre(); }},
        h("span", {class: "pk-antre-ik"}, ikJenis(s.jenis)),
        h("span", {class: "pk-antre-isi"}, h("span", {class: "pk-antre-atas"}, pil(nm, tk, ik), h("time", {teks: s.awal})),
          h("b", {teks: `${namaJenis(s.jenis)}, ${s.kab}`}), h("small", {teks: `${s.n_sumber} sumber, ${s.langsung} laporan langsung${s.berita ? `, ${s.berita} berita` : ""}${s.alam.length ? ", ada data alam" : ""}`})));
      b.style.setProperty("--pk-w", `var(${tk})`); b.style.setProperty("--jn", `var(${KAT[s.jenis] || "--kat-lain"})`); return b; }));
    gambarRinci(S.sinyal.find(s => s.id === S.pilih));
  }
  function gambarRinci(s) {
    if (!s) return rincian.replaceChildren();
    const [nm, tk, ik] = ST[s.status];
    const blok = (ikk, judul, ...isi) => h("div", {class: "pk-blok"}, h("p", {class: "pk-blok-j"}, ikon(ikk), h("span", {teks: judul})), ...isi);
    const kabarAsli = s.kabar.map(([sb, media, jam, teks, langsung]) => h("li", {class: "pk-kabar"},
      h("span", {class: "pk-kabar-ik", title: SUMBER_NAMA[sb] || sb}, ikon(SUMBER_IK[sb])),
      h("div", null, h("p", {class: "pk-kabar-atas"}, h("b", {teks: SUMBER_NAMA[sb] || sb}), h("span", {teks: media}), h("time", {teks: jam + " WIB"}), langsung ? h("span", {class: "pk-mini", teks: "dari lokasi"}) : null),
        h("p", {class: "pk-kabar-t", teks: teks})),
      h("a", {class: "pk-kabar-a", href: "#", title: "Tautan ke kabar asli (contoh)", "aria-label": "Buka kabar asli", onclick: e => { e.preventDefault(); kabar("Pratinjau: tautan kabar asli tidak tersedia pada data contoh"); }}, ikon("keluar"))));
    const putus = (k, t) => h("button", {type: "button", class: "pk-putus", "data-k": k, onclick: () => putuskan(s, k)}, ikon({benar: "centang", salah: "silang", ganda: "salin", bpbd: "telepon"}[k]), h("span", {teks: t}));
    const bisa = ["baru", "pantau", "benar"].includes(s.status);
    rincian.replaceChildren(
      h("div", {class: "pk-rinci-kep"}, h("span", {class: "pk-rinci-ik"}, ikJenis(s.jenis)),
        h("div", null, h("h4", {teks: `${namaJenis(s.jenis)}, ${s.kab}`}), h("p", {teks: `${s.prov}, kabar pertama ${s.awal} WIB, terakhir ${s.akhir} WIB`})), pil(nm, tk, ik)),
      h("div", {class: "pk-angka"}, ...[["Sumber berdiri sendiri", s.n_sumber], ["Kabar", s.n_kabar], ["Laporan langsung", s.langsung], ["Media berita", s.berita]].map(([t, v]) =>
        h("div", {class: "pk-angka-k"}, h("b", {teks: F(v)}), h("span", {teks: t})))),
      blok("ringkas", "Ringkasan otomatis", h("p", {class: "pk-ringkas", teks: s.ringkas})),
      blok("berita", `Kabar asli (${s.kabar.length} dari ${s.n_kabar})`, h("ul", {class: "pk-kabar-daftar"}, kabarAsli)),
      blok("alam", "Data alam di sekitar lokasi", s.alam.length ? h("ul", {class: "pk-alam"}, s.alam.map(a => h("li", {teks: a}))) : h("p", {class: "pk-kosong", teks: "Belum ada data alam yang cocok."})),
      blok("lapis", "Buku Besar Kejadian dan notifikasi", h("ul", {class: "pk-alam"}, h("li", {teks: s.kejadian ? `Cocok dengan ${s.kejadian}` : "Belum ada di Buku Besar Kejadian"}), h("li", {teks: s.notif}))),
      h("div", {class: "pk-putus-baris"}, bisa ? [putus("benar", "Benar"), putus("salah", "Salah"), putus("ganda", "Ganda"), putus("bpbd", "Hubungi BPBD")]
        : h("p", {class: "pk-kosong", teks: `Sudah diputuskan: ${nm.toLowerCase()}.`})));
  }
  function putuskan(s, k) {
    if (k === "bpbd") return kabar(`Pratinjau: kontak BPBD ${s.kab} belum disambungkan`);
    s.status = k === "benar" ? "benar" : k;
    s.ringkas = `Diputuskan ${k} oleh piket pada pratinjau ini. Keputusan nyata disimpan di D1 dan dipakai menguji ambang sinyal.`;
    kabar("Pratinjau: keputusan dicatat di peramban saja, tidak disimpan");
    segar();
  }

  /* ---------- Rapor sumber ---------- */
  function gambarSumber() {
    const hidup = D.sumber.filter(s => s.status === "hidup").length, kab = D.sumber.reduce((a, s) => a + (s.kabar || 0), 0), lolos = D.sumber.reduce((a, s) => a + (s.lolos || 0), 0);
    const kpi = (ik, t, v, ket) => h("div", {class: "dt-kpi-k"}, h("span", {class: "dt-kpi-l"}, ikon(ik), t), h("b", {teks: v}), h("small", {teks: ket}));
    const baris = D.sumber.map(s => { const [stn, tk] = SUMBER_ST[s.status];
      return h("tr", null, h("th", {scope: "row"}, h("span", {class: "pk-sb-nama"}, ikon(SUMBER_IK[s.k]), h("span", {teks: s.nama}))),
        h("td", {class: "pk-kiri", teks: s.jalur}), h("td", null, pil(stn, tk)), h("td", {"data-value": "", teks: s.terakhir ? s.terakhir + " WIB" : "belum ada"}),
        h("td", {"data-value": "", teks: F(s.kabar)}), h("td", {"data-value": "", teks: F(s.lolos)}), h("td", {"data-value": "", teks: F(s.sinyal)}),
        h("td", {class: "pk-kiri pk-galat", teks: s.galat || ""})); });
    const tabel = h("div", {class: "pk-gulir"}, h("table", {class: "dt-tabel pk-tabel"},
      h("thead", null, h("tr", null, ...[["Sumber", ""], ["Jalur", ""], ["Status", ""], ["Terakhir ditarik", ""], ["Kabar 24 jam", "Semua kabar mentah yang ditarik"], ["Lolos saringan", "Dibaca model bahasa"], ["Jadi sinyal", "Kabar yang menjadi bagian sinyal"], ["Catatan", ""]].map(([t, ti]) =>
        h("th", {scope: "col", title: ti || null}, h("span", {class: "pk-th", teks: t}))))), h("tbody", null, baris)));
    const lapis = D.model.lapis.map(([t, m, st, ket], i) => h("li", {class: "pk-lapis", "data-st": st},
      h("span", {class: "pk-lapis-no", teks: String(i + 1)}), h("div", null, h("b", {teks: t}), h("small", {teks: `${m}, ${ket}`})), pil(st === "aktif" ? "Aktif" : "Siaga", st === "aktif" ? "--ok" : "--ink2")));
    const sd = D.model.saldo, persen = sd.pakai / sd.isi;
    const jalur = h("span", {class: "pk-saldo-isi"}); jalur.style.setProperty("--pk-p", (persen * 100).toFixed(1) + "%");
    panel.sumber.replaceChildren(h("div", {class: "dt-isi"},
      h("div", {class: "dt-kpi pk-kpi4"}, kpi("sumber", "Sumber berhasil", `${hidup} dari ${D.sumber.length}`, "Facebook menunggu izin, X ditunda"), kpi("berita", "Kabar 24 jam", F(kab), "Kabar mentah dari semua sumber"),
        kpi("lapis", "Lolos saringan", F(lolos), Math.round(lolos / kab * 100) + "% dibaca model bahasa"), kpi("dompet", "Saldo model bulan ini", RP(sd.isi - sd.pakai), `terpakai ${RP(sd.pakai)} dari ${RP(sd.isi)}`)),
      kartu("sumber", "Status per sumber", tabel),
      h("div", {class: "dt-dua"},
        kartu("model", "Lapis penggolongan", h("ol", {class: "pk-lapis-daftar"}, lapis)),
        kartu("dompet", "Saldo OpenRouter", [h("div", {class: "pk-saldo"}, jalur), h("p", {class: "pk-saldo-ket", teks: `${RP(sd.pakai)} terpakai dari saldo prabayar ${RP(sd.isi)}, cukup untuk sekitar ${sd.sisaHari} hari lagi pada volume sekarang. Bila habis, penggolongan pindah ke model lokal di Mac mini.`})]))));
  }

  /* ---------- Ketepatan ---------- */
  function gambarTepat() {
    const hb = (rows, ket) => h("ul", {class: "dt-hb-daftar pk-hb"}, rows.map(([nama, ik, nilai, n, token], i) => { const bar = h("i"); bar.style.setProperty("background", `var(${token || "--brand2"})`);
      const jalurE = h("span", {class: "dt-hb-bar"}, bar); jalurE.style.setProperty("inline-size", nilai == null ? "0%" : (nilai * 100).toFixed(0) + "%");
      return h("li", null, h("div", {class: "dt-hb-baris", title: nilai == null ? `${nama}: ${ket.kosong}` : `${nama}: ${P(nilai)} ${ket.arti}`},
        h("span", {class: "dt-hb-no", teks: String(i + 1)}), h("span", {class: "dt-hb-nama"}, ik, h("span", {title: nama, teks: nama})), h("span", {class: "dt-hb-jalur"}, jalurE),
        h("b", {teks: P(nilai)}), h("small", {teks: n}))); }));
    const perSumber = D.sumber.map(s => [s.nama, ikon(SUMBER_IK[s.k]), s.benar, s.sinyal == null ? "" : String(s.sinyal), "--ok"]).sort((a, b) => (b[2] ?? -1) - (a[2] ?? -1));
    const perModel = D.model.uji.map(([m, n, b]) => [m, ikon("model"), n, Math.round(b / 1000) + " rb", "--brand2"]);
    const kpi = (ik, t, v, ket) => h("div", {class: "dt-kpi-k"}, h("span", {class: "dt-kpi-l"}, ikon(ik), t), h("b", {teks: v}), h("small", {teks: ket}));
    panel.ketepatan.replaceChildren(h("div", {class: "dt-isi"},
      h("div", {class: "dt-kpi pk-kpi4"}, kpi("tepat", "Sinyal benar, 7 hari", "64%", "dari keputusan piket"), kpi("jam", "Kabar pertama ke piket", D.jeda.kabarKePiket + " menit", "rata-rata 7 hari"),
        kpi("centang", "Piket memutuskan", D.jeda.piketKeKeputusan + " menit", "sejak sinyal tampil"), kpi("lapis", "Lebih awal dari logbook", "1 jam 40 menit", "median uji balik berita arsip")),
      h("div", {class: "dt-dua"},
        kartu("sumber", "Sinyal benar per sumber", hb(perSumber, {arti: "sinyal yang memuat sumber ini diputuskan benar", kosong: "belum terukur"}), h("span", {class: "dt-pil", teks: "Hipotesis, contoh"})),
        kartu("model", "Uji balik model bahasa", hb(perModel, {arti: "kejadian logbook yang muncul sebagai sinyal", kosong: "belum diuji"}), h("span", {class: "dt-pil", teks: "Contoh, belum diuji"})))));
  }

  /* ---------- pindah tab, segarkan, kabar ---------- */
  function pilihTab(k) {
    S.tab = k; wadah.dataset.tab = "pk-" + k;
    tombolTab.forEach(b => { const on = b.id === "pkTab-" + k; b.setAttribute("aria-selected", String(on)); b.setAttribute("tabindex", on ? "0" : "-1"); });
    for (const [n, p] of Object.entries(panel)) p.hidden = n !== k;
    if (location.hash.slice(1) !== k) history.replaceState(null, "", "#" + k);
    if (k === "peta") { buatPeta(); requestAnimationFrame(() => peta?.resize()); }
    if (k === "antrean") gambarAntre();
  }
  document.querySelector(".db-tabs").addEventListener("keydown", e => { const i = tombolTab.indexOf(document.activeElement), ke = {ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tombolTab.length - 1}[e.key];
    if (i < 0 || ke == null) return; e.preventDefault(); const b = tombolTab[(ke + tombolTab.length) % tombolTab.length]; b.focus(); b.click(); });
  function segar() {
    gambarRingkas(); gambarPenanda();
    document.getElementById("pkNAntre").textContent = F(jml("baru"));
    if (S.tab === "antrean") gambarAntre();
  }
  let tunda = null;
  const toast = h("div", {class: "pk-toast", role: "status", "aria-live": "polite", hidden: true}); document.body.append(toast);
  function kabar(t) { toast.textContent = t; toast.hidden = false; clearTimeout(tunda); tunda = setTimeout(() => { toast.hidden = true; }, 2600); }

  gambarSumber(); gambarTepat(); segar(); pilihTab(S.tab);
})();
