# Sistem Pakar Diagnosis Kerusakan PC

Aplikasi sistem pakar berbasis CLI untuk mendiagnosis kerusakan hardware/software PC desktop
dari gejala yang dialami pengguna. Metode: **Forward Chaining** + **Certainty Factor (CF)**.

| | |
|---|---|
| **Nama** | `MUHAMAD RIZKI KARBANI` |
| **NIM** | `241011401879` |
| **Mata Kuliah** | Kecerdasan Buatan |
| **Domain** | Troubleshooting hardware PC |

> Topik ini bukan topik kesehatan/keselamatan. Meski begitu, hasil diagnosis bersifat **bantuan awal**;
> untuk kerusakan serius tetap konsultasikan ke teknisi.

---

## 1. Teknologi & Cara Menjalankan

**Prasyarat:** Python 3.8+ (hanya library standar, **tanpa dependensi tambahan**).

```bash
# 1. Masuk ke folder proyek
cd sistem-pakar-diagnosa-pc

# 2. Mode interaktif (jawab pertanyaan gejala satu per satu)
python -m app.main

# 3. Mode berkas (tanpa tanya-jawab)
python -m app.main --facts contoh_input.json

# 4. Lihat daftar gejala
python -m app.main --list

# 5. Jalankan seluruh skenario uji
python -m tests.run_tests
```

> Semua perintah dijalankan dari **root proyek** (folder yang berisi `app/`, `engine/`, dst.).

### Struktur Direktori

```
sistem-pakar-diagnosa-pc/
├── README.md
├── requirements.txt           # dependensi (tidak ada, hanya Python 3.8+)
├── contoh_input.json          # contoh input untuk mode berkas
├── knowledge_base/
│   └── rules.json             # gejala, diagnosis, aturan IF-THEN + CF pakar
├── engine/
│   ├── knowledge_base.py      # loader + validasi basis pengetahuan
│   ├── inference_engine.py    # forward chaining + perhitungan CF
│   └── explanation.py         # fasilitas penjelasan hasil
├── app/
│   └── main.py                # antarmuka CLI
└── tests/
    ├── test_cases.json        # data skenario uji
    └── run_tests.py           # runner uji (menghasilkan tabel Markdown)
```

Pemisahan tanggung jawab: **data** (`knowledge_base/`) -> **logika** (`engine/`) -> **antarmuka** (`app/`).
Mengubah aturan cukup mengedit `rules.json` tanpa menyentuh kode.

---

## 2. Basis Pengetahuan (Knowledge Base)

**Sumber rujukan:**
- Panduan troubleshooting hardware PC desktop (pengetahuan teknisi komputer, diringkas).
- Mueller, S. *Upgrading and Repairing PCs*, Que Publishing, bab troubleshooting.
- Shortliffe, E.H. & Buchanan, B.G. (1975). *A Model of Inexact Reasoning in Medicine* (dasar Certainty Factor).

> Nilai CF pakar pada tabel aturan adalah estimasi berdasarkan pengetahuan umum untuk keperluan tugas ini.

### 2.1 Daftar Gejala

| Kode | Gejala |
|------|--------|
| G01 | PC tidak menyala sama sekali (tidak ada lampu/kipas) |
| G02 | Lampu dan kipas menyala, tetapi layar tidak menampilkan apa pun |
| G03 | Terdengar bunyi beep berulang saat PC dinyalakan |
| G04 | PC restart atau mati sendiri secara tiba-tiba |
| G05 | Suhu CPU tinggi atau kipas berisik/berputar sangat kencang |
| G06 | Muncul layar biru (Blue Screen / BSOD) |
| G07 | Proses booting sangat lambat |
| G08 | Terdengar bunyi klik/gesekan dari harddisk |
| G09 | Muncul pesan "No bootable device" / sistem operasi tidak ditemukan |
| G10 | Aplikasi sering not responding / hang |
| G11 | Layar berkedip, bergaris, atau muncul artefak gambar |
| G12 | Masalah muncul saat menjalankan aplikasi berat / game |

### 2.2 Daftar Diagnosis

| Kode | Diagnosis | Saran |
|------|-----------|-------|
| K01 | Kerusakan Power Supply (PSU) | Periksa kabel daya, uji PSU pengganti |
| K02 | Kerusakan / kontak buruk RAM | Pasang ulang RAM, bersihkan kontak, ganti bila perlu |
| K03 | Overheating | Bersihkan debu, ganti thermal paste, cek kipas |
| K04 | Kerusakan Harddisk / Storage | Backup data, cek SMART, ganti disk |
| K05 | Kerusakan VGA / Kartu Grafis | Pasang ulang VGA, update driver, uji VGA lain |
| K06 | Kegagalan / korupsi Sistem Operasi | Repair startup, scan malware, instal ulang OS |

