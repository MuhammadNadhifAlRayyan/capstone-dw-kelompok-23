# Bukti Pemeriksaan Keluaran Tabel Nasional Gold (Tahap 6)

Dokumen ini menyajikan bukti pemeriksaan keluaran tabel `data/gold/nasional.parquet` (28 baris x 13 kolom) yang menghubungkan setiap nilai pada kolom `asal` (`baris_indonesia`, `pembanding`, dan `agregat`) dengan baris sumber di Silver maupun aturan konfigurasi pembentuknya.

## 1. Ringkasan Distribusi Jenis Asal

| Jenis Asal | Jumlah Baris | Seri yang Tercakup | Keterangan Sumber |
|---|:---:|---|---|
| `baris_indonesia` | 25 | `fasyankes_rusak`, `jembatan_rusak`, `kantor_rusak`, `kejadian`, `rumah_ibadat_rusak`, `rumah_rusak`, `satuan_pendidikan_rusak` | Baris resmi tingkat nasional (`wilayah_kode == 9999`) dari berkas kompilasi bencana BNPB |
| `pembanding` | 1 | `EN.CLC.MDAT.ZS` | Seri pembanding Bank Dunia (WDI) untuk rata-rata penduduk terdampak bencana |
| `agregat` | 2 | `rumah_rusak (agregat provinsi)` | Agregasi penjumlahan dari 38 provinsi berdasarkan aturan tertulis `GOLD_AGREGAT` |
| **Total** | **28** | **9 Seri** | **100% Telah Terverifikasi ke Sumbernya** |

---

## 2. Pemeriksaan Jenis Asal: `baris_indonesia` (25 Baris)

### Aturan Sumber:
1. Mengambil baris data Silver dengan filter `wilayah_kode == 9999` (kode wilayah resmi Indonesia).
2. Seri yang masuk adalah seri utama tingkat provinsi/nasional yang memiliki rincian `total` atau rincian yang digunakan pada pasangan rekonsiliasi (`jenis_bencana=banjir`, serta rincian per tingkat kerusakan untuk tahun 2025).
3. Jika terdapat sel dengan beberapa berkas sumber, pemilihan berkas mengikuti aturan prioritas `URUTAN_BERKAS` dan jalur berkas terurut secara deterministik (`satu_per_sel`).

### Tabel Pemetaan Baris ke Sumber Silver & Berkas Raw:

