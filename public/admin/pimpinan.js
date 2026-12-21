/* Layar Pimpinan (/admin/pimpinan): satu layar lintas sistem, dirakit di peramban dari API admin dan JSON yang SUDAH ada, ditambah satu rute baru untuk kartu Respons laporan warga (GET /api/lapor/respons, profil-bpbd PF-08).
   Tiap kartu dimuat sendiri-sendiri: kartu yang gagal menjadi "belum ada data", kartu lain tetap tampil. Angka pipeline tidak dihitung ulang di sini;
   kejadian dan tingkat per bencana dibaca lewat /bnpb/ringkas_bencana.js (dipakai juga oleh /sitrep). CSP admin: tanpa skrip/gaya inline, semua teks lewat esc(). */
(() => {
  const {esc} = Admin;   // public/admin/bersama.js
  const app = document.getElementById("app"), aksiJudul = document.getElementById("aksiJudul");
  const ID = new Intl.NumberFormat("id-ID", {maximumFractionDigits: 1}), N0 = new Intl.NumberFormat("id-ID", {maximumFractionDigits: 0});
  const svg = d => `<svg viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
  const IK = {
    api: svg('<path d="M12 3c1 3 5 5 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-5 1-9z"/>'), peta: svg('<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>'),
    rapor: svg('<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>'), bahaya: svg('<path d="M12 3 2 20h20z"/><path d="M12 10v5M12 18v.5"/>'), orang: svg('<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>'),
    pesan: svg('<path d="M21 12a8 8 0 0 1-11.5 7.2L4 20l1-4.5A8 8 0 1 1 21 12z"/>'), uang: svg('<circle cx="12" cy="12" r="9"/><path d="M9 9.5c0-1.2 1.3-2 3-2s3 .8 3 2-1.3 1.8-3 2-3 .8-3 2 1.3 2 3 2 3-.8 3-2"/>'),
    lonceng: svg('<path d="M6 9a6 6 0 0 1 12 0c0 6 2 7 2 7H4s2-1 2-7z"/><path d="M10 20a2 2 0 0 0 4 0"/>'), perisai: svg('<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>'),
    naik: svg('<path d="M12 19V5M5 12l7-7 7 7"/>'), turun: svg('<path d="M12 5v14M19 12l-7 7-7-7"/>'), tetap: svg('<path d="M5 12h14"/>'), ok: svg('<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>'),
    waktu: svg('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'), buka: svg('<path d="M7 17 17 7M9 7h8v8"/>'), cetak: svg('<path d="M6 9V3h12v6M6 18H4v-7h16v7h-2M7 14h10v7H7z"/>'), info: svg('<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>'),
  };
  const WARNA = {ok: "var(--c4)", bahaya: "var(--c1)", tunggu: "var(--c3)", info: "var(--c5)"};
  const pil = (teks, ikon, ton, warna) => `<span class="pm-pil" data-w="${esc(warna || WARNA[ton || "info"])}">${ikon ? IK[ikon] : ""}${esc(teks)}</span>`;
  const kosong = (t = "Belum ada data.") => `<p class="pm-kosong">${IK.info}${esc(t)}</p>`;
  const DB = Admin.dasbor;   // kit dashboard bersama (bersama.js)
  const ukur = (nilai, label, ton, ikon = "grafik") => DB.ubin({ikon, label, nilai, ket: " ", warna: ton === "bahaya" ? "merah" : ton === "tunggu" ? "oranye" : ""}).outerHTML;
  /* angka perkiraan dibulatkan agar tidak berpresisi palsu: 8.528.782 -> "8,5 juta", 260.002 -> "260 ribu" */
  const kira = n => n >= 1e6 ? ID.format(Math.round(n / 1e5) / 10) + " juta" : n >= 1e5 ? N0.format(Math.round(n / 1e3)) + " ribu" : n >= 1e3 ? ID.format(Math.round(n / 100) / 10) + " ribu" : N0.format(n);
  const rp = n => n >= 1e12 ? "Rp" + ID.format(Math.round(n / 1e11) / 10) + " triliun" : n >= 1e9 ? "Rp" + (n >= 1e11 ? N0.format(Math.round(n / 1e9)) : ID.format(Math.round(n / 1e8) / 10)) + " miliar" : "Rp" + N0.format(Math.round(n / 1e6)) + " juta";
  const jam = ms => { const j = Math.floor(ms / 36e5); return j < 48 ? `${N0.format(j)} jam` : `${N0.format(Math.floor(j / 24))} hari`; };
  const wib = t => new Date(t).toLocaleTimeString("id-ID", {timeZone: "Asia/Jakarta", hour: "2-digit", minute: "2-digit", hour12: false}).replace(".", ":") + " WIB";
  const dummy = () => false  /* tanpa data dummy, pemilik 11 Nov 2026; dulu localStorage pm_dummy */, dq = () => dummy() ? "?dummy=1" : "";

  /* ---------- pengambilan: kegagalan jadi {g}, tidak melempar ---------- */
  const api = async (u, nama) => { try { return {j: await Admin.ambil(u, nama)}; } catch (e) { return {g: e.message}; } };
  const statis = u => fetch(u, {cache: "no-cache"}).then(r => r.ok ? r.json() : null).catch(() => null);
  const muatSkrip = u => new Promise(ok => { const s = document.createElement("script"); s.src = u; s.onload = s.onerror = ok; document.head.append(s); });

  /* ---------- kerangka kartu ---------- */
  const KARTU = [
    ["sit", "Situasi per bencana", "api", "/bnpb/sitrep", "pm-penuh"], ["pri", "Prioritas dampak hari ini", "peta", "/bnpb/risiko", "pm-4"], ["rap", "Rapor BPBD: skor terendah", "rapor", "/admin/meja", "pm-5"],
    ["bhy", "Tanda bahaya lintas meja", "bahaya", "/admin/meja", "pm-3"], ["rel", "Relawan", "orang", "/admin/relawan", "pm-b3"], ["aln", "Alun-alun", "pesan", "/admin/alun", "pm-b3 pm-lebar"],
    ["keb", "Kebutuhan 30 hari", "uang", "/bnpb/kebutuhan", "pm-b3"], ["png", "Pengingat terbuka", "lonceng", "/admin/pengingat", "pm-b3"], ["rsp", "Respons laporan warga", "pesan", "/lapor/meja", "pm-5"], ["dmp", "Dampak peringatan", "lonceng", "/bnpb/dalops#dampak", "pm-b3"]];
  const kartuHtml = ([id, judul, ik, href, kls]) => `<section class="ex ex-std db-std pm-k ${kls}" id="k_${id}" aria-label="${esc(judul)}"><header class="ex-hd"><div class="ex-jd"><h3>${IK[ik]}${esc(judul)}</h3><a class="pm-buka" href="${esc(href)}" aria-label="Buka ${esc(judul)}">Rincian${IK.buka}</a></div></header><div class="ex-bd pm-isi"><p class="pm-kosong">Memuat…</p></div></section>`;
  const isi = (id, html) => { const e = document.querySelector(`#k_${id} .pm-isi`); if (!e) return; e.innerHTML = html; e.querySelectorAll("[data-w]").forEach(x => x.style.setProperty("--w", x.dataset.w)); };
  const tabel = (kolom, baris) => `<div class="db-tabel-wadah"><table class="ex-tabel db-tabel"><thead><tr>${kolom.map(k => `<th scope="col">${esc(k)}</th>`).join("")}</tr></thead><tbody>${baris.join("")}</tbody></table></div>`;

  /* ---------- 1. situasi ---------- */
  async function situasi() {
    const [reg, gunung] = await Promise.all([statis("/bencana.json"), statis("/banjir/data/gunungapi_status.json")]);
    if (!reg) return isi("sit", kosong("Daftar bencana belum bisa dimuat."));
    const K = RingkasBencana.KONFIG, lap = {};
    await Promise.all((reg.bencana || []).filter(b => K[b.id] && K[b.id].t !== "gunung").map(async b => { lap[b.id] = await statis(K[b.id].u); }));
    const baris = RingkasBencana.kejadian(reg, lap, gunung, "");
    isi("sit", `<div class="pm-sit">${baris.map(r => {
      const titik = `<i class="pm-titik" data-w="${esc(r.b.warna || "#4f8fc4")}"></i>`;
      if (r.belum) return `<div class="pm-bc muda"><h3>${titik}${esc(r.b.nama)}</h3><p class="pm-kosong">${esc(r.belum)}</p></div>`;
      const tren = r.ubah.ikon ? `<span class="pm-tren ${r.ubah.kelas || ""}">${IK[r.ubah.ikon]}${esc(r.ubah.t)}</span>` : "";
      return `<div class="pm-bc"><h3>${titik}${esc(r.b.nama)}</h3><div class="pm-angka"><b>${esc(RingkasBencana.F(r.angka, r.utama?.desimal | 0))}</b><small>${esc(r.satuan || "")}</small></div>
        <div class="pm-bc-baris">${r.tingkat ? pil(r.tingkat.nama, "perisai", null, r.tingkat.warna) : `<span class="pm-redup">tanpa tingkat</span>`}${tren}</div></div>`;
    }).join("")}</div>`);
  }

  /* ---------- 2. prioritas dampak ---------- */
  async function prioritas() {
    const d = await statis("/banjir/data/risiko_prioritas.json");
    if (!d?.ringkas) return isi("pri", kosong());
    const r = d.ringkas, atas = (d.kec || []).slice(0, 5);
    isi("pri", `<div class="db-ubin-grid db-ubin-baris">${ukur(N0.format(r.kecamatan), "kecamatan", "", "peta")}${ukur("±" + kira(r.jiwa), "jiwa", "", "orang")}</div>
      <div class="pm-pils">${pil(d.label || "indeks komposit, belum diuji balik", "info", "tunggu")}${d.usang ? pil("data lama", "waktu", "bahaya") : ""}</div>
      ${atas.length ? tabel(["Kecamatan", "Bahaya", "Jiwa"], atas.map(k => `<tr><td data-label="Kecamatan"><b>${esc(k.kec)}</b><small>${esc(k.kab)}</small></td><td data-label="Bahaya">${esc(k.utama_nama)}</td><td data-label="Jiwa" class="n">±${esc(kira(k.dampak ?? k.pend))}</td></tr>`)) : kosong("Tidak ada kecamatan yang memenuhi syarat hari ini.")}`);
  }

  /* ---------- respons laporan warga per BPBD (PF-08, K12): median dan p90 menit dari laporan masuk ke dilihat dan ditangani; tanpa peringkat; kurang dari 5 laporan = belum cukup data ---------- */
  async function respons(bulan = "") {
    const {j, g} = await api("/api/lapor/respons" + (bulan ? "?bulan=" + bulan : ""), "Respons laporan");
    /* pemilih bulan bawaan peramban (LB-13, K8): kosong = 30 hari terakhir; ganti bulan hanya memuat ulang kartu ini, tanpa kerja berat di klik */
    const pilih = `<label class="pm-bulan">Bulan <input type="month" id="rsp_bln" value="${esc(bulan)}" min="2020-01" max="${new Date().toISOString().slice(0, 7)}"></label>`, tampil = html => { isi("rsp", pilih + html); const e = document.getElementById("rsp_bln"); if (e) e.onchange = () => respons(e.value); };
    if (g || !j) return tampil(kosong(g?.includes("belum diaktifkan") ? "Meja laporan belum diaktifkan." : "Belum ada data."));
    if (!j.bpbd.length) return tampil(kosong(bulan ? `Belum ada laporan warga pada ${esc(bulan)}.` : `Belum ada laporan warga dalam ${N0.format(j.jendela_hari)} hari terakhir.`));
    /* dibulatkan ke 5 menit (angka mesin, bukan janji layanan); jam bila 60 menit atau lebih; p90 hanya bila sampel paling sedikit 20 */
    const lima = m => { const r = Math.max(5, Math.round(m / 5) * 5); return r >= 60 ? `${N0.format(Math.floor(r / 60))} jam${r % 60 ? " " + (r % 60) + " menit" : ""}` : `${r} menit`; };
    const mp = x => x ? `${lima(x.median)} / ${x.n >= 20 ? lima(x.p90) : "sampel sedikit"}` : "–";
    tampil(`<div class="pm-pils">${pil(j.bulan ? `bulan ${esc(j.bulan)}` : `${N0.format(j.jendela_hari)} hari terakhir`, "info", "info")}${pil(`paling sedikit ${N0.format(j.ambang)} laporan per BPBD`, "info", "tunggu")}</div>
      ${tabel(["BPBD", "Laporan", "Dilihat (median / p90)", "Ditangani (median / p90)"], j.bpbd.map(b => b.cukup
        ? `<tr><td data-label="BPBD"><b>${esc(b.wilayah)}</b></td><td data-label="Laporan" class="n">${N0.format(b.laporan)}</td><td data-label="Dilihat" class="n">${mp(b.dilihat)}${b.belum_dilihat ? `<small>${N0.format(b.belum_dilihat)} belum dilihat</small>` : ""}</td><td data-label="Ditangani" class="n">${mp(b.ditangani)}${b.belum_diambil ? `<small>${N0.format(b.belum_diambil)} belum diambil</small>` : ""}</td></tr>`
        : `<tr><td data-label="BPBD"><b>${esc(b.wilayah)}</b></td><td data-label="Laporan" class="n">${N0.format(b.laporan)}</td><td colspan="2" data-label="Respons">belum cukup data</td></tr>`))}`);
  }

  /* ---------- Dampak peringatan (DP-16): hitung dari status.json publik; angka tidak dihitung ulang, hanya dihitung kab dan dijumlah per kab yang sama bahaya tertinggi ---------- */
  async function dampak() {
    const [st, rg] = await Promise.all([statis("/api/dampak-peringatan/status"), statis("/api/dampak-peringatan/ringkas")]);
    if (!st || st.belum_terukur || !st.kab) return isi("dmp", kosong("Status prakiraan belum terukur."));
    /* kab dihitung sekali meski beberapa bahaya; tingkat tertinggi lintas bahaya; Siaga = 2, Awas = 3; Normal tanpa umpan segar bukan angka */
    const tinggi = Object.entries(st.kab).filter(([k]) => /^\d{4}$/.test(k)).map(([k, v]) => [k, Math.max(-1, ...Object.values(v?.status || {}).map(e => Number.isInteger(e?.s) ? e.s : -1))]).filter(([, s]) => s >= 2);
    const jiwa = tinggi.map(([k]) => Object.values(rg?.kab?.[k]?.bahaya || {}).map(b => b?.penduduk_area_peringatan?.dukcapil).filter(Number.isFinite)).map(a => a.length ? Math.max(...a) : null);
    const ada = rg && !rg.belum_terukur && jiwa.length && jiwa.every(x => x != null), total = ada ? jiwa.reduce((a, b) => a + b, 0) : null;
    const hip = st.boleh_tampil === true || (st.boleh_tampil && typeof st.boleh_tampil === "object" && Object.values(st.boleh_tampil).length && Object.values(st.boleh_tampil).every(v => v === true)) ? "" : pil("hipotesis, belum lulus uji balik", "info", "tunggu");
    isi("dmp", `<div class="db-ubin-grid db-ubin-baris">${ukur(N0.format(tinggi.length), "kab/kota Siaga atau Awas", tinggi.length ? "bahaya" : "ok", "peta")}${ukur(total == null ? (tinggi.length ? "belum terukur" : "0") : "±" + kira(Math.round(total)), "penduduk di area peringatan", "", "orang")}</div>
      <div class="pm-pils">${hip}${pil("perkiraan, satu sumber Dukcapil", "info", "info")}</div>`);
  }

  /* ---------- 3. rapor BPBD ---------- */
  async function rapor() {
    const {j, g} = await api("/api/meja/rapor" + dq(), "Rapor BPBD");
    if (g || !j) return isi("rap", kosong(g?.includes("belum diaktifkan") ? "Meja Kerja belum diaktifkan." : "Belum ada data."));
    const PV = RingkasBencana.PROV, ada = (j.kab || []).filter(k => k.skor != null), rendah = [...ada].sort((a, b) => a.skor - b.skor || a.kab.localeCompare(b.kab)).slice(0, 10);
    if (!rendah.length) return isi("rap", kosong("Belum ada kabupaten yang punya skor."));
    isi("rap", `<div class="pm-pils">${pil(`${N0.format(ada.length)} kabupaten bernilai`, "rapor", "info")}${pil("indeks komposit, bobot sementara, belum diuji balik", "info", "tunggu")}</div>
      ${tabel(["Kabupaten", "Skor", "Respons median", "Regu aktif"], rendah.map(k => `<tr><td data-label="Kabupaten"><b>${esc(k.kab)}</b><small>${esc(PV[k.prov] || k.prov)}</small></td><td data-label="Skor" class="n">${N0.format(k.skor)}</td>
        <td data-label="Respons median" class="n">${k.respons?.median_menit != null ? ID.format(k.respons.median_menit) + " menit" : "–"}</td><td data-label="Regu aktif" class="n">${k.regu?.terdaftar ? N0.format(k.regu.aktif) + " dari " + N0.format(k.regu.terdaftar) : "–"}</td></tr>`))}`);
  }

  /* ---------- 4. tanda bahaya lintas meja ---------- */
  async function bahaya() {
    const [rk, sp] = await Promise.all([api("/api/meja/rekap" + dq(), "Meja Kerja"), api("/api/meja/spek", "Meja Kerja")]);
    if (rk.g || !rk.j?.per_kab) return isi("bhy", kosong(rk.g?.includes("belum diaktifkan") ? "Meja Kerja belum diaktifkan." : "Belum ada data."));
    const nama = Object.fromEntries((sp.j?.meja || []).map(m => [m.id, m])), baris = [];
    for (const [meja, per] of Object.entries(rk.j.per_kab)) {
      const e = Object.entries(per).filter(([, v]) => v.bahaya > 0).sort((a, b) => b[1].bahaya - a[1].bahaya), n = e.reduce((a, [, v]) => a + v.bahaya, 0);
      if (n) baris.push({meja, n, kab: e.slice(0, 2).map(([k]) => k.split("|")[1]).join(", "), arti: Object.values(nama[meja]?.bahaya || {}).join("; ")});
    }
    baris.sort((a, b) => b.n - a.n);
    const tr = new Set(Object.values(rk.j.tanpa_renkon || {}).flat()).size;
    const total = baris.reduce((a, r) => a + r.n, 0);
    isi("bhy", `<div class="db-ubin-grid db-ubin-baris">${ukur(N0.format(total), "catatan bertanda", total ? "bahaya" : "ok", "waspada")}</div>
      ${baris.length ? `<ul class="pm-daftar">${baris.slice(0, 5).map(r => `<li class="sebaris"><div>${pil(N0.format(r.n), "bahaya", "bahaya")}<b>${esc(nama[r.meja]?.nama || r.meja)}</b></div><small>${esc(r.kab)}</small></li>`).join("")}</ul>` : `<p class="pm-pils">${pil("Tidak ada tanda bahaya", "ok", "ok")}</p>`}
      ${tr ? `<p class="pm-catat">${IK.info}${N0.format(tr)} kabupaten belum punya rencana kontinjensi berlaku.</p>` : ""}`);
  }

  /* ---------- 5. relawan ---------- */
  async function relawan() {
    const [rg, pm] = await Promise.all([api("/api/relawan/ringkas" + dq(), "Relawan"), api("/api/relawan/admin/permintaan", "Relawan")]);
    if (rg.g && pm.g) return isi("rel", kosong(rg.g.includes("belum diaktifkan") ? "Relawan belum diaktifkan." : "Belum ada data."));
    const R = rg.j, buka = (pm.j?.permintaan || []).filter(p => p.status === "buka" && (dummy() || !p.dummy));
    const kurang = buka.reduce((a, p) => a + Math.max(0, (p.dibutuhkan || 0) - (p.ditugaskan || 0)), 0);
    isi("rel", `<div class="db-ubin-grid db-ubin-baris">${R ? ukur(N0.format(R.siap_tugas), "siap tugas", "", "orang") + ukur(N0.format(R.bertugas), "bertugas", "", "staf") : ""}${pm.j ? ukur(N0.format(buka.length), "permintaan terbuka", buka.length ? "tunggu" : "", "berkas") : ""}</div>
      ${pm.j && buka.length ? `<p class="pm-catat">${IK.info}Masih kurang ${N0.format(kurang)} orang dari kebutuhan permintaan terbuka.</p><ul class="pm-daftar">${buka.slice(0, 2).map(p => `<li><b>${esc(p.judul)}</b><small>${esc(p.kab)}</small></li>`).join("")}</ul>` : ""}`);
  }

  /* ---------- 6. alun-alun (AT-12): dari rekap berkas R2 lewat GET /api/alun/rekap; angka tidak dihitung ulang di sini ---------- */
  const ALUN_KOLOM = [["prov", "Provinsi"], ["kebutuhan_terbuka", "Terbuka"], ["lama_tak_terjawab", "Lama tak terjawab"], ["terjawab", "Terjawab"], ["belum_di_buku_besar", "Belum ada di Buku Besar"]];
  const hitung = v => v == null ? "–" : typeof v === "number" ? N0.format(v) : String(v);   // kosong tetap "–", bukan 0
  const median = v => typeof v === "number" ? (v < 1 ? `${N0.format(Math.round(v * 60))} menit` : jam(v * 36e5)) : v == null ? "–" : String(v);   // "belum cukup data" tampil apa adanya
  const bagian = t => !t || t.bagian == null ? "–" : typeof t.bagian === "number" ? ID.format(t.bagian) + " persen" : String(t.bagian);
  const tglWib = t => new Date(t).toLocaleString("id-ID", {timeZone: "Asia/Jakarta", day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit", hour12: false}).replace(".", ":") + " WIB";
  const alunTabel = (prov, urut, arah) => {
    const PV = RingkasBencana.PROV, nilai = (r, k) => k === "prov" ? (PV[r.k] || r.k) : k === "terjawab" ? (typeof r.u.terjawab?.bagian === "number" ? r.u.terjawab.bagian : -1) : (typeof r.u[k] === "number" ? r.u[k] : -1);
    const baris = Object.entries(prov).map(([k, u]) => ({k, u})).sort((x, y) => { const a = nilai(x, urut), b = nilai(y, urut); return (typeof a === "string" ? a.localeCompare(b, "id") : a - b) * arah; });
    return `<div class="db-tabel-wadah"><table class="ex-tabel db-tabel"><thead><tr>${ALUN_KOLOM.map(([k, n]) => `<th scope="col" aria-sort="${k === urut ? (arah > 0 ? "ascending" : "descending") : "none"}"><button type="button" class="pm-urut" data-urut="${k}">${esc(n)}</button></th>`).join("")}</tr></thead><tbody>${baris.map(r =>
      `<tr><td data-label="Provinsi"><b>${esc(PV[r.k] || r.k)}</b></td><td data-label="Terbuka" class="n">${hitung(r.u.kebutuhan_terbuka)}</td><td data-label="Lama tak terjawab" class="n">${hitung(r.u.lama_tak_terjawab)}</td><td data-label="Terjawab" class="n">${esc(bagian(r.u.terjawab))}</td><td data-label="Belum ada di Buku Besar" class="n">${hitung(r.u.belum_di_buku_besar)}</td></tr>`).join("")}</tbody></table></div>`;
  };
  async function alun() {
    const {j, g} = await api("/api/alun/rekap?tingkat=ringkas", "Rekap alun-alun");
    if (g || !j?.tersedia || !j.nasional) return isi("aln", kosong("Rekap belum tersedia."));
    const n = j.nasional, t = n.tamu || {}, lama = j.lama || !(Date.parse(j.dihitung) > 0);
    const tamu = `<p class="pm-catat">${IK.info}Kiriman tanpa akun: ${hitung(t.kebutuhan_terbuka)} terbuka, ${hitung(t.lama_tak_terjawab)} lama tak terjawab, waktu respons ${esc(median(t.respons_median_jam))}, terjawab ${esc(bagian(t.terjawab))}.</p>`;
    let urut = "prov", arah = 1;
    const gambar = () => {
      isi("aln", `<div class="db-ubin-grid db-ubin-baris">${ukur(hitung(n.kebutuhan_terbuka), "kebutuhan terbuka", "", "lonceng")}${ukur(hitung(n.lama_tak_terjawab), "lama tak terjawab", n.lama_tak_terjawab ? "bahaya" : "", "jam")}${ukur(median(n.respons_median_jam), "waktu respons, median 7 hari", "", "waktu")}${ukur(bagian(n.terjawab), "terjawab, 7 hari", "", "orang")}</div>
        ${tamu}${alunTabel(j.prov || {}, urut, arah)}
        <div class="pm-pils">${pil("Rekap " + tglWib(j.dihitung), "waktu", lama ? "tunggu" : "info")}${lama ? pil("rekap lebih dari 36 jam", "waktu", "bahaya") : ""}</div>`);
      document.querySelector("#k_aln .pm-isi").onclick = e => { const b = e.target.closest("[data-urut]"); if (!b) return; arah = b.dataset.urut === urut ? -arah : 1; urut = b.dataset.urut; gambar(); };
    };
    gambar();
  }

  /* ---------- 7. kebutuhan 30 hari ---------- */
  async function kebutuhan() {
    const d = await statis("/banjir/data/kebutuhan_musim.json"), a = d?.nasional?.["rata|30"];
    if (!a || a.rp_rendah == null) return isi("keb", kosong());
    const el = d.nasional["analog|30"];
    isi("keb", `<p class="pm-rentang"><b>${esc(rp(a.rp_rendah))}</b> sampai <b>${esc(rp(a.rp_tinggi))}</b></p>
      <div class="pm-pils">${pil(d.label || "perkiraan, belum diuji balik", "info", "tunggu")}</div>
      <ul class="pm-daftar"><li><b>Penduduk terdampak asap</b><small>±${esc(kira(a.terdampak))} jiwa</small></li>
      ${el?.rp_rendah != null ? `<li><b>Bila mirip tahun El Nino</b><small>${esc(rp(el.rp_rendah))} sampai ${esc(rp(el.rp_tinggi))}</small></li>` : ""}</ul>`);
  }

  /* ---------- 8. pengingat (endpoint dibuat agen lain: 404/503 = sembunyikan kartu) ---------- */
  async function pengingat() {
    const {j, g} = await api("/api/pengingat/admin" + dq(), "Pengingat");
    if (g) { if (/404|belum diaktifkan/.test(g)) return document.getElementById("k_png")?.remove(); return isi("png", kosong()); }
    const semua = Array.isArray(j) ? j : j.antrean || j.pengingat || j.daftar || [], tutup = ["terkirim", "dikirim", "selesai", "ditolak", "dilewati", "dibatalkan"];
    const t = semua.filter(x => !tutup.includes(x.status) && (dummy() || !x.dummy));
    isi("png", `<div class="db-ubin-grid db-ubin-baris">${ukur(N0.format(t.length), "menunggu kamu", t.length ? "tunggu" : "ok", "lonceng")}</div>
      ${t.length ? `<ul class="pm-daftar">${t.slice(0, 2).map(x => `<li><b>${esc(x.judul || x.pesan || x.jenis || "Pengingat")}</b><small>${esc([x.kab, x.jenis].filter(Boolean).join(", "))}</small></li>`).join("")}</ul>` : `<p class="pm-pils">${pil("Tidak ada yang menunggu", "ok", "ok")}</p>`}`);
  }

  /* tanpa data dummy dan tanpa tombol 🧪/🧹 (pemilik 11 Nov 2026) */
  aksiJudul.innerHTML = `<button class="adm-tombol" data-cetak="1" title="Cetak satu halaman A4 lanskap" aria-label="Cetak">${IK.cetak}Cetak</button>`;
  aksiJudul.addEventListener("click", e => { if (e.target.closest("[data-cetak]")) window.print(); });

  /* ---------- mulai ---------- */
  app.className = "adm-isi pm";
  DB.tumpuk(app);
  app.innerHTML = `<p class="pm-kop-cetak">Layar Pimpinan, Centurisk97, Ruang Koordinasi</p>
    <div class="pm-grid">${KARTU.slice(0, 4).map(kartuHtml).join("")}<div class="pm-baris3">${KARTU.slice(4).map(kartuHtml).join("")}</div></div>
    <div class="pm-bar"><p id="pmWaktu" class="pm-redup"></p>${dummy() ? pil("memuat data dummy", "info", "tunggu") : ""}<p id="pmPesan" class="pm-pesan" role="status"></p></div>`;
  document.getElementById("pmWaktu").textContent = "Diperbarui " + wib(Date.now());
  Promise.all([muatSkrip("/bnpb/ringkas_bencana.js?v=1"), muatSkrip("/inti/nanti.js")]).then(() => {
    const kerja = {sit: situasi, pri: prioritas, rap: rapor, bhy: bahaya, rel: relawan, aln: alun, keb: kebutuhan, png: pengingat, rsp: respons, dmp: dampak};
    for (const [id, f] of Object.entries(kerja)) { const jalan = () => f().catch(() => isi(id, kosong())); window.nanti ? window.nanti(jalan) : jalan(); }   // kartu bermunculan satu per satu; klik tidak menunggu
  });
})();
