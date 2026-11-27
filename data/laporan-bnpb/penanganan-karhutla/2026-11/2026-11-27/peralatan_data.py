"""Semua butir bagian 1.b Peralatan laporan WA Satgas 27 Nov 2026 (isi sama dengan 26 Nov) (pemilik 25 Nov: "tampilin semua"). Tidak ada butir yang dibuang.
Butir = (pemberi, jenis, angka, teks). angka '' = tercatat tanpa jumlah. Tidak ada penjumlahan: tiap kiriman tampil sendiri.
Kalteng: kalimat "dukungan lanjutan" di WA adalah ringkasan kiriman Kemhan yang dirinci di kalimat sesudahnya, jadi yang tampil rinciannya.
"""
UMUM = ('pompa pemadam berbagai kapasitas, pompa apung dan jinjing, selang, nozzle, jet shooter, tangki fleksibel, mobil tangki, kendaraan operasional, '
        'mobil pemadam, alat berat, kepyok, garu, APD, oksigen, drone, GPS, sarana komunikasi')

PROV = [('61', 'Kalimantan Barat'), ('62', 'Kalimantan Tengah'), ('63', 'Kalimantan Selatan'), ('16', 'Sumatera Selatan'), ('14', 'Riau'), ('15', 'Jambi')]
PEMBERI = ['BNPB', 'Kemhan', 'Kementan', 'Korem', 'Presiden', 'Lapangan']
NAMA_PEMBERI = {'BNPB': 'BNPB', 'Kemhan': 'Kemhan', 'Kementan': 'Kementan', 'Korem': 'Korem',
                'Presiden': 'Bantuan Presiden lewat Kemhan', 'Lapangan': 'Di lokasi pemadaman'}
CATATAN_PEMBERI = {('16', 'BNPB'): 'untuk provinsi, OKI, Ogan Ilir, Muba, Muara Enim',
                   ('16', 'Presiden'): 'diterima Makodam II/Sriwijaya 25-30 Agustus 2026',
                   ('62', 'Kemhan'): 'sebagian untuk Kodam XXII/Tambun Bungai, kiriman 5 September 2026 dan sesudahnya'}
JENIS = ['Pompa', 'Selang dan nozzle', 'Tangki dan sumber air', 'APD, sepatu, dan pelindung', 'Oksigen dan masker',
         'Kendaraan dan alat berat', 'Drone, daya, dan komunikasi', 'Bahan dan alat pemadam', 'Tenda']
PO, SE, AI, AP, OK, KE, DR, BA, LA = JENIS

