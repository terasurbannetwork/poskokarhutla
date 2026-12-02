/* Uji LAYAR Kemitraan Kampus (RU §2.3), bagian cangkang KM-A10: L7 tanpa sesi, L8 tema gelap, L9 INP; hak per tampilan.
   Uji statis (tanpa Chrome) selalu jalan; uji peramban memakai worker utuh + D1 (pola layar.test.mjs) dan DILEWATI dengan pesan bila tak ada Chrome.
   Isi tiap tampilan diuji di tiket tampilannya (L1-L6); di sini hanya cangkang. Nama uji ditulis literal: cakupan.json menunjuk potongan namanya. */
import {test, before, after} from "node:test";
import assert from "node:assert/strict";
import {readFileSync, readdirSync, writeFileSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import vm from "node:vm";
import {bukaPeramban, cariChrome} from "./_peramban.mjs";
import {buatDunia} from "./_dunia.mjs";
import {badanPanjang} from "../warga/_bantu.mjs";
import {fileURLToPath} from "node:url";

const AKAR = fileURLToPath(new URL("../../", import.meta.url));
const baca = p => readFileSync(AKAR + p, "utf8");
/* 8 tampilan DS §3 + "data" (Data lapor, agregat Lapor Bencana, KEPUTUSAN-LAPOR-AI K62 dan D93, 8c15499e0) */
const TAMPILAN = ["daerah", "masalah", "riset", "dana", "satgas", "talenta", "kampus", "dasbor", "data"];
const UKURAN = [[1440, 900], [390, 844]];
const TERLARANG = /\bNaN\b|\bundefined\b|\bnull\b|\[object|—|\bAnda\b/g;
/* bukan galat halaman: favicon, dan 401 dari /api/kemitraan/saya saat tanpa sesi (itu memang jawabannya) */
/* harness _dunia.mjs menyajikan statis tanpa content-type, jadi modul /inti/kepala.js ditolak peramban; di produksi ASSETS menyajikannya bertipe benar (bukan galat halaman) */
const KEPALA_MIME = /Failed to load module script.*\/inti\/kepala\.js/;
const bukanFavicon = g => !/favicon\.ico/.test(g) && !KEPALA_MIME.test(g);
const wajar = g => bukanFavicon(g) && !/status of 401/.test(g);

/* ---------------- statis ---------------- */
test("cangkang KM statis: kemitraan.html tanpa skrip atau gaya inline dan memuat inti serta 8 tampilan", () => {
  const h = baca("public/kemitraan.html");
  assert.deepEqual([...h.matchAll(/<script\b([^>]*)>/gi)].filter(m => !/\bsrc\s*=/.test(m[1])), [], "ada <script> tanpa src; CSP script-src 'self' memblokirnya");
  assert.ok(!/<style\b|\sstyle\s*=|\son[a-z]+\s*=\s*["']|javascript:/i.test(h), "ada gaya atau handler inline di kemitraan.html (CSP)");
  for (const f of ["inti", ...TAMPILAN]) assert.ok(h.includes(`/kemitraan/${f}.js`), `kemitraan.html tidak memuat /kemitraan/${f}.js`);
  for (const id of ["kmAngka", "kmTampil", "kmMasuk", "kmGalat", "kmMuat", "kmLembar", "kmSheet", "kmDpBar", "kmTip", ...TAMPILAN.map(t => "kmv-" + t)])
    assert.ok(h.includes(`id="${id}"`), `kemitraan.html tidak punya #${id} (DS §3)`);
  assert.ok(h.indexOf('href="/inti/tema.css"') < h.indexOf('href="/akademisi.css') && h.indexOf('href="/akademisi.css') < h.indexOf('href="/kemitraan.css'), "urutan CSS harus tema, akademisi, kemitraan (DS §1)");
});

test("cangkang KM statis: tiap .km-w-<kunci> di kemitraan.css cocok KM.RUMPUN dan warnanya sama dengan akademisi.js", () => {
  const lit = t => { const m = /const RUMPUN = (\{[\s\S]*?\n  \});/.exec(t); assert.ok(m, "literal RUMPUN tidak ditemukan"); return JSON.parse(JSON.stringify(vm.runInNewContext("(" + m[1] + ")"))); };   // lewat JSON: objek lintas konteks vm beda prototipe
  const km = lit(baca("public/kemitraan/inti.js")), ak = lit(baca("public/akademisi.js")), css = baca("public/kemitraan.css");
  assert.deepEqual(km, ak, "KM.RUMPUN menyimpang dari RUMPUN akademisi.js");
  const aturan = Object.fromEntries([...css.matchAll(/\.km-w-([a-z0-9-]+)\{--w:([^;}]+);--w0:([^;}]+);--gw:([^;}]+)\}/g)].map(m => [m[1], m.slice(2, 5)]));
  for (const [k, [, , w]] of Object.entries(km)) {
    const s = k.replace(/ /g, "-");
    assert.ok(aturan[s], `kemitraan.css tidak punya .km-w-${s} untuk rumpun "${k}"`);
    assert.deepEqual(aturan[s], [w, w, w], `.km-w-${s} warnanya ${aturan[s]} != ${w}`);
  }
  for (const s of ["udara", "multi", "p1", "p2", "p3"]) assert.ok(aturan[s], `kemitraan.css tidak punya .km-w-${s}`);
  const lebih = Object.keys(aturan).filter(s => !(s in Object.fromEntries(Object.keys(km).map(k => [k.replace(/ /g, "-"), 1]))) && !["udara", "multi", "p1", "p2", "p3"].includes(s));
  assert.deepEqual(lebih, [], "ada .km-w-* di CSS yang tidak ada di KM.RUMPUN: " + lebih.join(", "));
});

test("cangkang KM tampilan: tiap berkas mendaftar KM.tampilan dengan bangun dan angka (4 butir) dan menampilkan kosongHtml", () => {
  assert.deepEqual(readdirSync(AKAR + "public/kemitraan").filter(n => /\.js$/.test(n) && !["inti.js", "konst.js", "hitung.js", "peta.js", "panduan.js", "buku.js", "daftar.js", "masuk.js", "menu.js", "saya.js", "saya_bp.js", "saya_ag.js"].includes(n)).sort(), TAMPILAN.map(t => t + ".js").sort(), "berkas tampilan di public/kemitraan tidak sama dengan 8 tampilan DS §3 + Data lapor");
  for (const t of TAMPILAN) {
    const s = baca(`public/kemitraan/${t}.js`);
    assert.match(s, new RegExp(`KM\\.tampilan\\.${t}\\s*=\\s*\\{`), `${t}.js tidak mendaftar KM.tampilan.${t}`);
    assert.match(s, /bangun\(el\)/, `${t}.js tanpa bangun(el)`);
    assert.match(s, /kosongHtml\(/, `${t}.js tidak menampilkan kosongHtml()`);
    const a = /const angka = \(\) => \[([\s\S]*?)\];/.exec(s);   // boleh beberapa baris (data.js)
    assert.ok(a && (a[1].match(/\[IK\./g) || []).length === 4, `${t}.js: angka() harus 4 butir [ikon, nilai, label] (DS §3), dapat ${a ? (a[1].match(/\[IK\./g) || []).length : "tidak ada"}`);
  }
});

test("cangkang KM D2 statis: daftar.html dan masuk.html tanpa skrip atau gaya inline, memuat kepala situs dan inti.js, tanpa mendaftar tampilan", () => {
  for (const [h, j] of [["daftar", "daftar.js"], ["masuk", "masuk.js"]]) {
    const t = baca(`public/kemitraan/${h}.html`), js = baca(`public/kemitraan/${j}`);
    assert.ok(!/<script(?![^>]*\bsrc=)|\sstyle=|\sonclick=/i.test(t), `${h}.html: skrip atau gaya inline`);
    assert.match(t, /<header class="top">/); assert.match(t, /\/kemitraan\/inti\.js/); assert.match(t, new RegExp(`/kemitraan/${j}`));
    assert.ok(!/KM\.tampilan\./.test(js), `${j} tidak boleh mendaftar tampilan`);
    assert.ok(!/—|\bAnda\b|·/.test(js + t), `${h}: em dash, "Anda", atau titik tengah`);
  }
  assert.match(baca("public/kemitraan/daftar.html"), /\/bnpb\/turnstile\.js/);
});

test("cangkang KM C5 saya statis: saya.html tanpa skrip atau gaya inline, memuat antre bersama, tanpa antrean sendiri, tanpa kode di URL atau teks terlarang", () => {
  const t = baca("public/kemitraan/saya.html"), js = ["saya.js", "saya_bp.js", "saya_ag.js"].map(f => baca(`public/kemitraan/${f}`));
  assert.ok(!/<script(?![^>]*\bsrc=)|\sstyle=|\sonclick=/i.test(t), "saya.html: skrip atau gaya inline");
  for (const f of ["/inti/antre.js", "/inti/antre.css", "/kemitraan/saya.js", "/kemitraan/saya_bp.js", "/kemitraan/saya_ag.js", "/kemitraan/hitung.js"]) assert.ok(t.includes(f), `saya.html tidak memuat ${f}`);
  assert.ok(t.indexOf("/kemitraan/saya.js") < t.indexOf("/kemitraan/saya_bp.js") && t.indexOf("/kemitraan/saya.js") < t.indexOf("/kemitraan/saya_ag.js"), "saya.js harus dimuat sebelum bagian BP dan AG");
  const semua = js.join("\n") + t;
  assert.ok(!/indexedDB|localStorage|confirm\(|prompt\(|alert\(/.test(semua), "antrean sendiri, confirm, prompt, atau alert di halaman saya");
  assert.ok(!/KM\.tampilan\./.test(semua), "saya tidak boleh mendaftar tampilan");
  assert.ok(!/—|\bAnda\b|·/.test(semua), "em dash, Anda, atau titik tengah");
  assert.match(js[0], /credentials: "omit"/, "permintaan kode harus tanpa cookie");
  assert.match(js[0], /history\.replaceState/, "fragmen kode harus dibuang dari alamat");
});

/* ---------------- peramban ---------------- */
const CHROME = cariChrome();
if (!CHROME) {
  test("uji layar Kemitraan DILEWATI: Chrome tidak ditemukan", {skip: "tidak ada Chrome/Chromium (set CHROME_BIN atau pasang Google Chrome)"}, () => {});
} else {
  let dunia, br, tab;
  before(async () => { dunia = await buatDunia(); br = await bukaPeramban(CHROME); tab = await br.tab(); });
  after(async () => { await tab?.tutup(); await br?.tutup(); await dunia?.tutup(); });

  const staf = () => tab.cookie(dunia.base, "sesi_admin", dunia.sesi);
  const tamu = () => tab.kirim("Network.deleteCookies", {name: "sesi_admin", url: dunia.base});
  const buka = async (jalur, [w, ht], pra) => {
    await tab.ukuran(w, ht);
    /* pra: sumber JS yang dijalankan sebelum skrip halaman (mis. mengganti jawaban /api/kemitraan/saya untuk peran lain) */
    const id = pra ? (await tab.kirim("Page.addScriptToEvaluateOnNewDocument", {source: pra})).identifier : null;
    try { await tab.buka(dunia.base + jalur, {tunggu: "body *"}); await tab.tungguFungsi("document.readyState === 'complete'"); await new Promise(r => setTimeout(r, 900)); }
    finally { if (id) await tab.kirim("Page.removeScriptToEvaluateOnNewDocument", {identifier: id}); }
  };
  const sebagai = peran => `(() => { const f = window.fetch; window.fetch = (u, o) => String(u).includes("/api/kemitraan/saya") ? Promise.resolve(new Response(JSON.stringify({jenis: ${JSON.stringify(peran)}}), {status: 200, headers: {"content-type": "application/json"}})) : f(u, o); })()`;
  const tombol = () => tab.eval("[...document.querySelectorAll('#kmTampil button')].map(b => b.dataset.t)");

  test("cangkang KM L7: tanpa sesi /kemitraan menampilkan layar masuk, bukan galat", async () => {
    await tamu();
    for (const uk of UKURAN) {
      await buka("/kemitraan", uk);
      const k = await tab.eval(`({masuk: !document.querySelector('#kmMasuk').hidden, galat: !document.querySelector('#kmGalat').hidden, muat: !document.querySelector('#kmMuat').hidden, seg: !document.querySelector('#kmTampil').hidden,
        tombol: !!document.querySelector('#kmMasuk a[href^="/masuk?ke=%2Fkemitraan"]') && !!document.querySelector('#kmMasuk a[href="/kemitraan/masuk"]'), panel: document.querySelectorAll('.ak-tampilan:not([hidden])').length})`);
      assert.deepEqual(k, {masuk: true, galat: false, muat: false, seg: false, tombol: true, panel: 0}, `${uk[0]}: layar masuk salah: ${JSON.stringify(k)}`);
      assert.deepEqual(tab.galat().filter(wajar), [], `${uk[0]}: tanpa sesi tidak boleh ada galat konsol/CSP`);
      assert.ok(!TERLARANG.test(await tab.teks()), `${uk[0]}: teks terlarang di layar masuk`);
      const lb = await tab.lebihLebar(); assert.ok(lb.sw <= uk[0] + 1, `${uk[0]}: scroll horizontal ${lb.sw}`);
    }
  });

  test("cangkang KM staf: delapan segmen, pita empat angka en dash, satu panel tampil, tanpa galat", async () => {
    await staf();
    for (const uk of UKURAN) {
      await buka("/kemitraan?tampil=daerah", uk);
      assert.deepEqual(await tombol(), TAMPILAN, `${uk[0]}: segmen tampilan staf`);
      const p = await tab.eval(`({n: document.querySelectorAll('#kmAngka > div').length, b: [...document.querySelectorAll('#kmAngka b')].map(x => x.textContent), lbl: document.querySelector('#kmAngka span').textContent,
        tampil: [...document.querySelectorAll('.ak-tampilan:not([hidden])')].map(x => x.id), kosong: document.querySelectorAll('#kmv-daerah .ak-kosong').length, tekan: document.querySelector('#kmTampil [aria-pressed=true]').dataset.t})`);
      assert.equal(p.n, 4, `${uk[0]}: pita harus 4 butir`); assert.deepEqual(p.b.slice(2), ["–", "–"], `${uk[0]}: null harus en dash, bukan nol: ${p.b}`);   // tervalidasi dan kunjungan menunggu API (KM-B06 mengisi dua angka pertama dari ringkas.json)
      assert.equal(p.lbl, "Kab/kota berprofil"); assert.deepEqual(p.tampil, ["kmv-daerah"]); assert.equal(p.tekan, "daerah");
      assert.deepEqual(tab.galat().filter(bukanFavicon), [], `${uk[0]}: galat konsol/CSP`);
      assert.ok(!TERLARANG.test(await tab.teks()), `${uk[0]}: teks terlarang`);
      const lb = await tab.lebihLebar(); assert.ok(lb.sw <= uk[0] + 1, `${uk[0]}: scroll horizontal ${lb.sw}`);
    }
    /* klik tiap segmen: panel, pita, URL dan localStorage ikut; panel dibangun sekali */
    await buka("/kemitraan", UKURAN[0]);
    for (const t of TAMPILAN) {
      await tab.klik(`#kmTampil [data-t="${t}"]`);
      await tab.tungguFungsi(`localStorage.getItem("km-tampil") === ${JSON.stringify(t)}`);
      const s = await tab.eval(`({tampil: [...document.querySelectorAll('.ak-tampilan:not([hidden])')].map(x => x.id), url: new URL(location.href).searchParams.get("tampil"), pita: document.querySelector('#kmAngka span').textContent, isi: document.querySelector('#kmv-${t}').children.length})`);
      assert.deepEqual([s.tampil, s.url], [["kmv-" + t], t], `klik ${t}: panel/URL salah ${JSON.stringify(s)}`);
      assert.ok(s.pita && s.isi > 0, `klik ${t}: pita atau isi kosong ${JSON.stringify(s)}`);
    }
    await buka("/kemitraan", UKURAN[0]);   // tampilan terakhir diingat
    assert.equal(await tab.eval("document.querySelector('#kmTampil [aria-pressed=true]').dataset.t"), TAMPILAN.at(-1), "localStorage km-tampil tidak dipakai saat buka tanpa ?tampil=");
    await buka("/kemitraan?tampil=riset", UKURAN[0]);
    assert.equal(await tab.eval("document.querySelector('#kmTampil [aria-pressed=true]').dataset.t"), "riset", "?tampil= harus menang atas ingatan");
    /* helper angka: tahun kosong tidak jadi nol, seri nol semua tidak meledak, desimal maks 1 */
    const g = await tab.eval(`(() => { const d = document.createElement("div"); d.innerHTML = KM.grafik([[2019, 5], [2020, null], [2021, 3]], "Uji", "banjir", {satuan: "kejadian", sumber: "DIBI"});
      return {nilai: [...d.querySelectorAll(".ak-gr-nilai")].map(x => x.textContent), tahun: [...d.querySelectorAll(".ak-gr-tahun")].map(x => x.textContent), cap: d.querySelector(".ak-gcap").textContent,
        sumber: d.querySelector("small")?.textContent, nol: KM.grafik([[2019, 0], [2020, 0]], "Nol", "banjir"), fmt: [KM.fmt(null), KM.fmt(0.4732), KM.fmt(12345)]}; })()`);
    assert.deepEqual([g.nilai, g.tahun], [["5", "3"], ["2019", "2021"]], `grafik: tahun tanpa data harus dilewati, bukan nol: ${JSON.stringify(g)}`);
    assert.match(g.cap, /Puncak 2019: 5 kejadian/); assert.equal(g.sumber, "Sumber: DIBI");
    assert.equal(g.nol, "", "grafik seri nol semua: kosong, bukan galat");
    assert.deepEqual(g.fmt, ["–", "0,5", "12.345"], "fmt: null en dash, maks 1 desimal, titik ribuan");
  });

  test("cangkang KM hak: BP hanya daerah dan masalah, KK tanpa dasbor, AG tanpa tampilan", async () => {
    await staf();
    await buka("/kemitraan?tampil=dasbor", UKURAN[0], sebagai("BP"));
    assert.deepEqual(await tombol(), ["daerah", "masalah"], "BP");
    assert.equal(await tab.eval("document.querySelector('#kmTampil [aria-pressed=true]').dataset.t"), "daerah", "BP minta dasbor harus jatuh ke daerah, bukan membuka dasbor");
    assert.equal(await tab.eval("document.querySelectorAll('.ak-tampilan:not([hidden])').length"), 1);
    await buka("/kemitraan", UKURAN[0], sebagai("KK"));
    assert.deepEqual(await tombol(), TAMPILAN.filter(t => t !== "dasbor"), "KK");
    await buka("/kemitraan", UKURAN[0], sebagai("PM")); assert.deepEqual(await tombol(), TAMPILAN, "PM");
    await buka("/kemitraan", UKURAN[0], sebagai("AG"));
    const a = await tab.eval("({galat: !document.querySelector('#kmGalat').hidden, teks: document.querySelector('#kmGalat').textContent, seg: !document.querySelector('#kmTampil').hidden, panel: document.querySelectorAll('.ak-tampilan:not([hidden])').length})");
    assert.deepEqual([a.galat, a.seg, a.panel], [true, false, 0], "AG: " + JSON.stringify(a)); assert.match(a.teks, /Saya/);
  });

  test("cangkang KM L1: tampilan daerah memuat pita, kartu 24 per halaman, cari 'pulang' satu kartu, tanpa galat", async () => {
    await staf();
    for (const uk of UKURAN) {
      await buka("/kemitraan?tampil=daerah", uk);
      await tab.tungguFungsi("document.querySelectorAll('#kmv-daerah .km-daerah').length > 0");
      const k = await tab.eval(`({pita: [...document.querySelectorAll('#kmAngka b')].map(x => x.textContent), kartu: document.querySelectorAll('#kmv-daerah .km-daerah').length, hal: !!document.querySelector('#kmDHal [data-h="2"]'), chip: document.querySelectorAll('#kmv-daerah .ak-chip button').length})`);
      assert.ok(k.pita[0] !== "–" && k.pita[1] !== "–", `${uk[0]}: dua angka pita pertama harus terisi: ${k.pita}`);
      assert.equal(k.kartu, 24, `${uk[0]}: halaman pertama harus 24 kartu, dapat ${k.kartu}`); assert.ok(k.hal && k.chip >= 6, `${uk[0]}: paginasi atau chip hilang ${JSON.stringify(k)}`);
      await tab.eval(`(() => { const i = document.getElementById("kmDQ"); i.value = "pulang"; i.dispatchEvent(new Event("input", {bubbles: true})); })()`);
      await tab.tungguFungsi("document.querySelectorAll('#kmv-daerah .km-daerah').length === 1");
      assert.match(await tab.eval("document.querySelector('#kmv-daerah .km-daerah h3').textContent"), /Pulang Pisau/);
      assert.deepEqual(tab.galat().filter(bukanFavicon), [], `${uk[0]}: galat konsol/CSP`);
      assert.ok(!TERLARANG.test(await tab.teks()), `${uk[0]}: teks terlarang di daerah`);
      const lb = await tab.lebihLebar(); assert.ok(lb.sw <= uk[0] + 1, `${uk[0]}: scroll horizontal ${lb.sw}`);
    }
  });

  test("cangkang KM L2: lembar daerah menampilkan kepala di bawah 100 ms, tab bab berisi, ikon Buku menuju /kemitraan/buku", async () => {
    await staf();
    for (const uk of UKURAN) {
      await buka("/kemitraan?tampil=daerah", uk);
      await tab.tungguFungsi("document.querySelectorAll('#kmv-daerah .km-daerah').length > 0");
      const o = await tab.eval(`(async () => { const kartu = document.querySelector('#kmv-daerah .km-daerah[data-kab="6211"]') || document.querySelector('#kmv-daerah .km-daerah'); const t0 = performance.now(); kartu.click();
        while (document.querySelector('#kmSheet').hidden || !document.querySelector('#kmSheet .ak-dkepala h2')) await new Promise(r => requestAnimationFrame(() => r()));
        return {dt: performance.now() - t0, nama: document.querySelector('#kmSheet .ak-dkepala h2').textContent, buku: document.querySelector('#kmSheet .ak-dkepala a.km-ik').getAttribute('href'), kab: new URL(location.href).searchParams.get('kab')}; })()`);
      assert.ok(o.dt < 100, `${uk[0]}: kepala lembar tampil ${o.dt.toFixed(1)} ms >= 100 ms`);
      assert.match(o.buku, /^\/kemitraan\/buku\?kab=\d{4}$/); assert.equal(o.buku.slice(-4), o.kab, "?kab= harus mengikuti lembar");
      for (const bab of ["1", "2", "3", "4", "5", "6", "7", "9"]) {
        await tab.tungguFungsi(`!!document.querySelector('#kmSheet .km-bab [data-bab="${bab}"]')`);   // kerangka lembar dipasang lewat KM.nanti
        await tab.klik(`#kmSheet .km-bab [data-bab="${bab}"]`);
        await tab.tungguFungsi(`document.querySelector('#kmBabIsi') && document.querySelector('#kmBabIsi').children.length > 0 && !document.querySelector('#kmBabIsi .ak-hantu')`);
        const t = await tab.eval("document.querySelector('#kmBabIsi').textContent");
        assert.ok(t.trim().length > 20 && !TERLARANG.test(t) && !/\{|\[object/.test(t), `${uk[0]}: bab ${bab} kosong atau bocor: ${t.slice(0, 120)}`);
      }
      const lb = await tab.lebihLebar(); assert.ok(lb.sw <= uk[0] + 1, `${uk[0]}: scroll horizontal ${lb.sw}`);
      assert.deepEqual(tab.galat().filter(bukanFavicon), [], `${uk[0]}: galat konsol/CSP di lembar`);
    }
    /* buka kab, tutup, buka kab yang sama lagi: data sudah di memo, lembar tidak boleh macet di kerangka .ak-hantu */
    await buka("/kemitraan?tampil=daerah&q=pulang", UKURAN[0]);   // ?q= menyaring ke satu kartu (6211 tidak di halaman pertama)
    await tab.tungguFungsi("document.querySelectorAll('#kmv-daerah .km-daerah').length > 0");
    for (const putaran of [1, 2, 3]) {
      await tab.eval(`document.querySelector('#kmv-daerah .km-daerah[data-kab="6211"]').click()`);
      await tab.tungguFungsi("document.querySelector('#kmBabIsi') && document.querySelector('#kmBabIsi').children.length > 0 && !document.querySelector('#kmBabIsi .ak-hantu')");
      assert.ok((await tab.eval("document.querySelector('#kmBabIsi').textContent")).trim().length > 20, `buka ke-${putaran}: bab 1 kosong`);
      await tab.eval("KM.tutupSheet()");
    }
    await buka("/kemitraan?tampil=daerah&kab=6211", UKURAN[0]);   // ?kab= membuka lembar langsung
    await tab.tungguFungsi("!document.querySelector('#kmSheet').hidden && document.querySelector('#kmBabIsi') && !document.querySelector('#kmBabIsi .ak-hantu')");
    assert.match(await tab.eval("document.querySelector('#kmSheet .ak-dkepala h2').textContent"), /Pulang Pisau/);
  });

  test("cangkang KM L2b: bab Wilayah menggambar peta provinsi dengan kab terpilih disorot, bab Panduan memuat daftar pertanyaan tanpa slot kosong", async () => {
    await staf();
    for (const uk of UKURAN) {
      await buka("/kemitraan?tampil=daerah&kab=6211", uk);
      await tab.tungguFungsi("!!document.querySelector('#kmBabIsi svg.km-peta-wil')");
      const pt = await tab.eval(`(() => { const s = document.querySelector('#kmBabIsi svg.km-peta-wil'); return {n: s.querySelectorAll('path:not(.km-celah)').length, pilih: s.querySelectorAll('path.pilih').length, tt: s.querySelector('path.pilih')?.dataset.tt, akhir: s.lastElementChild === s.querySelector('path.pilih'), w: s.getBoundingClientRect().width}; })()`);
      assert.ok(pt.n >= 5, `${uk[0]}: peta hanya ${pt.n} kab`);
      assert.equal(pt.pilih, 1, `${uk[0]}: harus tepat satu kab disorot`);
      assert.ok(pt.akhir, `${uk[0]}: kab terpilih harus digambar terakhir supaya garis tebalnya tidak tertimpa`);
      assert.match(pt.tt, /Pulang Pisau/, `${uk[0]}: tooltip kab terpilih: ${pt.tt}`);
      assert.ok(pt.w > 100 && pt.w <= uk[0], `${uk[0]}: lebar peta ${pt.w}`);
      await tab.klik('#kmSheet .km-bab [data-bab="9"]');
      await tab.tungguFungsi("document.querySelectorAll('#kmBabIsi ol.km-tanya > li').length > 20");
      const t = await tab.eval("document.querySelector('#kmBabIsi').textContent");
      assert.ok(!TERLARANG.test(t) && !/[{}]|\[object/.test(t), `${uk[0]}: panduan bocor: ${t.slice(0, 120)}`);
      assert.deepEqual(await tab.eval("[...document.querySelectorAll('#kmBabIsi a[href^=\"/kemitraan/panduan\"]')].every(a => /^\\/kemitraan\\/panduan\\?kab=6211(&masalah=[^&\\s]+)?$/.test(a.getAttribute('href')))"), true, "tautan cetak panduan harus ?kab=&masalah=");
      assert.deepEqual(tab.galat().filter(bukanFavicon), [], `${uk[0]}: galat konsol/CSP di bab peta/panduan`);
    }
    /* halaman cetak /kemitraan/panduan: dengan masalah (judul masalah + riset) dan tanpa kab (pesan, bukan galat) */
    await buka("/kemitraan/panduan?kab=6211", UKURAN[0]);
    await tab.tungguFungsi("document.querySelectorAll('#pdIsi ol.km-tanya > li').length > 20");
    const pd = await tab.eval("({h1: document.querySelector('#pdJudul').textContent, teks: document.querySelector('#pdIsi').textContent, ns: document.querySelectorAll('#pdIsi details').length})");
    assert.match(pd.h1, /Pulang Pisau/); assert.equal(pd.ns, 8, "8 narasumber"); assert.ok(!TERLARANG.test(pd.teks) && !/[{}]/.test(pd.teks), "panduan cetak bocor");
    await buka("/kemitraan/panduan", UKURAN[0]);
    await tab.tungguFungsi("document.querySelector('#pdIsi .ak-kosong')");
    assert.deepEqual(tab.galat().filter(bukanFavicon), [], "galat konsol/CSP di halaman panduan");
  });

  test("cangkang KM L3: buku profil daerah punya 9 bab h1, A4, tanpa slot bocor, render di bawah 3 dtk, PDF 3 kab minimal 8 halaman", async () => {
    await staf();
    const galatBuku = () => tab.galat().filter(g => bukanFavicon(g) && !/\/pakar|status of (401|404|501|503)/.test(g));   // probe bab 8 (rute pakar C08 belum ada) boleh gagal
    for (const uk of UKURAN) {
      const t0 = Date.now();
      await buka("/kemitraan/buku?kab=6211", uk);
      await tab.tungguFungsi("!!document.querySelector('#bab-9 ol.km-tanya') && !!document.querySelector('#bkPeta svg.km-peta-wil')", 6000);
      assert.ok(Date.now() - t0 < 3000 + 900, `${uk[0]}: buku render ${Date.now() - t0} ms (batas 3 dtk + jeda uji 0,9 dtk)`);   // buka() menunggu 900 ms tetap
      const o = await tab.eval(`({h1: [...document.querySelectorAll('#bkIsi h1')].map(h => h.textContent), kaki: document.querySelectorAll('#bkIsi footer.km-kaki').length, teks: document.querySelector('#bkIsi').textContent, lebar: document.querySelector('#bkIsi').getBoundingClientRect().width,
        terbuka: [...document.querySelectorAll('#bkIsi details')].every(d => d.open), sw: document.documentElement.scrollWidth, tema: document.documentElement.dataset.theme, logo: !!document.querySelector('#bkIsi img'), halaman: getComputedStyle(document.body).display,
        page: [...document.styleSheets].some(ss => { try { return [...ss.cssRules].some(r => r.type === CSSRule.PAGE_RULE && /A4/i.test(r.cssText)); } catch (e) { return false; } })})`);
      assert.ok(o.h1.length >= 9, `${uk[0]}: hanya ${o.h1.length} h1 bab: ${o.h1}`);
      assert.match(o.h1.join("|"), /Pulang Pisau/); assert.ok(o.h1.some(h => /Panduan pendataan$/.test(h)) && o.h1.includes("Lampiran") && o.h1.includes("Ringkasan"));
      assert.ok(o.kaki >= 9, `${uk[0]}: kaki sumber per bab ${o.kaki}`);
      assert.ok(!/\bNaN\b|\bundefined\b|[{]|\[object|\bnull\b|—|Pantau Bencana|\bAnda\b/.test(o.teks), `${uk[0]}: teks bocor: ${(/.{30}(NaN|undefined|[{]|\[object|null|—|Pantau Bencana).{30}/.exec(o.teks) || [""])[0]}`);
      assert.ok(o.terbuka && !o.logo && o.tema === "light" && o.page, `${uk[0]}: ${JSON.stringify({terbuka: o.terbuka, logo: o.logo, tema: o.tema, page: o.page})}`);
      assert.ok(o.sw <= uk[0] + 1, `${uk[0]}: scroll horizontal ${o.sw}`);
      assert.deepEqual(galatBuku(), [], `${uk[0]}: galat konsol/CSP di buku`);
    }
    /* kab bernilai gelap (tanpa masalah, tanpa data) dan kode asing tidak boleh merusak halaman */
    await buka("/kemitraan/buku?kab=abcd", UKURAN[0]);
    assert.equal(await tab.eval("!!document.querySelector('#bkIsi .ak-kosong')"), true, "kode bukan 4 digit harus pesan, bukan buku");
    await buka("/kemitraan/buku?kab=9999", UKURAN[0]);
    await tab.tungguFungsi("!!document.querySelector('#bkIsi .ak-kosong')");
    /* PDF cetak 3 kab: >= 8 halaman, disimpan sebagai artefak (KM_PDF_DIR, bawaan folder sementara) */
    const dir = process.env.KM_PDF_DIR || tmpdir();
    for (const k of ["6211", "3171", "7271"]) {
      await buka(`/kemitraan/buku?kab=${k}`, UKURAN[0]);
      await tab.tungguFungsi("!!document.querySelector('#bab-9 ol.km-tanya') && !!document.querySelector('#bkPeta svg.km-peta-wil')", 6000);
      const pdf = await tab.kirim("Page.printToPDF", {preferCSSPageSize: true, printBackground: true});
      const buf = Buffer.from(pdf.data, "base64"), n = (buf.toString("latin1").match(/\/Type\s*\/Page[^s]/g) || []).length;
      writeFileSync(join(dir, `km-buku-${k}.pdf`), buf);
      assert.ok(n >= 8, `${k}: PDF hanya ${n} halaman (minimal 8)`);
    }
    /* buku provinsi */
    await buka("/kemitraan/buku?prov=62", UKURAN[0]);
    await tab.tungguFungsi("document.querySelectorAll('#bkIsi h1').length >= 3 && !!document.querySelector('#bkPeta svg.km-peta-wil')", 6000);
    assert.match(await tab.eval("document.querySelector('#bkIsi').textContent"), /Kalimantan Tengah/);
    assert.deepEqual(galatBuku(), [], "galat konsol/CSP di buku provinsi");
  });

  /* KM-D02: halaman daftar dan masuk (publik, tanpa sesi). Kampus aktif dibuat lewat API sungguhan (daftar multipart lalu setujui staf), bukan disisipkan ke D1. */
  const PDF = new Uint8Array([...new TextEncoder().encode("%PDF-1.4\n1 0 obj<<>>endobj\n"), ...Array(300).fill(65)]);
  let nD2 = 0;
  async function kampusUji(peran = "mitra") {
    const n = ++nD2, d = {nama: `Universitas Layar ${n} Nusantara`, singkatan: "ULN", jenis: "ptn", prov: "62", pic_nama: "Koordinator " + n, pic_jabatan: "Dosen", pic_email: `kk${n}@layar.ac.id`, pic_wa: "08127000" + String(1000 + n), setuju: true};
    const f = new FormData(); f.append("data", JSON.stringify(d)); f.append("surat", new File([PDF], "surat.pdf", {type: "application/pdf"}));
    const {body, headers} = await badanPanjang(f);
    const r = await dunia.mf.dispatchFetch(dunia.base + "/api/kemitraan/daftar/kampus", {method: "POST", headers, body}); assert.equal(r.status, 201, await r.text());
    const id = (await dunia.DB.prepare("SELECT id FROM institusi WHERE nama = ?").bind(d.nama).first()).id;
    const s = await dunia.api("POST", `/api/kemitraan/kampus/${id}`, {aksi: "setujui", peran}); assert.equal(s.s, 200, s.t);
    return {id, email: d.pic_email, nama: d.nama, token: s.j.token};
  }
  const isiForm = nilai => tab.eval(`(() => { for (const [id, v] of Object.entries(${JSON.stringify(nilai)})) { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event("input", {bubbles: true})); } })()`);
  const tunggu = ms => new Promise(r => setTimeout(r, ms));
  const pilihOpsi = async (id, cari, nilai) => {
    await tab.eval(`document.querySelector("#${id} .ak-kbtn").click()`); await tunggu(250);
    await tab.eval(`(() => { const q = document.querySelector("#${id} input"); q.value = ${JSON.stringify(cari)}; q.dispatchEvent(new Event("input", {bubbles: true})); })()`); await tunggu(350);
    await tab.eval(`document.querySelector('#${id} button[data-v="${nilai}"]').click()`);
  };
  const galatD2 = () => tab.galat().filter(wajar);
  const jalurAktif = "[...document.querySelectorAll('[data-sebagai]')].map(b => b.dataset.sebagai + ':' + b.getAttribute('aria-pressed'))";

  test("cangkang KM D2 daftar anggota: formulir terkirim menampilkan pesan sukses, 1440 dan 390 tanpa galat atau gulir mendatar", async () => {
    await tamu();
    const kampus = await kampusUji();
    for (const [i, uk] of UKURAN.entries()) {
      tab.kosongkanGalat();
      await buka("/kemitraan/daftar", uk);
      await tab.tungguFungsi("!!document.querySelector('#dfKampus .ak-kbtn')", 6000);
      assert.deepEqual(await tab.eval(jalurAktif), ["anggota:true", "kampus:false"], `${uk[0]}: pilihan jalur`);
      assert.ok(await tab.eval(`[...document.querySelectorAll('.km-bagi')].every(g => { const w = [...g.children].map(b => Math.round(b.getBoundingClientRect().width)); return Math.max(...w) - Math.min(...w) <= 2; })`), `${uk[0]}: baris pilihan tidak dibagi rata`);
      assert.ok(await tab.eval("[...document.querySelectorAll('.km-bagi button')].every(b => b.querySelector('svg'))"), `${uk[0]}: pilihan tanpa ikon`);
      assert.ok(!TERLARANG.test(await tab.teks()), `${uk[0]}: teks terlarang di formulir`);
      /* kirim kosong: pesan isian, bukan permintaan */
      await tab.eval("document.getElementById('dfKirim').click()"); await tunggu(200);
      assert.match(await tab.eval("document.getElementById('dfPesan').textContent"), /nama/i, `${uk[0]}: pesan isian kosong`);
      await isiForm({dfNama: `Dosen Layar ${i}`, dfWa: `08131230${i}00`, dfEmail: `dosen${i}@layar.ac.id`, dfProdi: "Kesehatan Masyarakat", dfAngkatan: "2005"});
      await pilihOpsi("dfKampus", "Layar", kampus.id);
      await pilihOpsi("dfKab", "Pulang Pisau", "6211");
      await tab.eval(`document.querySelector('[data-keahlian="medis"]').click()`);
      await tab.eval(`document.querySelector('[data-unsur="alumni"]').click()`);
      assert.equal(await tab.eval("document.getElementById('dfAlumni').hidden"), false, `${uk[0]}: kolom alumni`);
      await tab.eval(`document.querySelector('[data-unsur="dosen"]').click()`);
      /* tanpa centang PDP: ditahan di klien */
      await tab.eval("document.getElementById('dfKirim').click()"); await tunggu(200);
      assert.match(await tab.eval("document.getElementById('dfPesan').textContent"), /persetujuan/i, `${uk[0]}: PDP wajib`);
      const lb = await tab.lebihLebar(); assert.ok(lb.sw <= uk[0] + 1, `${uk[0]}: scroll horizontal ${lb.sw}`);
      await tab.eval("document.getElementById('dfSetuju').click(); document.getElementById('dfKirim').click()");
      await tab.tungguFungsi("!!document.querySelector('.km-sukses')", 8000);
      assert.match(await tab.teks(), /Pendaftaran terkirim/);
      assert.deepEqual(galatD2(), [], `${uk[0]}: galat konsol/CSP di halaman daftar`);
    }
    const n = await dunia.DB.prepare("SELECT count(*) n FROM km_anggota a JOIN relawan r ON r.id = a.relawan_id WHERE r.jalur = 'kampus' AND r.kampus_id = ?").bind(kampus.id).first();
    assert.equal(n.n, 2, "dua pendaftaran anggota harus tersimpan di D1");
  });

  test("cangkang KM D2 daftar kampus: surat PDF terkirim, kampus berstatus menunggu; PDF terlalu besar ditahan di klien", async () => {
    await tamu();
    for (const [i, uk] of UKURAN.entries()) {
      tab.kosongkanGalat();
      await buka("/kemitraan/daftar?sebagai=kampus", uk);
      await tab.tungguFungsi("!!document.querySelector('#dfProv .ak-kbtn')", 6000);
      assert.deepEqual(await tab.eval(jalurAktif), ["anggota:false", "kampus:true"]);
      await isiForm({dfNamaK: `Politeknik Layar ${i} Mandiri`, dfSingk: "PLM", dfPic: "Koordinator Layar", dfJab: "Dosen", dfWaK: `0812888${i}001`, dfEmailK: `pic${i}@poltek-layar.ac.id`});
      await pilihOpsi("dfProv", "Kalimantan Tengah", "62");
      await tab.eval("document.getElementById('dfSetuju').click()");
      const pasang = (isi, ukuran) => tab.eval(`(() => { const dt = new DataTransfer(); dt.items.add(new File([${isi}], "surat.pdf", {type: "application/pdf"})); document.getElementById("dfSurat").files = dt.files; document.getElementById("dfKirim").click(); })()`);
      await pasang(`new Uint8Array(${2 * 1048576 + 10})`); await tunggu(250);
      assert.match(await tab.eval("document.getElementById('dfPesan').textContent"), /2 MB/, `${uk[0]}: PDF besar harus ditahan`);
      const lb = await tab.lebihLebar(); assert.ok(lb.sw <= uk[0] + 1, `${uk[0]}: scroll horizontal ${lb.sw}`);
      await pasang(JSON.stringify("%PDF-1.4\n1 0 obj<<>>endobj\n" + "A".repeat(300)));
      await tab.tungguFungsi("!!document.querySelector('.km-sukses')", 8000);
      assert.match(await tab.teks(), /Pendaftaran kampus terkirim/);
      assert.deepEqual(galatD2(), [], `${uk[0]}: galat konsol/CSP`);
    }
    const n = await dunia.DB.prepare("SELECT count(*) n FROM km_kampus k JOIN institusi i ON i.id = k.institusi_id WHERE k.status = 'menunggu' AND i.nama LIKE 'Politeknik Layar%'").first();
    assert.equal(n.n, 2, "dua kampus menunggu harus tersimpan");
  });

  test("cangkang KM D2 masuk: atur sandi lewat tautan sekali pakai, token dibuang dari alamat, lalu masuk ke tampilan Kampus; sandi salah ditolak", async () => {
    await tamu();
    const kampus = await kampusUji();
    tab.kosongkanGalat();
    await buka("/kemitraan/masuk", UKURAN[1]);
    assert.equal(await tab.eval("!!document.getElementById('msEmail') && !!document.getElementById('msSandi') && !document.getElementById('msSandi2')"), true);
    await isiForm({msEmail: kampus.email, msSandi: "sandi-yang-salah-1"});
    await tab.eval("document.getElementById('msKirim').click()"); await tab.tungguFungsi("!document.getElementById('msPesan').hidden", 6000);
    assert.match(await tab.eval("document.getElementById('msPesan').textContent"), /salah/i);
    const lb = await tab.lebihLebar(); assert.ok(lb.sw <= 391, `390: scroll horizontal ${lb.sw}`);
    assert.ok(!TERLARANG.test(await tab.teks()), "390: teks terlarang");
    await buka("/kemitraan/masuk?atur=bukan-token", UKURAN[0]);
    assert.match(await tab.teks(), /Tautan atur sandi tidak sah/);
    await buka(`/kemitraan/masuk?atur=${kampus.token}`, UKURAN[0]);
    assert.equal(await tab.eval("location.search"), "", "token harus dibuang dari bilah alamat");
    await isiForm({msSandi: "sandi-koordinator-baru", msSandi2: "beda-sekali-ya"});
    await tab.eval("document.getElementById('msKirim').click()"); await tunggu(200);
    assert.match(await tab.eval("document.getElementById('msPesan').textContent"), /sama/);
    await isiForm({msSandi2: "sandi-koordinator-baru"});
    await tab.eval("document.getElementById('msKirim').click()");
    await tab.tungguFungsi("/Sandi tersimpan/.test(document.body.innerText)", 8000);
    await buka("/kemitraan/masuk", UKURAN[0]);
    await isiForm({msEmail: kampus.email, msSandi: "sandi-koordinator-baru"});
    await tab.eval("document.getElementById('msKirim').click()");
    await tab.tungguFungsi("location.pathname === '/kemitraan' && location.search === '?tampil=kampus'", 8000);
    assert.deepEqual(galatD2().filter(g => !/status of 40[13]/.test(g)), [], "galat konsol/CSP di alur masuk");
  });

  test("cangkang KM D4 kampus: ST menyaring Menunggu, membuka lembar, menyetujui dan menerima tautan atur sandi; 390 tanpa gulir mendatar", async () => {
    await staf();
    const d = {nama: "Universitas Menunggu Layar Nusantara", singkatan: "UML", jenis: "ptn", prov: "62", pic_nama: "Koordinator Menunggu", pic_jabatan: "Dosen", pic_email: "menunggu@layar.ac.id", pic_wa: "081270009999", setuju: true};
    const f = new FormData(); f.append("data", JSON.stringify(d)); f.append("surat", new File([PDF], "surat.pdf", {type: "application/pdf"}));
    const {body, headers} = await badanPanjang(f);
    const r = await dunia.mf.dispatchFetch(dunia.base + "/api/kemitraan/daftar/kampus", {method: "POST", headers, body}); assert.equal(r.status, 201, await r.text());
    for (const uk of [...UKURAN].reverse()) {   // 390 dulu: 1440 menyetujui kampus sehingga tidak lagi Menunggu
      tab.kosongkanGalat();
      await buka("/kemitraan?tampil=kampus", uk);
      await tab.tungguFungsi("!!document.querySelector('#kmv-kampus button[data-s=\"menunggu\"]')", 8000);
      await tab.eval("document.querySelector('#kmv-kampus button[data-s=\"menunggu\"]').click()");
      await tab.tungguFungsi("!!document.querySelector('#kmv-kampus button[data-id]')", 6000);
      assert.match(await tab.eval("document.querySelector('#kmv-kampus').textContent"), /Menunggu Layar/, `${uk[0]}: kampus menunggu tidak tampil`);
      const lb = await tab.lebihLebar(); assert.ok(lb.sw <= uk[0] + 1, `${uk[0]}: scroll horizontal ${lb.sw}`);
      assert.ok(!TERLARANG.test(await tab.teks()), `${uk[0]}: teks terlarang`);
      if (uk[0] !== 1440) continue;
      await tab.eval("[...document.querySelectorAll('#kmv-kampus button[data-id]')].find(b => /Menunggu Layar/.test(b.textContent)).click()");
      await tab.tungguFungsi("!!document.querySelector('#kmSIsi [data-kp=\"setujui\"]')", 6000);
      await tab.eval("document.querySelector('#kmSIsi [data-kp=\"setujui\"]').click()");
      await tab.tungguFungsi("!!document.querySelector('#kmTautan input')", 8000);
      assert.match(await tab.eval("document.querySelector('#kmTautan input').value"), /\/kemitraan\/masuk\?atur=/);
      assert.deepEqual(galatD2(), [], "galat konsol/CSP di tampilan kampus");
    }
    const k = await dunia.DB.prepare("SELECT k.status FROM km_kampus k JOIN institusi i ON i.id = k.institusi_id WHERE i.nama = ?").bind(d.nama).first();
    assert.equal(k.status, "aktif");
  });

  test("cangkang KM C4 masalah: ST mengajukan, menyaring, membuka lembar, memvalidasi dengan nilai; 390 tanpa gulir mendatar", async () => {
    await staf();
    const judul = "Peta rawan banjir kecamatan belum diperbarui sejak 2019";
    const a = await dunia.api("POST", "/api/kemitraan/masalah", {kab4: "6211", bahaya: "banjir", aspek: "A5", judul, uraian: "Peta rawan banjir tingkat kecamatan yang dipakai BPBD masih memakai data 2019 dan belum memuat perubahan alur sungai serta permukiman baru sesudahnya."});
    assert.equal(a.s, 201, a.t);
    for (const uk of [...UKURAN].reverse()) {
      tab.kosongkanGalat();
      await buka("/kemitraan?tampil=masalah", uk);
      await tab.tungguFungsi("!!document.querySelector('#kmv-masalah button[data-id]')", 8000);
      await tab.eval("(() => { const s = document.getElementById('kmmStatus'); s.value = 'diajukan'; s.dispatchEvent(new Event('change', {bubbles: true})); })()");
      await tab.tungguFungsi("/sesuai saringan/.test(document.getElementById('kmmKet').textContent)", 6000);
      assert.match(await tab.eval("document.querySelector('#kmv-masalah').textContent"), /Peta rawan banjir kecamatan/, `${uk[0]}: masalah diajukan tidak tampil`);
      const lb = await tab.lebihLebar(); assert.ok(lb.sw <= uk[0] + 1, `${uk[0]}: scroll horizontal ${lb.sw}`);
      assert.ok(!TERLARANG.test(await tab.teks()), `${uk[0]}: teks terlarang`);
      if (uk[0] !== 1440) continue;
      await tab.eval("document.querySelector('#kmv-masalah button[data-id]').click()");
      await tab.tungguFungsi("!!document.querySelector('#kmSIsi [data-ke=\"tervalidasi\"]')", 6000);
      await tab.eval("document.querySelector('#kmSIsi [data-ke=\"tervalidasi\"]').click()");
      assert.match(await tab.eval("document.getElementById('kmmCatat').textContent"), /Pilih nilai/, "nilai kosong harus ditolak");
      await tab.eval("document.querySelectorAll('#kmSIsi select[data-n]').forEach(x => { x.value = '2'; })");
      await tab.eval("document.querySelector('#kmSIsi [data-ke=\"tervalidasi\"]').click()");
      await tab.tungguFungsi("!document.getElementById('kmSheet') || document.getElementById('kmSheet').hidden", 8000);
      assert.deepEqual(galatD2(), [], "galat konsol/CSP di tampilan masalah");
    }
    const m = await dunia.DB.prepare("SELECT status, kelas FROM km_masalah WHERE judul = ?").bind(judul).first();
    assert.equal(m.status, "tervalidasi");
    assert.ok(m.kelas, "kelas harus terisi setelah validasi");
  });

  const tungguDb = async (sql, nilai, ms = 10000) => { const t0 = Date.now(); for (;;) { const n = (await dunia.DB.prepare(sql).first()).n; if (n === nilai) return n; if (Date.now() - t0 > ms) return n; await new Promise(r => setTimeout(r, 200)); } };
  const luring = offline => tab.kirim("Network.emulateNetworkConditions", {offline, latency: 0, downloadThroughput: -1, uploadThroughput: -1});

  test("cangkang KM C5 saya BP: kode keluar dari alamat, 3 jawaban diisi tanpa sinyal terkirim tepat sekali saat sinyal kembali, koreksi terkirim; 390 tanpa gulir mendatar", async () => {
    const tgl = new Date().toISOString().slice(0, 10);
    const k = await dunia.api("POST", "/api/kemitraan/kunjungan", {kab4: "6211", tanggal: tgl, narasumber: ["bpbd", "warga"], tim: [{nama: "Tim Uji Layar", lapangan: true}]});
    assert.equal(k.s, 201, k.t);
    const mulaiK = await dunia.api("POST", `/api/kemitraan/kunjungan/${k.j.id}/status`, {ke: "berjalan"}); assert.equal(mulaiK.s, 200, mulaiK.t);
    const kode = k.j.tim_kode[0].kode;
    await tamu(); tab.kosongkanGalat();
    await buka("/kemitraan/saya#k=" + kode, UKURAN[1]);
    assert.equal(await tab.eval("location.hash + '|' + location.search"), "|", "fragmen kode harus hilang dari alamat");
    assert.equal(await tab.eval("sessionStorage.getItem('km_kode')"), kode);
    await tab.tungguFungsi("!!document.querySelector('#syKerja button[data-id]')", 8000);
    assert.match(await tab.teks(), /Pulang Pisau/);
    const lb = await tab.lebihLebar(); assert.ok(lb.sw <= 391, `390: scroll horizontal ${lb.sw}`);
    assert.ok(!TERLARANG.test(await tab.teks()), "teks terlarang di halaman saya");
    await tab.eval("document.querySelector('#syKerja button[data-id]').click()");
    await tab.tungguFungsi("document.querySelectorAll('#syTanya li[data-id]').length >= 3", 8000);
    assert.deepEqual(galatD2(), [], "galat konsol/CSP di halaman saya BP");
    await luring(true);
    await tab.eval(`(() => { const li = document.querySelectorAll('#syTanya li[data-id]');
      li[0].querySelector('button[data-p="ya"]').click(); li[1].querySelector('button[data-p="sebagian"]').click();
      const t = li[2].querySelector('textarea'); t.value = 'Catatan uji tanpa sinyal'; t.dispatchEvent(new Event('input', {bubbles: true})); })()`);
    assert.match(await tab.eval("document.getElementById('syJml').textContent"), /3 jawaban belum disimpan/);
    await tab.eval("document.getElementById('sySimpan').click()");
    await tab.tungguFungsi("/3 jawaban tersimpan di perangkat/.test(document.getElementById('sySimpanCatat').textContent)", 6000);
    assert.equal(await tungguDb("SELECT count(*) n FROM km_jawaban", 0, 800), 0, "tanpa sinyal tidak ada jawaban yang boleh sampai");
    await luring(false);
    await tab.eval("window.dispatchEvent(new Event('online'))");
    assert.equal(await tungguDb("SELECT count(*) n FROM km_jawaban", 3), 3, "3 jawaban harus terkirim saat sinyal kembali");
    await tab.eval("window.dispatchEvent(new Event('online'))"); await tunggu(800);
    assert.equal(await tungguDb("SELECT count(*) n FROM km_jawaban", 3, 500), 3, "kiriman ulang tidak boleh menggandakan jawaban");
    await tab.tungguFungsi("(document.querySelector('.antre-pita') || {hidden: true}).hidden", 6000);
    /* koreksi angka profil: terkirim langsung */
    await tab.eval("(() => { document.getElementById('syKBaru').value = '150000'; document.getElementById('syKSumber').value = 'Data BPS kabupaten 2025'; document.getElementById('syKKirim').click(); })()");
    await tab.tungguFungsi("/menunggu telaah/.test(document.getElementById('syKOk').textContent)", 6000);
    assert.equal((await dunia.DB.prepare("SELECT count(*) n FROM km_koreksi WHERE kunjungan_id = ?").bind(k.j.id).first()).n, 1);
    assert.deepEqual(galatD2().filter(g => !/ERR_INTERNET_DISCONNECTED/.test(g)), [], "galat konsol/CSP sesudah kirim");   // satu-satunya galat sah: percobaan kirim saat sengaja tanpa sinyal
  });

  test("cangkang KM D3 saya AG: kartu panggilan dan profil anggota tampil, tombol 56 px di 390, fragmen kode hilang, tanpa gulir mendatar", async () => {
    const stub = `(() => { const f = window.fetch, j = o => Promise.resolve(new Response(JSON.stringify(o), {status: 200, headers: {"content-type": "application/json"}}));
      window.fetch = (u, o) => { const s = String(u);
        if (s.includes("/api/kemitraan/saya")) return j({jenis: "AG", profil: {nama: "Anggota Uji", status: "diverifikasi", unsur: "dosen", prodi: "Kesehatan Masyarakat", angkatan: 2005, mentor: 1, kampus: "Kampus Uji"}});
        if (s.includes("/api/relawan/saya") && (!o || !o.method || o.method === "GET")) return j({relawan: {nama: "Anggota Uji", status: "diverifikasi", keahlian: ["medis"]}, penugasan: [{id: "a1", status: "ditawarkan", judul: "Pos kesehatan uji", bencana: "banjir", kab: "Pulang Pisau", prov: "62", mulai: "2026-12-10", catatan: null}], jam: [], jam_sah_menit: 0, pelatihan: []});
        return f(u, o); }; })()`;
    await tamu(); tab.kosongkanGalat();
    for (const uk of [...UKURAN].reverse()) {
      await buka("/kemitraan/saya#k=" + dunia.kode.relawan, uk, stub);
      assert.equal(await tab.eval("location.hash"), "", `${uk[0]}: fragmen kode harus hilang`);
      await tab.tungguFungsi("!!document.querySelector('.km-panggil')", 8000);
      const t = await tab.teks();
      assert.match(t, /Anggota Uji/); assert.match(t, /Pos kesehatan uji/); assert.match(t, /Saya siap bertugas/);
      assert.ok(!TERLARANG.test(t), `${uk[0]}: teks terlarang`);
      const tinggi = await tab.eval("[...document.querySelectorAll('.km-panggil .ak-tbl')].map(b => Math.round(b.getBoundingClientRect().height))");
      assert.ok(tinggi.length === 2 && tinggi.every(h => h >= 56), `${uk[0]}: tombol panggilan kurang dari 56 px: ${tinggi}`);
      const l = await tab.lebihLebar(); assert.ok(l.sw <= uk[0] + 1, `${uk[0]}: scroll horizontal ${l.sw}`);
      assert.deepEqual(galatD2(), [], `${uk[0]}: galat konsol/CSP di halaman saya AG`);
    }
  });

  /* kontras WCAG dari computed style: warna apa pun yang diterima canvas (oklch, color-mix) diubah ke sRGB lewat piksel */
  const KONTRAS = `(sel) => { const cv = document.createElement("canvas").getContext("2d", {willReadFrequently: true});
    const rgb = c => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = "#000"; cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); return [...cv.getImageData(0, 0, 1, 1).data].slice(0, 3); };
    const lum = ([r, g, b]) => { const f = v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; return .2126 * f(r) + .7152 * f(g) + .0722 * f(b); };
    return [...document.querySelectorAll(sel)].map(e => { const kartu = e.closest(".ak-panel, .ak-orang"); const a = lum(rgb(getComputedStyle(e).color)), b = lum(rgb(getComputedStyle(kartu).backgroundColor));
      return {sel: e.tagName + "." + kartu.className, kontras: (Math.max(a, b) + .05) / (Math.min(a, b) + .05)}; }); }`;
  test("cangkang KM L8: tema gelap kontras teks kartu minimal 4,5:1 (juga terang)", async () => {
    await staf();
    await buka("/kemitraan?tampil=daerah", UKURAN[0]);
    for (const tema of ["dark", "light"]) {
      await tab.eval(`document.documentElement.dataset.theme = ${JSON.stringify(tema)}`);
      await new Promise(r => setTimeout(r, 200));
      const k = await tab.eval(`(${KONTRAS})("#kmv-daerah .ak-orang h3, #kmv-daerah .ak-orang .ak-mlabel, #kmv-daerah .ak-orang .ak-metrik b")`);
      assert.ok(k.length >= 2, `${tema}: tidak ada teks kartu untuk diukur`);
      for (const x of k) assert.ok(x.kontras >= 4.5, `${tema}: kontras ${x.kontras.toFixed(2)} < 4,5 pada ${x.sel}`);
    }
    assert.equal(await tab.eval("getComputedStyle(document.querySelector('#kmv-daerah .ak-orang')).backgroundColor !== getComputedStyle(document.body).backgroundColor"), true, "kartu harus beda dari latar halaman di tema terang");
  });

  test("cangkang KM L9: klik segmen ke bingkai berikutnya di bawah 100 ms", async () => {
    await staf();
    for (const uk of UKURAN) {
      await buka("/kemitraan?tampil=daerah", uk);
      const ukur = await tab.eval(`(async () => { const hasil = {}; for (const t of ${JSON.stringify(TAMPILAN.slice(1))}.concat(["daerah"])) { const b = document.querySelector('#kmTampil [data-t="' + t + '"]');
        const t0 = performance.now(); b.click(); await new Promise(r => requestAnimationFrame(() => r())); const dt = performance.now() - t0;
        hasil[t] = {dt, tampil: !document.querySelector('#kmv-' + t).hidden}; await new Promise(r => setTimeout(r, 250)); } return hasil; })()`);
      for (const [t, x] of Object.entries(ukur)) {
        assert.ok(x.tampil, `${uk[0]}: panel ${t} tidak tampil di bingkai berikutnya`);
        assert.ok(x.dt < 100, `${uk[0]}: klik ${t} ke bingkai berikutnya ${x.dt.toFixed(1)} ms >= 100 ms (INP buruk; bangun() harus lewat nanti())`);
      }
    }
  });
}
