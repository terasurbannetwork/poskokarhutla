"""Naskah paparan Provinsi Papua --ringkas (Revisi 13): naskah pa tanpa daftar isi dan tanpa slide riwayat bencana, banjir dan longsor per kabupaten, gempa, dan posko
(pemilik 16 Desember 2026: "daftar isi yang ga penting-penting", "slide 7, 8, 11, 13, 15 tidak usah" dari deck foto Revisi 12). Nomor slide dipetakan ke deck 11 lembar."""
import copy
from isi_naskah_pa import BAGIAN as _PA

PETA = {1: 1, 3: 2, 4: 3, 5: 4, 6: 5, 9: 6, 10: 7, 12: 8, 14: 9, 15: 10, 16: 11}  # nomor naskah pa (deck 16 slide) ke deck --ringkas
LABEL = ["PEMBUKA, SLIDE 1–2", "BAGIAN 01, SLIDE 3–5", "BAGIAN 02, SLIDE 6–7", "BAGIAN 03, SLIDE 8–9", "BAGIAN 04, SLIDE 10", "PENUTUP, SLIDE 11"]
BAGIAN = copy.deepcopy(_PA)
for b, lb in zip(BAGIAN, LABEL):
    b["label"] = lb; b["slide"] = [(PETA[s[0]],) + tuple(s[1:]) for s in b["slide"] if s[0] in PETA]
BAGIAN[0]["judul"] = "Salam dan Ringkasan"
