"""Diagram untuk dokumen SAR dan CP-SAR (Revisi 5). Pemilik 21 Des 2026: "coba tambahkan ilustrasi, gambar, atau diagram".

    py -3.14 data/laporan-bnpb/kajian/panduan-sar-cpsar-2026-12-19/buat_gambar.py
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

KELUAR = Path(__file__).resolve().parent / 'gambar'
KELUAR.mkdir(exist_ok=True)
plt.rcParams.update({'font.family': 'Arial', 'font.size': 8.5})

BIRU = '#1F4E79'
AIR = '#BDD7EE'
TANAH = '#D6C7AE'
DAUN = '#A9C99A'
ABU = '#7F7F7F'


def simpan(fig, nama):
    fig.savefig(KELUAR / nama, dpi=220, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def kanvas(ax, x, y):
    ax.set_xlim(*x); ax.set_ylim(*y); ax.set_aspect('equal'); ax.axis('off')


def panah(ax, a, b, warna=BIRU, lw=1.2, gaya='-|>', ls='-', z=6):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=gaya, mutation_scale=9, color=warna, lw=lw, linestyle=ls, zorder=z))


def gelombang(ax, a, b, panjang=0.3, amp=0.06, warna=BIRU, lw=1.1, ujung=True, z=6):
    a, b = np.array(a, float), np.array(b, float)
    v = b - a; L = np.hypot(*v); u = v / L; n = np.array([-u[1], u[0]])
    s = np.linspace(0, L * (0.93 if ujung else 1), 500)
    p = a[None, :] + np.outer(s, u) + np.outer(amp * np.sin(2 * np.pi * s / panjang), n)
    ax.plot(p[:, 0], p[:, 1], color=warna, lw=lw, zorder=z)
    if ujung:
        panah(ax, tuple(a + 0.9 * v), tuple(b), warna, lw, z=z)


def satelit(ax, x, y, s=0.3, alpha=1.0):
    ax.add_patch(Rectangle((x - 0.35 * s, y - 0.3 * s), 0.7 * s, 0.6 * s, fc='#595959', ec='black', lw=0.6, alpha=alpha, zorder=7))
    for x0 in (x - 1.3 * s, x + 0.4 * s):
        ax.add_patch(Rectangle((x0, y - 0.15 * s), 0.9 * s, 0.3 * s, fc=AIR, ec='black', lw=0.6, alpha=alpha, zorder=7))


def awan(ax, x, y, s=1.0):
    for dx, dy, r in [(-0.38, 0, 0.26), (0, 0.1, 0.34), (0.38, 0, 0.26), (0.18, -0.1, 0.24), (-0.18, -0.1, 0.24)]:
        ax.add_patch(Circle((x + dx * s, y + dy * s), r * s, fc='#D9D9D9', ec='none', zorder=4))


def tanah(ax, x0, x1, y0=-0.35):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, -y0, fc=TANAH, ec='none', zorder=1))


def kotak_teks(ax, x, y, w, h, judul, isi, fc='#F2F2F2'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.12', fc=fc, ec='black', lw=0.7, zorder=3))
    ax.text(x + w / 2, y + h * 0.68, judul, ha='center', va='center', fontsize=8.5, fontweight='bold', zorder=4)
    ax.text(x + w / 2, y + h * 0.3, isi, ha='center', va='center', fontsize=7.5, zorder=4, linespacing=1.2)


# 1. optik dan radar
def optik_radar():
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.0))
    for ax, judul in zip(axs, ['Sensor pasif (optik)', 'Sensor aktif (radar)']):
        kanvas(ax, (0, 4), (-0.75, 3.1)); tanah(ax, 0, 4)
        for hx in (0.7, 1.1, 2.6, 3.0):
            ax.add_patch(Rectangle((hx, 0), 0.25, 0.22, fc='white', ec='black', lw=0.5, zorder=2))
            ax.add_patch(Polygon([(hx - 0.04, 0.22), (hx + 0.125, 0.34), (hx + 0.29, 0.22)], fc='#A6A6A6', ec='black', lw=0.5, zorder=2))
        awan(ax, 2.0, 1.45, 1.1)
        ax.set_title(judul, fontsize=9.5, fontweight='bold')
    a = axs[0]
    a.add_patch(Circle((0.45, 2.65), 0.22, fc='#FFC000', ec='none'))
    satelit(a, 3.4, 2.75)
    panah(a, (0.65, 2.5), (1.75, 1.85), warna='#BF9000')
    panah(a, (2.15, 1.9), (3.2, 2.55), warna=ABU)
    a.text(2.0, -0.55, 'Kamera hanya melihat puncak awan', ha='center', fontsize=8)
    b = axs[1]
    satelit(b, 3.3, 2.75)
    gelombang(b, (3.1, 2.55), (1.3, 0.3), panjang=0.22, amp=0.05)
    gelombang(b, (1.55, 0.3), (3.3, 2.5), panjang=0.22, amp=0.05, warna='#5B9BD5')
    b.text(0.45, 2.65, 'siang\ndan malam', ha='center', va='center', fontsize=7.5, color=ABU)
    b.text(2.0, -0.55, 'Gelombang mikro menembus awan dan kembali', ha='center', fontsize=8)
    simpan(fig, '01_optik_radar.png')


# 2. geometri SAR
def geometri():
    fig, ax = plt.subplots(figsize=(6.2, 3.3))
    kanvas(ax, (0, 10), (-1.0, 5.6)); tanah(ax, 0, 10)
    satelit(ax, 2, 4.8, 0.35)
    ax.plot([2, 2], [4.5, 0], ls='--', color=ABU, lw=0.8)
    ax.text(1.85, 0.25, 'nadir', ha='right', fontsize=7.5, color=ABU)
    ax.add_patch(Polygon([(2.15, 4.6), (5.0, 0), (8.0, 0)], fc=AIR, ec='none', alpha=0.6, zorder=2))
    gelombang(ax, (2.2, 4.55), (6.5, 0.05), panjang=0.3, amp=0.07)
    ax.add_patch(Arc((6.5, 0), 1.8, 1.8, theta1=90, theta2=133.2, color='black', lw=0.7))
    ax.plot([6.5, 6.5], [0, 1.1], color='black', lw=0.6, ls=':')
    ax.text(6.25, 1.15, 'sudut\ndatang', ha='center', fontsize=7.5)
    ax.annotate('', xy=(5.0, -0.55), xytext=(8.0, -0.55), arrowprops=dict(arrowstyle='<->', lw=0.7))
    ax.text(6.5, -0.9, 'lebar sapuan (swath)', ha='center', fontsize=7.5)
    ax.text(4.7, 3.2, 'pandangan miring\nke samping-bawah', fontsize=8, color=BIRU)
    ax.text(2.6, 5.15, 'satelit bergerak tegak lurus bidang gambar', fontsize=7.5, color=ABU)
    simpan(fig, '02_geometri_sar.png')


# 3. apertur sintetis
def apertur():
    fig, ax = plt.subplots(figsize=(6.4, 2.9))
    kanvas(ax, (0, 10), (0, 4.6))
    ax.add_patch(Rectangle((0, 0), 10, 1.2, fc=TANAH, ec='none', alpha=0.5))
    panah(ax, (0.6, 3.9), (9.6, 3.9), warna=ABU, lw=0.8)
    ax.text(9.6, 3.55, 'arah gerak satelit', ha='right', fontsize=7.5, color=ABU)
    xs = [2.5, 3.75, 5.0, 6.25, 7.5]
    for i, x in enumerate(xs):
        satelit(ax, x, 3.9, 0.28, alpha=0.35 + 0.16 * i)
        ax.plot([x, 5.0], [3.75, 0.6], color=BIRU, lw=0.7, alpha=0.8)
    ax.plot(5.0, 0.6, marker='*', ms=12, color='black')
    ax.text(5.0, 0.15, 'satu titik di permukaan, terekam dari banyak posisi', ha='center', fontsize=7.5)
    ax.annotate('', xy=(2.5, 3.2), xytext=(7.5, 3.2), arrowprops=dict(arrowstyle='<->', lw=0.8))
    ax.text(5.0, 2.85, 'apertur sintetis: setara antena sepanjang beberapa kilometer', ha='center', fontsize=8,
            fontweight='bold', bbox=dict(fc='white', ec='none', pad=1))
    ax.text(7.5, 4.25, 'antena sebenarnya sekitar 10 m', ha='center', fontsize=7.5, color=ABU)
    simpan(fig, '03_apertur_sintetis.png')


# 4. mekanisme hamburan
def hamburan():
    fig, axs = plt.subplots(1, 4, figsize=(7.0, 2.7))
    judul = ['Air tenang', 'Tanah kasar', 'Bangunan', 'Hutan']
    terang = [0.06, 0.45, 0.97, 0.62]
    kata = ['gelap', 'abu-abu', 'sangat terang', 'abu-abu sedang']
    for ax, j, g, k in zip(axs, judul, terang, kata):
        kanvas(ax, (0, 3), (-1.5, 2.6))
        ax.set_title(j, fontsize=9, fontweight='bold')
        ax.add_patch(Rectangle((1.05, -1.25), 0.9, 0.6, fc=str(g), ec='black', lw=0.6))
        ax.text(1.5, -1.45, k, ha='center', va='top', fontsize=7.5)
    a = axs[0]
    a.add_patch(Rectangle((0, -0.3), 3, 0.3, fc=AIR, ec='none'))
    panah(a, (0.15, 2.2), (1.3, 0.02)); panah(a, (1.3, 0.02), (2.45, 2.2), ls='--')
    a = axs[1]
    xs = np.linspace(0, 3, 40); a.fill_between(xs, -0.3, 0.06 * np.sin(xs * 9) + 0.04, color=TANAH)
    panah(a, (0.15, 2.2), (1.3, 0.08))
    for dx, dy in [(-0.55, 0.9), (-0.1, 0.8), (0.4, 0.75), (0.8, 0.45), (-0.8, 0.35)]:
        panah(a, (1.3, 0.1), (1.3 + dx, 0.1 + dy), lw=0.9, ls='--')
    a = axs[2]
    tanah(a, 0, 3, -0.3)
    a.add_patch(Rectangle((1.8, 0), 0.8, 1.6, fc='#D9D9D9', ec='black', lw=0.6))
    a.plot([0.1, 1.2], [2.2, 0.02], color=BIRU, lw=1.2)
    a.plot([1.2, 1.8], [0.02, 1.19], color=BIRU, lw=1.2)
    panah(a, (1.8, 1.19), (0.9, 2.45), ls='--')
    a = axs[3]
    tanah(a, 0, 3, -0.3)
    for cx in (0.9, 2.1):
        a.add_patch(Rectangle((cx - 0.06, 0), 0.12, 0.8, fc='#7F6000', ec='none'))
        a.add_patch(Ellipse((cx, 1.05), 1.15, 0.85, fc=DAUN, ec='none'))
    panah(a, (0.15, 2.2), (1.25, 1.05))
    for dx, dy in [(-0.5, 0.7), (0.4, 0.55), (0.6, -0.35), (-0.3, -0.45), (0.05, 0.75)]:
        panah(a, (1.25, 1.05), (1.25 + dx, 1.05 + dy), lw=0.9, ls='--')
    fig.text(0.5, 0.02, 'Panah utuh: gelombang datang dari sensor. Panah putus-putus: pantulan. Kotak: kecerahan piksel di citra.',
             ha='center', fontsize=7.5, color=ABU)
    simpan(fig, '04_hamburan.png')


# 5. penetrasi pita
def pita():
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    kanvas(ax, (0.5, 11.0), (-1.3, 5.9))
    ax.add_patch(Rectangle((0.5, -1.2), 10.5, 1.2, fc=TANAH, ec='none'))
    ax.add_patch(Rectangle((4.75, 0), 0.4, 2.4, fc='#7F6000', ec='none'))
    ax.add_patch(Ellipse((4.95, 3.0), 4.8, 2.2, fc=DAUN, ec='none', alpha=0.9))
    data = [('X', '± 3 cm', 2.4, 3.85, 0.18), ('C', '± 5,6 cm', 3.9, 3.0, 0.3),
            ('L', '± 24 cm', 5.8, 0.05, 0.7), ('P', '± 70 cm', 7.3, -0.75, 1.3)]
    for nama, pj, x, y1, w in data:
        gelombang(ax, (x, 5.0), (x, y1), panjang=w, amp=0.1)
        ax.text(x, 5.55, nama, ha='center', fontsize=10, fontweight='bold')
        ax.text(x, 5.12, pj, ha='center', fontsize=7.5, va='bottom')
        ax.plot(x, y1, 'o', color='black', ms=3, zorder=8)
    ax.text(8.4, 3.4, 'Pita pendek berhenti\ndi pucuk daun', fontsize=7.5)
    ax.text(8.4, 1.6, 'Pita panjang menembus\nsampai batang dan tanah', fontsize=7.5)
    simpan(fig, '05_pita.png')


# 6. polarisasi
def polarisasi():
    fig = plt.figure(figsize=(7.0, 3.0))
    t = np.linspace(0, 3 * np.pi, 400)
    kasus = [('Linear H (mendatar)', np.sin(t), 0 * t), ('Linear V (tegak)', 0 * t, np.sin(t)),
             ('Sirkular (berputar)', np.cos(t), np.sin(t))]
    for i, (judul, y, z) in enumerate(kasus, 1):
        ax = fig.add_subplot(1, 3, i, projection='3d')
        ax.plot(t, y, z, color=BIRU, lw=1.3)
        for k in range(0, 400, 16):
            ax.plot([t[k], t[k]], [0, y[k]], [0, z[k]], color=BIRU, lw=0.5, alpha=0.5)
        ax.plot([0, 3 * np.pi + 1.0], [0, 0], [0, 0], color='black', lw=0.8)
        ax.set_xlim(0, 3 * np.pi + 0.5); ax.set_ylim(-1.2, 1.2); ax.set_zlim(-1.2, 1.2)
        ax.set_box_aspect((1.9, 1, 1), zoom=1.25); ax.view_init(elev=18, azim=-62); ax.set_axis_off()
        ax.set_title(judul, fontsize=9, fontweight='bold', y=0.92)
    fig.subplots_adjust(wspace=-0.05, left=0, right=1)
    fig.text(0.5, 0.06, 'Garis hitam: arah rambat gelombang. Garis biru: arah getaran di sepanjang rambatan.', ha='center', fontsize=7.5, color=ABU)
    simpan(fig, '06_polarisasi.png')


# 7. elips polarisasi
def elips():
    fig, axs = plt.subplots(1, 3, figsize=(6.4, 2.5))
    for ax in axs:
        kanvas(ax, (-1.5, 1.5), (-1.7, 1.45))
    a = axs[0]
    a.add_patch(Circle((0, 0), 1, fc='none', ec=BIRU, lw=1.4))
    a.add_patch(FancyArrowPatch((0.97, 0.26), (0.71, 0.71), connectionstyle='arc3,rad=0.12', arrowstyle='-|>', mutation_scale=10, color=BIRU))
    a.set_title('Sirkular sempurna', fontsize=9, fontweight='bold')
    a.text(0, -1.45, 'rasio aksial = 1', ha='center', fontsize=8)
    a = axs[1]
    sud = 30; r = np.radians(sud)
    a.add_patch(Ellipse((0, 0), 2.3, 1.0, angle=sud, fc=AIR, ec=BIRU, lw=1.4))
    ua = np.array([np.cos(r), np.sin(r)]); ub = np.array([-np.sin(r), np.cos(r)])
    a.plot(*zip(-1.15 * ua, 1.15 * ua), color='black', lw=0.8)
    a.plot(*zip(-0.5 * ub, 0.5 * ub), color='black', lw=0.8)
    a.text(*(0.7 * ua + np.array([0.02, 0.12])), 'a', fontsize=9, fontstyle='italic')
    a.text(*(0.3 * ub + np.array([-0.18, 0])), 'b', fontsize=9, fontstyle='italic')
    a.plot([0, 1.35], [0, 0], color=ABU, lw=0.7, ls='--')
    a.add_patch(Arc((0, 0), 1.3, 1.3, theta1=0, theta2=sud, color='black', lw=0.8))
    a.text(0.72, 0.12, 'τ', fontsize=9)
    a.set_title('Pantulan (elips)', fontsize=9, fontweight='bold')
    a.text(0, -1.45, 'rasio aksial = a/b\nsudut kemiringan = τ', ha='center', fontsize=8, va='center')
    a = axs[2]
    a.plot([-1.15, 1.15], [0, 0], color=BIRU, lw=1.6)
    a.set_title('Linear', fontsize=9, fontweight='bold')
    a.text(0, -1.45, 'rasio aksial tak hingga', ha='center', fontsize=8)
    simpan(fig, '07_elips.png')


# 8. wahana
def wahana():
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    kanvas(ax, (0, 10), (-0.4, 7.2))
    ax.add_patch(Rectangle((0, -0.4), 10, 0.4, fc=TANAH, ec='none'))
    baris = [(1.0, '1–4 km', 'Drone (UAV) JX-1', 'wahana uji', 0.7),
             (2.4, 'beberapa km', 'Pesawat (Hinotori)', 'sudah diuji terbang', 1.4),
             (4.2, '18–22 km', 'HAPS (STRATOS)', 'target rancangan', 2.6),
             (6.1, 'orbit rendah', 'Mikrosatelit CP-SAR', 'konsep dan purwarupa antena', 4.0)]
    for y, tinggi, nama, siap, lebar in baris:
        ax.plot([1.6, 9.8], [y, y], color='#D9D9D9', lw=0.6, ls='--', zorder=0)
        ax.text(1.4, y, tinggi, ha='right', va='center', fontsize=7.5, color=ABU)
        ax.add_patch(Polygon([(5.5, y - 0.35), (5.5 - lebar, 0), (5.5 + lebar, 0)], fc=AIR, ec='none', alpha=0.35, zorder=1))
        kotak_teks(ax, 3.6, y - 0.4, 3.8, 0.8, nama, siap, fc='white')
    ax.text(9.9, -0.3 + 0.0, 'skala tidak sebenarnya', ha='right', va='bottom', fontsize=7, color=ABU, zorder=5)
    ax.text(8.6, 3.0, 'makin tinggi,\nmakin luas cakupan', ha='center', fontsize=7.5, color=BIRU)
    simpan(fig, '08_wahana.png')


# 9. InSAR
def insar():
    fig = plt.figure(figsize=(7.0, 3.0))
    a = fig.add_axes([0.0, 0.05, 0.47, 0.9])
    kanvas(a, (0, 6), (-0.7, 4.6))
    satelit(a, 1.0, 4.0, 0.3)
    a.text(1.0, 4.35, 'pengamatan 1 dan 2\ndari posisi hampir sama', ha='center', fontsize=7.5)
    xs = np.linspace(2.2, 6, 400); naik = 0.9 * np.exp(-((xs - 4.2) / 0.55) ** 2)
    a.fill_between(xs, -0.6, 0, color=TANAH, zorder=1)
    a.plot(xs, 0 * xs, color='black', lw=1.0)
    a.plot(xs, naik, color='black', lw=1.0, ls='--')
    a.text(5.3, 0.12, 'sesudah', fontsize=7.5); a.text(5.3, -0.4, 'sebelum', fontsize=7.5)
    s0, g = np.array([1.1, 3.8]), np.array([4.5, 0.0])
    a.plot(*zip(s0, g), color=BIRU, lw=0.9)
    tt = np.linspace(0, 1, 2000); lx = s0[0] + (g[0] - s0[0]) * tt; ly = s0[1] + (g[1] - s0[1]) * tt
    k = np.argmax(ly <= 0.9 * np.exp(-((lx - 4.2) / 0.55) ** 2))
    a.plot([lx[k], g[0]], [ly[k], g[1]], color='#C00000', lw=2.6, zorder=6)
    a.text(2.3, 1.2, 'perubahan jarak\nsearah pandang (LOS)', fontsize=7.5, ha='center', color='#C00000')
    a.annotate('', xy=((lx[k] + g[0]) / 2, (ly[k] + g[1]) / 2), xytext=(2.9, 1.0), arrowprops=dict(arrowstyle='->', lw=0.6, color=ABU))
    b = fig.add_axes([0.53, 0.1, 0.36, 0.8])
    x = np.linspace(-10, 10, 400); X, Y = np.meshgrid(x, x)
    dalam = 4.0
    d = 0.10 * dalam ** 3 / (X ** 2 + Y ** 2 + dalam ** 2) ** 1.5
    fase = np.mod(4 * np.pi * d / 0.056, 2 * np.pi)
    im = b.imshow(fase, cmap='hsv', extent=(-10, 10, -10, 10), vmin=0, vmax=2 * np.pi)
    b.set_xlabel('km', fontsize=7.5); b.set_ylabel('km', fontsize=7.5); b.tick_params(labelsize=7)
    b.set_title('Contoh interferogram (sintetis)', fontsize=9, fontweight='bold')
    cb = fig.colorbar(im, cax=fig.add_axes([0.91, 0.1, 0.015, 0.8]), ticks=[0, 2 * np.pi])
    cb.ax.set_yticklabels(['0', '2,8 cm'], fontsize=7)
    cb.set_label('satu putaran warna (pita C)', fontsize=7)
    simpan(fig, '09_insar.png')


# 10. deteksi perubahan (sintetis)
def perubahan():
    rng = np.random.default_rng(7)
    n = 220; yy, xx = np.mgrid[0:n, 0:n]
    sungai_y = 110 + 22 * np.sin(xx / 32)
    jarak = np.abs(yy - sungai_y)
    s0 = 0.18 + 0.08 * ((xx // 37 + yy // 41) % 3)
    kota = (yy > 25) & (yy < 80) & (xx > 130) & (xx < 195)
    s0[kota] = 1.0
    s0[jarak < 4] = 0.01
    s1 = s0.copy()
    banjir = (jarak < 42) & ~kota
    s1[banjir] = 0.01
    s1[kota & (jarak < 60)] = 1.8
    def bintik(s):
        return 10 * np.log10(s * rng.gamma(4, 1 / 4, s.shape))
    fig, axs = plt.subplots(1, 3, figsize=(6.8, 2.5))
    for ax, img, j in zip(axs[:2], [bintik(s0), bintik(s1)], ['Sebelum', 'Sesudah']):
        ax.imshow(img, cmap='gray', vmin=-22, vmax=4); ax.set_title(j, fontsize=9, fontweight='bold'); ax.axis('off')
    axs[2].imshow(bintik(s1), cmap='gray', vmin=-22, vmax=4)
    baru = np.ma.masked_where(~((s0 > 0.05) & (s1 < 0.05)), np.ones_like(s0))
    axs[2].imshow(baru, cmap=matplotlib.colors.ListedColormap(['#2E75B6']), alpha=0.85)
    axs[2].set_title('Genangan baru (biru)', fontsize=9, fontweight='bold'); axs[2].axis('off')
    fig.text(0.5, 0.0, 'Sawah yang tergenang berubah gelap. Kota yang tergenang justru makin terang karena pantulan siku air dan dinding.',
             ha='center', fontsize=7.5, color=ABU)
    simpan(fig, '10_perubahan.png')


# 11. alur JMRSLPro
def alur():
    fig, ax = plt.subplots(figsize=(6.6, 2.9))
    kanvas(ax, (0, 12), (0, 5.2))
    langkah = [('1. Data', 'JAXA atau\nSentinel Asia'), ('2. Fokus', 'membentuk citra\ndan kalibrasi'),
               ('3. Koregistrasi', 'menumpuk citra\nsebelum dan sesudah'), ('4. Analisis', 'InSAR, polarimetri,\nperubahan'),
               ('5. Koreksi', 'DEM dan\natmosfer'), ('6. Peta', 'JPEG, PDF, GeoTIFF,\nKMZ, shapefile, CSV')]
    pos = [(0.2, 3.0), (4.2, 3.0), (8.2, 3.0), (8.2, 0.3), (4.2, 0.3), (0.2, 0.3)]
    for (j, isi), (x, y) in zip(langkah, pos):
        kotak_teks(ax, x, y, 3.5, 1.8, j, isi, fc='#F2F2F2' if j[0] != '6' else '#D9D9D9')
    panah(ax, (3.75, 3.9), (4.15, 3.9), 'black'); panah(ax, (7.75, 3.9), (8.15, 3.9), 'black')
    panah(ax, (9.95, 2.95), (9.95, 2.15), 'black')
    panah(ax, (8.15, 1.2), (7.75, 1.2), 'black'); panah(ax, (4.15, 1.2), (3.75, 1.2), 'black')
    simpan(fig, '11_alur_jmrslpro.png')


# 12. linimasa citra pertama
def linimasa():
    fig, ax = plt.subplots(figsize=(6.4, 2.1))
    data = [('Erupsi Lewotobi\n17 Juni 2025', [(4, 'EOS-04'), (10, 'ALOS-2')]),
            ('Banjir dan longsor Sumatra\n28 November 2025', [(0, 'Sentinel-1'), (4, 'ALOS-2')]),
            ('Gempa Flores\n15 Agustus 2026', [(3, 'Sentinel-1, EOS-04'), (8, 'ALOS-4')])]
    for i, (nama, citra) in enumerate(data):
        y = 2 - i
        ax.plot([0, 10.5], [y, y], color='#D9D9D9', lw=0.8, zorder=0)
        ax.plot(0, y, marker='D', color='black', ms=5, zorder=3)
        for k, (h, sat) in enumerate(citra):
            ax.plot(h, y, 'o', ms=7, color=BIRU if k == 0 else 'white', mec=BIRU, zorder=3)
            ax.text(h, y + 0.2, sat, ha='center', fontsize=7)
    ax.set_yticks([2, 1, 0]); ax.set_yticklabels([d[0] for d in data], fontsize=7.5)
    ax.set_xticks(range(0, 11)); ax.tick_params(labelsize=7.5)
    ax.set_xlim(-0.6, 11); ax.set_ylim(-0.5, 2.6)
    ax.set_xlabel('Hari sesudah kejadian', fontsize=8)
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis='y', length=0)
    from matplotlib.lines import Line2D
    tanda = [Line2D([], [], marker='D', color='black', ls='', ms=5, label='kejadian'),
             Line2D([], [], marker='o', color=BIRU, ls='', ms=7, label='citra SAR pertama'),
             Line2D([], [], marker='o', color='white', mec=BIRU, ls='', ms=7, label='citra berikutnya')]
    ax.legend(handles=tanda, loc='upper center', bbox_to_anchor=(0.5, -0.42), ncol=3, frameon=False, fontsize=7.5)
    simpan(fig, '12_linimasa.png')


for f in (optik_radar, geometri, apertur, hamburan, pita, polarisasi, elips, wahana, insar, perubahan, alur, linimasa):
    f()
print(KELUAR)
