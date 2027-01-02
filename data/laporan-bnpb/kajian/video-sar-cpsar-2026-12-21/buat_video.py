"""Video edukasi SAR dan CP-SAR: animasi datar, tokoh petugas BNPB, suara AI.

Pemilik 21 Des 2026: "coba buat video edukasinya dengan menggunakan ilustrasi, ada logo bnpb dan baju bnpb,
gayanya seperti youtube kok bisa, yaa animasi seperti itu lah. VO dari AI".
Isi mengikuti dokumen "SAR dan CP-SAR" (kajian/panduan-sar-cpsar-2026-12-19, Revisi 5).

    py -3.14 buat_video.py              # suara + render penuh ke Revisi N
    py -3.14 buat_video.py --cek        # gambar diam tiap kalimat untuk diperiksa
Suara: edge-tts id-ID-ArdiNeural. Render: Playwright (Chromium cache) ke ffmpeg.
"""
import asyncio
import base64
import hashlib
import io
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SINI = Path(__file__).resolve().parent
AKAR = SINI.parents[3]
REVISI = 'Revisi 1'
KELUAR = SINI / REVISI / 'Video SAR dan CP-SAR.mp4'
SUARA_DIR = SINI / 'suara'
CEK_DIR = SINI / 'cek'
CHROME = Path.home() / 'AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe'
LOGO_BNPB = AKAR / 'data/kajian-bnpb/skill/surat-bnpb/assets/logo-bnpb.png'
LOGO_KRIS = AKAR / 'data/laporan-bnpb/generator/sampul/media/kris-logo.png'
SUARA, LAJU = 'id-ID-ArdiNeural', '+6%'
FPS, SR = 30, 24000
LEAD, GAP, TAIL = 0.7, 0.35, 0.9

ADEGAN = [
    ('pembuka', [
        'Halo! Kalau di BNPB kita mendengar kata SAR, yang terbayang biasanya tim pencarian dan pertolongan.',
        'Tapi ada SAR lain yang sama pentingnya saat bencana.',
        'SAR yang ini adalah radar satelit, yang bisa melihat bumi menembus awan, siang maupun malam.',
        'Bagaimana caranya? Yuk kita bahas.']),
    ('optik', [
        'Satelit pengamat bumi bekerja dengan dua cara.',
        'Satelit optik bekerja seperti kamera: ia menangkap cahaya matahari yang dipantulkan permukaan bumi.',
        'Masalahnya, saat banjir atau erupsi, langit Indonesia hampir selalu tertutup awan, asap, atau abu.',
        'Kamera optik hanya melihat puncak awan.',
        'Radar berbeda. Radar membawa senternya sendiri, berupa gelombang mikro.',
        'Gelombang mikro menembus awan, dan radar tetap bekerja siang maupun malam.']),
    ('sar', [
        'SAR adalah singkatan dari Synthetic Aperture Radar.',
        'Satelit SAR memancarkan denyut gelombang mikro, miring ke samping bawah.',
        'Sebagian gelombang memantul kembali ke satelit.',
        'Satelit mencatat seberapa kuat pantulannya, dan kapan pantulan itu tiba.',
        'Kumpulan pantulan inilah yang menjadi citra SAR: terang berarti banyak pantulan, gelap berarti sedikit.']),
    ('apertur', [
        'Masalahnya, citra radar yang tajam butuh antena yang sangat panjang, sampai beberapa kilometer.',
        'Satelit tidak mungkin membawa antena sepanjang itu.',
        'Jadi satelit memakai trik: sambil terus bergerak, ia merekam satu titik dari banyak posisi.',
        'Komputer lalu menggabungkan semua rekaman itu, seolah berasal dari satu antena raksasa.',
        'Itulah apertur sintetis. Mirip memotret panorama dengan ponsel yang kita geser pelan.']),
    ('terang', [
        'Lalu, kenapa citra SAR sangat berguna saat bencana?',
        'Kuncinya ada pada cara permukaan memantulkan gelombang.',
        'Air yang tenang bekerja seperti cermin. Gelombang memantul menjauh, sehingga genangan tampak gelap.',
        'Bangunan membentuk sudut siku dengan tanah. Gelombang memantul dua kali lalu kembali ke satelit, sehingga kota tampak sangat terang.',
        'Pepohonan menghamburkan gelombang ke segala arah, sehingga hutan tampak abu-abu.']),
    ('pita', [
        'Radar juga punya pilihan panjang gelombang. Para ahli menyebutnya pita.',
        'Pita X dan C yang pendek, sekitar tiga sampai enam sentimeter, memantul di pucuk daun.',
        'Pita L, yang panjangnya sekitar dua puluh empat sentimeter, menembus tajuk hutan sampai ke tanah.',
        'Kemampuan ini sangat berguna untuk hutan tropis Indonesia.',
        'Gelombang radar juga bergetar ke arah tertentu. Arah getaran inilah yang kita sebut polarisasi.',
        'SAR biasa memakai getaran lurus: mendatar, atau H, dan tegak, atau V.']),
    ('cpsar', [
        'Nah, di sinilah CP-SAR masuk.',
        'CP-SAR adalah SAR berpolarisasi sirkular. Laboratorium Profesor Josaphat Tetuko Sri Sumantyo di Chiba University, Jepang, mengembangkan teknologi ini.',
        'Gelombangnya tidak bergetar lurus, tetapi berputar seperti spiral.',
        'Keuntungan pertama: gelombang sirkular tahan terhadap gangguan ionosfer, yang kuat di wilayah khatulistiwa seperti Indonesia.',
        'Keuntungan kedua: hasilnya tidak bergantung pada posisi antena, sehingga cocok untuk wahana kecil yang bergoyang, seperti drone dan pesawat ringan.']),
    ('kesiapan', [
        'Tapi, kita perlu mencatat soal kesiapannya.',
        'CP-SAR sudah punya wahana uji berupa drone, dan versi pesawatnya sudah uji terbang di Sulawesi Selatan pada 2018.',
        'Sementara versi stratosfer dan versi satelit masih berupa rancangan.',
        'Peta bencana yang JMRSL tampilkan selama ini berasal dari satelit SAR biasa, seperti ALOS-2 dan Sentinel-1, lalu JMRSL mengolahnya dengan perangkat lunak JMRSLPro.']),
    ('olah', [
        'Dari citra SAR, analis bisa membuat beberapa jenis peta.',
        'Bandingkan citra sebelum dan sesudah banjir. Daerah yang berubah menjadi gelap kemungkinan besar tergenang.',
        'Lalu bandingkan fase gelombangnya. Teknik ini bernama InSAR.',
        'InSAR bisa mengukur tanah yang naik atau turun sampai hitungan sentimeter, misalnya akibat gempa, atau gunung api yang menggembung.']),
    ('baca', [
        'Satu hal penting saat membaca peta SAR: angkanya adalah perkiraan dari satelit.',
        'Bangunan di area terdampak, belum tentu bangunan rusak.',
        'Daerah yang tidak terukur, bukan berarti nol.',
        'Jadi selalu cek nama satelit dan tanggal citranya, lalu bandingkan dengan laporan BPBD dan petugas di lapangan.']),
    ('penutup', [
        'Jadi, radar satelit adalah mata yang tetap melihat saat awan menutup langit.',
        'Makin kita paham cara kerjanya, makin tepat kita memakainya dalam penanggulangan bencana.']),
]


