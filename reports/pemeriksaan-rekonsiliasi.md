# Bukti Pemeriksaan Tabel Rekonsiliasi Gold (Tahap 6)

Dokumen ini menyajikan hasil pemeriksaan lengkap yang dapat dibuka langsung untuk seluruh **33 baris × 16 kolom** pada `data/gold/rekonsiliasi.parquet` (dihasilkan oleh `python pipeline.py` melalui `src/gold/rekonsiliasi.py`), termasuk seluruh periode tanpa pasangan, sehingga setiap `kategori` dan `penjelasan` dapat ditinjau per baris.

## 1. Ringkasan Distribusi Kategori (33 Baris)

| Kategori | Jumlah Baris | Pasangan & Periode | Keterangan |
|---|:---:|---|---|
| `tidak berselisih` | 3 | P1 (2024, 2025), P2 (2025) | Kedua sisi tersedia (`keduanya`), selisih = `0.0` (0.00%) |
| `tanpa pasangan` | 29 | P1 (2010–2023), P2 (2010–2024) | Hanya seri utama nasional (`hanya_utama`), pembanding belum tersedia di periode tersebut |
| `definisi berbeda` | 1 | P3 (2009) | Pembanding konteks internasional (WDI persen penduduk terdampak vs BNPB unit rumah rusak) |
| **Total** | **33** | **3 Pasangan (P1, P2, P3)** | **Seluruh baris tercatat utuh tanpa penghapusan** |

---

## 2. Pemeriksaan Lengkap Setiap Baris (33 Baris)

### A. Pasangan P1 — `rumah_rusak` banjir: Baris INDONESIA vs Agregat 38 Provinsi (16 Baris)
- **Seri Utama:** `rumah_rusak` (`jenis_bencana=banjir`, satuan: `unit`)
- **Seri Pembanding:** `rumah_rusak (agregat provinsi)` (`jenis_bencana=banjir`, satuan: `unit`)
- **Jenis:** `selisih`

| No | pasangan_id | periode | nilai_utama | nilai_pembanding | selisih | selisih_relatif | asal | kategori | penjelasan | catatan |
|:---:|:---:|:---:|---:|---:|---:|---:|---|---|---|---|
| 1 | P1 | 2010 | 24,894 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 2 | P1 | 2011 | 40,877 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 3 | P1 | 2012 | 16,357 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 4 | P1 | 2013 | 39,803 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 5 | P1 | 2014 | 7,725 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 6 | P1 | 2015 | 3,802 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 7 | P1 | 2016 | 14,872 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 8 | P1 | 2017 | 16,328 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 9 | P1 | 2018 | 7,537 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 10 | P1 | 2019 | 16,389 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 11 | P1 | 2020 | 39,199 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 12 | P1 | 2021 | 94,667 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 13 | P1 | 2022 | 10,342 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 14 | P1 | 2023 | 18,244 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | - |
| 15 | P1 | 2024 | 32,664 | 32,664 | 0.0 | 0.00% | `keduanya` | `tidak berselisih` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | agregat provinsi (GOLD_AGREGAT) |
| 16 | P1 | 2025 | 243,774 | 243,774 | 0.0 | 0.00% | `keduanya` | `tidak berselisih` | seharusnya sama: satu rumah tidak dihitung di dua provinsi (berbeda dengan kejadian) | agregat provinsi (GOLD_AGREGAT) |

**Catatan Peninjauan P1:** Pada periode 2010–2023, berkas sumber BNPB hanya menyediakan angka agregat nasional (`wilayah_kode=9999`) tanpa rincian per provinsi untuk seri `rumah_rusak` banjir, sehingga 14 baris tersebut berstatus `tanpa pasangan`. Pada 2024–2025, data 38 provinsi tersedia dan hasil penjumlahannya (`GOLD_AGREGAT`) tepat sama dengan baris `INDONESIA` (selisih `0.0`).

---

### B. Pasangan P2 — `rumah_rusak` banjir 2025: Tabel per Jenis vs Rekap Nasional Berat + Sedang + Ringan (16 Baris)
- **Seri Utama:** `rumah_rusak` (`jenis_bencana=banjir`, satuan: `unit`)
- **Seri Pembanding:** `rumah_rusak berat + sedang + ringan` (`hitung`, satuan: `unit`)
- **Jenis:** `selisih`

| No | pasangan_id | periode | nilai_utama | nilai_pembanding | selisih | selisih_relatif | asal | kategori | penjelasan | catatan |
|:---:|:---:|:---:|---:|---:|---:|---:|---|---|---|---|
| 17 | P2 | 2010 | 24,894 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 18 | P2 | 2011 | 40,877 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 19 | P2 | 2012 | 16,357 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 20 | P2 | 2013 | 39,803 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 21 | P2 | 2014 | 7,725 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 22 | P2 | 2015 | 3,802 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 23 | P2 | 2016 | 14,872 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 24 | P2 | 2017 | 16,328 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 25 | P2 | 2018 | 7,537 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 26 | P2 | 2019 | 16,389 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 27 | P2 | 2020 | 39,199 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 28 | P2 | 2021 | 94,667 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 29 | P2 | 2022 | 10,342 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 30 | P2 | 2023 | 18,244 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 31 | P2 | 2024 | 32,664 | - | - | - | `hanya_utama` | `tanpa pasangan` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | - |
| 32 | P2 | 2025 | 243,774 | 243,774 | 0.0 | 0.00% | `keduanya` | `tidak berselisih` | seharusnya sama: dua tabel 2025 dari kompilasi yang sama | pembanding = jumlah rumah rusak berat, sedang, ringan (rekap nasional) |

**Catatan Peninjauan P2:** Tabel rekap nasional yang memecah tingkat kerusakan (`berat = 64,587`, `sedang = 55,560`, `ringan = 123,627`; total = `243,774`) hanya tersedia untuk tahun 2025. Periode 2010–2024 (15 baris) hanya memiliki seri utama sehingga berstatus `tanpa pasangan`, sedangkan tahun 2025 berstatus `tidak berselisih` dengan selisih `0.0`.

---

### C. Pasangan P3 — Konteks WDI `EN.CLC.MDAT.ZS` vs `rumah_rusak` BNPB (1 Baris)
- **Seri Utama:** `EN.CLC.MDAT.ZS` (`total`, satuan: `persen`)
- **Seri Pembanding:** `rumah_rusak` (`jenis_bencana=banjir`, satuan: `unit`)
- **Jenis:** `konteks`

| No | pasangan_id | periode | nilai_utama | nilai_pembanding | selisih | selisih_relatif | asal | kategori | penjelasan | catatan |
|:---:|:---:|:---:|---:|---:|---:|---:|---|---|---|---|
| 33 | P3 | 2009 | 0.160590 | - | - | - | `hanya_utama` | `definisi berbeda` | periode dan konsep berbeda: WDI persen penduduk terdampak 1990–2009, BNPB unit rusak | - |

**Catatan Peninjauan P3:** Indikator WDI hanya mencakup rata-rata 1990–2009 dalam satuan persen penduduk terdampak, sedangkan BNPB mencakup 2010–2025 dalam satuan unit rumah rusak. Karena definisi dan rentang periodenya berbeda, baris ini dikategorikan `definisi berbeda` dan 16 periode pembanding BNPB di luar rentang WDI tidak diduplikasi (sesuai aturan `DI_LUAR` pada `reports/rekonsiliasi.md`).
