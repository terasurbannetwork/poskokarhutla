"""Sunting langsung dua PDF (tiap halaman satu gambar 3840x2160 + lapisan teks tak terlihat).
Hanya angka/teks usang dan panjang batang yang diganti; font, ukuran, warna, jarak huruf dicocokkan ke piksel asli.
Slide anggaran (Talking point 4 dan 5, Evaluasi 3) TIDAK disentuh: arahan 23 Des 2026, bukan domain kita.
Pemakaian: sunting.py <folder keluar> <tp|ev>. Perlu: pymupdf, pillow, numpy, opencv-python-headless."""
import io, re, sys
from pathlib import Path
import numpy as np, cv2, pymupdf
from PIL import Image, ImageFont, ImageDraw
A = Path(__file__).resolve().parent; T = A.parent; K = 4; SS = 3
LUAR = Path(sys.argv[1]); FT = {}
def font(nm, px):
    if (nm, px) not in FT:
        if nm[0] == 'PJ':
            f = ImageFont.truetype(str(A/'font/PlusJakartaSans-VariableFont_wght.ttf'), px); f.set_variation_by_axes([nm[1]])
        else: f = ImageFont.truetype(str(A/f'font/{nm[0]}-{nm[1]}.ttf'), px)
        FT[nm, px] = f
    return FT[nm, px]
def pos(nm, size, tr, s):
    f = font(nm, size*K*SS)
    return [f.getlength(s[:i+1]) - f.getlength(s[i]) + i*tr*size*K*SS for i in range(len(s))] + [f.getlength(s)+len(s)*tr*size*K*SS]
def lukis(shape, nm, size, tr, s, x, y, mulai=0):
    h, w = shape; im = Image.new('L', (w*SS, h*SS), 0); d = ImageDraw.Draw(im); f = font(nm, size*K*SS); p = pos(nm, size, tr, s)
    for i, c in enumerate(s):
        if i >= mulai and c != ' ': d.text((x*SS+p[i], y*SS), c, font=f, fill=255, anchor='ls')
    return np.asarray(im.resize((w, h), Image.BOX), np.float32)/255
