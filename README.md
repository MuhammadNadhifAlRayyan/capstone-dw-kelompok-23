# Kasus 23 — Kerusakan dan Kerugian Akibat Bencana

**Kelompok 23 — Capstone Data Wrangling**  
Program Studi Sains Data, Institut Teknologi Sumatera (ITERA) · SDG 1 & SDG 11 · Klaster G (Bencana)

Repositori ini berisi pipeline *end-to-end* yang dapat direproduksi dari data mentah (lapis **Bronze**) hingga tabel rapi ber-provenans (**Silver**), panel siap analisis (**Gold**), basis data **DuckDB** berkunci primer, tabel **rekonsiliasi** pembanding nasional, serta validasi skema otomatis.

---

## Pertanyaan yang Dijawab

1. **Integrasi multi-sumber & multi-format:** Bagaimana mengubah 58 berkas mentah BNPB (JSON CKAN, JSON Datastore, XLSX bertingkat) dan World Bank WDI menjadi tabel panel provinsi × tahun dengan aturan **satu nilai per sel** yang seluruhnya tertelusur ke `_sha256_raw` berkas asal?
2. **Transparansi sel kosong & pemekaran wilayah:** Bagaimana membedakan sel kosong karena sumber belum menerbitkan (`tidak_diterbitkan`) dengan wilayah hasil pemekaran sebelum terbentuk (`belum_ada`), tanpa melakukan interpolasi atau pengisian nol artifisial?
3. **Konsistensi agregat & pembanding:** Seberapa konsisten angka agregat nasional BNPB terhadap penjumlahan 38 provinsi, rekap kerusakan rumah (berat + sedang + ringan), serta pembanding internasional WDI?

---

## Sumber Data (Lapis Bronze)

Total **58 berkas mentah** (persis seperti diunduh pada 17–20 Oktober 2026) yang diverifikasi integritasnya terhadap [`data/raw/MANIFEST.csv`](data/raw/MANIFEST.csv):

| Sumber | Jumlah Berkas | Seri & Cakupan |
|---|---|---|
| **BNPB** | 54 berkas (39 JSON, 15 XLSX) | **14 seri utama** kerusakan & kerugian bencana (2010–2025): 12 seri tingkat provinsi + 2 seri tingkat nasional (`luas_sawah_rusak`, `luas_lahan_kebun_hutan_rusak`) |
| **World Bank (WDI)** | 4 berkas JSON | **1 seri pembanding nasional**: `EN.CLC.MDAT.ZS` (persentase penduduk terdampak bencana iklim, 2009) |

---

## Alur Pipeline (Bronze → Silver → Gold → SQL → Rekonsiliasi)

Satu perintah `python pipeline.py` mengeksekusi seluruh tahapan secara deterministik:

```text
data/raw/ (58 berkas Bronze, terverifikasi SHA-256)
   │
   ▼  1. Ekstraksi (src/ekstraksi/)
      Pembacaan JSON CKAN/Datastore, XLSX bertingkat, & JSON WDI (15.058 baris mentah)
   │
   ▼  2. Silver (src/silver/ -> data/silver/silver.parquet)
      Penyeragaman skema kanonik, pemetaan 38 provinsi 2025 + nasional (9999),
      penyeragaman satuan (luas -> hektar), & penandaan anomali tanpa mengubah nilai asli
      → 18.187 baris · 15 seri · 40 rincian · 39 wilayah
   │
   ▼  3. Gold (src/gold/)
      • panel.parquet        : 5.244 baris (12 indikator × 38 provinsi; 1.688 terisi, 3.556 kosong berkategori)
      • panel_lebar.parquet  : 608 baris × 16 kolom (pivot lebar sel terisi)
      • nasional.parquet     : 28 baris (2 seri luas lahan nasional + pembanding WDI)
   │
   ▼  4. Penyimpanan SQL (src/gold/muat_sql.py -> data/gold/gudang.duckdb)
      DDL berkunci primer & batasan CHECK (src/gold/silver.sql, src/gold/gold.sql):
      seri (15), silver (18.187), gold_panel (5.244), gold_nasional (28),
      rekonsiliasi (33), dan dokumen_mentah (43 berkas JSON mentah utuh)
   │
   ▼  5. Rekonsiliasi (src/gold/rekonsiliasi.py -> data/gold/rekonsiliasi.parquet)
      33 baris perbandingan seri utama vs pembanding nasional (pasangan P1–P3)
   │
   ▼  6. Validasi (src/validasi/ & tests/)
      24 aturan skema Silver & Gold (reports/validasi.md) + unit test pytest
```

---

## Temuan Utama

