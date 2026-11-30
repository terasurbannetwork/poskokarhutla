// Render diagram HTML kajian prediksi banjir jadi PNG 2x.  node render.mjs alur  -> ../gbr/pbg-alur.png
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';
const DI = path.dirname(fileURLToPath(import.meta.url));
const GEN = path.resolve(DI, '../../../laporan-bnpb/generator') + '/';
const { luncur } = await import(pathToFileURL(GEN + 'pw.mjs').href);
const FONT = 'file:///' + process.env.USERPROFILE.replace(/\\/g, '/') + '/.claude/skills/ppt-konsultan/bnpb/assets/fonts';
const b = await luncur();
const p = await b.newPage({ viewport: { width: 1600, height: 1200 }, deviceScaleFactor: 2 });
for (const nama of process.argv.slice(2)) {
  const html = fs.readFileSync(path.join(DI, nama + '.html'), 'utf8').replaceAll('url(FONT/', `url(${FONT}/`);
  await p.setContent(html, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await (await p.$('#w')).screenshot({ path: path.join(DI, '../gbr', 'pbg-' + nama + '.png') });
  console.log('ok', nama);
}
await b.close();
