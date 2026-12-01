"""Pembantu bersama Pantau Kabar (Mac mini): jalur, waktu, pemuat mesin lama. Python 3.9+ stdlib.
Mesin yang ada dipakai dengan impor (D3), tidak disalin: scripts/umum/berita.py, jaring.py, siklus/pasang.py, data/dalops_kabar.py."""
import datetime as dt, importlib.util, json, os, sys

AB = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(AB, "../.."))
UTC = dt.timezone.utc
WIB = dt.timezone(dt.timedelta(hours=7))


def muat(rel, nama):
    if nama in sys.modules:
        return sys.modules[nama]
    sp = importlib.util.spec_from_file_location(nama, os.path.join(AKAR, rel))
    m = importlib.util.module_from_spec(sp); sys.modules[nama] = m; sp.loader.exec_module(m)
    return m


def umum():
    return muat("scripts/umum/berita.py", "umum_berita")   # nama sama dengan sosmed.py dan scripts/berita/*: satu salinan di memori


def jaring():
    return muat("scripts/umum/jaring.py", "umum_jaring")


def kini_utc(kini=None):
    return kini or dt.datetime.now(UTC)


def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ") if t else None


def urai_iso(s):
    if not s:
        return None
    t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=UTC)


def daftar(nama):
    with open(os.path.join(AB, "daftar", nama), encoding="utf-8") as f:
        return json.load(f)


def jenis_sah():
    """Kode jenis bencana dari registri (public/bencana.json); bukan daftar tulis tangan."""
    with open(os.path.join(AKAR, "public/bencana.json"), encoding="utf-8") as f:
        return {b["id"] for b in json.load(f)["bencana"]}