ITEM = {
    '61': [
        ('BNPB', PO, '16', 'set pompa berbagai kapasitas'), ('BNPB', AI, '4', 'set tangki fleksibel 5.000 liter'),
        ('BNPB', SE, '72', 'set selang polyester'), ('BNPB', AP, '32', 'set APD karhutla'), ('BNPB', AP, '600', 'set sepatu boot pemadam'),
        ('BNPB', KE, '2', 'set mobil dapur umum lapangan'), ('BNPB', KE, '', 'alat berat'), ('BNPB', AI, '', 'mobil tangki air'),
        ('Kemhan', PO, '75', 'pompa'), ('Kemhan', SE, '16', 'nozzle'), ('Kemhan', SE, '225', 'selang semprot'), ('Kemhan', SE, '', 'selang hisap'),
        ('Kemhan', PO, '', 'dudukan pompa'), ('Kemhan', PO, '', 'aksesori pendukung'),
        ('Lapangan', PO, '', 'mesin Mini Striker'), ('Lapangan', PO, '', 'mesin pompa berbagai merek'), ('Lapangan', KE, '', 'mobil damkar'),
        ('Lapangan', AI, '', 'truk tangki'), ('Lapangan', SE, '', 'jaringan selang'), ('Lapangan', DR, '', 'HT'), ('Lapangan', DR, '', 'drone'),
    ],
    '62': [
        ('BNPB', SE, '100', 'roll selang'), ('BNPB', PO, '', 'pompa'), ('BNPB', KE, '', 'motor trail karhutla'), ('BNPB', AI, '', 'tangki air'),
        ('BNPB', AP, '', 'APD'), ('BNPB', AP, '', 'SCBA'), ('BNPB', LA, '', 'tenda pengungsi'), ('BNPB', KE, '', 'alat berat'), ('BNPB', AI, '', 'mobil tangki air'),
        ('Kemhan', PO, '75', 'set mesin Alkon'), ('Kemhan', SE, '225', 'pcs selang keluar'), ('Kemhan', SE, '2', 'gulung selang isap'),
        ('Kemhan', OK, '', 'masker, oksigen, regulator'), ('Kemhan', AP, '', 'seragam APD'),
        ('Kemhan', SE, '75', 'unit selang semprot'), ('Kemhan', AP, '500', 'set APD'), ('Kemhan', AP, '475', 'pasang sepatu'),
        ('Kemhan', OK, '25', 'boks regulator'), ('Kemhan', OK, '500', 'boks oksigen'), ('Kemhan', OK, '4', 'boks masker asap'),
        ('Kemhan', OK, '1.280', 'pcs masker N95'), ('Kemhan', OK, '4.000', 'pcs masker KN95'),
        ('Kemhan', OK, '180', 'tabung oksigen 1 m³ (6,7 liter)'), ('Kemhan', DR, '21', 'unit drone DJI Agras T-50'), ('Kemhan', DR, '63', 'unit battery flight'),
        ('Kemhan', DR, '21', 'unit genset'), ('Kemhan', DR, '21', 'unit kabel charge'), ('Kemhan', DR, '1', 'unit portable charge'),
        ('Kemhan', DR, '1', 'unit intelligent battery'),
        ('Kemhan', AP, '150', 'set APD'), ('Kemhan', AP, '150', 'pasang sepatu'), ('Kemhan', OK, '150', 'tabung oksigen 1 m³ (6,7 liter)'),
        ('Kemhan', OK, '160', 'unit regulator'), ('Kemhan', OK, '1', 'koli masker'), ('Kemhan', SE, '492', 'unit selang semprot 1,5 inci × 30 m'),
        ('Lapangan', PO, '', 'pompa portabel'), ('Lapangan', AI, '', 'mobil water supply'), ('Lapangan', KE, '', 'motor trail'),
        ('Lapangan', SE, '', 'nozzle, jet shooter'), ('Lapangan', BA, '', 'peralatan manual'),
    ],
    '63': [
        ('BNPB', PO, '37', 'unit pompa jinjing (21 set 2 HP, 16 unit)'), ('BNPB', PO, '', 'pompa air dan mesin Alkon 6 HP'),
        ('BNPB', SE, '21', 'set selang pompa'), ('BNPB', SE, '40', 'rol selang 1,5 inci'), ('BNPB', SE, '20', 'rol selang 2,5 inci'),
        ('BNPB', AI, '16', 'unit flexible tank'), ('BNPB', AI, '14', 'set tangki air portabel'), ('BNPB', AP, '200', 'pasang sepatu boot tahan api'),
        ('BNPB', AP, '120', 'set APD'), ('BNPB', AP, '36', 'set SCBA'), ('BNPB', KE, '13', 'set motor trail karhutla'),
        ('BNPB', OK, '16.000', 'pcs masker (800 dus, CSR)'), ('BNPB', LA, '', 'tenda'), ('BNPB', DR, '', 'sarana komunikasi'),
        ('Kemhan', PO, '49', 'unit pompa Honda'), ('Kemhan', SE, '140', 'dus selang semprot'), ('Kemhan', SE, '45', 'unit gun nozzle'),
        ('Kemhan', SE, '', 'selang sedot'), ('Kemhan', OK, '', 'masker'), ('Kemhan', SE, '', 'aksesori'),
        ('Kementan', PO, '30', 'unit pompa air 6 inci, dengan selang dan perlengkapan'),
        ('Korem', PO, '400', 'unit pompa punggung'), ('Korem', BA, '400', 'unit gebyok api'),
    ],
    '16': [
        ('BNPB', KE, '7', 'unit motor trail'), ('BNPB', PO, '17', 'unit pompa jinjing 2 HP (8 dengan selang)'), ('BNPB', AI, '8', 'unit tangki fleksibel'),
        ('BNPB', AP, '20', 'unit APD'), ('BNPB', SE, '16', 'roll selang 1,5 inci'), ('BNPB', AP, '200', 'pcs baju oranye BNPB'),
        ('BNPB', AP, '150', 'pasang sepatu boot pemadam'), ('BNPB', KE, '', 'alat berat'), ('BNPB', AI, '', 'mobil tangki air'),
        ('Presiden', AP, '250', 'set APD'), ('Presiden', BA, '50', 'set tabung motor pemadam kebakaran'), ('Presiden', BA, '6.864', 'liter foam pemadam'),
        ('Presiden', BA, '1.750', 'liter gel pemadam api'), ('Presiden', KE, '100', 'unit Kawasaki KLX 150 dan 100 helm'),
        ('Presiden', KE, '20', 'unit excavator SANY SY75C'),
    ],
    '14': [
        ('Lapangan', KE, '', 'mobil angkut'), ('Lapangan', PO, '', 'pompa Kohler'), ('Lapangan', PO, '', 'pompa Mini Striker'), ('Lapangan', PO, '', 'mesin Robin'),
        ('Lapangan', SE, '', 'selang, nozzle, Y-connector, jet shooter'), ('Lapangan', DR, '', 'drone'), ('Lapangan', BA, '', 'peralatan pemadaman manual'),
        ('Lapangan', AI, '', 'sumber air embung dan sekat kanal'),
    ],
    '15': [
        ('Lapangan', PO, '', 'mesin Mini Striker, Waterax, Shibaura, Tohatsu'), ('Lapangan', PO, '', 'pompa apung dan jinjing'), ('Lapangan', AI, '', 'mobil tangki'),
        ('Lapangan', KE, '', 'kendaraan operasional'), ('Lapangan', DR, '', 'drone'), ('Lapangan', KE, '', 'alat berat'),
        ('Lapangan', SE, '', 'selang, nozzle, jet shooter'), ('Lapangan', BA, '', 'peralatan manual'), ('Lapangan', DR, '', 'peralatan komunikasi'),
    ],
}
