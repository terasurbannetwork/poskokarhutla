/* Kemitraan Kampus, tampilan Masalah (KM-C04): daftar berfilter, lembar masalah (ringkasan, bukti, nilai U C R J, gabung), ajukan masalah (ST, BP).
   Data dari /api/kemitraan/masalah (GET: SA ST PM KK; POST: SA ST BP), /masalah/:id/status, /masalah/:id/saran-gabung. Semua teks data lewat esc().
   Belum: tab Pakar (KM-C11, rute pakar belum ada), Pertanyaan, Donor (KM-E06), Jejak, lampiran, kontak PIC (tak ada rute). */
(() => {
  "use strict";
  const KM = window.KM, IK = KM.IK, {$, esc, fmt, ikon, kosongHtml} = KM;
  const BAHAYA = [["banjir", "Banjir", "banjir"], ["longsor", "Tanah longsor", "longsor"], ["gempa", "Gempa bumi", "gempa"], ["tsunami", "Tsunami", "tsunami"], ["gunungapi", "Gunung api", "gunung api"],
    ["kekeringan", "Kekeringan", "kekeringan"], ["karhutla", "Karhutla", "karhutla"], ["cuaca_ekstrem", "Cuaca ekstrem", "hidrometeorologi"], ["abrasi_rob", "Abrasi dan rob", "pesisir"], ["udara", "Udara", "udara"], ["multi", "Multi bahaya", "multi"]];
  const ASPEK = [["A1", "Kajian risiko"], ["A2", "Rencana kontingensi"], ["A3", "Peringatan dini"], ["A4", "Kapasitas BPBD"], ["A5", "Data dan peta"], ["A6", "Tata ruang"], ["A7", "Kesiapsiagaan warga"], ["A8", "Logistik"], ["A9", "Pemulihan"], ["A10", "Pembiayaan"]];
  const STATUS = [["diajukan", "Diajukan"], ["ditelaah", "Ditelaah"], ["tervalidasi", "Tervalidasi"], ["digabung", "Digabung"], ["ditolak", "Ditolak"], ["dicocokkan", "Dicocokkan"], ["diambil", "Diambil"], ["berjalan", "Berjalan"], ["selesai", "Selesai"]];
  const SUMBER = [["otomatis", "Otomatis"], ["bpbd", "BPBD"], ["unit", "Unit BNPB"], ["lapangan", "Lapangan"]];
  const KEB = [["kajian", "Kajian"], ["data_peta", "Data dan peta"], ["model_peringatan", "Model peringatan"], ["teknologi_tepat_guna", "Teknologi tepat guna"], ["pelatihan", "Pelatihan"], ["pendampingan_dokumen", "Pendampingan dokumen"], ["tenaga", "Tenaga"]];
  const NILAI = [["U", "Urgensi"], ["C", "Cakupan"], ["R", "Kemampuan riset"], ["J", "Kesiapan jejaring"]];
  const skor2 = n => Number(n).toLocaleString("id-ID", {minimumFractionDigits: 2, maximumFractionDigits: 2});   // skor dan kemiripan 0 sampai 1: dua desimal, koma
  const lab = (daftar, k) => daftar.find(x => x[0] === k)?.[1] || k;
  const bz = k => BAHAYA.find(x => x[0] === k);
  const staf = () => ["SA", "ST"].includes(KM.peran), bacaSaja = () => ["SA", "ST", "PM", "KK"].includes(KM.peran), boleh = () => ["SA", "ST", "BP"].includes(KM.peran);
  const PER = 20;
  const baris = new Map();
  let kode = null, S = {status: "", kelas: "", b: "", a: "", sumber: "", kab4: ""}, hal = 1, tokenD = 0, dipilih = null, hitung = {}, lembar = null;
  const angka = () => [[IK.masalah, hitung.total ?? null, "Masalah terdata"], [IK.tanya, hitung.diajukan ?? null, "Diajukan"], [IK.cek, hitung.tervalidasi ?? null, "Tervalidasi"], [IK.aktifkan, hitung.diambil ?? null, "Diambil"]];

  async function ambilKode() {
    if (kode) return kode;
    try { const r = await fetch("/data/kemitraan/kode.json"); kode = r.ok ? await r.json() : {}; } catch (e) { kode = {}; }
    return kode;
  }
  const namaKab = k => kode?.[k]?.nama || k;
  /* POST JSON; galat server (pesan Indonesia) dikembalikan apa adanya */
  async function kirim(jalur, badan) {
    try { const r = await fetch("/api/kemitraan/" + jalur, {method: "POST", credentials: "same-origin", headers: {accept: "application/json", "content-type": "application/json"}, body: JSON.stringify(badan)});
      const j = await r.json().catch(() => ({})); return r.ok ? {ok: true, j} : {ok: false, pesan: j.galat || j.error || `Gagal (${r.status})`}; }
    catch (e) { return {ok: false, pesan: "Jaringan gagal. Coba lagi."}; }
  }
  const catat = (el, t, ok) => { if (!el) return; el.textContent = t; el.className = "km-catat" + (ok ? " ya" : ""); el.hidden = !t; };
  const pilih = (nama, daftar, semua, nilai) => `<label class="km-f"><span>${esc(nama)}</span><select data-f="${esc(nama)}">${semua ? `<option value="">${esc(semua)}</option>` : ""}${daftar.map(([k, l]) => `<option value="${esc(k)}"${k === nilai ? " selected" : ""}>${esc(l)}</option>`).join("")}</select></label>`;

  /* ---------- daftar ---------- */
  function rangka(el) {
    const fHtml = (id, nama, daftar, semua) => `<label class="km-f"><span>${esc(nama)}</span><select id="${id}"><option value="">${esc(semua)}</option>${daftar.map(([k, l]) => `<option value="${esc(k)}">${esc(l)}</option>`).join("")}</select></label>`;
    const kabHtml = KM.htmlPilih("kmmKab", IK.daerah, "Cari kab/kota"), ajuHtml = boleh() ? '<button type="button" class="ak-tbl" id="kmmAju">Ajukan masalah</button>' : "";
    el.innerHTML = `<div class="km-ms-saring km-grid2">${fHtml("kmmStatus", "Status", STATUS, "Semua status")}${fHtml("kmmKelas", "Kelas", [["P1", "P1"], ["P2", "P2"], ["P3", "P3"]], "Semua kelas")}
      ${fHtml("kmmB", "Bahaya", BAHAYA.map(x => [x[0], x[1]]), "Semua bahaya")}${fHtml("kmmA", "Aspek", ASPEK.map(x => [x[0], x[0] + " " + x[1]]), "Semua aspek")}${fHtml("kmmSumber", "Sumber", SUMBER, "Semua sumber")}
      <div class="km-f"><span>Kab/kota</span>${kabHtml}</div></div>
      <p class="km-ms-aksi">${ajuHtml}</p>
      <p class="km-ket" id="kmmKet" aria-live="polite"></p><div class="km-ms-daftar" id="kmmDaftar"></div><div class="ak-hal" id="kmmHal"></div>`;
  }
  const kartuHtml = m => {
    const b = bz(m.bahaya), w = (b?.[2] || m.bahaya).replace(/\s+/g, "-");
    const bukti = (m.bukti || []).slice(0, 3).map(x => `<li class="km-bukti-i">${esc(x.teks)}${x.sumber ? ` <small>${esc(x.sumber)}${x.tanggal ? ", " + esc(x.tanggal) : ""}</small>` : ""}</li>`).join("");
    return `<button type="button" class="ak-orang km-masalah km-ms km-w-${esc(w)}" data-id="${esc(m.id)}"><span class="ak-atas"><span class="ak-nama"><h3>${esc(m.judul)}</h3><small>${esc(namaKab(m.kab4))}, ${esc(b?.[1] || m.bahaya)}, ${esc(m.aspek)} ${esc(lab(ASPEK, m.aspek))}</small></span></span>
      <span class="ak-pil">${m.kelas ? `<i class="km-kelas km-w-${esc(m.kelas.toLowerCase())}">${esc(m.kelas)}</i>` : ""}<i class="ak-r">${esc(lab(SUMBER, m.sumber))}</i><i class="ak-r">${esc(lab(STATUS, m.status))}</i>${m.skor == null ? '<i class="ak-r km-uji">Belum diuji</i>' : ""}</span>
      ${bukti ? `<ul class="km-bukti">${bukti}</ul>` : ""}<span class="km-ms-skor">Skor ${m.skor == null ? "–" : esc(skor2(m.skor))} dari 1</span></button>`;
  };
  async function muatDaftar() {
    const tk = ++tokenD, w = $("kmmDaftar"); if (!w) return;
    if (!bacaSaja()) { w.innerHTML = kosongHtml("Masalah", "Akunmu boleh mengajukan masalah, tetapi tidak melihat daftarnya."); return; }
    w.innerHTML = '<div class="ak-hantu"></div><div class="ak-hantu"></div>';
    const q = new URLSearchParams({hal: String(hal), per: String(PER)}); for (const [k, v] of Object.entries(S)) if (v) q.set(k, v);
    const [j] = await Promise.all([KM.ambil("masalah?" + q), ambilKode()]);
    if (tk !== tokenD) return;
    if (!j) { $("kmmDaftar").innerHTML = kosongHtml("Masalah", "Daftar masalah gagal dimuat. Muat ulang halaman."); return; }
    if (!Object.values(S).some(Boolean)) { hitung = {...hitung, total: j.total}; KM.segarPita(); }
    baris.clear(); j.masalah.forEach(m => baris.set(m.id, m));
    $("kmmKet").textContent = `${fmt(j.total)} masalah${Object.values(S).some(Boolean) ? " sesuai saringan" : ""}.`;
    $("kmmDaftar").innerHTML = j.masalah.map(kartuHtml).join("") || kosongHtml("Masalah", "Tidak ada masalah yang cocok dengan saringan.");
    $("kmmHal").innerHTML = KM.navHal(j.hal, j.total, j.per, "masalah");
  }
  async function hitungStatus() {   // angka pita per status: satu permintaan per status, per=1 hanya untuk total
    if (!bacaSaja()) return;
    const [a, b, c] = await Promise.all(["diajukan", "tervalidasi", "diambil"].map(s => KM.ambil("masalah?per=1&status=" + s)));
    hitung = {...hitung, diajukan: a?.total ?? null, tervalidasi: b?.total ?? null, diambil: c?.total ?? null}; KM.segarPita();
  }

  /* ---------- lembar masalah ---------- */
  const kv = rows => `<dl class="km-kv">${rows.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${v == null || v === "" ? "–" : esc(v)}</dd></div>`).join("")}</dl>`;
  const ALUR = {diajukan: ["ditelaah", "tervalidasi", "ditolak", "digabung"], ditelaah: ["tervalidasi", "ditolak", "digabung"], ditolak: ["ditelaah"]};
  function ringkasHtml(m) {
    const keb = (m.kebutuhan || []).map(k => lab(KEB, k)).join(", ");
    const bukti = (m.bukti || []).map(x => `<li>${esc(x.teks)}${typeof x.nilai === "number" ? ": " + esc(fmt(x.nilai)) : ""}${x.sumber ? ` <small>${esc(x.sumber)}${x.tanggal ? ", " + esc(x.tanggal) : ""}</small>` : ""}</li>`).join("");
    return `<section class="ak-dbagian"><div class="ak-disi"><h3 class="km-t">Ringkasan</h3>${kv([["Kab/kota", namaKab(m.kab4)], ["Bahaya", bz(m.bahaya)?.[1]], ["Aspek", m.aspek + " " + lab(ASPEK, m.aspek)], ["Sumber", lab(SUMBER, m.sumber)], ["Status", lab(STATUS, m.status)], ["Kelas", m.kelas], ["Skor, dari 1", m.skor == null ? null : fmt(m.skor)], ["Kebutuhan", keb]])}
      ${m.uraian ? `<h4>Uraian</h4><p>${esc(m.uraian)}</p>` : ""}${m.dampak ? `<h4>Dampak</h4><p>${esc(m.dampak)}</p>` : ""}${m.pernah ? `<h4>Yang pernah dicoba</h4><p>${esc(m.pernah)}</p>` : ""}${m.alasan ? `<h4>Alasan</h4><p>${esc(m.alasan)}</p>` : ""}</div></section>
      ${bukti ? `<section class="ak-dbagian"><div class="ak-disi"><h3 class="km-t">Bukti</h3><ul class="km-bukti">${bukti}</ul></div></section>` : ""}`;
  }
  function nilaiHtml(m) {
    if (!staf()) return m.nilai ? `<section class="ak-dbagian"><div class="ak-disi"><h3 class="km-t">Nilai</h3>${kv(NILAI.map(([k, l]) => [l, m.nilai[k]]))}</div></section>` : "";
    const ke = ALUR[m.status] || [];
    if (!ke.length) return m.nilai ? `<section class="ak-dbagian"><div class="ak-disi"><h3 class="km-t">Nilai</h3>${kv(NILAI.map(([k, l]) => [l, m.nilai[k]]))}</div></section>` : "";
    const sel = NILAI.map(([k, l]) => `<label class="km-f"><span>${esc(l)}, 0 sampai 3</span><select data-n="${k}"><option value="">Pilih</option>${[0, 1, 2, 3].map(i => `<option value="${i}"${m.nilai?.[k] === i ? " selected" : ""}>${i}</option>`).join("")}</select></label>`).join("");
    const btn = (k, l, alt) => ke.includes(k) ? `<button type="button" class="ak-tbl${alt ? " alt" : ""}" data-ke="${k}">${esc(l)}</button> ` : "";
    return `<section class="ak-dbagian"><div class="ak-disi"><h3 class="km-t">Keputusan staf</h3><div class="km-grid2">${sel}</div>
      <label class="km-f"><span>Alasan, wajib bila ditolak</span><input id="kmmAlasan" maxlength="500"></label>
      <p>${btn("tervalidasi", "Validasi dengan nilai ini")}${btn("ditelaah", "Tandai ditelaah", true)}${btn("ditolak", "Tolak", true)}${ke.includes("digabung") ? '<button type="button" class="ak-tbl alt" data-gabung="1">Cari masalah serupa</button>' : ""}</p>
      <div id="kmmSaran"></div><p class="km-catat" id="kmmCatat" hidden></p></div></section>`;
  }
  async function bukaLembar(id) {
    dipilih = id; lembar = null;
    const kepalaHtml = (judul, sub) => `<div class="ak-dkepala km-kepala"><div class="ak-dk-atas"><div class="ak-nama"><h2 id="kmSJudul">${esc(judul)}</h2><p>${esc(sub)}</p></div></div></div>`;
    let isi = null, terisi = false;
    KM.bukaSheet("masalah", kepalaHtml("Memuat masalah", ""), () => { terisi = true; return isi ?? '<div class="ak-hantu"></div>'; });
    await Promise.resolve();   // baris sudah dimuat bersama daftar; lembar tidak mengambil ulang
    const m = baris.get(id) || null;
    if (dipilih !== id || $("kmSheet").hidden) return;
    $("kmSIsi").querySelector(".ak-dkepala").outerHTML = m ? kepalaHtml(m.judul, namaKab(m.kab4)) : kepalaHtml("Masalah", "");
    lembar = m; isi = m ? ringkasHtml(m) + nilaiHtml(m) : kosongHtml("Masalah", "Lembar masalah gagal dimuat.");
    if (terisi) $("kmSTubuh").innerHTML = isi;
  }

  const formHtml = () => `<form class="km-form km-grid2" id="kmmForm" novalidate>
    ${staf() ? `<div class="km-f"><span>Kab/kota</span>${KM.htmlPilih("kmmFKab", IK.daerah, "Cari kab/kota")}</div>` : ""}
    ${pilih("Bahaya", BAHAYA.map(x => [x[0], x[1]]), "", "")}${pilih("Aspek", ASPEK.map(x => [x[0], x[0] + " " + x[1]]), "", "")}
    <label class="km-f km-lebar"><span>Judul, 5 sampai 120 huruf</span><input name="judul" maxlength="120" required></label>
    <label class="km-f km-lebar"><span>Uraian, 50 sampai 2.000 huruf</span><textarea name="uraian" rows="5" maxlength="2000" required></textarea></label>
    <label class="km-f km-lebar"><span>Dampak yang dirasakan</span><textarea name="dampak" rows="3" maxlength="1000"></textarea></label>
    <label class="km-f km-lebar"><span>Yang pernah dicoba</span><textarea name="pernah" rows="3" maxlength="1000"></textarea></label>
    <fieldset class="km-f km-lebar"><legend>Kebutuhan</legend><div class="km-pilgrid">${KEB.map(([k, l]) => `<label class="km-cekbox"><input type="checkbox" name="keb" value="${k}"> ${esc(l)}</label>`).join("")}</div></fieldset>
    <div class="km-f"><button class="ak-tbl" type="submit">Kirim masalah</button></div><p class="km-catat" id="kmmFCatat" hidden></p></form>`;
  function bukaForm(el) {
    let kab = "";
    KM.bukaSheet("masalah", `<div class="ak-dkepala km-kepala"><div class="ak-dk-atas"><div class="ak-nama"><h2 id="kmSJudul">Ajukan masalah</h2><p>Masalah yang belum tercatat otomatis</p></div></div></div>`, () => formHtml());
    let coba = 0;
    const pasang = async () => {
      const f = $("kmmForm"); if (!f) { if (!$("kmSheet").hidden && ++coba < 30) setTimeout(pasang, 60); return; }
      if (staf()) { await ambilKode(); const opsi = () => Object.entries(kode).map(([k, v]) => [k, v.nama]).sort((a, b) => a[1].localeCompare(b[1], "id")); KM.pasangPilih("kmmFKab", {opsi, nilai: () => kab, pilih: v => { kab = v; }, semua: "Pilih kab/kota"}); }
      f.onsubmit = async e => {
        e.preventDefault(); const tb = f.querySelector("button[type=submit]"), c = $("kmmFCatat"); if (tb.disabled) return;
        const o = {bahaya: f.elements.Bahaya.value, aspek: f.elements.Aspek.value, judul: f.elements.judul.value.trim(), uraian: f.elements.uraian.value.trim(), dampak: f.elements.dampak.value.trim() || null, pernah: f.elements.pernah.value.trim() || null};
        const keb = [...f.querySelectorAll("input[name=keb]:checked")].map(x => x.value); if (keb.length) o.kebutuhan = keb;
        if (staf()) { if (!kab) return catat(c, "Pilih kab/kota.", false); o.kab4 = kab; }
        if (o.judul.length < 5) return catat(c, "Judul minimal 5 huruf.", false);
        if (o.uraian.length < 50) return catat(c, "Uraian minimal 50 huruf.", false);
        tb.disabled = true; catat(c, "Memproses…", true);
        const r = await kirim("masalah", o); tb.disabled = false;
        if (!r.ok) return catat(c, r.pesan, false);
        catat(c, "Masalah terkirim dan menunggu telaah staf.", true); f.reset(); hitung = {}; if (bacaSaja()) { muatDaftar(); hitungStatus(); }
      };
    };
    nantiPasang(pasang);
  }
  const nantiPasang = f => KM.nanti(f);

  function pasangSheet(el) {
    let sedang = false;
    const sh = $("kmSIsi");
    sh.onclick = async e => {
      const ke = e.target.closest("[data-ke]"), gb = e.target.closest("[data-gabung]"), pk = e.target.closest("[data-induk]"), c = $("kmmCatat");
      const m = lembar; if (!m) return;
      if (gb && !gb.disabled) {
        gb.disabled = true; $("kmmSaran").innerHTML = '<div class="ak-hantu"></div>';
        const j = await KM.ambil(`masalah/${encodeURIComponent(m.id)}/saran-gabung`); gb.disabled = false;
        if (dipilih !== m.id) return;
        $("kmmSaran").innerHTML = !j ? '<p class="km-catat">Saran gagal dimuat.</p>' : j.saran.length ? `<ul class="km-cek">${j.saran.map(s => `<li><b>${esc(s.judul)}</b><span>${esc(namaKab(s.kab4))}, skor ${s.skor == null ? "–" : esc(skor2(s.skor))}, kemiripan ${esc(skor2(s.jaccard))}</span><button type="button" class="ak-tbl alt" data-induk="${esc(s.id)}">Gabungkan ke sini</button></li>`).join("")}</ul>` : "<p>Tidak ada masalah serupa.</p>";
      }
      const kePost = async (b, tb) => {
        if (sedang) return; sedang = true; const semua = sh.querySelectorAll("button[data-ke],button[data-induk]"); semua.forEach(x => { x.disabled = true; }); catat(c, "Memproses…", true);
        const r = await kirim(`masalah/${encodeURIComponent(m.id)}/status`, b); sedang = false; semua.forEach(x => { x.disabled = false; });
        if (!r.ok) return catat(c, r.pesan, false);
        catat(c, "Tersimpan.", true); KM.tutupSheet(); muatDaftar(); hitungStatus();
      };
      if (pk) return kePost({ke: "digabung", induk_id: pk.dataset.induk}, pk);
      if (ke) {
        const b = {ke: ke.dataset.ke, alasan: $("kmmAlasan").value.trim() || null};
        if (b.ke === "tervalidasi") { const v = NILAI.map(([k]) => [k, sh.querySelector(`[data-n="${k}"]`).value]); if (v.some(x => x[1] === "")) return catat(c, "Pilih nilai 0 sampai 3 untuk keempat unsur.", false); b.nilai = Object.fromEntries(v.map(([k, x]) => [k, +x])); }
        if (b.ke === "ditolak" && (b.alasan || "").length < 5) return catat(c, "Isi alasan penolakan, minimal 5 huruf.", false);
        return kePost(b, ke);
      }
    };
  }

  KM.tampilan.masalah = {
    async bangun(el) {
      rangka(el); pasangSheet(el);
      const ubah = (id, k) => $(id).addEventListener("change", e => { S[k] = e.target.value; hal = 1; muatDaftar(); });
      ubah("kmmStatus", "status"); ubah("kmmKelas", "kelas"); ubah("kmmB", "b"); ubah("kmmA", "a"); ubah("kmmSumber", "sumber");
      await ambilKode();
      KM.pasangPilih("kmmKab", {opsi: () => Object.entries(kode).map(([k, v]) => [k, v.nama]).sort((a, b) => a[1].localeCompare(b[1], "id")), nilai: () => S.kab4, pilih: v => { S.kab4 = v; hal = 1; muatDaftar(); }, semua: "Semua kab/kota"});
      el.addEventListener("click", e => {
        const h = e.target.closest("button[data-h]"), k = e.target.closest("button[data-id]");
        if (h && !h.disabled) { hal = +h.dataset.h; muatDaftar(); }
        if (k) bukaLembar(k.dataset.id);
        if (e.target.closest("#kmmAju")) bukaForm(el);
      });
      await muatDaftar(); hitungStatus();
    },
    angka,
  };
})();