class Hal:
    def __init__(s, doc, n, ev):
        s.d, s.p, s.ev, s.n, s.antre, s.btg = doc, doc[n-1], ev, n, [], []; s.x = s.p.get_images()[0][0]
        e = doc.extract_image(s.x); s.a = np.asarray(Image.open(io.BytesIO(e['image'])).convert('RGB'), np.float32).copy(); s.asli = s.a.copy()
        s.c = s.p.read_contents(); s.sp = [q for b in s.p.get_text('dict')['blocks'] for l in b.get('lines', []) for q in l['spans']]
    def bersih(s, x0, y0, x1, y1, mask, simpan=None):
        r = s.a[y0:y1, x0:x1]
        if not s.ev:
            v, c = np.unique(r.reshape(-1, 3).astype(np.uint8), axis=0, return_counts=True)
            if mask.all(): v, c = np.unique(s.a[y0-8:y0, x0:x1].reshape(-1, 3).astype(np.uint8), axis=0, return_counts=True)
            r[mask > 0] = v[c.argmax()]
        else:
            g = 14; b = s.a[y0-g:y1+g, x0-g:x1+g]; m = np.zeros(b.shape[:2], np.uint8); m[g:-g, g:-g] = mask
            tulis = m > 0
            if simpan is not None:  # huruf yang dipertahankan ikut ditambal saat menghitung, tetapi tidak ditimpa
                m[g:-g, g:-g] |= cv2.dilate(simpan, np.ones((9, 9), np.uint8)); z = np.zeros_like(tulis); z[g:-g, g:-g] = simpan > 0; tulis &= ~z
            o = cv2.inpaint(np.ascontiguousarray(np.clip(b, 0, 255).astype(np.uint8)), m, 7, cv2.INPAINT_TELEA); b[tulis] = o[tulis]
    def ganti(s, lama, baru, dx=0, kanan=False):
        q = [q for q in s.sp if q['text'].strip() == lama.strip()]; assert len(q) == 1, (lama, len(q)); q = q[0]
        ox, oy = q['origin']; W = q['bbox'][2]-q['bbox'][0]; size = round((q['bbox'][3]-q['bbox'][1])/.925)
        lead = len(q['text'])-len(q['text'].lstrip()); teks = q['text'].rstrip(); m = 6
        X0, Y0 = int(ox*K)-m, int((oy-size*.95)*K); X1, Y1 = int((ox+W)*K)+m, int((oy+size*.55)*K)
        o = s.asli[Y0:Y1, X0:X1]; bg = np.median(o.reshape(-1, 3), 0); j = np.abs(o-bg).sum(2); j = np.clip(j/np.percentile(j[j > 60], 90), 0, 1)
        if s.ev: j[j < .15] = 0
        fam = [('PJ', w) for w in (400, 500, 600, 700, 800)] if s.ev else [(f, w) for f in ('Barlow', 'BarlowSemiCondensed') for w in ('Regular', 'Medium', 'SemiBold', 'Bold')]
        best = [9e9]; by, bx = oy*K-Y0, ox*K-X0
        def coba(nm, tr, yy, xx):
            e = float(((lukis(j.shape, nm, size, tr, teks, xx, yy)-j)**2).mean())
            if e < best[0]: best[:] = [e, nm, tr, yy, xx]
        # garis dasar teks PDF bisa meleset belasan piksel dari gambar: luruskan lewat profil baris dan tepi kiri tinta
        rj = j.sum(1); rr = lukis(j.shape, fam[2], size, 0, teks, bx, by).sum(1); g = range(-24, 25)
        by += max(g, key=lambda v: float((np.roll(rr, v)*rj).sum()/(np.linalg.norm(np.roll(rr, v)-rj)+1)))
        for nm in fam:
            t0 = (W*K-pos(nm, size, 0, teks)[-1]/SS)/len(teks)/(size*K)
            for tr in {0, -.01, -.02, round(t0, 4)}: coba(nm, tr, by, bx)
        for _ in range(2):
            for v in (-2, -1, -.5, .5, 1, 2): coba(best[1], best[2], best[3]+v, best[4])
            for v in (-1, -.5, .5, 1): coba(best[1], best[2], best[3], best[4]+v)
            for v in (-.002, -.001, .001, .002): coba(best[1], best[2]+v, best[3], best[4])
        e, nm, tr, yy, xx = best; warna = np.median(o[lukis(j.shape, nm, size, tr, teks, xx, yy) > .97], 0)
        b = ' '*lead+baru.strip(); pb = pos(nm, size, tr, b)[-1]/SS/K; pl = pos(nm, size, tr, teks)[-1]/SS/K
        nx = ox+dx+((pl-pb) if kanan else 0); mulai = 0
        if abs(nx-ox) < .01:
            while mulai < min(len(b), len(teks)) and b[mulai] == teks[mulai]: mulai += 1
        mk = cv2.dilate((lukis(j.shape, nm, size, tr, teks, xx, yy, mulai) > .02).astype(np.uint8), np.ones((13, 13), np.uint8))
        sim = None
        if mulai: sim = cv2.dilate((lukis(j.shape, nm, size, tr, teks[:mulai], xx, yy) > .02).astype(np.uint8), np.ones((3, 3), np.uint8)); mk[sim > 0] = 0
        s.bersih(X0, Y0, X1, Y1, mk, sim); s.antre.append((X0, Y0, nm, size, tr, b, xx+(nx-ox)*K, yy, mulai, warna))
        print(f'{s.n:>2} galat {e:.4f} {nm} {size}px {tr:+.4f} kanan {ox+pl:.0f}->{nx+pb:.0f} | {baru}', flush=True)
        hx = lambda t: ''.join(f'{ord(c):04x}' for c in t).encode(); hl = hx(teks); cari = 0
        while True:
            i = s.c.find(b'<'+hl, cari); assert i >= 0, lama
            tm = list(re.finditer(rb'1 0 0 1 ([\d.]+) ([\d.]+) Tm', s.c[:i]))[-1]
            if abs(540-float(tm[2])-oy) < 2 and abs(float(tm[1])-ox) < 2: break
            cari = i+1
        tz = list(re.finditer(rb'([\d.]+) Tz', s.c[:i]))[-1]; z = float(tz[1])*(pb/len(b))/(pl/len(teks))
        s.c = s.c[:tz.start()]+b'%.2f Tz' % z+s.c[tz.end():tm.start()]+b'1 0 0 1 %.2f %s Tm' % (nx, tm[2])+s.c[tm.end():i+1]+hx(b)+s.c[i+1+len(hl):]
    def batang(s, xpt, ypt, N):
        X, Y = int(xpt*K), int(ypt*K); w = s.asli[Y, X+3]; sama = lambda v: np.abs(v-w).sum(-1) < 40
        x0 = x1 = X+3
        while sama(s.asli[Y, x0-1]): x0 -= 1
        while sama(s.asli[Y, x1]): x1 += 1
        xm = (x0+x1)//2; y0 = y1 = Y
        while sama(s.asli[y0-1, xm]): y0 -= 1
        while sama(s.asli[y1, xm]): y1 += 1
        L = x1-x0; g = 3; pot = s.asli[y0-g:y1+g, x0-g:x1+g].copy(); c = 14
        br = np.concatenate([pot[:, :g+c], np.repeat(pot[:, g+L//2:g+L//2+1], N-2*c, 1), pot[:, -(g+c):]], 1)
        s.bersih(x0-g, y0-g, x1+g, y1+g, np.ones((y1-y0+2*g, L+2*g), np.uint8)); s.btg.append((y0-g, x0-g, br))
        print(f'{s.n:>2} batang {L}px->{N}px'); return (N-L)/K
    def simpan(s):
        for y, x, br in s.btg: s.a[y:y+br.shape[0], x:x+br.shape[1]] = br
        for X0, Y0, nm, size, tr, b, xx, yy, mulai, w in s.antre:
            f = 40; h = int(size*1.27*K)+4; W = int(pos(nm, size, tr, b)[-1]/SS)+2*f; gx = int(np.floor(xx))
            al = lukis((h, W), nm, size, tr, b, f+xx-gx, yy, mulai)[..., None]; r = s.a[Y0:Y0+h, X0+gx-f:X0+gx-f+W]; r[:] = r*(1-al)+w*al
        u = np.clip(s.a+.5, 0, 255).astype(np.uint8)
        if s.ev:
            z = io.BytesIO(); Image.fromarray(u).save(z, 'JPEG', quality=95, subsampling=0); s.d.update_stream(s.x, z.getvalue(), compress=False); s.d.xref_set_key(s.x, 'Filter', '/DCTDecode')
        else: s.d.update_stream(s.x, u.tobytes(), compress=True)
        s.d.update_stream(s.p.get_contents()[0], s.c, compress=True)
def kerja(n, ev, isi):
    d = pymupdf.open(T/'masukan'/n)
    for hal, (gt, bt) in isi.items():
        h = Hal(d, hal, ev)
        for a, b, *k in gt: h.ganti(a, b, kanan=bool(k))
        for x, y, a, v, penuh in bt: h.ganti(a, str(v), dx=h.batang(x, y, round(penuh*v/1110)))
        h.simpan()
    d.save(LUAR/n, garbage=3, deflate=True)
# DIBI ditarik 23 Des 2026, bencana alam: karhutla 1.110, banjir 864, cuaca ekstrem 486, longsor 142, kekeringan 124, pasang/abrasi 14, geologi 18 = 2.758
TP = {1: ([('Data hingga 18 Desember 2026', 'Data hingga 23 Desember 2026')], []),
 3: ([('2.660', '2.758'), ('kejadian bencana hingga 16 Desember', 'kejadian bencana hingga 23 Desember'), ('466 jiwa', '471 jiwa'), ('6,58 juta jiwa', '6,86 juta jiwa'), ('164.828 rumah', '165.786 rumah'),
  ('rusak, 33.047 di antaranya rusak berat', 'rusak, 33.180 di antaranya rusak berat'), ('Kejadian menurut jenis, hingga 2 Desember', 'Kejadian menurut jenis, hingga 23 Desember'), ('1.107', '1.110'),
  ('Bencana geologi hanya 0,71% kejadian, tetapi gempa Flores 15', 'Bencana geologi hanya 0,65% kejadian, tetapi gempa Flores 15'),
  ('Korban, warga terdampak, dan rumah: rekap BNPB per 18 Desember 2026. Jenis bencana: 2.544 kejadian per 2 Desember 2026.', 'Kejadian, korban, dan rumah: DIBI BNPB per 23 Desember 2026. Korban gempa Flores: laporan harian BNPB, 12 November 2026.')],
  [(628, 191, '724', 864, 860), (628, 221.6, '426', 486, 860), (628, 252.2, '131', 142, 860)]),
 8: ([('Terbit 6 Juli 2026. Kebutuhan', 'Pengarusutamaan gender, terbit'), ('perempuan, anak, lansia, dan', '6 Juli 2026. Kebutuhan perempuan'), ('penyandang disabilitas wajib', 'serta hak anak, lansia, dan'), ('diperhatikan di setiap tahap.', 'penyandang disabilitas dipenuhi.')], []),
 10: ([('70 kabupaten/kota (365 kecamatan) berstatus awas', 'Desember: 70 kab/kota (365 kecamatan) awas', 1)], [])}
EV = {2: ([('Sepanjang 2026, bencana merenggut 466 jiwa dan', 'Sepanjang 2026, bencana merenggut 471 jiwa dan'), ('2.660', '2.758'), ('kejadian bencana hingga 16', 'kejadian bencana hingga 23'), ('466', '471'), ('hingga 18 Desember', 'hingga 23 Desember'),
  ('6,58 juta', '6,86 juta'), ('164.828', '165.786'), ('rumah rusak, 33.047 di', 'rumah rusak, 33.180 di'), ('1.107', '1.110'), ('Keenamnya 99,29% dari 2.544 kejadian hingga 2 Desember.', 'Keenamnya 99,35% dari 2.758 kejadian hingga 23 Des.'),
  ('Sumber: BNPB, per 2, 16, dan 18 Des 2026; gempa Flores dari kompilasi laporan terbuka. Latar: ilustrasi, bukan foto kejadian.', 'Sumber: DIBI BNPB, 23 Des 2026; gempa Flores: laporan harian BNPB, 12 Nov 2026. Latar: ilustrasi, bukan foto kejadian.')],
  [(653.5, 254.5, '724', 864, 680), (653.5, 291, '426', 486, 680), (653.5, 327.3, '131', 142, 680)]),
 5: ([('Mewajibkan perlindungan perempuan, anak, lansia, dan', 'Pengarusutamaan gender yang juga memastikan hak anak,'), ('penyandang disabilitas di setiap tahap.', 'lansia, dan penyandang disabilitas terpenuhi.'), ('data terpilah belum ada dan logistik', 'data terpilah belum merata, logistik')], []),
 8: ([('16 provinsi', '17 provinsi'), ('berkategori siaga, 17–23 Desember', 'siaga dan 2 provinsi awas, 22–24 Desember'), ('berstatus awas di 365 kecamatan', 'awas di 365 kecamatan pada Desember')], [])}
if sys.argv[2] == 'tp': kerja('Talking point Kepala BNPB evaluasi penanggulangan bencana 2026.pdf', 0, TP)
else: kerja('Evaluasi Sistem Penanggulangan Bencana 2026.pdf', 1, EV)
