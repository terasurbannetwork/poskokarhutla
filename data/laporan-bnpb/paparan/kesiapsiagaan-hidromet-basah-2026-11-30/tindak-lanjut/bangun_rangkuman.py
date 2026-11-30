# Rangkuman arahan Kepala BNPB dan tanggapan Mendagri, Rakor Antisipasi Bencana Hidrometeorologi Basah 30 Nov 2026.
# Gaya: mesin naskah AMMDM (data/kegiatan-bnpb/ammdm-14-251126/sumber/bangun_desain.py), tanpa mengubah berkasnya.
# Pakai: py -I bangun_rangkuman.py [folder_keluar]
import subprocess, sys, tempfile, shutil
from pathlib import Path
AKAR = Path(r"D:\Project\Work\BNPB\poskokarhutla")
sys.path.insert(0, str(AKAR / "data/kegiatan-bnpb/ammdm-14-251126/sumber"))
import bangun_desain as BD
from bangun_desain import Naskah, huruf, NAVY, ORANYE, TEKS2, TEKS3

KELUAR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
NAMA = "Rangkuman Arahan Rakor Hidrometeorologi Basah 301126"
SIARAN = "https://www.youtube.com/live/wAV7r76k9ls"

N = Naskah("Rangkuman Arahan, Rakor Antisipasi Bencana Hidrometeorologi Basah")
N.atur_isi(N.d.sections[0])
# kop: kolom logo dilebarkan agar KRIS dan BNPB sebaris, tinggi KRIS disetarakan dengan logo BNPB
_kop = N.d.sections[0].header.tables[0]
BD.tetap(_kop, [BD.LEBAR - 6.2, 6.2])
for _r in _kop.cell(0, 1).paragraphs[0].runs:
    for _g in _r._element.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent'):
        pass
N.p("RANGKUMAN ARAHAN", size=9, sesudah=2, bold=True, color=ORANYE)
N.p("Rapat Koordinasi Antisipasi Bencana Hidrometeorologi Basah", size=18, sesudah=2, bold=True, color=NAVY)
N.p("Paparan Kepala BNPB dan tanggapan Menteri Dalam Negeri, Jakarta, 30 November 2026", size=10.5, sesudah=12, color=TEKS2)

# ---------------------------------------------------------------- A
N.h1("BAGIAN A", "Tanggapan Menteri Dalam Negeri", "a", baru=False)
N.tabel(("No.", "Tanggapan", "Maksud bagi daerah"), [
    ("1", ("Bahan paparan dibagikan",), "Seluruh bahan paparan narasumber dibagikan kepada peserta sebagai acuan rapat koordinasi di wilayah masing-masing."),
    ("2", ("Operasi Modifikasi Cuaca",), "OMC diapresiasi karena memindahkan curah hujan ke laut sehingga potensi banjir di darat berkurang; langkah pencegahan ini lebih hemat biaya dibandingkan penanganan sesudah bencana."),
    ("3", ("Respons peringatan dini",), "Daerah segera menanggapi peringatan dini BMKG dengan menetapkan status siaga darurat, agar bantuan logistik pusat tersalur cepat dan tepat sasaran sebelum bencana memuncak."),
    ("4", ("Prosedur dan anggaran",), "Penggunaan anggaran darurat harus didasarkan pada penetapan status siaga darurat yang sah; tanpa penetapan itu, penggunaan anggaran dapat menjadi temuan BPK."),
], (1.0, 3.8, 12.4), tengah=(0,), size=9)

# ---------------------------------------------------------------- B
N.h1("BAGIAN B", "Delapan Arahan Kepala BNPB kepada Kepala Daerah", "b", baru=False)
N.tabel(("No.", "Arahan", "Rincian", "Penanggung jawab"), [
    ("1", ("Tetapkan status siaga darurat",), "Atas dasar rapid assessment dan rekomendasi instansi teknis seperti BMKG atau PVMBG, paling lambat 24 jam sesudah rapat koordinasi. Lebak dan Sukabumi kini berperingatan Awas.", "Gubernur, bupati/wali kota"),
    ("2", ("Aktifkan posko dan Pusdalops",), "Bentuk pos komando dengan keputusan kepala daerah; Pusdalops BPBD berjaga sepanjang hari selama status berlaku.", "Kepala daerah, BPBD"),
    ("3", ("Siapkan evakuasi dini",), "Tetapkan jalur evakuasi dan tempat pengungsian di desa rawan, dengan prioritas warga bantaran sungai.", "BPBD, camat dan kepala desa"),
    ("4", ("Siapkan belanja tidak terduga",), "Anggarkan belanja tidak terduga dan logistik awal; penetapan status menjadi dasar penggunaannya.", "Sekretaris daerah, Kemendagri"),
    ("5", ("Mutakhirkan data kebencanaan",), "Laporkan kejadian dan dampak ke BNPB paling lambat 3 hari, lalu catat di DIBI; termasuk data stok peralatan BPBD.", "BPBD"),
    ("6", ("Ajukan dukungan pusat",), "Surat kepala daerah kepada Kepala BNPB dengan 6 dokumen pokok agar Dana Siap Pakai dan logistik segera disalurkan.", "Kepala daerah, BNPB"),
    ("7", ("Perkuat kapasitas daerah",), "218 kab/kota berkapasitas rendah menuntaskan rencana kontinjensi banjir dan longsor serta gladinya.", "Pemerintah daerah, BNPB"),
    ("8", ("Tuntaskan administrasi pemulihan",), "Selesaikan laporan pertanggungjawaban tahap I, cocokkan NIK dan KK penerima, dan sampaikan permintaan penyaluran hibah RR paling lambat 7 Desember 2026.", "Kepala daerah, BPBD"),
], (1.0, 4.0, 8.8, 3.4), tengah=(0,), size=9)
N.p("Bila status belum ditetapkan, Dana Siap Pakai juga dapat diberikan melalui penetapan Status Keadaan Tertentu oleh Kepala BNPB (Peraturan BNPB Nomor 4 Tahun 2020, Pasal 7).",
    size=9, sebelum=4, sesudah=4, color=TEKS3)

