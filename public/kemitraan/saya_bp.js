/* Kemitraan Kampus, halaman saya untuk BPBD dan tim pendataan (KM-C05, PRD F-M7, ALUR §2.5, DS §5.5 mode isi).
   Rute (src/kemitraan_masalah.js, hak BP): GET /api/kemitraan/kunjungan (hanya kunjungan yang timnya memuat kodenya), POST /kunjungan/:id/jawaban (idempoten per klien_id),
   POST /koreksi (wajib kunjungan_id), POST /masalah (hanya kode jenis bpbd). Pertanyaan disusun hitung.js dari profil daerah dan pertanyaan.json (publik), sama dengan panduan cetak.
   Jawaban lewat antrean luring bersama public/inti/antre.js (saluran kemitraan-jawaban): tersimpan di perangkat, terkirim satu per satu saat ada sinyal, klien_id yang sama tidak pernah dobel.
   Koreksi dan masalah baru TIDAK diantre: POST-nya belum idempoten di server (tanpa klien_id), jadi dikirim langsung dan gagal dengan pesan jelas bila tanpa sinyal.
   Jawaban sebelum disimpan hanya ada di layar (draf tidak ikut tersimpan bila halaman ditutup). Semua teks dari data lewat esc() atau textContent. */
(() => {
  "use strict";
  const KM = window.KM, S = window.KM_SAYA, {$, esc, fmt, kosongHtml, ikon} = KM, IK = KM.IK;
  const K = window.KM_KONST, H = window.KM_HITUNG, NS = K.NARASUMBER;
  const LABEL_ARAH = {konfirmasi: "Konfirmasi keadaan", akar: "Akar masalah", kapasitas: "Kapasitas daerah", upaya: "Upaya yang sudah ada", kebutuhan: "Kebutuhan", harapan: "Harapan"};
  const PILIHAN = [["ya", "Ya"], ["sebagian", "Sebagian"], ["tidak", "Tidak"]];
  const STATUS_KJ = {rencana: "Belum dimulai", berjalan: "Berjalan", selesai: "Selesai", batal: "Dibatalkan"};
  const BAHAYA = [["banjir", "Banjir"], ["longsor", "Tanah longsor"], ["gempa", "Gempa bumi"], ["tsunami", "Tsunami"], ["gunungapi", "Gunung api"], ["kekeringan", "Kekeringan"], ["karhutla", "Karhutla"],
    ["cuaca_ekstrem", "Cuaca ekstrem"], ["abrasi_rob", "Abrasi dan rob"], ["udara", "Udara"], ["multi", "Multi bahaya"]];
  const ASPEK = [["A1", "Kajian risiko"], ["A2", "Rencana kontingensi"], ["A3", "Peringatan dini"], ["A4", "Kapasitas BPBD"], ["A5", "Data dan peta"], ["A6", "Tata ruang"], ["A7", "Kesiapsiagaan warga"], ["A8", "Logistik"], ["A9", "Pemulihan"], ["A10", "Pembiayaan"]];
  /* angka profil yang boleh dikoreksi: jalur di profil daerah (RE_JALUR server: huruf, angka, titik) */
  const ANGKA = [["penduduk.total", "Jumlah penduduk"], ["penduduk.balita", "Jumlah balita"], ["penduduk.lansia", "Jumlah lansia"], ["penduduk.bangunan.n", "Jumlah bangunan"], ["kapasitas.dokumen_n", "Jumlah dokumen perencanaan"]];
  const dalam = (o, jalur) => jalur.split(".").reduce((x, k) => x == null ? null : x[k], o);
  const memo = new Map();   // satu unduhan per URL; hasil null (gagal) dibuang supaya dicoba lagi
  const getJson = u => { if (!memo.has(u)) memo.set(u, fetch(u).then(r => r.ok ? r.json() : null).catch(() => null).then(j => { if (j == null) memo.delete(u); return j; })); return memo.get(u); };
  const panduanMemo = new Map();   // kab + daftar narasumber -> hasil H.panduan
  let giliran = 0;   // naik tiap daftar() atau buka(); render yang kalah giliran dibatalkan sesudah await

  const sal = () => window.PbAntre.saluran("kemitraan-jawaban", {
    kirim: async badan => {   // satu butir per kirim (batch 1): jalur memuat id kunjungan, tubuhnya larik jawaban tanpa kunjungan_id
      const k = badan[0].kunjungan_id;
      return S.api("POST", `/api/kemitraan/kunjungan/${k}/jawaban`, {jawaban: badan.map(({kunjungan_id, ...j}) => j)});
    }});

  async function bangun(el, profil) {
    const antre = sal(), semuaKab = await getJson("/data/kemitraan/kode.json") || {};
    const kab = semuaKab[profil.kab4]?.nama || profil.kab4, bpbd = profil.jenis === "bpbd";
    el.innerHTML = `<section class="ak-panel km-sy"><h2 class="km-judul">Profil</h2><dl class="km-kv"><div><dt>Nama</dt><dd>${esc(profil.nama)}</dd></div><div><dt>Jabatan</dt><dd>${esc(profil.jabatan || "–")}</dd></div>
      <div><dt>Kabupaten/kota</dt><dd>${esc(kab)}</dd></div><div><dt>Jenis kode</dt><dd>${bpbd ? "BPBD" : "Tim pendataan"}</dd></div><div><dt>Berlaku sampai</dt><dd>${esc(S.tglWib(profil.berlaku))}</dd></div></dl></section>
      <div id="syPita"></div><div id="syKerja"></div>`;
    window.PbAntre.pasangPita($("syPita"));
    const kerja = $("syKerja");

    /* ---------- daftar kunjungan ---------- */
    async function daftar() {
      const g = ++giliran;
      kerja.innerHTML = '<section class="ak-panel km-sy"><h2 class="km-judul">Kunjungan pendataan</h2><div class="ak-hantu"></div></section>';
      const r = await S.api("GET", "/api/kemitraan/kunjungan?per=50");
      if (g !== giliran) return;
      const sec = kerja.firstElementChild;
      if (r.s !== 200) { sec.innerHTML = `<h2 class="km-judul">Kunjungan pendataan</h2><p class="km-pesan" role="alert">${esc(S.galatTeks(r))}</p>`; return; }
      const kj = r.j.kunjungan || [];
      const kartuHtml = k => {
        const bisa = k.status === "berjalan" || k.status === "selesai", ns = (k.narasumber || []).map(n => NS[n] || n).join(", ");
        const isi = `<span class="ak-atas"><span class="ak-nama"><h3>Kunjungan ${esc(S.tglId(k.tanggal))}</h3><small>${esc(kab)}</small></span></span><span class="ak-pil"><i class="ak-r">${esc(STATUS_KJ[k.status] || k.status)}</i></span><span class="km-ms-skor">Narasumber: ${esc(ns || "–")}</span>`;
        return bisa ? `<button type="button" class="ak-orang km-ms" data-id="${esc(k.id)}">${isi}</button>`
          : `<div class="ak-orang km-ms km-redup">${isi}<span class="km-ms-skor">${k.status === "rencana" ? "Staf BNPB yang memulai kunjungan. Jawaban baru diterima sesudah itu." : "Kunjungan ini tidak menerima jawaban."}</span></div>`;
      };
      const daftarHtml = kj.length ? `<div class="km-ms-daftar">${kj.map(kartuHtml).join("")}</div>` : kosongHtml("Belum ada kunjungan", "Belum ada kunjungan yang menyertakan kodemu. Minta staf BNPB menambahkanmu ke tim kunjungan.");
      const masalahHtml = bpbd ? '<p class="km-aksi"><button type="button" class="ak-tbl alt" id="syMasalah"><span>Ajukan masalah baru</span></button></p>' : "";
      sec.innerHTML = `<h2 class="km-judul">Kunjungan pendataan</h2>${daftarHtml}${masalahHtml}`;
      sec.addEventListener("click", ev => {
        const b = ev.target.closest("button[data-id]"); if (b) return buka(kj.find(x => x.id === b.dataset.id));
        if (ev.target.closest("#syMasalah")) formMasalah();
      });
    }

    /* ---------- kerja satu kunjungan ---------- */
    async function buka(k) {
      const g = ++giliran;
      kerja.innerHTML = `<section class="ak-panel km-sy"><h2 class="km-judul">Kunjungan ${esc(S.tglId(k.tanggal))}</h2><div class="ak-hantu"></div></section>`;
      const [p, bank, meta] = await Promise.all([getJson(`/data/kemitraan/daerah/${profil.kab4}.json`), getJson("/data/kemitraan/pertanyaan.json"), getJson("/data/meta.json")]);
      if (g !== giliran) return;
      const daftarNs = (k.narasumber || []).filter(n => NS[n]);
      let pd = null;
      try { const kunci = profil.kab4 + "|" + daftarNs.join(","); pd = panduanMemo.get(kunci) || null; if (!pd && p && bank && daftarNs.length) { pd = H.panduan(bank, p, null, daftarNs, {prov_nama: (meta?.provinsi || {})[p.prov] ?? null}); panduanMemo.set(kunci, pd); } } catch (e) { console.warn("kemitraan saya", e); }
      const balikHtml = '<p class="km-aksi"><button type="button" class="ak-tbl alt" id="syBalik"><span>Kembali ke daftar kunjungan</span></button></p>';
      if (!pd) { kerja.innerHTML = `<section class="ak-panel km-sy"><h2 class="km-judul">Kunjungan ${esc(S.tglId(k.tanggal))}</h2>${kosongHtml("Pertanyaan belum bisa disusun", "Profil daerah atau daftar pertanyaan gagal dimuat. Muat ulang halaman saat ada sinyal.")}${balikHtml}</section>`; $("syBalik").addEventListener("click", daftar); return; }
      const draf = new Map(), kini = {ns: daftarNs[0]};   // draf: "ns|id" -> {pilihan, teks}
      const terisi = d => d.pilihan || (d.teks || "").trim();
      const jml = () => [...draf.values()].filter(terisi).length;

      const segHtml = daftarNs.length > 1 ? `<div class="ak-seg" role="group" aria-label="Narasumber">${daftarNs.map(n => `<button type="button" data-ns="${esc(n)}" aria-pressed="${n === kini.ns}">${esc(NS[n])}</button>`).join("")}</div>` : `<p class="km-ket">Narasumber: ${esc(NS[kini.ns])}</p>`;
      const selesaiHtml = k.status === "selesai" ? '<p class="km-ket">Kunjungan ini sudah selesai. Jawaban yang masuk sekarang tetap disimpan, tetapi tidak mengubah status masalah.</p>' : "";
      kerja.innerHTML = `<section class="ak-panel km-sy"><h2 class="km-judul">Kunjungan ${esc(S.tglId(k.tanggal))}</h2>
        ${selesaiHtml}
        ${segHtml}<div id="syTanya"></div>
        <p class="km-ket" id="syJml" aria-live="polite"></p>
        <div class="km-aksi"><button type="button" class="ak-tbl" id="sySimpan">${ikon(IK.cek, "")}<span>Simpan jawaban</span></button></div><p class="km-catat" id="sySimpanCatat" role="status" hidden></p></section>
        <section class="ak-panel km-sy" id="syKoreksi"></section>${balikHtml}`;
      $("syBalik").addEventListener("click", daftar);

      const tanyaHtml = () => {
        const g = pd.narasumber[kini.ns] || {};
        const arah = K.ARAH.filter(a => g[a]);
        if (!arah.length) return kosongHtml("Tidak ada pertanyaan", "Data profil daerah ini belum cukup untuk menyusun pertanyaan bagi narasumber ini.");
        return arah.map(a => `<h4>${esc(LABEL_ARAH[a])}</h4><ol class="km-tanya km-isi">${g[a].map(q => {
          const d = draf.get(kini.ns + "|" + q.id) || {};
          return `<li data-id="${esc(q.id)}"><span>${esc(q.teks)}</span>${q.sub?.length ? `<ol>${q.sub.map(s => `<li>${esc(s)}</li>`).join("")}</ol>` : ""}
            <div class="km-j"><div class="ak-seg" role="group" aria-label="Jawaban">${PILIHAN.map(([v, l]) => `<button type="button" data-p="${v}" aria-pressed="${d.pilihan === v}">${esc(l)}</button>`).join("")}</div>
            <label class="km-f"><span>Catatan jawaban</span><textarea rows="3" maxlength="3000" data-t>${esc(d.teks || "")}</textarea></label></div></li>`;
        }).join("")}</ol>`).join("");
      };
      const tulisJml = () => { const n = jml(); $("syJml").textContent = n ? `${n.toLocaleString("id-ID")} jawaban belum disimpan.` : ""; };
      let tg = 0;   // token: hanya render terakhir yang digambar; kerja berat di luar handler klik
      const gambarSegera = () => { $("syTanya").innerHTML = tanyaHtml(); tulisJml(); };
      const gambar = () => { const t = ++tg; KM.nanti(() => { if (t === tg && $("syTanya")) gambarSegera(); }); };
      gambarSegera();
      const ambil = li => { const key = kini.ns + "|" + li.dataset.id; if (!draf.has(key)) draf.set(key, {}); return draf.get(key); };
      $("syTanya").addEventListener("click", ev => {
        const b = ev.target.closest("button[data-p]"); if (!b) return;
        const d = ambil(b.closest("li")), aktif = d.pilihan === b.dataset.p;
        d.pilihan = aktif ? null : b.dataset.p;
        b.closest(".ak-seg").querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x.dataset.p === d.pilihan))); tulisJml();
      });
      $("syTanya").addEventListener("input", ev => { const t = ev.target.closest("textarea[data-t]"); if (!t) return; ambil(t.closest("li")).teks = t.value; tulisJml(); });
      kerja.firstElementChild.addEventListener("click", ev => { const b = ev.target.closest("button[data-ns]"); if (!b) return; kini.ns = b.dataset.ns; b.parentElement.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b))); gambar(); });
      $("sySimpan").addEventListener("click", ev => S.sibuk(ev.currentTarget, async () => {
        const butir = [...draf].filter(([, d]) => terisi(d));
        if (!butir.length) return S.catat($("sySimpanCatat"), "Belum ada jawaban yang diisi.");
        try {
          for (const [key, d] of butir) {
            const [ns, templat_id] = key.split("|"), t = (d.teks || "").trim();
            await antre.tambah({kunjungan_id: k.id, narasumber: ns, templat_id, ...(d.pilihan ? {pilihan: d.pilihan} : {}), ...(t ? {teks: t} : {})});
            draf.delete(key);
          }
        } catch (e) { return S.catat($("sySimpanCatat"), "Jawaban gagal disimpan di perangkat. Penyimpanan penuh atau diblokir peramban."); }
        gambar();
        S.catat($("sySimpanCatat"), `${butir.length.toLocaleString("id-ID")} jawaban tersimpan di perangkat. Terkirim otomatis begitu ada sinyal, selama halaman ini terbuka. Bila kamu menutupnya, buka lagi tautan pribadimu dari BNPB supaya kiriman bisa dikirim; pantau di pita "Belum terkirim".`, true);
      }));
      koreksi(k, p);
    }

    /* ---------- koreksi angka profil ---------- */
    function koreksi(k, p) {
      const sec = $("syKoreksi");
      sec.innerHTML = `<h2 class="km-judul">Koreksi angka profil</h2><p class="km-ket">Bila angka di profil daerah tidak sesuai catatan setempat, isi angka yang benar beserta sumbernya. Koreksi ditelaah staf BNPB dan butuh sinyal saat dikirim.</p>
        <form id="syKForm" novalidate><label class="km-f"><span>Angka yang keliru</span><select id="syKJalur">${ANGKA.map(([v, l]) => `<option value="${esc(v)}">${esc(l)}</option>`).join("")}</select></label>
        <p class="km-ket" id="syKLama" aria-live="polite"></p>
        <label class="km-f"><span>Angka yang benar</span><input id="syKBaru" type="text" maxlength="200" autocomplete="off"></label>
        <label class="km-f"><span>Sumber angka yang benar</span><input id="syKSumber" type="text" maxlength="200" autocomplete="off"></label>
        <p class="km-pesan" id="syKPesan" role="alert" hidden></p><p class="km-catat" id="syKOk" role="status" hidden></p>
        <div class="km-aksi"><button type="submit" class="ak-tbl" id="syKKirim"><span>Kirim koreksi</span></button></div></form>`;
      const lama = () => { const v = dalam(p, $("syKJalur").value); return typeof v === "number" ? v : null; };
      const tulisLama = () => { $("syKLama").textContent = lama() == null ? "Angka di profil: tidak ada data." : `Angka di profil: ${fmt(lama())}.`; };
      tulisLama(); $("syKJalur").addEventListener("change", tulisLama);
      $("syKForm").addEventListener("submit", ev => { ev.preventDefault(); S.sibuk($("syKKirim"), async () => {
        const baru = $("syKBaru").value.trim(), sumber = $("syKSumber").value.trim(), pesan = t => { const e = $("syKPesan"); e.textContent = t; e.hidden = !t; };
        pesan("");
        if (!baru) return pesan("Isi angka yang benar.");
        if (sumber.length < 3) return pesan("Isi sumber angka yang benar, minimal 3 huruf.");
        const r = await S.api("POST", "/api/kemitraan/koreksi", {kunjungan_id: k.id, jalur: $("syKJalur").value, ...(lama() != null ? {lama: String(lama())} : {}), baru, sumber});
        if (r.s !== 201) return pesan(S.galatTeks(r));
        $("syKBaru").value = ""; $("syKSumber").value = "";
        S.catat($("syKOk"), "Koreksi terkirim dan menunggu telaah staf BNPB.", true);
      }); });
    }

    /* ---------- masalah baru (hanya kode BPBD) ---------- */
    function formMasalah() {
      kerja.innerHTML = `<section class="ak-panel km-sy km-form"><h2 class="km-judul">Ajukan masalah baru</h2><p class="km-ket">Masalah yang kamu ajukan ditelaah staf BNPB lebih dulu sebelum masuk daftar. Butuh sinyal saat dikirim.</p>
        <form id="syMForm" novalidate><div class="km-grid2"><label class="km-f"><span>Jenis bencana</span><select id="syMB">${BAHAYA.map(([v, l]) => `<option value="${esc(v)}">${esc(l)}</option>`).join("")}</select></label>
        <label class="km-f"><span>Aspek</span><select id="syMA">${ASPEK.map(([v, l]) => `<option value="${esc(v)}">${esc(v + " " + l)}</option>`).join("")}</select></label></div>
        <label class="km-f"><span>Judul masalah</span><input id="syMJ" type="text" minlength="5" maxlength="120" autocomplete="off"></label>
        <label class="km-f"><span>Uraian (50 sampai 2.000 huruf)</span><textarea id="syMU" rows="6" maxlength="2000"></textarea></label>
        <p class="km-pesan" id="syMPesan" role="alert" hidden></p>
        <div class="km-aksi"><button type="submit" class="ak-tbl" id="syMKirim"><span>Kirim masalah</span></button><button type="button" class="ak-tbl alt" id="syMBatal"><span>Batal</span></button></div></form></section>`;
      $("syMBatal").addEventListener("click", daftar);
      $("syMForm").addEventListener("submit", ev => { ev.preventDefault(); S.sibuk($("syMKirim"), async () => {
        const pesan = t => { const e = $("syMPesan"); e.textContent = t; e.hidden = !t; }, judul = $("syMJ").value.trim(), uraian = $("syMU").value.trim();
        pesan("");
        if (judul.length < 5) return pesan("Judul minimal 5 huruf.");
        if (uraian.length < 50) return pesan("Uraian minimal 50 huruf supaya staf bisa menelaahnya.");
        const r = await S.api("POST", "/api/kemitraan/masalah", {kab4: profil.kab4, bahaya: $("syMB").value, aspek: $("syMA").value, judul, uraian});
        if (r.s !== 201) return pesan(S.galatTeks(r));
        kerja.innerHTML = '<section class="ak-panel km-sy" role="status"><h2 class="km-judul">Masalah terkirim</h2><p>Staf BNPB akan menelaahnya. Kamu bisa kembali ke daftar kunjungan.</p><p class="km-aksi"><button type="button" class="ak-tbl" id="syOk"><span>Kembali</span></button></p></section>';
        $("syOk").addEventListener("click", daftar);
      }); });
    }

    daftar();
  }
  S.jenis.BP = {bangun};
})();