### 2.3 Aturan IF-THEN

| Aturan | IF (semua terpenuhi / AND) | THEN | CF Pakar |
|--------|----------------------------|------|---------:|
| R01 | G01 | K01 | 0.90 |
| R02 | G04 | K01 | 0.50 |
| R03 | G03 | K02 | 0.80 |
| R04 | G02 AND G03 | K02 | 0.90 |
| R05 | G06 AND G10 | K02 | 0.60 |
| R06 | G05 AND G04 | K03 | 0.85 |
| R07 | G05 AND G12 | K03 | 0.70 |
| R08 | G08 | K04 | 0.90 |
| R09 | G09 | K04 | 0.60 |
| R10 | G07 AND G10 | K04 | 0.50 |
| R11 | G11 | K05 | 0.80 |
| R12 | G11 AND G12 | K05 | 0.90 |
| R13 | G02 | K05 | 0.40 |
| R14 | G06 AND G07 | K06 | 0.70 |
| R15 | G09 | K06 | 0.40 |
| R16 | G10 AND G07 | K06 | 0.60 |

### 2.4 Skala Keyakinan Pengguna

| Pilihan | Label | CF User |
|:------:|-------|--------:|
| 0 | Tidak | 0.0 |
| 1 | Tidak yakin | 0.2 |
| 2 | Ragu-ragu | 0.4 |
| 3 | Cukup yakin | 0.6 |
| 4 | Yakin | 0.8 |
| 5 | Sangat yakin | 1.0 |

### 2.5 Validasi Konsistensi Basis Pengetahuan

Saat program dimuat, `engine/knowledge_base.py` otomatis mengecek: ID aturan unik, semua gejala &
diagnosis yang dirujuk ada, nilai CF di rentang `0 < CF <= 1`, bagian IF tidak kosong, dan tidak ada
aturan duplikat. Jika ada pelanggaran, program berhenti dengan pesan error yang jelas (tidak crash).

---

## 3. Metode Inferensi & Contoh Perhitungan

### 3.1 Alur Forward Chaining

1. **Working memory** diisi gejala yang dipilih pengguna beserta CF user (gejala dengan CF 0 diabaikan).
2. Mesin memeriksa setiap aturan. Aturan **aktif (fired)** jika **semua** gejala premisnya ada di working memory.
3. Pengulangan berhenti ketika tidak ada lagi aturan baru yang aktif.
4. Hasil diurutkan dari CF tertinggi.

### 3.2 Rumus Certainty Factor

| Langkah | Rumus |
|---------|-------|
| CF premis (operator AND) | `CF_premis = MIN(CF user semua gejala premis)` |
| CF hasil aturan | `CF_aturan = CF_premis x CF_pakar` |
| Gabung aturan dengan kesimpulan sama | `CF_gabung = CF_lama + CF_baru x (1 - CF_lama)` |

### 3.3 Contoh Penelusuran (Skenario T05)

Input: **G11 = 0.8** (Yakin), **G12 = 0.6** (Cukup yakin).

1. **R11** (IF G11 THEN K05, CF pakar 0.80): CF premis = 0.8 -> CF = 0.8 x 0.80 = **0.64**
2. **R12** (IF G11 AND G12 THEN K05, CF pakar 0.90): CF premis = min(0.8; 0.6) = 0.6 -> CF = 0.6 x 0.90 = **0.54**
3. Kedua aturan menyimpulkan **K05**, maka digabung:
   `CF = 0.64 + 0.54 x (1 - 0.64) = 0.64 + 0.1944 = 0.8344`
4. Kesimpulan: **Kerusakan VGA / Kartu Grafis dengan CF 0.8344 (83,44%)** -> kategori *Sangat tinggi*.

Aturan lain (misalnya R13) tidak aktif karena G02 tidak dipilih.

---

## 4. Fitur Penjelasan (Explanation Facility)

Modul `engine/explanation.py` menampilkan:

