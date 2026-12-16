// Tangkapan layar peta Centurisk97 untuk Laporan Penggunaan Data Kemenhut (11 Des 2026).
// Kode layar dari folder kerja (server statis public/ di port 8814, lihat .claude/launch.json "statis-8814"),
// data /data/** ditarik dari centurisk97.id supaya titik panas sama dengan situs hari ini.
//   node data/laporan-bnpb/kajian/penggunaan-data-kemenhut-2026-12-11/foto_layar.mjs
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { luncur } from '../../generator/pw.mjs';

const SINI = path.dirname(fileURLToPath(import.meta.url));
const KE = n => path.join(SINI, 'dokumentasi', n);
const ASAL = 'http://localhost:8814';

const FOTO = [
  // [berkas, lat, lon, zoom, lapisan yang dinyalakan (data-l), potong ke bidang peta?]
  ['1-kawasan-hutan-status-2026.png', -1.2, 113.6, 6.2, ['hutan']],
  ['2-kawasan-hutan-fungsi-gdb.png', -1.2, 113.6, 6.2, ['kawasan']],
  ['3-titik-panas-kawasan-merauke.png', -8.0, 138.6, 8.2, ['kawasan']],
  ['4-batas-pbph-2026.png', -1.3, 114.0, 7.4, ['konsesig']],
];

const b = await luncur();
for (const [nama, lat, lon, z, lapis, potong] of FOTO) {
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, locale: 'id-ID', timezoneId: 'Asia/Jakarta' });
  const p = await ctx.newPage();
  await p.route(`${ASAL}/data/**`, async r => {
    const u = new URL(r.request().url());
    try {
      const res = await fetch('https://centurisk97.id' + u.pathname + u.search);
      if (!res.ok) return r.continue();
      await r.fulfill({ status: 200, body: Buffer.from(await res.arrayBuffer()), headers: { 'content-type': res.headers.get('content-type') || 'application/json' } });
    } catch { await r.continue(); }
  });
  await p.goto(`${ASAL}/?lat=${lat}&lon=${lon}&z=${z}`, { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(9000);
  // tutup pop-up situasi bila muncul
  for (const t of await p.locator('button:has-text("Tutup")').all()) { if (await t.isVisible()) await t.click().catch(() => {}); }
  await p.evaluate(ls => {
    for (const l of ls) {
      const i = document.querySelector(`input[data-l="${l}"]`);
      if (i && !i.checked) { i.checked = true; i.dispatchEvent(new Event('change', { bubbles: true })); i.dispatchEvent(new Event('input', { bubbles: true })); }
    }
  }, lapis);
  await p.waitForTimeout(12000);
  for (let k = 0; k < 3; k++) {   // pop-up situasi muncul sesudah data siap; tutup sampai hilang
    for (const t of await p.locator('button[aria-label="Tutup"], button:has-text("Tutup"), button:has-text("×")').all()) { if (await t.isVisible()) await t.click().catch(() => {}); }
    await p.keyboard.press('Escape');
    await p.waitForTimeout(800);
  }
  await p.waitForTimeout(2000);
  await p.screenshot({ path: KE(nama), ...(potong ? { clip: potong } : {}) });
  console.log('foto', nama);
  await ctx.close();
}
await b.close();