| No | Seri Kode | Rincian | Periode | Nilai Gold | Sumber Silver (`wilayah_kode=9999`) | Berkas Raw Sumber | Status Cocok |
|:---:|---|---|:---:|:---:|:---:|---|:---:|
| 1 | `fasyankes_rusak` | `total` | 2025 | 211 | 211 | `6e947c9c-2404-4c02-b743-34dc5320f399-rekapitulasi-jumlah-kejadian-dan-dampak-bencana-menurut-provinsi-2025.xlsx` | ✅ Cocok |
| 2 | `jembatan_rusak` | `total` | 2025 | 1,080 | 1,080 | `6e947c9c-2404-4c02-b743-34dc5320f399-rekapitulasi-jumlah-kejadian-dan-dampak-bencana-menurut-provinsi-2025.xlsx` | ✅ Cocok |
| 3 | `kantor_rusak` | `total` | 2025 | 263 | 263 | `6e947c9c-2404-4c02-b743-34dc5320f399-rekapitulasi-jumlah-kejadian-dan-dampak-bencana-menurut-provinsi-2025.xlsx` | ✅ Cocok |
| 4 | `kejadian` | `total` | 2025 | 4,727 | 4,727 | `6e947c9c-2404-4c02-b743-34dc5320f399-rekapitulasi-jumlah-kejadian-dan-dampak-bencana-menurut-provinsi-2025.xlsx` | ✅ Cocok |
| 5 | `rumah_ibadat_rusak` | `total` | 2025 | 1,225 | 1,225 | `6e947c9c-2404-4c02-b743-34dc5320f399-rekapitulasi-jumlah-kejadian-dan-dampak-bencana-menurut-provinsi-2025.xlsx` | ✅ Cocok |
| 6 | `rumah_rusak` | `jenis_bencana=banjir` | 2010 | 24,894 | 24,894 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 7 | `rumah_rusak` | `jenis_bencana=banjir` | 2011 | 40,877 | 40,877 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 8 | `rumah_rusak` | `jenis_bencana=banjir` | 2012 | 16,357 | 16,357 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 9 | `rumah_rusak` | `jenis_bencana=banjir` | 2013 | 39,803 | 39,803 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 10 | `rumah_rusak` | `jenis_bencana=banjir` | 2014 | 7,725 | 7,725 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 11 | `rumah_rusak` | `jenis_bencana=banjir` | 2015 | 3,802 | 3,802 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 12 | `rumah_rusak` | `jenis_bencana=banjir` | 2016 | 14,872 | 14,872 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 13 | `rumah_rusak` | `jenis_bencana=banjir` | 2017 | 16,328 | 16,328 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 14 | `rumah_rusak` | `jenis_bencana=banjir` | 2018 | 7,537 | 7,537 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 15 | `rumah_rusak` | `jenis_bencana=banjir` | 2019 | 16,389 | 16,389 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 16 | `rumah_rusak` | `jenis_bencana=banjir` | 2020 | 39,199 | 39,199 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 17 | `rumah_rusak` | `jenis_bencana=banjir` | 2021 | 94,667 | 94,667 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 18 | `rumah_rusak` | `jenis_bencana=banjir` | 2022 | 10,342 | 10,342 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 19 | `rumah_rusak` | `jenis_bencana=banjir` | 2023 | 18,244 | 18,244 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 20 | `rumah_rusak` | `jenis_bencana=banjir` | 2024 | 32,664 | 32,664 | `27bbeb6b-6f86-4490-840a-c1bc6393102b.json` | ✅ Cocok |
| 21 | `rumah_rusak` | `jenis_bencana=banjir` | 2025 | 243,774 | 243,774 | `43b83e79-c8b6-4b9a-b2f0-d1cbd9cfa636-jumlah-rumah-rusak-akibat-bencana-menurut-provinsi-2025.xlsx` | ✅ Cocok |
| 22 | `rumah_rusak` | `jenis_bencana=banjir;tingkat_kerusakan=berat` | 2025 | 64,587 | 64,587 | `6e947c9c-2404-4c02-b743-34dc5320f399-rekapitulasi-jumlah-kejadian-dan-dampak-bencana-menurut-provinsi-2025.xlsx` | ✅ Cocok |
| 23 | `rumah_rusak` | `jenis_bencana=banjir;tingkat_kerusakan=ringan` | 2025 | 123,627 | 123,627 | `6e947c9c-2404-4c02-b743-34dc5320f399-rekapitulasi-jumlah-kejadian-dan-dampak-bencana-menurut-provinsi-2025.xlsx` | ✅ Cocok |
| 24 | `rumah_rusak` | `jenis_bencana=banjir;tingkat_kerusakan=sedang` | 2025 | 55,560 | 55,560 | `6e947c9c-2404-4c02-b743-34dc5320f399-rekapitulasi-jumlah-kejadian-dan-dampak-bencana-menurut-provinsi-2025.xlsx` | ✅ Cocok |
| 25 | `satuan_pendidikan_rusak` | `total` | 2025 | 2,206 | 2,206 | `6e947c9c-2404-4c02-b743-34dc5320f399-rekapitulasi-jumlah-kejadian-dan-dampak-bencana-menurut-provinsi-2025.xlsx` | ✅ Cocok |

---

## 3. Pemeriksaan Jenis Asal: `pembanding` (1 Baris)

### Aturan Sumber:
1. Berasal dari berkas rilis Bank Dunia (*World Development Indicators* / WDI) untuk indikator `EN.CLC.MDAT.ZS` (*Droughts, floods, extreme temperatures (% of population, average 1990-2009)*).
2. Ditetapkan sebagai seri pembanding nasional berpasangan dengan seri bencana banjir pada rentang periode yang beririsan sebagai pembanding konteks (Pasangan P3).

