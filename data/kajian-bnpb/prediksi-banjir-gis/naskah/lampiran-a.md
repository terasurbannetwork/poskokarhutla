# Lampiran A. Sumber Data GIS untuk Prediksi Banjir di Indonesia

Tabel A.1. Sumber data parameter dan inventaris kejadian

| Data | Sumber | Resolusi atau skala | Akses | Catatan |
| --- | --- | --- | --- | --- |
| DEM nasional | DEMNAS, Badan Informasi Geospasial | 0,27 detik busur (sekitar 8 m) | Terbuka | DEM terbuka terbaik untuk Indonesia; memuat sebagian tinggi gedung dan pohon |
| DEM global | Copernicus GLO-30, FABDEM, MERIT | 30 sampai 90 m | Terbuka; FABDEM nonkomersial | FABDEM membuang gedung dan pohon |
| Jaringan sungai | Peta Rupabumi BIG, OpenStreetMap, HydroRIVERS | 1:25.000 sampai global | Terbuka | Dapat juga diturunkan dari DEM |
| Batas DAS | HydroBASINS, peta DAS KLHK | Tingkat 7 sampai 12 | Terbuka | Unit untuk uji per blok wilayah |
| Tutupan lahan tahunan | KLHK, ESA WorldCover, Dynamic World | 10 sampai 30 m | Terbuka | Dynamic World tersedia sejak 2015, cocok untuk menyelaraskan tahun |
| Tanah | Peta tanah Kementerian Pertanian, SoilGrids | 250 m | Terbuka | Rinci di Jawa, kasar di luar Jawa |
| Hujan harian | BMKG, GSMaP, IMERG, CHIRPS, ERA5 | 0,05 sampai 0,25 derajat | Terbuka, sebagian perlu akun | ERA5 meremehkan hujan langka |
| Prakiraan hujan | BMKG, ECMWF | Bervariasi | Sebagian terbuka | Masukan prakiraan waktu |
| Prakiraan debit | GloFAS, Google Flood Hub | Sungai besar | Terbuka | Lemah di DAS kecil |
| Tinggi muka air | Pos duga air BBWS dan SIHKA | Titik | Terbatas | Bahan ambang per DAS |
| Kejadian bencana | DIBI BNPB | Kabupaten, harian | Terbuka | Memuat bias pelaporan |
| Logbook Pusdalops | BNPB | Kabupaten dan kecamatan | Internal | Memuat lama genangan |
| Genangan radar | Copernicus Global Flood Monitoring (Sentinel-1) | 20 m | Terbuka | Lemah di kota dan bawah tajuk hutan |
| Genangan pemetaan darurat | UNOSAT, Copernicus EMS | Per kejadian | Terbuka | Kejadian besar saja |
| Genangan kota | Peta genangan DSDA dan BPBD DKI, PetaBencana | Poligon dan titik | Sebagian terbuka | Bahan uji terbaik untuk kota |
| Peta bahaya resmi | InaRISK BNPB | 100 m | Terbuka | Pembanding wajib |

Sumber: disusun dari pustaka dan katalog data sistem Centurisk97.
