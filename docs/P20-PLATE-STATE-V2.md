# P20 — regenerasi 6 plate state APEX non-idle (generasi v2)

Tanggal: 1 Des 2026 · lingkup: `Niumination/Niu-Humanoid` (klon APEX) · jenis: **aset saja**
Acuan absolut: `apex-humanoid.vercel.app`. Tidak ada tindakan produksi oleh agen.

## 1. Kenapa tahap ini ada

P14 meregenerasi 12 plate dengan generator generasi ke-2 (`p14-plate.py`). P18 menemukan
bahwa anggaran parameter generator itu salah alokasi (`kv` oversample 1,42x pada backdrop)
dan memperkenalkan `p18-plate.py` dengan dua perbaikan **tanpa menambah parameter**:
`--kv auto` (satu baris knot = satu baris citra) dan `--iter 2` (penghalusan residual
Richardson). Perbaikan itu sudah diterapkan ke `backdrop` (P18) dan ke
`apex-idle`/`mira-idle`/`mira-hair` (P19). Enam plate state APEX belum ikut.

Keadaan tayang sebelum P20 (diambil langsung dari `niu-humanoid.vercel.app`, bukan asumsi):

| plate | mae_sil | r_grad | iou | luma |
|---|---|---|---|---|
| `apex-listening-v1` | 7,41 | 0,880 | 0,994 | 0,996 |
| `apex-speaking-v1` | 7,57 | 0,934 | 0,988 | 1,001 |
| `apex-speaking-strong-v1` | 8,40 | 0,932 | 0,986 | 0,999 |
| `apex-thinking-v1` | 7,61 | 0,936 | 0,983 | 1,002 |
| `apex-assembly-25-v1` | 7,60 | 0,926 | 0,986 | 1,002 |
| `apex-assembly-60-v1` | 8,43 | 0,932 | 0,988 | 1,002 |

## 2. Temuan baru: `kv auto` BUKAN optimum universal

P18 menyimpulkan `kv = jumlah baris siluet` (penjajaran 1:1) mengalahkan oversample.
Sapuan P20 (kv ∈ {auto, 1000, 800, 650, 500}, anggaran dikunci ~89,7 % di tiap titik
dengan menaikkan `ku` sebagai kompensasi) menunjukkan gambaran yang lebih halus:

| plate | kv auto | kv 1000 | kv 800 | kv 650 | kv 500 |
|---|---|---|---|---|---|
| `listening` | 5,92 | 5,34 | **5,30** | 6,11 | 7,24 |
| `speaking` | **4,25** | 5,94 | 7,33 | 8,74 | 9,59 |
| `speaking-strong` | **4,82** | 6,40 | 7,89 | 9,64 | 10,97 |
| `thinking` | **4,33** | 5,76 | 7,05 | 8,39 | 9,31 |
| `assembly-25` | **4,49** | 6,01 | 7,21 | 8,40 | 9,46 |
| `assembly-60` | **5,00** | 6,20 | 7,52 | 9,36 | 10,82 |

Lima dari enam plate memang optimum di `kv auto`. **`listening` adalah pengecualian** —
plate itu punya struktur horizontal lebih dominan (lengan terangkat), jadi anggaran lebih
baik digeser ke arah `u`. Penghalusan sapuan (kv 950/900/850/750/700) menempatkan
optimum di **kv = 900, ku = 512** → mae_sil **5,21**, r_grad 0,963.
Menaikkan `--iter` dari 2 ke 3/4 pada plate ini **nihil** (5,93 → 5,93): yang kurang
adalah alokasi sumbu, bukan jumlah iterasi.

## 3. Konfigurasi final dan hasil gerbang

| plate | ku | kv | param % | mae_sil | r_grad | iou | luma |
|---|---|---|---|---|---|---|---|
| `apex-listening-v1` | 512 | 900 | 89,8 | 7,41 → **5,21** (−30 %) | 0,880 → **0,963** | 0,995 | 1,007 |
| `apex-speaking-v1` | 366 | auto 1259 | 89,8 | 7,57 → **4,25** (−44 %) | 0,934 → **0,972** | 0,991 | 1,002 |
| `apex-speaking-strong-v1` | 364 | auto 1264 | 89,6 | 8,40 → **4,82** (−43 %) | 0,932 → **0,973** | 0,985 | 1,001 |
| `apex-thinking-v1` | 372 | auto 1240 | 89,8 | 7,61 → **4,33** (−43 %) | 0,936 → **0,974** | 0,987 | 1,005 |
| `apex-assembly-25-v1` | 369 | auto 1248 | 89,7 | 7,60 → **4,49** (−41 %) | 0,926 → **0,966** | 0,989 | 1,005 |
| `apex-assembly-60-v1` | 379 | auto 1214 | 89,6 | 8,43 → **5,00** (−41 %) | 0,932 → **0,976** | 0,990 | 1,006 |
| **rata-rata** | | | | 7,84 → **4,68** (−40 %) | 0,923 → **0,971** | | |

Gerbang `tools/gerbang-p14.py` (mae_sil ≤ 12 · iou ≥ 0,95 · r_grad ≥ 0,75 ·
luma 0,98–1,02 · param ≤ 90 %): **6/6 ✅ lulus**.

## 4. Pagar lisensi

Anggaran parameter tertinggi 89,78 % dari jumlah piksel (pagar 90 %). sha256 keenam
kandidat berbeda dari sha256 aset asli — tidak ada penyalinan berkas. Keputusan pemilik
("regenerasi plate sendiri, anggaran terbesar di bawah pagar") dipatuhi.

## 5. Yang BELUM diverifikasi di layar

Plate state hanya tampil pada state non-idle. Verifikasi layar menuntut pemicu state
lewat URL; `HumanoidMode.tsx` memaparkan `auto`, `figonly`, `t`, tetapi **tidak ada knob
pemilih state** di build saat ini. Jadi P20 diverifikasi pada tingkat aset (gerbang plate),
sama seperti jalur P14 untuk plate non-idle. Risiko rendah: perubahan bersifat per-berkas,
lulus gerbang yang sama yang dipakai P18/P19, dan `terapkan.sh --batal` mengembalikan
keadaan lama dari cadangan `.bak-p20`.

Bila pemilik ingin bukti layar, langkah berikutnya adalah menambah knob diagnosa
`?st=listening` (perubahan kode kecil, paket terpisah) — **tidak** disertakan di sini agar
P20 tetap aset murni.

## 6. Berkas

- Kandidat: `work/out/kandidat-p20/*.webp` (6)
- Paket: `paket/UPSTREAM-P20-APEX/` (`aset/`, `MANIFEST.md`, `terapkan.sh`, `SHA256.txt`)
- Sapuan mentah: `work/out/p20-sweep.json`, konfigurasi `work/out/p20-cfg.json`
- Uji pasang: dicoba pada repo tiruan — pasang 6/6, jalan kedua idempoten (dilewati 6/6),
  `--batal` memulihkan sha asal (`apex-thinking` kembali ke `53417ec6bcec`).
