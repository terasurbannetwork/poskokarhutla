/* Kemitraan Kampus, halaman saya untuk anggota kampus (KM-D03, PRD F-D3, DS §5.8, DESAIN-TEKNIS ADR-09).
   Rute yang sudah ada: GET /api/kemitraan/saya (profil anggota), GET dan POST /api/relawan/saya (status, siap tugas, istirahat, hapus data), POST /api/relawan/saya/penugasan/:id (terima atau tolak panggilan),
   semuanya dengan x-kode anggota. Kartu panggilan = penugasan berstatus ditawarkan: Bersedia memanggil aksi terima, Tidak memanggil aksi tolak.
   Belum ada rute: sertifikat per anggota (id sertifikat), lamaran magang (G01), flag mentor yang bisa diubah, panggilan satgas F06 di luar penugasan relawan. Semua teks dari data lewat esc(). */
(() => {
  "use strict";
  const KM = window.KM, S = window.KM_SAYA, {$, esc, kosongHtml, tabelHtml} = KM;
  const UNSUR = {dosen: "Dosen", tendik: "Tenaga kependidikan", mahasiswa: "Mahasiswa", alumni: "Alumni"};
  const STATUS = {terdaftar: "Menunggu verifikasi", diverifikasi: "Terverifikasi", siap_tugas: "Siap tugas", ditugaskan: "Ditugaskan", bertugas: "Sedang bertugas", selesai: "Selesai", ditolak: "Ditolak", nonaktif: "Nonaktif"};
  const TUGAS = {ditawarkan: "Menunggu jawabanmu", diterima: "Kamu terima", ditolak: "Kamu tolak", bertugas: "Sedang bertugas", selesai: "Selesai", dibatalkan: "Dibatalkan"};
  const SAH = {0: "Menunggu validasi", 1: "Sah", 2: "Ditolak"};
  const lama = m => m == null ? "–" : `${(m / 60).toLocaleString("id-ID", {maximumFractionDigits: 1})} jam`;

  async function bangun(el, profil) {
    el.innerHTML = '<div id="syAg"></div>';
    const wadah = $("syAg");

    async function muat() {
      const r = await S.api("GET", "/api/relawan/saya");
      if (r.s !== 200) { wadah.innerHTML = `<section class="ak-panel"><h2 class="km-judul">Tugas dan jam</h2><p class="km-pesan" role="alert">${esc(S.galatTeks(r))}</p></section>`; return; }
      gambar(r.j);
    }
    function gambar(d) {
      const rel = d.relawan || {}, tugas = d.penugasan || [], jam = d.jam || [], status = rel.status;
      const panggilan = tugas.filter(t => t.status === "ditawarkan"), lain = tugas.filter(t => t.status !== "ditawarkan");
      const kartuHtml = t => `<article class="km-panggil" data-id="${esc(t.id)}"><div class="km-panggil-kepala"><h3>${esc(t.judul || "Panggilan tugas")}</h3><small>${esc([t.bencana, t.kab, t.prov].filter(Boolean).join(", "))}${t.mulai ? ", mulai " + esc(S.tglId(t.mulai)) : ""}</small></div>
        ${t.catatan ? `<p class="km-ket">${esc(t.catatan)}</p>` : ""}<div class="km-aksi"><button type="button" class="ak-tbl" data-aksi="terima"><span>Bersedia</span></button><button type="button" class="ak-tbl alt" data-aksi="tolak"><span>Tidak</span></button></div><p class="km-catat" role="alert" hidden></p></article>`;
      const siapHtml = status === "diverifikasi" || status === "selesai" ? '<button type="button" class="ak-tbl" data-saya="siap"><span>Saya siap bertugas</span></button>'
        : status === "siap_tugas" ? '<button type="button" class="ak-tbl alt" data-saya="istirahat"><span>Istirahat dulu</span></button>' : "";
      const panggilanHtml = panggilan.length ? `<section class="ak-panel km-sy"><h2 class="km-judul">Panggilan tugas</h2>${panggilan.map(kartuHtml).join("")}</section>` : "";
      wadah.innerHTML = `<section class="ak-panel km-sy"><h2 class="km-judul">Profil</h2><dl class="km-kv"><div><dt>Nama</dt><dd>${esc(profil.nama)}</dd></div><div><dt>Kampus</dt><dd>${esc(profil.kampus || "–")}</dd></div>
          <div><dt>Unsur</dt><dd>${esc(UNSUR[profil.unsur] || profil.unsur || "–")}</dd></div><div><dt>Program studi</dt><dd>${esc(profil.prodi || "–")}</dd></div><div><dt>Angkatan atau tahun lulus</dt><dd>${esc(profil.angkatan ?? "–")}</dd></div>
          <div><dt>Bersedia menjadi mentor</dt><dd>${esc(profil.mentor == null ? "–" : profil.mentor ? "Ya" : "Tidak")}</dd></div>
          <div><dt>Keahlian</dt><dd>${esc((rel.keahlian || []).join(", ") || "–")}</dd></div><div><dt>Keadaan</dt><dd>${esc(STATUS[status] || status || "–")}</dd></div></dl>
        ${siapHtml ? `<p class="km-aksi">${siapHtml}</p><p class="km-catat" id="syStatusCatat" role="alert" hidden></p>` : ""}</section>
        ${panggilanHtml}
        <section class="ak-panel km-sy"><h2 class="km-judul">Daftar tugas</h2>${lain.length ? tabelHtml([["Tugas"], ["Lokasi"], ["Keadaan"]], lain.map(t => [esc(t.judul || "–"), esc([t.kab, t.prov].filter(Boolean).join(", ") || "–"), esc(TUGAS[t.status] || t.status)]))
          : kosongHtml("Belum ada tugas", "Kamu belum pernah ditugaskan. Panggilan tugas muncul di sini.")}</section>
        <section class="ak-panel km-sy"><h2 class="km-judul">Jam tugas</h2>${jam.length ? `<p class="km-ket">Jam yang sudah disahkan: <b>${esc(lama(d.jam_sah_menit))}</b>.</p>` + tabelHtml([["Tugas"], ["Masuk"], ["Keluar"], ["Lama"], ["Keadaan"]],
          jam.map(j => [esc(j.judul || "–"), esc(S.tglWib(j.masuk)), esc(j.keluar ? S.tglWib(j.keluar) : "Belum keluar"), esc(lama(j.menit)), esc(SAH[j.sah] || "–")])) : kosongHtml("Belum ada jam tercatat", "Jam tugas tercatat saat kamu check-in dan check-out di tugas yang kamu terima.")}</section>
        <section class="ak-panel km-sy"><h2 class="km-judul">Data pribadi</h2><p class="km-ket">Kamu berhak meminta datamu dihapus. Penghapusan tidak bisa dibatalkan.</p>
          <p class="km-aksi"><button type="button" class="ak-tbl alt" id="syCabut"><span>Hapus data saya</span></button></p>
          <div id="syCabutIsi" hidden><label class="km-f"><span>Ketik HAPUS untuk memastikan</span><input id="syCabutKata" type="text" autocomplete="off" maxlength="10"></label>
            <p class="km-aksi"><button type="button" class="ak-tbl" id="syCabutYa"><span>Hapus sekarang</span></button></p><p class="km-catat" id="syCabutCatat" role="alert" hidden></p></div></section>`;
    }

    wadah.addEventListener("click", ev => {
      const tg = ev.target.closest("button[data-aksi]"), st = ev.target.closest("button[data-saya]");
      if (tg) { if (tg.disabled) return; const saudara = [...tg.closest(".km-aksi").querySelectorAll("button")].filter(x => x !== tg);
        saudara.forEach(x => { x.disabled = true; });   // Bersedia dan Tidak tidak boleh ditekan bergantian selama satu jawaban diproses
        return S.sibuk(tg, async () => {
          const kartu = tg.closest(".km-panggil"), cat = kartu.querySelector(".km-catat"), r = await S.api("POST", "/api/relawan/saya/penugasan/" + kartu.dataset.id, {aksi: tg.dataset.aksi});
          if (r.s !== 200) return S.catat(cat, S.galatTeks(r));
          await muat();
        }).finally(() => saudara.forEach(x => { x.disabled = false; })); }
      if (st) return S.sibuk(st, async () => {
        const r = await S.api("POST", "/api/relawan/saya", {aksi: st.dataset.saya});
        if (r.s !== 200) return S.catat($("syStatusCatat"), S.galatTeks(r));
        await muat();
      });
      if (ev.target.closest("#syCabut")) { $("syCabutIsi").hidden = false; return $("syCabutKata").focus(); }
      const ya = ev.target.closest("#syCabutYa");
      if (ya) return S.sibuk(ya, async () => {
        if ($("syCabutKata").value.trim() !== "HAPUS") return S.catat($("syCabutCatat"), "Ketik HAPUS dengan huruf besar untuk memastikan.");
        const r = await S.api("POST", "/api/relawan/saya", {aksi: "cabut", konfirmasi: "HAPUS"});
        if (r.s !== 200) return S.catat($("syCabutCatat"), S.galatTeks(r));
        S.lupaKode(); el.innerHTML = kosongHtml("Datamu sudah dihapus", "Kodemu tidak berlaku lagi. Terima kasih sudah bergabung.");
      });
    });
    await muat();
  }
  S.jenis.AG = {bangun};
})();
