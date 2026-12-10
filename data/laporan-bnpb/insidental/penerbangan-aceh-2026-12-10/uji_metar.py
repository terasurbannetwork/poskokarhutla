"""Uji pola "pagi lebih cerah" dari catatan nyata.

1. METAR WITT (Sultan Iskandar Muda), Nov 2025 sampai 8 Des 2026, dari arsip Iowa Environmental Mesonet.
   Rembele (WITK) tidak punya METAR di arsip internasional (IEM, Ogimet, aviationweather kosong).
2. ERA5 per jam (reanalisis, bukan pengamatan) untuk kedua bandara, Desember 2015 sampai 2025, lewat Open-Meteo archive.
   ERA5 di SIM dicocokkan dulu ke METAR; bila polanya sejalan, ERA5 Rembele dipakai sebagai petunjuk.

    py -3.14 data/laporan-bnpb/insidental/penerbangan-aceh-2026-12-10/uji_metar.py
"""
import csv
import json
import re
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

SINI = Path(__file__).resolve().parent
M = SINI / 'masukan'
BULAN_BASAH = {11, 12, 1}
JAM = range(6, 19)

HUJAN = re.compile(r'(?<![A-Z])(?:[-+]|VC)?(?:TS|SH)?(?:RA|DZ)\b|(?<![A-Z])[-+]?TS(?:RA)?\b')
AWAN = re.compile(r'\b(FEW|SCT|BKN|OVC|VV)(\d{3})(CB|TCU)?\b')
VIS = re.compile(r'\s(\d{4})\s')


def metar():
    per = defaultdict(lambda: defaultdict(int))
    for r in csv.DictReader(open(M / 'metar' / 'WITT.csv', encoding='utf-8')):
        t = datetime.strptime(r['valid'], '%Y-%m-%d %H:%M') + timedelta(hours=7)
        if t.month not in BULAN_BASAH or t.minute != 0:
            continue
        teks = r['metar'].split(' RMK')[0].split(' NOSIG')[0].split(' TEMPO')[0].split(' BECMG')[0]
        h = per[t.hour]
        h['n'] += 1
        h['hujan'] += bool(HUJAN.search(teks))
        awan = AWAN.findall(teks)
        h['cb'] += any(a[2] for a in awan)
        h['badai'] += bool(re.search(r'(?<![A-Z])(?:VC|[-+])?TS|CB(?![A-Z])', teks))   # petir di atau dekat bandara, atau awan CB
        h['auto'] += ' AUTO ' in teks
        h['plafon'] += any(a[0] in ('BKN', 'OVC', 'VV') and int(a[1]) < 15 for a in awan)   # plafon < 1.500 kaki
        v = VIS.search(teks)
        h['vis'] += bool(v and int(v.group(1)) < 5000)
    return per


def era5(kode):
    h = json.loads((M / f'era5_{kode}.json').read_text())['hourly']
    per = defaultdict(lambda: defaultdict(float))
    for t, p, lo in zip(h['time'], h['precipitation'], h['cloud_cover_low']):
        if int(t[5:7]) != 12 or p is None:
            continue
        j = int(t[11:13]); x = per[j]
        x['n'] += 1; x['hujan'] += p >= 0.5; x['rendah'] += lo or 0
    return per


def main():
    mt = metar()
    print('METAR WITT, Nov-Des-Jan, jam WIB: n, % ada hujan, % petir atau CB, % plafon <1500 ft, % jarak pandang <5 km')
    for j in JAM:
        h = mt[j]
        if h['n']:
            f = lambda k: round(100 * h[k] / h['n'])
            print(f'{j:02d} n={h["n"]:3d} hujan={f("hujan"):3d} badai={f("badai"):3d} plafon={f("plafon"):3d} vis={f("vis"):3d} auto={f("auto"):3d}')
    for kode in ('sim', 'rembele'):
        e = era5(kode)
        print(f'ERA5 {kode}, Desember 2015-2025: % jam hujan >= 0,5 mm, rata-rata awan rendah %')
        for j in JAM:
            x = e[j]
            print(f'{j:02d} n={int(x["n"])} hujan={round(100 * x["hujan"] / x["n"]):3d} rendah={round(x["rendah"] / x["n"]):3d}')


if __name__ == '__main__':
    main()
