"""Tabel INFORMASI BENCANA slide 1 versi 3 Des 2026: tiga kolom BENCANA, PROVINSI, KAB/KOTA (kolom DAMPAK dan KERUSAKAN dihapus,
arahan grup 3 Des: "kolom kerusakan hilangkan", "fokus ke bencana"). Pemilik 4 Des: isi kolom provinsi rata kiri.
Baris sudah digabung per (jenis, provinsi) oleh jalan.py; nilai bencana dan provinsi ditulis sekali di tengah rentangnya."""


def pasang(H, ikon_jenis):
    """H = modul harian; ikon_jenis(jenis) -> nama gambar putih di dk.I."""

    def info_bencana(s, X=8503920, W=3139135):
        Y, HH = getattr(s, 'INFO_Y', None) or (2331720, 3017520)
        o = s.kotak(X, Y, W, HH, 'FFFFFF', 'roundRect', ln='BFC5CC', adj=3000) + s.tx(X + 164592, Y + 109728, W - 329184, 182880, ['INFORMASI BENCANA'], sz=750, b=True, c=H.NAVY, spc=100)
        XL = X + 109728; WL = W - 219456
        nm_ = [H.JENIS_LAIN[j][0] for j in H.JENIS_LAIN if any(x['jenis'] == j for x in s.LN)]
        CB = max([s.lebar_runs([(n, H.INK, True)], 700) for n in nm_] or [0]) + 182880 + 100584 + 54864
        CB = max(CB, 900000)
        CP = max(s.lebar_runs([(H.NAMA[x['prov']], H.INK, True)], 700) for x in s.LN) + 182880   # nama provinsi lengkap: kolom selebar nama terpanjang
        CK = WL - CB - CP
        C = [('BENCANA', XL, CB), ('PROVINSI', XL + CB, CP), ('KAB/KOTA', XL + CB + CP, CK)]
        yk = Y + 310896
        o += s.kotak(XL, yk, WL, 182880, H.NAVY, 'roundRect', adj=12000)
        for t, x, w in C: o += s.tx(x + 54864, yk, w - 109728, 182880, [t], sz=620, b=True, c='FFFFFF', spc=40, al='ctr', an='ctr', wrap='none')
        urut_j = {j: i for i, j in enumerate(H.JENIS_LAIN)}
        rank_ = lambda x: 1 if x['jenis'] in H.GEO_VUL else 2 if x['jenis'] in getattr(s, 'JENIS_AKHIR', ()) else 0
        baris = sorted(s.LN, key=lambda x: (rank_(x), urut_j.get(x['jenis'], 99), int(x['prov'])))
        y0, yb = yk + 182880 + 27432, Y + HH - 73152
        SI_ = getattr(s, 'SIAGA_INFO', False) and s.GA
        TI_ = getattr(s, 'TINDAK_INFO', False); RES_T = (getattr(s, 'RES_T', None) or 1143000) if TI_ else 0
        if SI_: yb -= 1234440 + RES_T
        rp = min(256032, (yb - y0) // max(1, len(baris))); sz = 780 if rp >= 320040 else 700 if rp >= 137160 else 620

        def rentang(n, sama):
            m = n + 1
            while m < len(baris) and sama(baris[m]): m += 1
            return m - n

        def lok(x):
            if x.get('lok_teks'): return x['lok_teks']
            return x['lokasi'] if x['lokasi'].startswith(('Kota ', 'TN ', 'Gunung ')) else f"Kab. {x['lokasi']}"
        for n, x in enumerate(baris):
            y = y0 + n * rp; sbl = baris[n - 1] if n else None
            ben_awal = n == 0 or sbl['jenis'] != x['jenis']
            pro_awal = ben_awal or sbl['prov'] != x['prov']
            if n: o += s.garis(XL, y, WL, 'D1D5DB') if ben_awal else s.garis(XL + CB, y, WL - CB, 'E5E7EB') if pro_awal else s.garis(XL + CB + CP, y, WL - CB - CP, 'F1F2F4')
            if ben_awal:
                nama = H.JENIS_LAIN[x['jenis']][0]; t_b = rentang(n, lambda b: b['jenis'] == x['jenis']) * rp
                d = min(182880, rp - 18288); wn = CB - d - 100584
                szn = sz if len(nama) * sz * 66 < wn else max(540, int(wn / len(nama) / 66))
                o += s.kotak(XL + 54864, y + (t_b - d) // 2, d, d, H.JENIS_LAIN[x['jenis']][2], 'ellipse')
                o += s.gambar(XL + 54864 + d * .18, y + (t_b - d) // 2 + d * .18, d * .64, d * .64, ikon_jenis(x['jenis']))
                o += s.tx(XL + 54864 + d + 45720, y, wn, t_b, [nama], sz=szn, b=True, c=H.INK, an='ctr', wrap='none')
            if pro_awal:
                pv = H.NAMA[x['prov']]   # pemilik 4 Des: nama provinsi lengkap
                t_p = rentang(n, lambda b: b['jenis'] == x['jenis'] and b['prov'] == x['prov']) * rp
                o += s.tx(XL + CB + 54864, y - 9144, CP - 109728, t_p, [pv], sz=sz, b=True, c=H.INK, al='l', an='ctr', wrap='none')   # pemilik 4 Des: rata kiri
            o += s.tx(XL + CB + CP + 54864, y - 9144, CK - 109728, rp, [lok(x)], sz=sz, c=H.TEKS, al='l', an='ctr', wrap='none')   # pemilik 4 Des: kab/kota rata kiri, tanpa warna selang-seling
        if SI_:
            ys = y0 + len(baris) * rp + 54864
            o += s.siaga_info(XL, ys, WL, Y + HH - 54864 - RES_T - ys)
            if TI_: o += s.tindak_info(XL, Y + HH - 54864 - RES_T, WL, RES_T)
        return o

    H.Deck.info_bencana = info_bencana