# ---------------------------------------------------------------- C
N.h1("BAGIAN C", "Tindak Lanjut Daerah", "c", baru=False)
N.p("Gabungan arahan Kepala BNPB dan tanggapan Mendagri, diurutkan menurut waktu pelaksanaan.", size=9.5, sesudah=8, color=TEKS3)
N.tabel(("No.", "Langkah", "Batas waktu", "Dasar"), [
    ("1", ("Gelar rapat koordinasi daerah memakai bahan paparan rakor ini",), "Segera", "Tanggapan Mendagri 1"),
    ("2", ("Tetapkan status siaga darurat bila ada peringatan dini BMKG dan rekomendasi instansi teknis",), "Paling lambat 24 jam sesudah rapat koordinasi daerah", "Arahan 1; Mendagri 3; Pedoman Penetapan Status BNPB 2016"),
    ("3", ("Gunakan belanja tidak terduga hanya atas dasar keputusan status yang sah",), "Sejak status ditetapkan", "Arahan 4; Mendagri 4"),
    ("4", ("Aktifkan posko dan Pusdalops BPBD, siapkan jalur evakuasi dan tempat pengungsian",), "Sejak status ditetapkan", "Arahan 2 dan 3"),
    ("5", ("Laporkan kejadian ke BNPB dan catat di DIBI",), "Paling lambat 3 hari sejak kejadian", "Arahan 5; Perban BNPB 4/2020, Pasal 4"),
    ("6", ("Ajukan dukungan pusat, termasuk OMC, logistik, dan Dana Siap Pakai",), "Sejak status ditetapkan", "Arahan 6; Mendagri 2"),
    ("7", ("Terima logistik dan peralatan BNPB untuk BPBD",), "10 sampai 16 Desember 2026", "Paparan slide 18 sampai 21"),
    ("8", ("Sampaikan permintaan penyaluran hibah rehabilitasi dan rekonstruksi",), "Paling lambat 7 Desember 2026", "Arahan 8; paparan slide 22"),
], (1.0, 7.6, 4.2, 4.4), tengah=(0,), size=9)

# ---------------------------------------------------------------- D
N.h1("BAGIAN D", "Data Pendukung dari Paparan", "d", baru=False)
N.tabel(("Pokok", "Data", "Sumber"), [
    (("Status saat ini",), "Peringatan Awas dan Siaga BMKG berlaku di 8 provinsi, tetapi baru 5 provinsi dan 21 kab/kota berstatus siaga darurat.", "Pusdalops BNPB, 29 November 2026"),
    (("Pola kejadian",), "Desember 2025 mencatat 375 kejadian hidrometeorologi basah, terbanyak dalam setahun terakhir.", "DIBI BNPB"),
    (("Kapasitas daerah",), "5 provinsi berpaparan banjir tinggi berkapasitas di bawah rata-rata; 218 kab/kota berkapasitas rendah.", "InaRISK BNPB, 24 November 2026"),
    (("OMC Aceh",), "Kejadian bencana turun dari 55 menjadi 27 selama operasi (turun 50,91%); 23 sorti, 20,4 ton bahan semai.", "Laporan OMC BNPB, 28 November 2026"),
    (("Logistik dan peralatan",), "Dikirim ke 542 BPBD provinsi dan kab/kota dari 552 daerah; 10 kab/kota belum memiliki BPBD.", "Data logistik BNPB, 29 November 2026"),
    (("Hibah RR 2026",), "Rp564,57 miliar untuk 36 pemerintah daerah; permintaan penyaluran paling lambat 7 Desember 2026.", "Laporan RR BNPB, 27 November 2026"),
], (3.4, 9.4, 4.4), size=9)

jalur = N.simpan(KELUAR / f"{NAMA}.docx")
tmp = Path(tempfile.mkdtemp())
subprocess.run([BD.SOFFICE, "-env:UserInstallation=file:///" + str(tmp / "lo").replace("\\", "/"), "--headless",
                "--convert-to", "pdf", "--outdir", str(KELUAR), str(jalur)], check=True, capture_output=True, timeout=300)
shutil.rmtree(tmp, ignore_errors=True)
print(jalur)
