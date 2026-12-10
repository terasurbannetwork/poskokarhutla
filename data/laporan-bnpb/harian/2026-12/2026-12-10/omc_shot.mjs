import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const DI = path.dirname(fileURLToPath(import.meta.url));
const { luncur } = await import(pathToFileURL(path.resolve(DI, '../../../generator/pw.mjs')).href);

const [htmlPath, pngPath] = process.argv.slice(2);
const browser = await luncur();
try {
  const page = await browser.newPage({ viewport: { width: 1456, height: 640 }, deviceScaleFactor: 3 });
  await page.goto(pathToFileURL(path.resolve(htmlPath)).href, { waitUntil: 'load' });
  await page.waitForTimeout(250);
  await page.screenshot({ path: path.resolve(pngPath) });
} finally {
  await browser.close();
}
