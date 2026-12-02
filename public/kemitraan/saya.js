/* Kemitraan Kampus, halaman saya /kemitraan/saya (KM-C05 kerangka + bagian BPBD, KM-D03 bagian anggota). ALUR §1.2 dan §2.5, DS §5.5 dan §5.8.
   Kerangka: kode pribadi (26 hex) datang di fragmen #k=, dipindah ke sessionStorage lalu fragmen dibuang dari alamat (KEAMANAN-PRIVASI §3); tiap permintaan membawa header x-kode,
   tanpa cookie (credentials omit) supaya yang dinilai server kodenya, bukan sesi staf yang kebetulan terbuka. Jenis kode (AG, BP, PL) ditentukan server lewat GET /api/kemitraan/saya;
   bagian per jenis mendaftar di KM_SAYA.jenis (saya_bp.js, saya_ag.js). Keluar menghapus kode dan DITAHAN selama masih ada kiriman luring yang belum terkirim (kode dibutuhkan untuk mengirimnya). */
(() => {
  "use strict";
  const KM = window.KM, {$, esc, kosongHtml} = KM;
  const KUNCI = "km_kode", RE = /^[0-9a-f]{26}$/;
  const baca = () => { try { return sessionStorage.getItem(KUNCI); } catch (e) { return null; } };
  let kode = (location.hash.match(/^#k=([0-9a-fA-F]{26})$/) || [])[1]?.toLowerCase() || null;
  if (location.hash) { try { history.replaceState(null, "", location.pathname + location.search); } catch (e) {} }   // fragmen apa pun dibuang dari alamat
  if (kode) { try { sessionStorage.setItem(KUNCI, kode); } catch (e) {} }
  else { const b = baca(); if (b && RE.test(b)) kode = b; }

  /* {s, j}; s = 0 bila jaringan gagal. Teks galat server dipakai apa adanya (Indonesia). */
  async function api(metode, jalur, badan) {
    try {
      const r = await fetch(jalur, {method: metode, credentials: "omit", headers: {accept: "application/json", "x-kode": kode || "", ...(badan ? {"content-type": "application/json"} : {})}, body: badan ? JSON.stringify(badan) : undefined});
      return {s: r.status, j: await r.json().catch(() => ({}))};
    } catch (e) { return {s: 0, j: {}}; }
  }
  const galatTeks = r => r.s === 0 ? "Tidak tersambung ke server. Periksa sambunganmu lalu coba lagi." : r.s === 429 ? "Terlalu banyak permintaan. Coba lagi beberapa menit lagi." : r.j.galat || `Gagal (${r.s}).`;
  const tglWib = t => t ? new Date(t).toLocaleString("id-ID", {timeZone: "Asia/Jakarta", day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit"}).replace(",", "") + " WIB" : "–";
  const tglId = s => /^\d{4}-\d{2}-\d{2}/.test(s || "") ? new Date(s.slice(0, 10) + "T00:00:00Z").toLocaleDateString("id-ID", {timeZone: "UTC", day: "numeric", month: "long", year: "numeric"}) : "–";
  /* pesan di bawah tombol: teks lewat textContent */
  const catat = (el, t, ok) => { if (!el) return; el.textContent = t || ""; el.className = "km-catat" + (ok ? " ya" : ""); el.hidden = !t; };
  /* tombol sibuk: "Memproses…" seketika, klik berikutnya diabaikan; kembali ke teks semula sesudah selesai */
  async function sibuk(tombol, kerja) {
    if (tombol.disabled) return;
    const span = tombol.querySelector("span") || tombol, asal = span.textContent;
    tombol.disabled = true; span.textContent = "Memproses…";
    try { return await kerja(); } finally { tombol.disabled = false; span.textContent = asal; }
  }

  const S = window.KM_SAYA = {api, galatTeks, tglWib, tglId, catat, sibuk, kode: () => kode, lupaKode: () => hapusKode(), jenis: {}};

  const isi = $("syIsi");
  const tampil = (judul, pesan, tautan) => { isi.innerHTML = kosongHtml(judul, pesan) + (tautan ? `<p><a class="ak-tbl" href="${esc(tautan[0])}">${esc(tautan[1])}</a></p>` : ""); };
  const hapusKode = () => { kode = null; try { sessionStorage.removeItem(KUNCI); } catch (e) {} };

  /* tombol Keluar di kepala halaman: kode dihapus dari perangkat bila tidak ada kiriman tertahan */
  function pasangKeluar(el) {
    el.insertAdjacentHTML("beforeend", '<p class="km-aksi"><button type="button" class="ak-tbl alt" id="syKeluar"><span>Keluar dari perangkat ini</span></button></p><p class="km-catat" id="syKeluarCatat" hidden></p>');
    $("syKeluar").addEventListener("click", ev => sibuk(ev.currentTarget, async () => {
      const n = window.PbAntre ? await window.PbAntre.menungguSemua() : 0;
      if (n) return catat($("syKeluarCatat"), `Masih ada ${n.toLocaleString("id-ID")} kiriman yang belum terkirim. Tunggu sampai terkirim dulu; kodemu masih dibutuhkan untuk mengirimnya.`);
      hapusKode(); tampil("Kamu sudah keluar", "Kodemu sudah dihapus dari perangkat ini. Buka lagi tautan dari BNPB untuk masuk kembali.");
    }));
  }

  /* kode mati: kiriman luring yang masih tertahan tidak bisa terkirim lagi; tampilkan jumlahnya dan beri jalan membuangnya (panel di halaman, tanpa confirm) */
  async function kodeMati() {
    tampil("Kode tidak berlaku", "Kode ini salah, sudah dicabut, atau sudah lewat masa berlakunya. Minta tautan baru dari BNPB atau koordinator kampusmu.");
    const n = window.PbAntre ? await window.PbAntre.menungguSemua() : 0;
    if (!n) return;
    isi.insertAdjacentHTML("beforeend", `<section class="ak-panel km-sy"><h2 class="km-judul">Kiriman yang belum terkirim</h2><p>Ada ${esc(n.toLocaleString("id-ID"))} kiriman di perangkat ini yang belum terkirim. Kiriman itu tidak bisa dikirim dengan kode ini. Buka tautan baru dari BNPB bila ingin mengirimnya, atau buang di sini.</p>
      <p class="km-aksi"><button type="button" class="ak-tbl alt" id="syBuang"><span>Buang kiriman yang belum terkirim</span></button></p><p class="km-catat" id="syBuangCatat" role="status" hidden></p></section>`);
    $("syBuang").addEventListener("click", ev => sibuk(ev.currentTarget, async () => {
      for (const s of window.PbAntre._registri.values()) for (const x of await s.daftar()) await s.buang(x.klien_id);
      catat($("syBuangCatat"), "Kiriman yang belum terkirim sudah dibuang dari perangkat ini.", true);
    }));
  }

  async function mulai() {
    if (!kode) return tampil("Buka dari tautan pribadimu", "Halaman ini hanya bisa dibuka lewat tautan berisi kode pribadi dari BNPB, koordinator kampus, atau BPBD. Staf dan koordinator kampus yang sudah masuk membuka halaman Kemitraan Kampus.", ["/kemitraan", "Ke Kemitraan Kampus"]);
    const r = await api("GET", "/api/kemitraan/saya");
    if (r.s === 401 || r.s === 403) { hapusKode(); return kodeMati(); }
    if (r.s !== 200 || !r.j.jenis) return tampil("Halaman gagal dimuat", galatTeks(r));
    const B = S.jenis[r.j.jenis];
    $("sySub").textContent = r.j.profil?.nama || "";
    if (!B) return tampil("Belum ada tampilan untuk kodemu", "Kode ini sah, tetapi halaman untuk jenis kode ini belum tersedia. Hubungi koordinator yang memberimu kode.");
    isi.innerHTML = "";
    await B.bangun(isi, r.j.profil, r.j);
    pasangKeluar(isi);
  }
  document.addEventListener("DOMContentLoaded", mulai);
})();
