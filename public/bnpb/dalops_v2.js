/* Pantau Dalops v2 (/bnpb/dalops-v2; data/kajian-bnpb/dalops-v2/). Satu layar berpeta untuk semua jenis bencana: bilah kontrol tetap di atas,
   satu peta penuh, panel mengambang yang bisa ditarik (public/inti/tarik_lebar.js) berisi enam ubin dan tiga tab (Berlangsung, Perlu ditanya, Prakiraan),
   lalu rincian kab di panel yang sama. Hitungan lama dipanggil dari mesinnya (DalopsHitung, DalopsKarhutla, DalopsPrakiraan), gabungan baru di
   dalops_v2_hitung.js (murni, diuji tests/bnpb/dalops_v2.test.mjs). Baca saja: tanpa rute API baru dan tanpa tulisan. Dalops lama tidak disentuh.
   CSP: teks data lewat textContent (h(..., {teks})), tanpa gaya atau skrip sebaris, warna dari token tema.css (peta lewat kanvas). */
(() => {
  "use strict";
  const W = window.Wilayah, H = window.DalopsHitung, KH = window.DalopsKarhutla, V = window.DalopsV2Hitung;
  const {h, ikon, F, PROV} = W;
  const app = document.getElementById("app");
  const DASAR = "/api/dalops";
  const st = V.bacaAlamat(location.hash);
  let waspada = false;   // KEPUTUSAN Q6: bawaan Siaga ke atas, Waspada lewat tombol
  const D = {jenis: {}, kab: null, ga: null, pra: undefined, kantor: []};   // pra: undefined = sedang dimuat, null = gagal
  let hasil = null, rinci = null, gulirTab = 0;
  const tglP = s => H.tglPendek(s), tglL = s => H.tglPanjang(s);
  const kosongTeks = "belum dilaporkan";

  /* ---------- pembantu tampilan ---------- */
  const chip = (teks, nada, tip) => h("span", {class: "dv-chip dv-n-" + (nada || "netral"), title: tip || null}, h("span", {teks}));
  const chipJenis = jn => { const j = V.J[jn]; return h("span", {class: "dv-jn dv-k-" + jn}, ikon(j.ik), h("span", {teks: j.nama})); };
  const angka = (v, sat = "") => v == null || v === "" ? h("span", {class: "dv-redup", title: kosongTeks, teks: "–"}) : h("span", {teks: F(v) + (sat ? " " + sat : "")});
  const tombolWA = (teks, label, kelas = "") => h("a", {class: "dv-wa " + kelas, href: "https://wa.me/?text=" + encodeURIComponent(teks), target: "_blank", rel: "noopener noreferrer",
    "aria-label": label, title: label}, ikonWA());
  function ikonWA() {   // logo WhatsApp polos (gelembung bicara + gagang telepon), bukan ikon kirim
    const NS = "http://www.w3.org/2000/svg", s = document.createElementNS(NS, "svg"); s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("aria-hidden", "true");
    for (const d of ["M3.5 20.5l1.3-4.2A8.5 8.5 0 1 1 8 19.3z", "M9 8.6c.2-.5.7-.6 1-.3l.9 1.6c.1.3 0 .6-.2.8l-.5.5c.5 1.1 1.4 2 2.5 2.5l.5-.5c.2-.2.5-.3.8-.2l1.6.9c.3.2.3.7-.1 1-.9.9-2.2.9-3.3.3a8.6 8.6 0 0 1-3.6-3.6c-.6-1.1-.5-2.4.4-3.3z"]) {
      const p = document.createElementNS(NS, "path"); p.setAttribute("d", d); s.append(p); }
    return s;
  }
  /* kartu standar .ex-std (AGENTS 3.5): pil kategori, kepala = nama seksi, isi; tanpa kaki sumber */
  const kartu = ({ey, ik, judul, isi}) => h("section", {class: "ex ex-std dv-kartu"},
    h("header", {class: "ex-hd"}, h("span", {class: "ex-ey"}, ik ? ikon(ik) : null, ey), h("div", {class: "ex-jd"}, h("h3", {teks: judul}))),
    h("div", {class: "ex-bd"}, ...isi));
  const pesanKosong = (ik, teks) => h("p", {class: "dv-kosong"}, ikon(ik), h("span", {teks}));
  const th = (t, tip) => h("th", {scope: "col", teks: t, title: tip || null});

  function kartuMasuk(s) {
    app.replaceChildren(h("div", {class: "bn-blok dv-masuk"}, h("h2", {teks: "Masuk staf"}),
      h("p", {teks: s === 403 ? "Akunmu belum berhak membuka Pantau Dalops. Hanya peran Pusdalops, Koordinator Pusdalops, dan Pimpinan yang boleh. Minta Super Admin menambah perannya."
        : "Pantau Dalops hanya untuk staf Pusdalops BNPB. Masuk dulu dengan akun staf, lalu buka halaman ini lagi."}),
      h("a", {class: "bn-tombol", href: "/masuk?ke=" + encodeURIComponent(location.pathname + location.search), teks: "Masuk staf"})));
  }

  /* ---------- kerangka: bilah kontrol, peta, panel ---------- */
  const el = {};
  function kerangka() {
    const pPer = h("div", {class: "dv-seg", role: "group", "aria-label": "Periode"},
      ...[[1, "Hari ini"], [3, "3 hari"], [7, "Sepekan"], [30, "30 hari"], [0, "Rentang"]].map(([n, t]) =>
        h("button", {type: "button", class: "dv-seg-b", "data-per": String(n), "aria-pressed": String(st.per === n)}, ikon(n ? "kalender" : "daftar"), h("span", {teks: t}))));
    el.tMulai = h("input", {type: "date", class: "dv-tgl", "aria-label": "Tanggal mulai"}); el.tSampai = h("input", {type: "date", class: "dv-tgl", "aria-label": "Tanggal sampai"});
    el.rentang = h("div", {class: "dv-rentang", hidden: st.per !== 0}, el.tMulai, h("span", {teks: "sampai"}), el.tSampai);
    el.jenis = h("div", {class: "dv-jenis", role: "group", "aria-label": "Jenis bencana"},
      ...V.JENIS.map(j => h("button", {type: "button", class: "dv-jn-b dv-k-" + j.k, "data-jn": j.k, "aria-pressed": String(st.jenis.includes(j.k)), "aria-label": j.nama}, ikon(j.ik), h("span", {teks: j.pendek || j.nama}), h("b", {class: "dv-jn-n"}))));
    el.prov = h("select", {class: "dv-pilih", "aria-label": "Provinsi"}, h("option", {value: "", teks: "Semua provinsi"}),
      ...Object.entries(PROV).sort((a, b) => a[1].localeCompare(b[1], "id")).map(([k, n]) => h("option", {value: k, teks: n})));
    el.prov.value = st.prov;
    el.cari = h("input", {type: "search", class: "dv-cari", placeholder: "Cari kab/kota", "aria-label": "Cari kab/kota", maxlength: "40", value: st.cari});
    el.unduh = h("button", {type: "button", class: "dv-alat-b", title: "Unduh daftar yang tampil sebagai Excel"}, ikon("unduh"), h("span", {teks: "Unduh Excel"}));
    const bilah = h("div", {class: "dv-bilah"},
      h("div", {class: "dv-bilah-a"}, pPer, el.rentang),
      h("div", {class: "dv-bilah-b"}, h("label", {class: "dv-wadah-pilih"}, ikon("wilayah"), el.prov), h("label", {class: "dv-wadah-cari"}, ikon("cari"), el.cari),
        h("a", {class: "dv-alat-b", href: "/bnpb/dalops#ringkasan", title: "Data Bencana Indonesia (DIBI) ada di Dalops lama"}, ikon("grafik"), h("span", {teks: "Data Bencana"})), el.unduh),
      el.jenis);
    el.ubin = h("div", {class: "dv-ubin"});
    el.tab = h("div", {class: "dv-tab", role: "tablist", "aria-label": "Isi panel"},
      ...[["berlangsung", "Berlangsung", "peringatan"], ["tanya", "Perlu ditanya", "tunggu"], ["prakiraan", "Prakiraan", "kalender"]].map(([k, t, ik]) =>
        h("button", {type: "button", role: "tab", id: "dv-tab-" + k, class: "dv-tab-b", "data-tab": k, "aria-selected": String(st.tab === k), "aria-controls": "dv-isi"},
          ikon(ik), h("span", {teks: t}), h("b", {class: "dv-tab-n"}))));
    el.isi = h("div", {class: "dv-isi", id: "dv-isi", role: "tabpanel"}, pesanKosong("tunggu", "Memuat data semua jenis bencana…"));
    el.utama = h("div", {class: "dv-utama"}, el.ubin, el.tab, el.isi);
    el.rinci = h("div", {class: "dv-rinci", hidden: true});
    el.panel = h("aside", {class: "dv-panel", "aria-label": "Daftar kejadian"}, el.utama, el.rinci);
    el.peta = h("div", {class: "dv-peta", role: "region", "aria-label": "Peta kejadian"});
    el.legenda = h("div", {class: "dv-legenda", hidden: true});
    el.tunggu = h("p", {class: "dv-status", role: "status"});
    app.classList.add("dv-wrap");
    app.replaceChildren(bilah, h("div", {class: "dv-badan"}, el.peta, el.legenda, el.panel), el.tunggu);
    window.TarikLebar?.pasang(el.panel, {kunci: "dalops-v2", min: 380, maks: .6});

    pPer.addEventListener("click", e => { const b = e.target.closest("[data-per]"); if (!b) return; const n = +b.dataset.per;
      for (const x of pPer.querySelectorAll("[data-per]")) x.setAttribute("aria-pressed", String(x === b));
      st.per = n; el.rentang.hidden = n !== 0;
      if (n === 0) { const akhir = hariData(), awal = new Date(Date.parse(akhir) - 6 * 864e5).toISOString().slice(0, 10);
        st.dari ||= awal; st.sampai ||= akhir; el.tMulai.value = st.dari; el.tSampai.value = st.sampai; el.tMulai.max = el.tSampai.max = akhir; }
      segar(); });
    const ubahTgl = () => { const a = el.tMulai.value, b = el.tSampai.value; if (!a || !b || a > b) return; st.dari = a; st.sampai = b; segar(); };
    el.tMulai.addEventListener("change", ubahTgl); el.tSampai.addEventListener("change", ubahTgl);
    el.jenis.addEventListener("click", e => { const b = e.target.closest("[data-jn]"); if (!b) return; const k = b.dataset.jn, ada = st.jenis.includes(k);
      st.jenis = ada ? st.jenis.filter(x => x !== k) : [...st.jenis, k]; b.setAttribute("aria-pressed", String(!ada)); segar(); });
    el.prov.addEventListener("change", () => { st.prov = el.prov.value; segar(); if (st.prov) terbangProv(st.prov); });
    let tCari = 0; el.cari.addEventListener("input", () => { clearTimeout(tCari); tCari = setTimeout(() => { st.cari = el.cari.value.trim(); segar(); }, 250); });
    el.tab.addEventListener("click", e => { const b = e.target.closest("[data-tab]"); if (b) pilihTab(b.dataset.tab); });
    el.tab.addEventListener("keydown", e => { if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return; const bs = [...el.tab.querySelectorAll("[data-tab]")],
      i = bs.findIndex(b => b.dataset.tab === st.tab), j = (i + (e.key === "ArrowRight" ? 1 : bs.length - 1)) % bs.length; pilihTab(bs[j].dataset.tab); bs[j].focus(); });
    el.unduh.addEventListener("click", unduhExcel);
    addEventListener("keydown", e => { if (e.key === "Escape" && rinci) tutupRinci(); });
    if (st.per === 0) { el.tMulai.value = st.dari; el.tSampai.value = st.sampai; }
  }
  const hariData = () => [...V.LOGBOOK.map(j => D.jenis[j]?.hari), D.kab?.hari?.at(-1)].filter(Boolean).sort().at(-1) || new Date(Date.now() + 7 * 36e5).toISOString().slice(0, 10);

  function pilihTab(k) {
    st.tab = k;
    for (const b of el.tab.querySelectorAll("[data-tab]")) b.setAttribute("aria-selected", String(b.dataset.tab === k));
    el.isi.setAttribute("aria-labelledby", "dv-tab-" + k);
    tulisAlamat(); isiTab();
  }
  const tulisAlamat = () => { const q = V.tulisAlamat(st); history.replaceState(null, "", location.pathname + location.search + (q ? "#" + q : "")); };

  /* ---------- hitung ulang dari data yang sudah dimuat (tanpa unduh ulang) ---------- */
  function hitung() {
    const per = V.jendela(st), perJenis = {}, belum = [];
    for (const j of V.LOGBOOK) { perJenis[j] = V.barisLogbook(H, j, D.jenis[j], per); if (!perJenis[j]) belum.push(j); }
    perJenis.karhutla = V.barisKarhutla(KH, D.kab, D.jenis.karhutla, per, PROV); if (!perJenis.karhutla) belum.push("karhutla");
    perJenis.gunungapi = V.barisGunung(D.ga, PROV); if (!perJenis.gunungapi) belum.push("gunungapi");
    const semua = V.pasangLama(H, Object.values(perJenis).filter(Boolean).flat());
    const tampil = V.saring(semua, st).sort(V.urutGenting);
    const perJenisT = {}; for (const x of tampil) (perJenisT[x.jn] ||= []).push(x);
    const tanya = V.antrean(H, KH, perJenisT);
    const pra = D.pra ? V.saring(V.prakiraan(H, D.pra, perJenis, waspada ? 1 : 2).map(x => ({...x, prov: PROV[x.prov_kode] || ""})), st) : D.pra;
    const nJenis = {}; for (const x of V.saring(semua, {...st, jenis: []})) if (x.berlangsung) nJenis[x.jn] = (nJenis[x.jn] || 0) + 1;
    return {perJenis, semua, tampil, tanya, pra, belum, nJenis, ubin: V.ubin(tampil, tanya.length)};
  }
  function segar() {
    hasil = hitung(); tulisAlamat();
    tulisUbin(); tulisJenis(); tulisTab(); isiTab(); warnaiPeta();
    if (rinci) bukaRinci(rinci, false);
  }

  function tulisUbin() {
    const u = hasil.ubin, dipilih = js => !st.jenis.length || st.jenis.some(j => js.includes(j)), lbOn = dipilih(V.LOGBOOK), khOn = dipilih(["karhutla"]);
    const luar = "–", tipLuar = "jenis ini tidak termasuk saringan Jenis";
    const satu = (ik, nilai, lbl, tip, nada, on = lbOn) => h("div", {class: "dv-u" + (nada && on ? " dv-u-" + nada : ""), title: on ? tip : tipLuar},
      ikon(ik), !on ? h("b", {class: "dv-u-kosong", teks: luar}) : nilai == null ? h("b", {class: "dv-u-kosong", teks: kosongTeks}) : h("b", {teks: F(nilai)}), h("span", {teks: lbl}));
    el.ubin.replaceChildren(
      satu("wilayah", u.kab, "Kab/kota berlangsung", "kab/kota dengan kejadian logbook yang belum selesai dalam periode"),
      satu("personel", u.jiwa, "Jiwa terdampak", "jumlah jiwa terdampak yang dilaporkan di logbook Pusdalops dalam periode"),
      satu("tenda", u.mengungsi, "Jiwa mengungsi", "jumlah jiwa mengungsi yang dilaporkan di logbook Pusdalops dalam periode"),
      satu("sosial", u.korban, "Meninggal dan hilang", "meninggal ditambah hilang yang dilaporkan di logbook Pusdalops dalam periode", u.korban ? "bad" : null),
      h("div", {class: "dv-u", title: khOn ? "kab/kota dengan api belum padam pada hari data terakhir, data satelit NOAA-20/21 (sistem Centurisk97), tidak dijumlah dengan logbook" : tipLuar},
        ikon("karhutla"), khOn ? h("b", {teks: F(u.khtKab)}) : h("b", {class: "dv-u-kosong", teks: luar}), h("span", {teks: !khOn || u.khtHa == null ? "Karhutla belum padam (satelit)" : `Karhutla belum padam, ${F(u.khtHa)} ha (satelit)`})),
      satu("tunggu", u.tanya, "Perlu ditanya", "kejadian belum selesai yang kabarnya basi, angkanya belum ada, atau kabar luar menyebut kemungkinan selesai", u.tanya ? "warn" : null, true));
  }
  function tulisJenis() {
    for (const b of el.jenis.querySelectorAll("[data-jn]")) { const k = b.dataset.jn, n = b.querySelector(".dv-jn-n"), gagal = hasil.belum.includes(k);
      n.textContent = gagal ? "belum termuat" : F(hasil.nJenis[k] || 0); b.classList.toggle("dv-jn-gagal", gagal);
      b.title = gagal ? `${V.J[k].nama}: data belum termuat, tidak dihitung` : `${V.J[k].nama}: ${F(hasil.nJenis[k] || 0)} kejadian berlangsung`; }
  }
  function tulisTab() {
    const n = {berlangsung: hasil.tampil.filter(x => x.berlangsung).length, tanya: hasil.tanya.length, prakiraan: hasil.pra?.length};
    for (const b of el.tab.querySelectorAll("[data-tab]")) b.querySelector(".dv-tab-n").textContent = n[b.dataset.tab] == null ? "" : F(n[b.dataset.tab]);
  }

  /* ---------- tab ---------- */
  function isiTab() {
    if (!hasil) return;
    el.isi.replaceChildren(st.tab === "tanya" ? tabTanya() : st.tab === "prakiraan" ? tabPrakiraan() : tabBerlangsung());
  }
  const wilayahSel = x => h("td", {class: "dv-wil"}, h("b", {teks: x.nama}), h("small", {teks: x.prov || PROV[x.prov_kode] || ""}));
  const barisKlik = (tr, x) => { tr.tabIndex = 0; tr.classList.add("dv-klik"); tr.dataset.kunci = V.kunciBaris(x);
    const buka = () => bukaRinci(x.jn === "gunungapi" ? {ga: x.kunci} : {kab: x.kab_kode || null, nama: x.nama, prov_kode: x.prov_kode});
    tr.addEventListener("click", e => { if (!e.target.closest("a,button")) buka(); });
    tr.addEventListener("keydown", e => { if (e.key === "Enter" && e.target === tr) buka(); });
    tr.addEventListener("mouseenter", () => sorot(x.kab_kode)); tr.addEventListener("mouseleave", () => sorot(null));
    return tr; };
  const statusChip = x => x.jn === "gunungapi" ? chip(x.status, x.level >= 4 ? "bad" : x.level === 3 ? "warn" : "info")
    : chip(x.berlangsung ? V.J[x.jn].tidak : V.J[x.jn].ya, x.berlangsung ? "bad" : "ok");
  const terdampak = x => x.jn === "karhutla" ? angka(x.belum || null, "ha") : x.jn === "gunungapi" ? angka(x.radius_km, "km") : angka(x.jiwa, "jiwa");
  const kabarSel = x => x.jn === "gunungapi" ? h("span", {teks: "PVMBG"}) : x.jn === "karhutla" ? (x.terakhir ? h("span", {teks: tglP(x.terakhir)}) : h("span", {class: "dv-redup", teks: "belum ada"}))
    : h("span", {teks: tglP(x.terakhir)});

  function tabelBaris(xs) {
    return h("div", {class: "dv-gulir"}, h("table", {class: "dv-tabel"},
      h("thead", null, h("tr", null, th("Wilayah"), th("Bencana"), th("Status"), th("Lama", "hari berlangsung sampai hari data; karhutla: hari belum padam berturut-turut"),
        th("Terdampak", "jiwa terdampak (logbook); karhutla: hektare belum padam (satelit); gunung api: radius bahaya PVMBG"), th("Kabar", "tanggal kabar BPBD terakhir"))),
      h("tbody", null, xs.map(x => barisKlik(h("tr", null, wilayahSel(x), h("td", null, chipJenis(x.jn)), h("td", null, statusChip(x)),
        h("td", null, angka(x.lama)), h("td", null, terdampak(x)), h("td", null, kabarSel(x))), x)))));
  }
  function tabBerlangsung() {
    const hidup = hasil.tampil.filter(x => x.berlangsung), usai = hasil.tampil.filter(x => !x.berlangsung);
    const catatan = hasil.belum.length ? h("p", {class: "dv-catatan"}, ikon("peringatan"), h("span", {teks: `Belum termuat, tidak dihitung: ${hasil.belum.map(k => V.J[k].nama).join(", ")}.`})) : null;
    if (!hidup.length && !usai.length) return h("div", null, catatan, pesanKosong("daftar", "Tidak ada kejadian tercatat dalam periode ini."));
    return h("div", null, catatan,
      hidup.length ? tabelBaris(hidup) : pesanKosong("ok", "Tidak ada kejadian yang masih berlangsung dalam periode ini."),
      usai.length ? h("details", {class: "dv-usai"}, h("summary", {teks: `Sudah selesai dalam periode ini (${F(usai.length)})`}), tabelBaris(usai)) : null);
  }

  function tabTanya() {
    const xs = hasil.tanya;
    if (!xs.length) return pesanKosong("centang", "Semua kejadian yang masih berlangsung sudah berkabar dan angkanya lengkap.");
    const lb = xs.filter(x => x.jn !== "karhutla");
    const sapa = st.prov ? "Provinsi " + PROV[st.prov] + " dan kab/kota" : null;
    const atas = h("div", {class: "dv-tanya-atas"}, h("span", {teks: `${F(xs.length)} kejadian menunggu kabar BPBD`}),
      lb.length ? h("a", {class: "dv-alat-b dv-wa-semua", href: "https://wa.me/?text=" + encodeURIComponent(V.pesanTanya(H, lb, sapa)), target: "_blank", rel: "noopener noreferrer",
        title: "Satu pesan WA untuk semua baris logbook yang tampil (paling banyak 40 baris); karhutla dikirim per baris"}, ikonWA(), h("span", {teks: `Kirim semua lewat WA (${F(Math.min(lb.length, 40))})`})) : null);
    const pesan = x => x.jn === "karhutla" ? (KH.pesanWA ? KH.pesanWA(x, x.hari, tglP) : null) : H.pesanWA({...x, kurang: x.kurang || []}, H.KATA[x.jn]);   // Dalops lama tidak mengekspor pesanWA karhutla (pemilik 11 Des: Pantau Dalops tidak diubah lagi)
    return h("div", null, atas, h("div", {class: "dv-gulir"}, h("table", {class: "dv-tabel"},
      h("thead", null, h("tr", null, th("Wilayah"), th("Bencana"), th("Alasan ditanya"), th("Kabar", "tanggal kabar BPBD terakhir"), th("WA"))),
      h("tbody", null, xs.map(x => barisKlik(h("tr", null, wilayahSel(x), h("td", null, chipJenis(x.jn)),
        h("td", {class: "dv-alasan"}, V.alasan(x).map(([t, n, tip]) => chip(t, n, tip))), h("td", null, kabarSel(x)),
        h("td", null, pesan(x) == null ? "–" : tombolWA(pesan(x), `Kirim permintaan kabar ${V.J[x.jn].nama.toLowerCase()} ${x.nama} lewat WhatsApp`))), x))))));
  }

  function tabPrakiraan() {
    const togol = h("label", {class: "dv-togol"}, h("input", {type: "checkbox", checked: waspada}), h("span", {teks: "Tampilkan Waspada"}));
    togol.querySelector("input").addEventListener("change", e => { waspada = e.target.checked; segar(); el.isi.querySelector(".dv-togol input")?.focus(); });
    const pil = h("p", {class: "dv-pil-pra"}, ikon("peringatan"), h("span", {teks: "Prakiraan Centurisk97, bukan pernyataan BMKG. Berlabel hipotesis sampai uji balik lulus."}));
    if (hasil.pra === undefined) return h("div", null, pil, pesanKosong("tunggu", "Memuat prakiraan…"));
    if (hasil.pra === null) return h("div", null, pil, pesanKosong("peringatan", "Prakiraan belum termuat."));
    const hari = D.pra.hari || [];
    const xs = hasil.pra;
    const atas = h("div", {class: "dv-tanya-atas"}, h("span", {teks: `${F(xs.length)} kab/kota ${waspada ? "Waspada ke atas" : "Siaga ke atas"}, ${tglP(hari[0])} sampai ${tglP(hari.at(-1))}`}), togol);
    if (!xs.length) return h("div", null, pil, atas, pesanKosong("kalender", `Tidak ada kab/kota berprakiraan ${waspada ? "Waspada" : "Siaga"} ke atas untuk saringan ini.`));
    const lv = l => l == null ? h("span", {class: "dv-redup", teks: "–"}) : h("span", {class: "dv-lv dv-lv-" + l, teks: H.NAMA_LEVEL[l]});
    return h("div", null, pil, atas, h("div", {class: "dv-gulir"}, h("table", {class: "dv-tabel"},
      h("thead", null, h("tr", null, th("Wilayah"), th("Bencana"), ...hari.map(t => th(tglP(t), "prakiraan " + tglL(t))), th("Kejadian", "sudah ada kejadian jenis yang sama dalam periode"), th("WA"))),
      h("tbody", null, xs.map(x => barisKlik(h("tr", null, wilayahSel(x), h("td", null, chipJenis(x.jn)), ...hari.map((_, i) => h("td", null, lv(x.b[i]))),
        h("td", null, x.sudah ? chip("Sudah ada", "bad") : h("span", {class: "dv-redup", teks: "–"})),
        h("td", null, tombolWA(H.pesanSiaga(x, hari, H.KATA[x.jn] || H.kataJenis(x.jn)), `Kirim prakiraan ${V.J[x.jn].nama.toLowerCase()} ${x.nama} lewat WhatsApp`))), x))))));
  }

  /* ---------- rincian kab (atau gunung api) di panel yang sama ---------- */
  function bukaRinci(r, terbang = true) {
    if (!rinci) gulirTab = el.panel.scrollTop;
    const baru = !rinci || rinci.kab !== r.kab || rinci.ga !== r.ga || rinci.nama !== r.nama;   // dibuka ulang karena saringan berganti: posisi gulir tetap
    rinci = r; el.utama.hidden = true; el.rinci.hidden = false;
    if (baru) el.panel.scrollTop = 0;
    const kembali = h("button", {type: "button", class: "dv-kembali"}, ikon("lanjut"), h("span", {teks: "Kembali"}));
    kembali.addEventListener("click", tutupRinci);
    if (r.ga) {
      const x = hasil.semua.find(y => y.kunci === r.ga); if (!x) return tutupRinci();
      el.rinci.replaceChildren(h("div", {class: "dv-rinci-kepala"}, kembali, h("div", null, h("h2", {teks: x.nama}), h("small", {teks: x.prov}))),
        kartu({ey: "Gunung api", ik: "gunungapi", judul: "Status PVMBG", isi: [h("dl", {class: "dv-dl"}, h("dt", {teks: "Status"}), h("dd", null, statusChip(x)),
          h("dt", {teks: "Radius bahaya"}), h("dd", null, angka(x.radius_km, "km")), h("dt", {teks: "Periode laporan"}), h("dd", {teks: x.periode_ga || "–"})),
          x.rekomendasi ? h("p", {class: "dv-teks", teks: x.rekomendasi}) : null,
          h("a", {class: "dv-alat-b", href: "/bnpb/dalops#gunungapi", teks: "Buka tab Gunung api di Dalops lama"})]}));
      if (terbang && peta && Number.isFinite(x.lon)) peta.flyTo({center: [x.lon, x.lat], zoom: 9});
      return kembali.focus({preventScroll: true});
    }
    const xs = hasil.semua.filter(y => r.kab ? y.kab_kode === r.kab : y.nama === r.nama && y.prov_kode === r.prov_kode).sort(V.urutGenting);
    const nama = xs[0]?.nama || r.nama, prov = PROV[r.prov_kode] || xs[0]?.prov || "";
    const kt = V.kontak(D.kantor, {kab_kode: r.kab, prov_kode: r.prov_kode, nama}, PROV);
    const pra = (hasil.pra || []).filter(x => x.kab_kode === r.kab);
    el.rinci.replaceChildren(h("div", {class: "dv-rinci-kepala"}, kembali, h("div", null, h("h2", {teks: nama}), h("small", {teks: prov}))),
      ...xs.map(kartuKejadian),
      xs.length ? null : pesanKosong("daftar", "Tidak ada kejadian tercatat dalam periode ini."),
      pra.length ? kartu({ey: "Prakiraan", ik: "kalender", judul: "Prakiraan tiga hari", isi: [tabelPraKab(pra)]}) : null,
      kartu({ey: "Kontak", ik: "personel", judul: "Pusdalops BPBD", isi: [kt ? h("p", {class: "dv-teks"}, h("b", {teks: kt.nama}), " ", h("a", {href: "https://wa.me/" + kt.no, target: "_blank", rel: "noopener noreferrer", teks: "+" + kt.no}))
        : pesanKosong("personel", "Nomor Pusdalops BPBD belum ada di daftar kantor BPBD.")]}),
      h("p", {class: "dv-keluar"}, h("a", {href: `/bnpb/dalops#${xs[0]?.jn && xs[0].jn !== "gunungapi" ? xs[0].jn : "banjir"}`, teks: "Buka di Dalops lama"}), h("a", {href: "/bnpb/dalops#dampak", teks: "Dampak per desa"})));
    if (terbang) terbangKab(r.kab);
    sorot(r.kab, true);
    kembali.focus({preventScroll: true});
  }
  function tutupRinci() {
    rinci = null; el.rinci.hidden = true; el.utama.hidden = false; el.rinci.replaceChildren(); sorot(null, true);
    el.panel.scrollTop = gulirTab;
    el.tab.querySelector(`[data-tab="${st.tab}"]`)?.focus({preventScroll: true});
  }
  function kartuKejadian(x) {
    const j = V.J[x.jn], dl = (...p) => h("dl", {class: "dv-dl"}, p.flatMap(([t, v]) => [h("dt", {teks: t}), h("dd", null, v)]));
    if (x.jn === "karhutla") {
      return kartu({ey: j.nama, ik: j.ik, judul: "Kondisi api (satelit)", isi: [dl(["Status", statusChip(x)], ["Belum padam", angka(x.belum, "ha")], ["Luas terbakar hari data", angka(x.luas, "ha")],
        ["Belum padam berturut-turut", angka(x.lama || null, "hari")], ["Kabar BPBD terakhir", x.kabar ? h("span", {teks: tglL(x.kabar.terakhir)}) : h("span", {class: "dv-redup", teks: "belum ada"})]),
        h("div", {class: "dv-gulir"}, h("table", {class: "dv-tabel dv-tabel-kecil"}, h("thead", null, h("tr", null, th("Tanggal"), th("Luas, ha"), th("Belum padam, ha"))),
          h("tbody", null, x.harian.slice().reverse().map(r => h("tr", null, h("td", {class: "dv-wil", teks: tglL(r.tgl)}), h("td", null, angka(r.luas || null)), h("td", null, angka(r.belum || null))))))),
        x.berlangsung && KH.pesanWA ? h("p", {class: "dv-aksi"}, tombolWA(KH.pesanWA(x, x.hari, tglP), `Kirim permintaan kabar karhutla ${x.nama} lewat WhatsApp`, "dv-wa-teks"), h("span", {teks: "Minta kabar BPBD"})) : null]});
    }
    const daftar = (judul, xs) => xs?.length ? h("div", {class: "dv-butir"}, h("b", {teks: judul}), h("ul", null, xs.map(t => h("li", {teks: t})))) : null;
    const desa = (x.desa || []).map(d => d.nama + (d.kec ? ` (${d.kec})` : ""));
    const luar = x.luar ? h("div", {class: "dv-butir"}, h("b", {teks: "Kabar luar"}), chip({masih: "Masih berlangsung", mungkin_selesai: "Kemungkinan selesai", belum_ada: "Belum ada kabar luar"}[x.luar.label] || "Belum ada kabar luar",
      x.luar.label === "masih" ? "bad" : x.luar.label === "mungkin_selesai" ? "info" : "warn"), x.luar.bukti?.length ? h("ul", null, x.luar.bukti.map(a =>
        h("li", null, /^https?:\/\//i.test(a.url || "") ? h("a", {href: a.url, target: "_blank", rel: "noopener noreferrer", teks: a.judul}) : h("span", {teks: a.judul}),
          h("span", {class: "dv-redup", teks: ` ${a.media || "media tidak tercatat"}, ${tglP(a.tgl)}`})))) : null,
      h("small", {class: "dv-redup", teks: "Kabar luar tidak menutup kejadian; penutupan hanya dari laporan resmi."})) : null;
    return kartu({ey: j.nama, ik: j.ik, judul: "Kondisi terkini", isi: [
      dl(["Status", statusChip(x)], ["Sejak", h("span", {teks: tglL(x.mulai)})], ["Kabar terakhir", h("span", {teks: tglL(x.terakhir)})], ["Lama", angka(x.lama, "hari")],
        ["KK terdampak", angka(x.kk)], ["Jiwa terdampak", angka(x.jiwa)], ["KK mengungsi", angka(x.kk_u)], ["Jiwa mengungsi", angka(x.mengungsi)],
        ["Meninggal", angka(x.md)], ["Hilang", angka(x.hilang)], ...(x.jn === "banjir" ? [["Tinggi air", angka(x.tinggi_cm, "cm")]] : []),
        ...(x.status_darurat ? [["Status darurat", h("span", {teks: String(x.status_darurat)})]] : [])),
      x.kondisi ? h("p", {class: "dv-teks", teks: x.kondisi}) : null,
      daftar("Kecamatan", x.kec), daftar("Desa/kel.", desa), daftar("Upaya penanganan", x.upaya), daftar("Pihak terlibat", x.terlibat), daftar("Kebutuhan", x.kebutuhan), daftar("Kendala", x.kendala), luar,
      x.berlangsung ? h("p", {class: "dv-aksi"}, tombolWA(H.pesanWA({...x, kurang: x.kurang || H.perluDitanya([x], x.hari, H.KATA[x.jn])[0]?.kurang || []}, H.KATA[x.jn]),
        `Kirim permintaan kabar ${j.nama.toLowerCase()} ${x.nama} lewat WhatsApp`, "dv-wa-teks"), h("span", {teks: "Minta kabar BPBD"})) : null]});
  }
  function tabelPraKab(xs) {
    const hari = D.pra.hari || [];
    return h("div", {class: "dv-gulir"}, h("table", {class: "dv-tabel dv-tabel-kecil"}, h("thead", null, h("tr", null, th("Bencana"), ...hari.map(t => th(tglP(t))))),
      h("tbody", null, xs.map(x => h("tr", null, h("td", {class: "dv-wil"}, chipJenis(x.jn)), ...hari.map((_, i) => h("td", null, x.b[i] == null ? h("span", {class: "dv-redup", teks: "–"}) : h("span", {class: "dv-lv dv-lv-" + x.b[i], teks: H.NAMA_LEVEL[x.b[i]]}))))))));
  }

  /* ---------- Excel: daftar yang tampil (tab aktif) ---------- */
  function unduhExcel() {
    if (!hasil) return;
    const nmJ = x => V.J[x.jn].nama, sts = x => x.jn === "gunungapi" ? x.status : x.berlangsung ? V.J[x.jn].tidak : V.J[x.jn].ya;
    const lembar = st.tab === "tanya" ? {nama: "Perlu ditanya", kepala: ["No", "Bencana", "Provinsi", "Kab/kota", "Kabar terakhir", "Alasan"],
      baris: hasil.tanya.map((x, i) => [i + 1, nmJ(x), x.prov || PROV[x.prov_kode] || "", x.nama, x.terakhir ? tglL(x.terakhir) : "belum ada", V.alasan(x).map(a => a[0]).join(", ")])}
      : st.tab === "prakiraan" ? {nama: "Prakiraan", kepala: ["No", "Bencana", "Provinsi", "Kab/kota", ...(D.pra?.hari || []).map(tglL), "Sudah ada kejadian"],
        baris: (hasil.pra || []).map((x, i) => [i + 1, nmJ(x), x.prov, x.nama, ...(D.pra?.hari || []).map((_, k) => x.b[k] == null ? "" : H.NAMA_LEVEL[x.b[k]]), x.sudah ? "ya" : ""])}
      : {nama: "Kejadian", kepala: ["No", "Bencana", "Provinsi", "Kab/kota", "Status", "Sejak", "Kabar terakhir", "Lama (hari)", "Jiwa terdampak", "Jiwa mengungsi", "Meninggal", "Hilang", "Belum padam (ha, satelit)"],
        baris: hasil.tampil.map((x, i) => [i + 1, nmJ(x), x.prov || PROV[x.prov_kode] || "", x.nama, sts(x), x.mulai ? tglL(x.mulai) : "", x.terakhir ? tglL(x.terakhir) : "", x.lama ?? null,
          x.jiwa ?? null, x.mengungsi ?? null, x.md ?? null, x.hilang ?? null, x.jn === "karhutla" ? x.belum : null])};
    const nama = ["dalops-v2", st.tab, hariData(), st.prov ? PROV[st.prov] : ""].filter(Boolean).join("-").toLowerCase().replace(/[^a-z0-9-]+/g, "-");
    const a = h("a", {href: URL.createObjectURL(new Blob([H.xlsx([lembar])], {type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"})), download: nama + ".xlsx"});
    document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  }

  /* ---------- peta tunggal ---------- */
  let peta = null, siapPeta = false, sorotId = null, idKab = new Map();
  const GEO = new Map(), ambilGeo = u => { if (!GEO.has(u)) GEO.set(u, fetch(u).then(r => r.ok ? r.json() : null).catch(() => null)); return GEO.get(u); };
  const SEMUA_PROV = Object.keys(PROV).sort();
  const kabGeo = {};   // kab_kode -> fitur geojson (batas), diisi sekali sesudah batas termuat
  /* warna token -> rgb lewat kanvas (MapLibre tidak mengurai oklch) */
  const warna = (() => { const c = document.createElement("canvas").getContext("2d"), css = getComputedStyle(document.documentElement), simpan = {};
    return n => simpan[n] ||= (() => { c.fillStyle = "#000"; c.fillStyle = css.getPropertyValue(n).trim() || "#888"; c.fillRect(0, 0, 1, 1); const [r, g, b] = c.getImageData(0, 0, 1, 1).data; return `rgb(${r},${g},${b})`; })(); })();

  function pasangPeta() {
    if (!window.maplibregl) { el.peta.replaceChildren(pesanKosong("peringatan", "Peta gagal dimuat, coba muat ulang.")); return; }
    peta = new maplibregl.Map({container: el.peta, style: "https://tiles.openfreemap.org/styles/positron", bounds: [[94.8, -11.2], [141.2, 6.2]],
      fitBoundsOptions: {padding: {top: 20, bottom: 60, left: lebarPanel() + 20, right: 20}}, minZoom: 3, maxZoom: 13, dragRotate: false, pitchWithRotate: false, attributionControl: {compact: true}});
    peta.addControl(new maplibregl.NavigationControl({showCompass: false}), "top-right");
    peta.touchZoomRotate.disableRotation();
    peta.on("load", async () => {
      const [prov, ...kabs] = await Promise.all([ambilGeo("/geo/provinsi.json"), ...SEMUA_PROV.map(p => ambilGeo(`/geo/kabupaten/${p}.json`))]);
      kabs.forEach((g, i) => (g?.features || []).forEach(f => { kabGeo[SEMUA_PROV[i] + "|" + f.properties.kab] = f; }));
      peta.addSource("dv-kab", {type: "geojson", data: {type: "FeatureCollection", features: []}});
      peta.addLayer({id: "dv-kab-isi", type: "fill", source: "dv-kab", paint: {"fill-color": ["get", "w"], "fill-opacity": ["case", ["boolean", ["feature-state", "sorot"], false], .9, ["==", ["get", "hidup"], 1], .65, .2]}});
      peta.addLayer({id: "dv-kab-garis", type: "line", source: "dv-kab", paint: {"line-color": ["case", ["boolean", ["feature-state", "sorot"], false], warna("--brand"), warna("--card")],
        "line-width": ["case", ["boolean", ["feature-state", "sorot"], false], 2.4, .8]}});
      peta.addSource("dv-batas-kab", {type: "geojson", data: {type: "FeatureCollection", features: kabs.flatMap(g => g?.features || [])}});
      peta.addLayer({id: "dv-batas-kab", type: "line", source: "dv-batas-kab", paint: {"line-color": warna("--ink2"), "line-width": ["interpolate", ["linear"], ["zoom"], 4, .2, 8, .8], "line-opacity": .45}}, "dv-kab-isi");
      if (prov) { peta.addSource("dv-batas-prov", {type: "geojson", data: prov});
        peta.addLayer({id: "dv-batas-prov", type: "line", source: "dv-batas-prov", paint: {"line-color": warna("--ink"), "line-width": ["interpolate", ["linear"], ["zoom"], 4, .8, 8, 1.8], "line-opacity": .6}}); }
      peta.addSource("dv-ga", {type: "geojson", data: {type: "FeatureCollection", features: []}});
      peta.addLayer({id: "dv-ga", type: "circle", source: "dv-ga", paint: {"circle-color": ["get", "w"], "circle-radius": ["interpolate", ["linear"], ["zoom"], 4, 6, 9, 11],
        "circle-stroke-color": warna("--card"), "circle-stroke-width": 2}});
      const pop = new maplibregl.Popup({closeButton: false, closeOnClick: false, offset: 10, className: "dv-pop", maxWidth: "260px"});
      const isiPop = (judul, baris) => h("div", null, h("b", {teks: judul}), ...baris.map(t => h("div", {teks: t})));
      peta.on("mousemove", "dv-kab-isi", e => { const f = e.features[0]; sorot(f.properties.kode); peta.getCanvas().style.cursor = "pointer";
        const xs = hasil.tampil.filter(x => x.kab_kode === f.properties.kode);
        pop.setLngLat(e.lngLat).setDOMContent(isiPop(xs[0]?.nama || "", xs.slice(0, 4).map(x => `${V.J[x.jn].nama}: ${x.berlangsung ? V.J[x.jn].tidak : V.J[x.jn].ya}` +
          (x.jn === "karhutla" ? (x.belum ? `, ${F(x.belum)} ha` : "") : x.jiwa != null ? `, ${F(x.jiwa)} jiwa` : "")))).addTo(peta); });
      peta.on("mouseleave", "dv-kab-isi", () => { sorot(rinci?.kab || null); peta.getCanvas().style.cursor = ""; pop.remove(); });
      peta.on("click", "dv-kab-isi", e => { const kode = e.features[0].properties.kode, x = hasil.tampil.find(y => y.kab_kode === kode);
        if (x) bukaRinci({kab: kode, nama: x.nama, prov_kode: x.prov_kode}, false); });
      peta.on("mousemove", "dv-ga", e => { const p = e.features[0].properties; peta.getCanvas().style.cursor = "pointer";
        pop.setLngLat(e.lngLat).setDOMContent(isiPop(p.nama, [`Status ${p.status} (PVMBG)`])).addTo(peta); });
      peta.on("mouseleave", "dv-ga", () => { peta.getCanvas().style.cursor = ""; pop.remove(); });
      peta.on("click", "dv-ga", e => bukaRinci({ga: e.features[0].properties.kunci}, false));
      siapPeta = true; warnaiPeta();
    });
  }
  const lebarPanel = () => matchMedia("(min-width: 901px)").matches ? el.panel.offsetWidth : 0;
  function warnaiPeta() {
    if (!siapPeta || !hasil) return;
    /* satu kab bisa punya beberapa jenis: warna jenis dari baris paling genting (urutan hasil.tampil) */
    const perKab = new Map();
    for (const x of hasil.tampil) if (x.jn !== "gunungapi" && V.kabSah(x.kab_kode) && !perKab.has(x.kab_kode)) perKab.set(x.kab_kode, x);
    const fitur = [];
    for (const [kode, x] of perKab) { const f = kabGeo[kode]; if (!f) continue;
      fitur.push({type: "Feature", id: fitur.length, properties: {kode, w: warna(V.J[x.jn].kat), hidup: x.berlangsung ? 1 : 0}, geometry: f.geometry}); }
    sorotId = null; idKab = new Map(fitur.map(f => [f.properties.kode, f.id]));
    peta.getSource("dv-kab").setData({type: "FeatureCollection", features: fitur});
    const lvW = {2: "--f1", 3: "--f2", 4: "--f3"};
    peta.getSource("dv-ga").setData({type: "FeatureCollection", features: hasil.tampil.filter(x => x.jn === "gunungapi" && Number.isFinite(x.lon))
      .map(x => ({type: "Feature", properties: {kunci: x.kunci, nama: x.nama, status: x.status, w: warna(lvW[x.level])}, geometry: {type: "Point", coordinates: [x.lon, x.lat]}}))});
    /* legenda: hanya jenis yang tergambar, ditambah keterangan pudar = selesai dan level gunung api */
    const ada = [...new Set([...perKab.values()].map(x => x.jn))], lv = [...new Set(hasil.tampil.filter(x => x.jn === "gunungapi").map(x => x.level))].sort();
    el.legenda.hidden = !ada.length && !lv.length;
    el.legenda.replaceChildren(...ada.map(k => h("span", {class: "dv-leg dv-k-" + k}, h("i"), h("span", {teks: V.J[k].nama}))),
      ada.length ? h("span", {class: "dv-leg dv-leg-pudar"}, h("i"), h("span", {teks: "Pudar = sudah selesai"})) : null,
      ...lv.map(l => h("span", {class: "dv-leg dv-leg-ga dv-ga-" + l}, h("i"), h("span", {teks: "Gunung api " + V.LEVEL_GA[l]}))));
    if (rinci?.kab) sorot(rinci.kab, true);
  }
  function sorot(kode, tetap = false) {
    if (!siapPeta) return;
    if (!tetap && rinci?.kab && kode == null) kode = rinci.kab;
    const id = kode ? idKab.get(kode) ?? null : null;
    if (sorotId !== null && sorotId !== id) peta.setFeatureState({source: "dv-kab", id: sorotId}, {sorot: false});
    if (id !== null) peta.setFeatureState({source: "dv-kab", id}, {sorot: true});
    sorotId = id;
  }
  const kotak = g => { let x0 = 180, x1 = -180, y0 = 90, y1 = -90;
    JSON.stringify(g.coordinates).replace(/\[(-?[\d.]+),(-?[\d.]+)\]/g, (_, a, b) => { a = +a; b = +b; if (a < x0) x0 = a; if (a > x1) x1 = a; if (b < y0) y0 = b; if (b > y1) y1 = b; });
    return [[x0, y0], [x1, y1]]; };
  const pad = () => ({top: 40, bottom: 70, left: lebarPanel() + 40, right: 40});
  function terbangKab(kode) { const f = kode && kabGeo[kode]; if (peta && f) peta.fitBounds(kotak(f.geometry), {padding: pad(), maxZoom: 9, duration: 700}); }
  function terbangProv(p) { ambilGeo("/geo/provinsi.json").then(g => { const f = g?.features?.find(x => String(x.properties.kode) === p); if (peta && f) peta.fitBounds(kotak(f.geometry), {padding: pad(), maxZoom: 8, duration: 700}); }); }

  /* ---------- mulai ---------- */
  (async () => {
    let r0;
    try { r0 = await fetch(DASAR + "/banjir", {credentials: "same-origin"}); } catch { return app.replaceChildren(pesanKosong("peringatan", "Tidak ada sinyal. Muat ulang halaman ini.")); }
    if (r0.status === 401 || r0.status === 403) return kartuMasuk(r0.status);
    kerangka(); pasangPeta();
    el.tunggu.textContent = "Memuat data semua jenis bencana…";
    const ambil = u => fetch(u, {credentials: "same-origin"}).then(r => r.ok ? r.json() : null).catch(() => null);
    D.pra = undefined;
    window.DalopsPrakiraan.prediksi().then(p => p?.kab && window.Besok ? H.statusDariPrediksi(p, window.Besok.levelSel) : null).catch(() => null)
      .then(s => { D.pra = s; if (hasil) { hasil = hitung(); tulisTab(); if (st.tab === "prakiraan" && !rinci) isiTab(); } });
    await Promise.all([
      (r0.ok ? r0.json().catch(() => null) : Promise.resolve(null)).then(d => { D.jenis.banjir = d; }),
      ...V.LOGBOOK.filter(j => j !== "banjir").map(j => ambil(`${DASAR}/${j}`).then(d => { D.jenis[j] = d; })),
      ambil(`${DASAR}/karhutla`).then(d => { D.jenis.karhutla = d; }),
      ambil("/data/peta_karhutla_kab.json").then(d => { D.kab = d; }),
      ambil("/banjir/data/gunungapi_status.json").then(d => { D.ga = d; }),
      ambil("/data/bpbd.json").then(d => { D.kantor = d?.kantor || []; })]);
    el.tunggu.textContent = `Data logbook per ${tglL(hariData())}.`;
    if (st.per === 0 && st.dari) { el.tMulai.value = st.dari; el.tSampai.value = st.sampai; }
    el.tMulai.max = el.tSampai.max = hariData();
    segar();
  })();
})();