- **Kelengkapan Panel Gold (`12 indikator provinsi`):** Dari **5.244** sel (`panel.parquet`), **1.688** sel berstatus `terisi` (32,2%), **3.158** berstatus `tidak_diterbitkan`, dan **398** berstatus `belum_ada` (provinsi pemekaran sebelum tahun terbentuk). Sel kosong tetap dipertahankan dengan kategorinya dan tidak diinterpolasi.
- **Rekonsiliasi Agregat & Rekap (P1 & P2):** Perbandingan baris `INDONESIA` vs penjumlahan 38 provinsi pada `rumah_rusak` banjir (**P1**) dan tabel per jenis vs rekap berat + sedang + ringan tahun 2025 (**P2**) menghasilkan **median selisih relatif mutlak `0,00%`** (`tidak berselisih`).
- **Konteks Pembanding WDI (P3):** Indikator `EN.CLC.MDAT.ZS` dikategorikan `definisi berbeda` (persen populasi terdampak rata-rata 1990–2009 vs jumlah unit rumah rusak fisik BNPB), sehingga tidak digabung paksa.
- **Penegakan Kunci Primer & Lineage:** DuckDB menolak penyisipan sel ganda (`ConstraintException`), jumlah baris seluruh tabel SQL 100% cocok dengan Parquet, dan setiap sel Gold tertelusur hingga `_berkas_raw` serta `_sha256_raw` di `MANIFEST.csv`.

---

## Struktur Folder

```text
.
├── pipeline.py               # Orkestrasi satu perintah: ekstraksi -> silver -> gold -> SQL -> validasi
├── unduh_data.py             # Pengunduh paket data mentah kasus 23 + verifikasi SHA-256 MANIFEST.csv
├── requirements.txt          # Dependensi Python yang dipatok
├── log-keputusan.csv         # Catatan seluruh keputusan wrangling & dampaknya terhadap baris
├── AI_LOG.md                 # Catatan penggunaan AI oleh seluruh anggota tim
├── DEMO.md                   # Naskah demo pipeline Sprint 2
├── data/
│   ├── raw/                  # Data mentah Bronze (tidak di-commit; diunduh via unduh_data.py)
│   ├── silver/               # silver.parquet (18.187 baris)
│   └── gold/                 # panel.parquet, panel_lebar.parquet, nasional.parquet, rekonsiliasi.parquet
├── src/
│   ├── common/               # Utilitas starter: manifest.py, skema.py, hasil.py
│   ├── ekstraksi/            # Pembaca JSON BNPB, XLSX bertingkat, dan WDI
│   ├── silver/               # Profil, deteksi anomali, penyeragaman wilayah/periode/satuan
│   ├── gold/                 # Pembentukan panel Gold, DDL SQL (silver.sql, gold.sql), muat_sql.py, rekonsiliasi.py
│   └── validasi/             # Aturan validasi Silver & Gold
├── tests/                    # Pengujian otomatis pytest (termasuk test_gold.py & test_gold_rules.py)
├── docs/                     # Kamus data (data-dictionary.md), katalog seri (seri.csv), catatan tahap
├── reports/                  # Laporan tim, panel Gold, basis data, rekonsiliasi, validasi, grafik, & laporan individu
├── results/                  # Metrik JSON per NIM dan kunci pembanding
└── sprint/                   # Catatan progres Sprint 0–2 & log reproduksi klon bersih
```

---

## Anggota Tim (Kelompok 23)

| NIM | Nama | Peran / Komponen |
|---|---|---|
| `124450048` | Nabila Nur Azizah | Koordinator Tim · Transformasi & Panel Gold (Tahap 4) |
| `124450044` | Selma Siti Aisyah | Ekstraksi, Lineage, & Integrasi Nasional Gold (Tahap 1 & 6) |
| `124450091` | Alya Ramadhanti | Profil, Deteksi Anomali, & Pembersihan (Tahap 2–3) |
| `124450071` | Muhammad Nadhif Al Rayyan | Integrasi, Penyimpanan SQL (DuckDB), & Reproduksi (Tahap 5–7) |
| `124450080` | Abigael Limbong | Integrasi & Rekonsiliasi Nasional (Tahap 6–7) |
| `124450063` | Fernando Dimetrius Barus | Validasi Skema, Data Dictionary, & Dokumentasi (Tahap 8) |

---

## Tautan Laporan & Dokumentasi

- **Laporan Tim:** [`reports/tim.md`](reports/tim.md)
- **Laporan Panel Gold:** [`reports/panel-gold.md`](reports/panel-gold.md)
- **Laporan Basis Data SQL:** [`reports/basis-data.md`](reports/basis-data.md)
- **Laporan Rekonsiliasi:** [`reports/rekonsiliasi.md`](reports/rekonsiliasi.md)
- **Laporan Validasi:** [`reports/validasi.md`](reports/validasi.md)
- **Kamus Data Silver & Gold:** [`docs/data-dictionary.md`](docs/data-dictionary.md)
- **Log Keputusan Wrangling:** [`log-keputusan.csv`](log-keputusan.csv)
- **Log Penggunaan AI:** [`AI_LOG.md`](AI_LOG.md)

---

## Cara Menjalankan Ulang

Jalankan perintah berikut dari klon bersih untuk mengunduh data mentah, menjalankan seluruh pipeline sampai Gold dan DuckDB, serta memeriksa skema Silver:

```bash
git clone https://github.com/MuhammadNadhifAlRayyan/capstone-dw-kelompok-23.git && cd capstone-dw-kelompok-23
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 23
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```

Untuk menjalankan seluruh pengujian otomatis:

```bash
python -m pytest -q
```

---

## Lisensi

Kode starter berlisensi MIT. Data mentah mengikuti lisensi sumber (`data/LISENSI.md`); basis data turunan diterbitkan dengan lisensi ODbL 1.0 dengan atribusi BNPB, BPS, World Bank, WHO, dan ILO.
