/* Kemitraan Kampus, tampilan Kampus (KM-D04): daftar kampus + saring status, lembar kampus (profil, perjanjian, anggota), setujui/tolak kampus (ST),
   setujui/tolak/kode anggota (ST, KK), tambah perjanjian PDF (ST, KK). Data dari /api/kemitraan/kampus[/:id], /perjanjian. Semua teks data lewat esc().
   Belum: bar pakar per rumpun (butuh /api/akademisi/kampus), skor keaktifan (KM-D06), satgas, desa, dampingan (tiket lain). */
(() => {
  "use strict";
  const KM = window.KM, IK = KM.IK, {$, esc, fmt, ikon, kosongHtml, tabelHtml} = KM;
  const STATUS = [["", "Semua"], ["menunggu", "Menunggu"], ["aktif", "Aktif"], ["ditolak", "Ditolak"], ["dicabut", "Dicabut"]];
  const PERAN = {simpul: "Simpul", satelit: "Satelit", mitra: "Mitra"};
  const JENIS = {mou_payung: "MoU payung", mou_kampus: "MoU kampus", pks_pendampingan: "PKS pendampingan", pks_satgas: "PKS satgas", lainnya: "Lainnya"};
  const STATUS_MOU = {belum: "Belum ada", aktif: "Aktif", segera_habis: "Segera habis", habis: "Habis"};
  const STATUS_AG = {terdaftar: "Menunggu", diverifikasi: "Disetujui", siap_tugas: "Siap tugas", ditugaskan: "Ditugaskan", bertugas: "Bertugas", selesai: "Selesai", ditolak: "Ditolak", nonaktif: "Nonaktif"};
  const staf = () => ["SA", "ST"].includes(KM.peran);
  let L = null, saring = "", dipilih = null, lembarId = null;   // L = {total, kampus[]} dari status yang sedang disaring; semuaStat = angka pita
  let hitung = {};

  const angka = () => [[IK.kampus, hitung.aktif ?? null, "Kampus mitra"], [IK.orang, hitung.simpul ?? null, "Simpul"], [IK.waktu, hitung.menunggu ?? null, "Menunggu persetujuan"], [IK.riset, hitung.segera ?? null, "MoU segera habis"]];

  /* POST JSON atau multipart; galat server (pesan Indonesia) dikembalikan apa adanya untuk ditampilkan */
  async function kirim(jalur, badan) {
    const opsi = {method: "POST", credentials: "same-origin", headers: {accept: "application/json"}};
    if (badan instanceof FormData) opsi.body = badan; else { opsi.headers["content-type"] = "application/json"; opsi.body = JSON.stringify(badan); }
    try { const r = await fetch("/api/kemitraan/" + jalur, opsi); const j = await r.json().catch(() => ({})); return r.ok ? {ok: true, j} : {ok: false, pesan: j.galat || j.error || `Gagal (${r.status})`}; }
    catch (e) { return {ok: false, pesan: "Jaringan gagal. Coba lagi."}; }
  }
  const catat = (el, t, ok) => { el.textContent = t; el.className = "km-catat" + (ok ? " ya" : ""); el.hidden = !t; };

  let tokenD = 0;
  const labelStatus = k => STATUS.find(x => x[0] === k)?.[1] || k;
  /* kerangka (segmen, keterangan, wadah daftar) dibangun sekali; filter hanya mengganti isi wadah daftar */
  function rangka(el) {
    const segHtml = STATUS.map(([k, l]) => `<button type="button" data-s="${esc(k)}" aria-pressed="${k === saring}">${esc(l)}</button>`).join("");
    el.innerHTML = `<div class="ak-seg km-kmp-seg" role="group" aria-label="Status kampus">${segHtml}</div>
      <p class="km-ket" id="kmKetK" aria-live="polite"></p><div class="km-kmp-daftar" id="kmKmpDaftar"><div class="ak-hantu"></div><div class="ak-hantu"></div></div>`;
  }
  async function muatDaftar(el) {
    const tk = ++tokenD, w = $("kmKmpDaftar");
    if (w) w.innerHTML = '<div class="ak-hantu"></div><div class="ak-hantu"></div>';
    const j = await KM.ambil("kampus" + (saring ? "?status=" + saring : ""));
    if (tk !== tokenD) return;
    if (!j) { $("kmKmpDaftar").innerHTML = kosongHtml("Kampus", "Daftar kampus gagal dimuat. Muat ulang halaman."); return; }
    L = j;
    if (!saring) {
      const per = j.kampus, mou = per.filter(k => k.status === "aktif");
      hitung = {aktif: mou.length, simpul: mou.filter(k => k.peran === "simpul").length, menunggu: per.filter(k => k.status === "menunggu").length, segera: hitung.segera ?? null};
    }
    tampilDaftar();
    KM.segarPita();
  }
  function tampilDaftar() {
    const kartuHtml = L.kampus.map(k => `<button type="button" class="ak-panel km-kmp" data-id="${esc(k.id)}"><b>${esc(k.nama)}</b><span>${esc(k.singkatan || "")}</span>
      <i class="ak-r">${esc(labelStatus(k.status))}</i>${k.peran ? `<i class="ak-r">${esc(PERAN[k.peran] || k.peran)}</i>` : ""}</button>`).join("") || kosongHtml("Kampus", saring ? "Tidak ada kampus berstatus ini." : "Belum ada kampus terdaftar.");
    $("kmKetK").textContent = `${fmt(L.total)} kampus${saring ? " berstatus " + labelStatus(saring).toLowerCase() : ""}.`;
    $("kmKmpDaftar").innerHTML = kartuHtml;
  }

  /* ---------- lembar kampus ---------- */
  const kv = rows => `<dl class="km-kv">${rows.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${v == null || v === "" ? "–" : esc(v)}</dd></div>`).join("")}</dl>`;
  function profilHtml(k, pic) {
    const web = KM.urlOk(k.web);
    return kv([["Jenis", k.jenis], ["Provinsi", k.prov], ["Kota", k.kota], ["Peran", PERAN[k.peran] || null], ["Mata kuliah kebencanaan dibuka", k.mk_dibuka], ["Dokumen renkon ada sejak", k.renkon_ada], ["Disetujui", k.disetujui ? new Date(k.disetujui).toLocaleDateString("id-ID") : null]])
      + (web ? `<p><a class="ak-tbl alt" href="${esc(web)}" ${KM.LUAR}>Situs kampus</a></p>` : "")
      + (k.pusat_studi?.length ? `<h4>Pusat studi</h4><ul class="km-bukti">${k.pusat_studi.map(x => `<li>${esc(x)}</li>`).join("")}</ul>` : "")
      + (k.fasilitas?.length ? tabelHtml([["Fasilitas"], ["Jenis"], ["Kapasitas", "r"]], k.fasilitas.map(f => [esc(f.nama), esc(f.jenis), fmt(f.kapasitas)])) : "")
      + (pic ? `<h4>Penanggung jawab</h4>${kv([["Nama", pic.nama], ["Jabatan", pic.jabatan]])}` : "");
  }
  function mouHtml(d) {
    const baru = d.perjanjian.map(p => [esc(JENIS[p.jenis] || p.jenis), esc(p.nomor), esc(p.pihak), esc(p.mulai), esc(p.berakhir), `<i class="ak-r">${esc(STATUS_MOU[p.status] || p.status)}</i>`,
      p.ada_berkas ? `<a href="/api/kemitraan/perjanjian/${esc(p.id)}" ${KM.LUAR}>PDF</a>` : "–"]);
    const lama = (d.perjanjian_lama || []).map(p => [esc(p.jenis_perjanjian), esc(p.nomor), "–", esc(p.mulai), esc(p.berakhir), `<i class="ak-r">${esc(STATUS_MOU[p.status] || p.status || "–")}</i>`, "–"]);
    const semua = [...baru, ...lama];
    return semua.length ? tabelHtml([["Jenis"], ["Nomor"], ["Pihak"], ["Mulai"], ["Berakhir"], ["Status"], ["Berkas"]], semua) : '<p class="km-kosong">Belum ada perjanjian tercatat.</p>';
  }
  const formPerjanjian = (id, st) => `<form class="km-form km-grid2" id="kmPjForm" novalidate>
    <label class="km-f"><span>Jenis</span><select name="jenis">${Object.entries(JENIS).filter(([k]) => st || k !== "mou_payung").map(([k, v]) => `<option value="${esc(k)}">${esc(v)}</option>`).join("")}</select></label>
    <label class="km-f"><span>Nomor</span><input name="nomor" maxlength="80" required></label>
    <label class="km-f"><span>Pihak</span><input name="pihak" maxlength="200" required></label>
    <label class="km-f"><span>Mulai</span><input name="mulai" type="date" required></label>
    <label class="km-f"><span>Berakhir</span><input name="berakhir" type="date" required></label>
    <label class="km-f"><span>PDF, maksimal 5 MB</span><input name="berkas" type="file" accept="application/pdf"></label>
    <div class="km-f"><button class="ak-tbl" type="submit">Simpan perjanjian</button></div><p class="km-catat" id="kmPjCatat" hidden></p></form>`;

  function anggotaHtml(d) {
    if (d.anggota_agregat) return tabelHtml([["Unsur"], ["Jumlah", "r"]], Object.entries(d.anggota_agregat).map(([u, n]) => [esc(u), typeof n === "number" ? fmt(n) : esc(n)]));
    if (!d.anggota?.length) return '<p class="km-kosong">Belum ada anggota.</p>';
    return `<label class="km-f"><span>Alasan bila menolak anggota</span><input id="kmAlasanAg" maxlength="300"></label><div class="km-kmp-ag">${d.anggota.map(a => `<div class="ak-panel km-kmp-a"><b>${esc(a.nama)}</b><span>${esc(a.unsur)}${a.prodi ? ", " + esc(a.prodi) : ""}</span><i class="ak-r">${esc(STATUS_AG[a.status] || a.status)}</i>
      ${a.status === "terdaftar" ? `<button type="button" class="ak-tbl" data-ag="setujui" data-rid="${esc(a.id)}">Setujui</button><button type="button" class="ak-tbl alt" data-ag="tolak" data-rid="${esc(a.id)}">Tolak</button>` : ""}
      ${["diverifikasi", "siap_tugas"].includes(a.status) ? `<button type="button" class="ak-tbl alt" data-ag="kode" data-rid="${esc(a.id)}">Terbitkan ulang kode</button>` : ""}</div>`).join("")}</div><p class="km-catat" id="kmAgCatat" hidden></p>`;
  }
  function stafHtml(k) {
    if (!staf()) return "";
    if (k.status === "menunggu") return `<section class="ak-dbagian"><div class="ak-disi"><h3 class="km-t">Keputusan pendaftaran</h3>
      ${k.ada_surat ? `<p><a class="ak-tbl alt" href="/api/kemitraan/kampus/${esc(k.id)}/surat" ${KM.LUAR}>Lihat surat tugas</a></p>` : ""}
      <div class="km-grid2"><label class="km-f"><span>Peran kampus</span><select id="kmPeran">${Object.entries(PERAN).map(([v, l]) => `<option value="${esc(v)}">${esc(l)}</option>`).join("")}</select></label>
      <label class="km-f"><span>Alasan bila ditolak</span><input id="kmAlasan" maxlength="500"></label></div>
      <p><button type="button" class="ak-tbl" data-kp="setujui">Setujui</button> <button type="button" class="ak-tbl alt" data-kp="tolak">Tolak</button></p><p class="km-catat" id="kmKpCatat" hidden></p><div id="kmTautan"></div></div></section>`;
    if (k.status === "aktif") return `<section class="ak-dbagian"><div class="ak-disi"><h3 class="km-t">Tautan atur sandi koordinator</h3>
      <p>Tautan berlaku 72 jam dan tampil sekali. Kirim sendiri lewat WhatsApp atau salin.</p><p><button type="button" class="ak-tbl alt" data-kp="tautan">Buat tautan baru</button></p><p class="km-catat" id="kmKpCatat" hidden></p><div id="kmTautan"></div></div></section>`;
    return "";
  }
  function lembarHtml(d) {
    const k = d.kampus, boleh = ["SA", "ST", "KK"].includes(KM.peran);
    return `<div class="km-kmp-lembar">
      <section class="ak-dbagian"><div class="ak-disi"><h3 class="km-t">Profil kampus</h3>${profilHtml(k, d.pic)}</div></section>
      ${stafHtml(k)}
      <section class="ak-dbagian"><div class="ak-disi"><h3 class="km-t">Perjanjian dan MoU</h3>${mouHtml(d)}${boleh && k.status === "aktif" ? `<h4>Tambah perjanjian</h4>${formPerjanjian(k.id, staf())}` : ""}</div></section>
      <section class="ak-dbagian"><div class="ak-disi"><h3 class="km-t">Anggota</h3>${d.anggota_menunggu ? `<p>${fmt(d.anggota_menunggu)} anggota menunggu persetujuan.</p>` : ""}${anggotaHtml(d)}</div></section></div>`;
  }
  async function bukaLembar(id, el) {
    dipilih = id;
    const kepalaHtml = (judul, sub, lencana) => `<div class="ak-dkepala km-kepala"><div class="ak-dk-atas"><div class="ak-nama"><h2 id="kmSJudul">${esc(judul)}</h2><p>${esc(sub)}</p></div></div>${lencana ? `<div class="ak-pil"><i class="ak-r">${esc(lencana)}</i></div>` : ""}</div>`;
    let isi = null, terisi = false;
    KM.bukaSheet("kampus", kepalaHtml("Memuat kampus", "", ""), () => { terisi = true; return isi ?? '<div class="ak-hantu"></div>'; });
    pasangLembar(el);
    const d = await KM.ambil("kampus/" + encodeURIComponent(id));
    if (dipilih !== id || $("kmSheet").hidden) return;
    const k = d?.kampus;
    $("kmSIsi").querySelector(".ak-dkepala").outerHTML = k ? kepalaHtml(k.nama, k.prov || "", labelStatus(k.status)) : kepalaHtml("Kampus", "", "");
    lembarId = k ? id : null;
    isi = k ? lembarHtml(d) : kosongHtml("Kampus", "Lembar kampus gagal dimuat.");
    if (terisi) $("kmSTubuh").innerHTML = isi;
  }
  const tautanHtml = j => `<p><input class="km-salin" readonly value="${esc(j.tautan)}" aria-label="Tautan atur sandi"></p>${j.wa ? `<p><a class="ak-tbl alt" href="https://wa.me/${esc(String(j.wa).replace(/\D/g, ""))}?text=${esc(encodeURIComponent("Tautan atur sandi Kemitraan Kampus (berlaku 72 jam): " + j.tautan))}" ${KM.LUAR}>Kirim lewat WhatsApp</a></p>` : ""}`;
  const kodeHtml = j => `Kode pribadi, tampil sekali: <b>${esc(j.kode)}</b> <a href="https://wa.me/?text=${esc(encodeURIComponent("Tautan Kemitraan Kampus: " + j.tautan))}" ${KM.LUAR}>Kirim lewat WhatsApp</a>`;
  function pasangLembar(el) {
    const sh = $("kmSIsi");
    sh.onclick = async e => {
      const kp = e.target.closest("[data-kp]"), ag = e.target.closest("[data-ag]");
      if (kp) {
        const id = lembarId, aksi = kp.dataset.kp, c = $("kmKpCatat"); if (!id || kp.disabled) return; kp.disabled = true; catat(c, "Memproses…", true);
        const b = {aksi}; if (aksi === "setujui") b.peran = $("kmPeran").value; if (aksi === "tolak") b.alasan = $("kmAlasan").value.trim();
        const r = await kirim("kampus/" + encodeURIComponent(id), b); kp.disabled = false;
        if (!r.ok) return catat(c, r.pesan, false);
        if (r.j.tautan) $("kmTautan").innerHTML = tautanHtml(r.j);
        catat(c, aksi === "tolak" ? "Pendaftaran ditolak." : "Berhasil. Tautan atur sandi tampil di bawah, sekali ini saja.", true);
        muatDaftar(el);
      }
      if (ag) {
        const id = lembarId, aksi = ag.dataset.ag, c = $("kmAgCatat"); let b = {aksi};
        if (!id || ag.disabled) return;
        if (aksi === "tolak") { const a = $("kmAlasanAg").value.trim(); if (a.length < 3) return catat(c, "Isi alasan penolakan (3 sampai 300 huruf) di kolom alasan.", false); b.alasan = a; }
        ag.disabled = true; catat(c, "Memproses…", true); const r = await kirim(`kampus/${encodeURIComponent(id)}/anggota/${encodeURIComponent(ag.dataset.rid)}`, b); ag.disabled = false;
        if (!r.ok) return catat(c, r.pesan, false);
        if (r.j.kode) { c.hidden = false; c.className = "km-catat ya"; c.innerHTML = kodeHtml(r.j); }
        else catat(c, aksi === "tolak" ? "Anggota ditolak." : "Berhasil.", true);
      }
    };
    sh.onsubmit = async e => {
      const f = e.target.closest("#kmPjForm"); if (!f) return; e.preventDefault();
      const id = lembarId, tb = f.querySelector("button[type=submit]"); if (!id || tb.disabled) return;
      const c = $("kmPjCatat"), o = Object.fromEntries(["jenis", "nomor", "pihak", "mulai", "berakhir"].map(n => [n, f.elements[n].value.trim()]));
      if (!o.nomor || !o.pihak || !o.mulai || !o.berakhir) return catat(c, "Isi nomor, pihak, tanggal mulai dan berakhir.", false);
      if (o.berakhir <= o.mulai) return catat(c, "Tanggal berakhir harus sesudah tanggal mulai.", false);
      const berkas = f.elements.berkas.files[0];
      if (berkas && berkas.size > 5 * 1024 * 1024) return catat(c, "Berkas PDF maksimal 5 MB.", false);
      if (staf() && o.jenis !== "mou_payung") o.institusi_id = id;
      const fd = new FormData(); fd.append("data", JSON.stringify(o)); if (berkas) fd.append("berkas", berkas);
      tb.disabled = true; catat(c, "Mengunggah…", true);
      const r = await kirim("perjanjian", fd);
      tb.disabled = false; catat(c, r.ok ? "Perjanjian tersimpan." : r.pesan, r.ok);
      if (r.ok) bukaLembar(id, el);
    };
  }

  KM.tampilan.kampus = {
    async bangun(el) {
      rangka(el);
      el.addEventListener("click", e => {
        const s = e.target.closest("button[data-s]"), k = e.target.closest("button[data-id]");
        if (s) { saring = s.dataset.s; el.querySelectorAll("button[data-s]").forEach(b => b.setAttribute("aria-pressed", String(b === s))); muatDaftar(el); }
        if (k) bukaLembar(k.dataset.id, el);
      });
      await muatDaftar(el);
      const id = new URLSearchParams(location.search).get("kampus");
      if (id && /^[\w-]{4,40}$/.test(id)) bukaLembar(id, el);
      else if (KM.peran === "KK" && L?.kampus?.length === 1) bukaLembar(L.kampus[0].id, el);
    },
    angka,
  };
})();
