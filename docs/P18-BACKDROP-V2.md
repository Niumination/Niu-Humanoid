# P18 — Backdrop v2: realokasi anggaran parameter plate

Tanggal: 28 Nov 2026. Alat baru: `work/tools/p18-diagnosa.py`, `work/tools/p18-plate.py`.
Status: **plate selesai & lulus gerbang; verifikasi layar belum dijalankan.**

## 1. Diagnosa — ke mana anggaran P14 terbuang

`backdrop-v1.webp` berukuran 1672 × 941 = 1.573.352 piksel; pagar anggaran 90 % = 1.416.016 parameter.
Model p14: `param = ku·kv·3 + ge²·3 + 2·span`. Setelan live: `ku 480 · kv 941 · ge 96 · span 600`
= 1.383.888 (87,96 %).

Temuan menentukan: **siluet backdrop hanya mencakup 663 baris** (y0 = 275 … y1 = 937, 70,5 % tinggi),
sedangkan koordinat `v` dinormalkan terhadap rentang siluet itu. Dengan `kv = 941`, grid memakai
**941 baris knot untuk 663 baris citra = oversample 1,42×**. Sekitar **400 ribu parameter**
dipakai meniru baris yang sudah ada, sementara arah horizontal kelaparan: `ku = 480` untuk baris
selebar 1.673 px = **downsample 3,49×**.

Profil galat P14 sejalan dengan kerapatan detail horizontal `|dI/dx|` (0,01 di langit → 11,8 di
pita tengah): 70 % bobot galat ada di 4 pita baris y 470–784.

## 2. Dua perbaikan — keduanya tanpa menambah parameter

1. **`--kv auto`** — `kv` disetel persis = jumlah baris siluet (663), sehingga tiap baris knot
   memetakan **1:1** ke satu baris citra (tanpa resampling vertikal). Sisa anggaran dialihkan ke
   `ku`: 480 → **697** (downsample horizontal 3,49× → 2,40×).
2. **`--iter N`** — nilai knot bukan lagi rata-rata sel, melainkan hasil **iterasi residual
   (Richardson)** agar interpolasi bikubik-nya paling dekat ke citra asli; mengompensasi
   pemburaman bawaan rata-rata sel. Konvergen pada **N = 2**.

`kv = 663` ternyata **optimum tajam**, bukan tren: kv 630/650/680/700 semuanya ≈ 4,25,
sedangkan kv 663 = 3,56. Penyebabnya justru penjajaran 1:1 tadi.

## 3. Sapuan konfigurasi (MAE plate vs asli; lantai WebP q92 = **1,18**)

| Konfigurasi | ku | kv | ge | param | % | MAE | interior | eksterior |
|---|---|---|---|---|---|---|---|---|
| A — P14 live | 480 | 941 | 96 | 1.383.888 | 87,96 | 4,74 | 8,05 | 1,58 |
| B — kv auto | 697 | 663 | 96 | 1.415.181 | 89,95 | 3,56 | 5,68 | 1,54 |
| C — kv 600 | 770 | 600 | 96 | 1.414.848 | 89,93 | 4,20 | 6,93 | 1,59 |
| D — kv 500 | 924 | 500 | 96 | 1.414.848 | 89,93 | 4,22 | 6,95 | 1,61 |
| F — kv 400 | 1155 | 400 | 96 | 1.414.848 | 89,93 | 4,58 | 7,67 | 1,64 |
| **B + iter 2** | **697** | **663** | **96** | **1.415.181** | **89,95** | **3,36** | **5,26** | **1,54** |

Sapuan `ge` 48…160 pada iter 2 memberi MAE 3,41…3,35 — datar. Dipilih **ge = 96** agar tidak
mengubah parameter yang tidak perlu dari P14, dan karena eksterior (langit) **sudah setara**
di layar (MAE 0,6).

## 4. Hasil terpilih

```
python3 tools/p18-plate.py asli/backdrop-v1.webp out/kandidat-p18/backdrop-v1.webp \
        --ku 697 --kv auto --ge 96 --span 600 --iter 2
param=1415181 (89.95% dari 1573352 piksel)
```

**Gerbang resmi (ambang P14) — ✅ SEMUA LULUS**

| Metrik | P14 live | **P18** | Ambang |
|---|---|---|---|
| `mae_sil` | 8,05 | **5,26** | ≤ 12,0 |
| `iou` | 0,988 | **0,989** | ≥ 0,95 |
| `r_grad` | 0,909 | **0,966** | ≥ 0,75 |
| `luma` | 0,997 | **1,004** | 0,98–1,02 |
| `param%` | 87,96 | **89,95** | ≤ 90 |

MAE keseluruhan **4,74 → 3,36** (−29 %) · p95 **22,0 → 14,7** (−33 %) · berkas 265.624 → 308.022 B.
`r_grad` 0,909 → **0,966** adalah inti perbaikan: korelasi gradien, yaitu persis struktur
kontur lereng yang gagal ditiru P14.

## 5. Perbaikan per pita baris — tepat di sasaran

| pita-y | P14 | P18 | turun |
|---|---|---|---|
| 0–313 (langit/atas siluet) | 0,37–0,87 | 0,37–0,83 | ~0 % |
| 313–392 | 4,15 | 2,91 | −30 % |
| 392–470 | 6,91 | 4,75 | −31 % |
| 470–548 | 8,58 | 5,65 | −34 % |
| 548–627 | 9,97 | 6,72 | −33 % |
| 627–705 | 8,91 | 6,13 | −31 % |
| 705–784 | 7,14 | 4,76 | −33 % |
| 784–862 | 4,92 | 3,62 | −27 % |
| 862–941 | 3,82 | 3,34 | −13 % |

Pita yang pada peta layar menjadi sumber utama (sayap kiri/kanan pita tengah) turun **30–34 %**,
sementara langit tidak berubah — persis pola yang diinginkan.

## 6. Langkah berikutnya

1. **Verifikasi layar** (belum): build lokal dengan plate P18 → capture klon-lokal vs asli
   dengan `--tanpa-figur` → `ukur-fase.py`. Prediksi kasar: porsi latar 5,36 / 4,05 turun
   ke ≈ 3,8 / 2,9 (skala MAE plate), masih di atas lantai 0,57 / 0,50.
2. Bila terkonfirmasi, paketkan **P17 + P18** sebagai satu paket upstream
   (`src/components/Figure.tsx` bloom K 0,5 + `public/humanoid/backdrop-v1.webp` v2),
   dua berkas terpisah agar bisa dibatalkan sendiri-sendiri. Tanpa commit/push oleh agen.
3. Catatan: teknik `--kv auto` + `--iter` berlaku umum. Plate lain (`apex-idle-v1`,
   `mira-idle-v1`, `mira-hair-v1`) kemungkinan punya oversample serupa — layak diperiksa
   di P19/P20 dengan `p18-diagnosa.py`.