1. **Ranking diagnosis** beserta nilai CF, persentase, dan kategori kepastian (Rendah / Sedang / Tinggi / Sangat tinggi).
2. **Fakta terpenuhi:** gejala yang dipakai beserta CF dari pengguna.
3. **Aturan aktif (fired rules):** ID aturan, bentuk IF-THEN, CF premis, dan CF hasil.
4. **Jejak penggabungan CF** langkah demi langkah.
5. **Saran penanganan** untuk diagnosis utama.

Contoh keluaran nyata (`python -m app.main --facts input.json` dengan `{"G11": 0.8, "G12": 0.6}`):

```text
=== HASIL DIAGNOSIS (urut tingkat kepastian) ===
1. Kerusakan VGA / Kartu Grafis (K05) - CF 0.8344 = 83.44% [Sangat tinggi]

=== PENJELASAN DIAGNOSIS UTAMA: Kerusakan VGA / Kartu Grafis ===
Fakta yang terpenuhi:
  - G11: Layar berkedip, bergaris, atau muncul artefak gambar (CF user 0.8)
  - G12: Masalah muncul saat menjalankan aplikasi berat / game (CF user 0.6)
Aturan yang aktif (fired rules):
  - R11: IF G11 THEN K05
      CF premis = min -> 0.8; CF = 0.8 x 0.8 = 0.64
  - R12: IF G11 AND G12 THEN K05
      CF premis = min -> 0.6; CF = 0.6 x 0.9 = 0.54
Penggabungan CF:
  - 0.64 + 0.54 x (1 - 0.64) = 0.8344

Saran penanganan: Pasang ulang kartu grafis, update driver, cek suhu GPU, uji dengan VGA lain.
```

### Penanganan Input & Error

| Kasus | Perilaku |
|-------|----------|
| Input kosong (Enter) saat interaktif | Dianggap 0 (Tidak) |
| Pilihan tidak valid (mis. `x`, `9`) | Pertanyaan diulang dengan pesan peringatan |
| Tidak ada aturan yang cocok | Menampilkan pesan "tidak ada aturan yang cocok" |
| Kode gejala tidak dikenal / CF di luar 0..1 (mode berkas) | Pesan error, tanpa crash |
| File JSON rusak / tidak ditemukan | Pesan error yang jelas |
| `Ctrl+C` / `Ctrl+D` | Keluar dengan rapi |

---

## 5. Skenario Pengujian

Dihasilkan langsung dari `python -m tests.run_tests` (data di `tests/test_cases.json`).

| ID | Skenario | Input (gejala: CF) | Diharapkan | Keluaran Aplikasi | Status |
|----|----------|--------------------|------------|-------------------|--------|
| T01 | PC mati total | G01: 1.0 | K01 | K01 (CF 0.9000) | Sesuai |
| T02 | Layar kosong + beep | G02: 1.0, G03: 1.0 | K02 | K02 (CF 0.9800) | Sesuai |
| T03 | Panas + restart sendiri | G05: 0.8, G04: 0.8 | K03 | K03 (CF 0.6800) | Sesuai |
| T04 | Harddisk berbunyi klik | G08: 1.0 | K04 | K04 (CF 0.9000) | Sesuai |
| T05 | Layar bergaris saat main game | G11: 0.8, G12: 0.6 | K05 | K05 (CF 0.8344) | Sesuai |
| T06 | BSOD + booting lambat | G06: 1.0, G07: 0.8 | K06 | K06 (CF 0.5600) | Sesuai |
| T07 | Tanpa gejala (kasus tanpa aturan cocok) | (kosong) | Tidak ada diagnosis | Tidak ada diagnosis | Sesuai |
| T08 | Harddisk klik + OS tidak ditemukan | G09: 1.0, G08: 1.0 | K04 | K04 (CF 0.9600) | Sesuai |
| T09 | Gejala ragu-ragu (restart sendiri) | G04: 0.6 | K01 | K01 (CF 0.3000) | Sesuai |
| T10 | Hang + booting lambat (ambigu) | G10: 1.0, G07: 1.0 | K06 | K06 (CF 0.6000) | Sesuai |

**Hasil: 10/10 kasus uji sesuai.**

Catatan: T10 sengaja ambigu (G07 AND G10 memicu K04 dan K06). K06 menang karena CF pakar R16 (0.60)
lebih tinggi daripada R10 (0.50); diagnosis lain tetap tampil di ranking.

---

## 6. Pengembangan Lanjutan (Opsional)

- Tambah aturan/gejala baru cukup dengan mengedit `knowledge_base/rules.json`.
- Antarmuka web/API dapat dibuat di folder `app/` memakai `InferenceEngine` yang sama.