def b64(path_or_bytes, mime='image/png'):
    data = path_or_bytes if isinstance(path_or_bytes, bytes) else Path(path_or_bytes).read_bytes()
    return f'data:{mime};base64,' + base64.b64encode(data).decode()


def png(arr):
    from PIL import Image
    buf = io.BytesIO(); Image.fromarray(arr).save(buf, 'PNG'); return buf.getvalue()


def gambar_olah():
    """Ubin sintetis sebelum, sesudah, genangan baru, dan interferogram."""
    rng = np.random.default_rng(7)
    n = 540; yy, xx = np.mgrid[0:n, 0:n]
    jarak = np.abs(yy - (270 + 55 * np.sin(xx / 80)))
    s0 = 0.18 + 0.08 * ((xx // 90 + yy // 100) % 3)
    kota = (yy > 60) & (yy < 190) & (xx > 320) & (xx < 480)
    s0[kota] = 1.0; s0[jarak < 10] = 0.01
    s1 = s0.copy(); banjir = (jarak < 100) & ~kota
    s1[banjir] = 0.01; s1[kota & (jarak < 150)] = 1.8
    def ubin(s):
        db = 10 * np.log10(s * rng.gamma(4, 1 / 4, s.shape))
        return (np.clip((db + 22) / 26, 0, 1) * 255).astype(np.uint8)
    baru = (s0 > 0.05) & (s1 < 0.05)
    mask = np.zeros((n, n, 4), np.uint8); mask[baru] = (46, 117, 182, 215)
    import matplotlib.cm as cm
    m = 440; x = np.linspace(-10, 10, m); X, Y = np.meshgrid(x, x)
    d = 0.10 * 64 / (X ** 2 + Y ** 2 + 16) ** 1.5
    fase = np.mod(4 * np.pi * d / 0.056, 2 * np.pi) / (2 * np.pi)
    ifg = (cm.hsv(fase) * 255).astype(np.uint8)
    return {'sebelum': b64(png(ubin(s0))), 'sesudah': b64(png(ubin(s1))), 'genangan': b64(png(mask)), 'ifg': b64(png(ifg))}


async def _tts(teks, path):
    import edge_tts
    await edge_tts.Communicate(teks, SUARA, rate=LAJU).save(str(path))


def suara(teks):
    SUARA_DIR.mkdir(exist_ok=True)
    kunci = hashlib.sha1(f'{SUARA}|{LAJU}|{teks}'.encode()).hexdigest()[:16]
    mp3 = SUARA_DIR / f'{kunci}.mp3'
    for coba in range(5):
        if mp3.exists() and mp3.stat().st_size > 2000:
            break
        try:
            asyncio.run(_tts(teks, mp3))
        except Exception as e:
            print('tts gagal, coba lagi:', type(e).__name__, flush=True)
        import time; time.sleep(1.5 * (coba + 1))
    else:
        raise SystemExit(f'TTS gagal: {teks}')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(mp3), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def susun():
    potong, adegan, t = [], [], 0.0
    for aid, kalimat in ADEGAN:
        mulai = t; t += LEAD; kal = []
        for k in kalimat:
            a = suara(k)
            potong.append((t, a)); kal.append({'teks': k, 'mulai': round(t, 3), 'dur': round(len(a) / SR, 3)})
            t += len(a) / SR + GAP
        t += TAIL - GAP
        adegan.append({'id': aid, 'mulai': round(mulai, 3), 'selesai': round(t, 3), 'kal': kal})
    total = np.zeros(int(t * SR) + SR, np.float32)
    for t0, a in potong:
        i = int(t0 * SR); total[i:i + len(a)] += a
    jendela = SR // FPS
    rms = np.array([np.sqrt(np.mean(total[i:i + jendela] ** 2)) for i in range(0, len(total), jendela)])
    amp = np.clip(rms / (np.percentile(rms[rms > 0.01], 90) + 1e-9), 0, 1)
    return total, adegan, [round(float(v), 2) for v in amp], t


def tulis_wav(path, a):
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def halaman(adegan, amp, durasi):
    data = {'adegan': adegan, 'amp': amp, 'fps': FPS, 'durasi': durasi}
    img = {'bnpb': b64(LOGO_BNPB), 'kris': b64(LOGO_KRIS), **gambar_olah()}
    html = (SINI / 'animasi.html').read_text(encoding='utf-8')
    return html.replace('/*DATA*/', 'const DATA=' + json.dumps(data, ensure_ascii=False) + ';const IMG=' + json.dumps(img) + ';')


def buka(html):
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    b = pw.chromium.launch(executable_path=str(CHROME))
    pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    galat = []
    pg.on('pageerror', lambda e: galat.append(str(e)))
    pg.on('console', lambda m: galat.append(m.text) if m.type == 'error' else None)
    pg.set_content(html, wait_until='load')
    pg.wait_for_timeout(300)
    return pw, b, pg, galat


def main():
    cek = '--cek' in sys.argv
    total, adegan, amp, durasi = susun()
    print(f'durasi {durasi:.1f} s, {sum(len(a["kal"]) for a in adegan)} kalimat')
    html = halaman(adegan, amp, durasi)
    (SINI / 'cek').mkdir(exist_ok=True)
    (SINI / 'cek' / 'animasi_jadi.html').write_text(html, encoding='utf-8')
    pw, b, pg, galat = buka(html)
    if cek:
        waktu = []
        for a in adegan:
            for k in a['kal']:
                waktu.append(k['mulai'] + k['dur'] * 0.8)
        for i, t in enumerate(waktu):
            pg.evaluate(f'render({t})')
            pg.screenshot(path=str(CEK_DIR / f'k{i:02d}.png'))
        print('galat:', galat or 'tidak ada')
        b.close(); pw.stop(); return
    KELUAR.parent.mkdir(parents=True, exist_ok=True)
    wav = SINI / 'suara' / 'vo.wav'; tulis_wav(wav, total)
    n = int(durasi * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-vcodec', 'mjpeg', '-i', '-',
                           '-i', str(wav), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', str(KELUAR)], stdin=subprocess.PIPE)
    for f in range(n):
        pg.evaluate(f'render({f / FPS})')
        ff.stdin.write(pg.screenshot(type='jpeg', quality=93))
        if f % 300 == 0:
            print(f'{f}/{n}', flush=True)
    ff.stdin.close(); ff.wait()
    print('galat:', galat or 'tidak ada')
    b.close(); pw.stop()
    print(KELUAR)


if __name__ == '__main__':
    main()
