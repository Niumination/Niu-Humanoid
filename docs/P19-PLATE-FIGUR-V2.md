# P19 — plate figur v2 (apex-idle, mira-idle, mira-hair)

Tanggal: 28 Nov 2026. Alat: `tools/p18-plate.py` (`--kv auto` + `--iter`), gerbang `tools/gerbang-p14.py`.

## Model anggaran parameter — terkonfirmasi

`param = ku·kv·kanal + ge²·kanal + 2·span`, dengan **kanal = 4 bila plate RGBA**, 3 bila RGB.
Ini menjelaskan catatan P14 "MIRA `ku=300` tembus 107 %": 300·1374·4 + 96²·4 + 1200 = 1.686.864
dari 1.573.230 piksel = 107,2 %. Mode berkas asli: `apex-idle` **RGB**, `mira-idle` **RGBA**,
`mira-hair` **RGB**, `backdrop` **RGB**.

## Parameter final

| Plate | P14 | P19 | param% |
|---|---|---|---|
| `apex-idle-v1` | ku 320 · kv 1295 · iter 0 | **ku 365 · kv auto 1263 · iter 2** | 89,73 |
| `mira-idle-v1` | ku 240 · kv 1374 · iter 0 | **ku 261 · kv auto 1318 · iter 2** | 89,88 |
| `mira-hair-v1` | ku 400 · kv 1422 · iter 0 | **ku 432 · kv auto 1343 · iter 2** | 89,84 |

Semua di bawah pagar 90 % yang ditetapkan user.

## Gerbang P14 — semua lulus, membaik di semua plate

| Plate | mae_sil P14 → P19 | iou | r_grad P14 → P19 | luma |
|---|---|---|---|---|
| `apex-idle-v1` | **8,45 → 4,74** (−44 %) | 0,989 → 0,990 | 0,935 → **0,974** | 1,002 |
| `mira-hair-v1` | **8,33 → 5,28** (−37 %) | 0,978 → 0,979 | 0,939 → **0,961** | 1,000 |
| `mira-idle-v1` | **7,99 → 6,95** (−13 %) | 0,998 → 0,997 | 0,764 → **0,785** | 0,995 |

Ambang: `mae_sil` ≤ 12,0 · `iou` ≥ 0,95 · `r_grad` ≥ 0,75 · `luma` 0,98–1,02 · `param` ≤ 90 %.

## Sapuan iterasi (mira-idle, metrik mentah `ukur_plate_lib.skor`)

| Varian | mae_full | mae_sil | iou | r_row | r_grad |
|---|---|---|---|---|---|
| P14 ku240 kv1374 iter0 | 17,735 | 11,018 | 0,741 | **0,721** | 0,764 |
| P19 ku257 kv1318 iter2 | 17,721 | 9,969 | 0,747 | 0,661 | 0,783 |
| **P19 ku261 kv1318 iter2 ← dipakai** | 17,734 | **9,894** | 0,747 | 0,662 | **0,785** |
| P19 ku261 kv1318 iter3 | 18,355 | 9,902 | 0,744 | 0,628 | 0,779 |

`iter 3` memburuk (`mae_full` +0,6, `r_row` −0,034) → **konvergen di iter 2**, sama seperti P18.

**Catatan jujur:** pada `mira-idle` ada satu metrik yang MUNDUR — `r_row` 0,721 → 0,662
(korelasi struktur per baris). `r_row` bukan syarat gerbang, dan `mae_sil`/`r_grad` membaik,
tetapi ini membuat `mira-idle` satu-satunya plate yang **wajib** diverifikasi di layar sebelum
dikirim. `apex-idle` dan `mira-hair` tidak punya metrik yang mundur.

## Mengapa perolehan apex-idle & mira-hair besar padahal oversample kv kecil

Oversample `kv` hanya 1,03–1,06x (vs 1,42x pada backdrop), jadi hampir seluruh perbaikan datang
dari **iterasi residual `--iter 2`** plus kenaikan `ku` (+14 % apex-idle, +8 % mira-hair) yang
dibebaskan oleh `kv` yang lebih rapat. Artinya mekanisme `--iter` ternyata **lebih umum**
manfaatnya daripada koreksi oversample, dan layak dipakai pada semua plate berikutnya (P20).

## Berkas

`work/out/kandidat-p19/{apex-idle-v1,mira-idle-v1,mira-hair-v1}.webp`
(281.796 B / 353.726 B / 150.818 B). Sapuan di `work/out/p19-sweep/`.

## Langkah berikutnya

1. Verifikasi layar APEX: pasang `apex-idle-v1` P19 ke build lokal, capture **`--tanpa-latar`**
   (kanal figur) lokal P14 vs lokal P19 — 1 capture per giliran.
2. Verifikasi layar MIRA untuk `mira-idle` + `mira-hair` (wajib karena regresi `r_row`).
3. Paket terpisah per repo: `UPSTREAM-P19-APEX` (1 aset) dan `UPSTREAM-P19-MIRA` (2 aset).