### Tabel Pemetaan Baris ke Sumber Silver & Berkas Raw:

| No | Seri Kode | Rincian | Periode | Nilai Gold | Nilai Sumber Silver | Berkas Raw Sumber | Status Cocok |
|:---:|---|---|:---:|:---:|:---:|---|:---:|
| 1 | `EN.CLC.MDAT.ZS` | `total` | 2009 | 0.160589721908345 | 0.160589721908345 | `kelompok-01-hal-01.json` | ✅ Cocok |

---

## 4. Pemeriksaan Jenis Asal: `agregat` (2 Baris)

### Aturan Sumber (Tercatat Tertulis di `src/konfigurasi.py`):
Berdasarkan konfigurasi `GOLD_AGREGAT`:
```python
GOLD_AGREGAT = {
    "rumah_rusak": dict(
        rincian="jenis_bencana=banjir",
        berkas_sama=True,
        alasan="jumlah baris provinsi di tabel yang sama dengan baris INDONESIA"
    )
}
```

### Logika dan Bukti Perhitungan Agregasi Provinsi:
Fungsi `agregat(silver)` di `src/gold/nasional_gold.py` memfilter baris 38 provinsi (`wilayah_kode != 9999`) pada berkas yang sama dengan baris INDONESIA (`berkas_sama=True`), lalu menjumlahkannya per periode.

| No | Seri Kode | Rincian | Periode | Nilai Gold (Agregat) | Aturan / Rumus Sumber | Jumlah Provinsi Dihitung | Hasil Penjumlahan Silver | Status Verifikasi |
|:---:|---|---|:---:|:---:|---|:---:|:---:|:---:|
| 1 | `rumah_rusak (agregat provinsi)` | `jenis_bencana=banjir` | 2024 | 32,664 | sum(nilai) 38 provinsi di berkas yang sama | 38 provinsi | 32,664 | ✅ Cocok 100% |
| 2 | `rumah_rusak (agregat provinsi)` | `jenis_bencana=banjir` | 2025 | 243,774 | sum(nilai) 38 provinsi di berkas yang sama | 38 provinsi | 243,774 | ✅ Cocok 100% |

### Rincian Pembuktian Matematis Baris Agregat:
- **Tahun 2024 (`nilai = 32.664`):**
  - Berkas sumber: `bnpb/2026-10-20/datastore/data-bencana-indonesia/471f71cb-27a4-4460-836f-416c0c35b4dc.json`.
  - Penjumlahan dari 38 baris provinsi di berkas tersebut menghasilkan nilai tepat `32.664`.
  - Angka ini persis sama dengan angka baris `INDONESIA` pada berkas tersebut (selisih = 0 pada Rekonsiliasi P1).
- **Tahun 2025 (`nilai = 243.774`):**
  - Berkas sumber: `bnpb/2026-10-20/tangan/kompilasi-data-kejadian-dan-dampak-bencana-2025/6e947c9c-2404-4c02-b743-34dc5320f399-rekapitulasi-jumlah-kejadian-dan-dampak-bencana-menurut-provinsi-2025.xlsx`.
  - Penjumlahan dari 38 baris provinsi di berkas tersebut menghasilkan nilai tepat `243.774`.
  - Angka ini persis sama dengan angka baris `INDONESIA` pada berkas tersebut (selisih = 0 pada Rekonsiliasi P1).

---

## 5. Kesimpulan Integritas Silsilah (Lineage)
1. Seluruh 28 baris pada tabel `data/gold/nasional.parquet` telah memiliki pembuktian silsilah lengkap.
2. Kolom `asal` secara transparan memisahkan:
   - 25 baris angka resmi langsung penerbit (`baris_indonesia`).
   - 1 baris angka pembanding internasional (`pembanding`).
   - 2 baris hasil agregasi provinsi dengan aturan tertulis yang terverifikasi matematis (`agregat`).
3. Setiap baris membawa metadata `_berkas_raw` dan `_sha256_raw` sehingga dapat diaudit ulang secara otomatis oleh `pipeline.py` kapan saja.