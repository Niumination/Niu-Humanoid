# P24 — plate latar v3: alokasi knot adaptif (aset saja)

Tanggal 2 Des 2026 · lingkup IDLE APEX · basis **P23 tayang** (`index-CZmeACB8.js`).

## 1 Kenapa latar lagi

Sesudah P23, dekomposisi kanal menunjukkan sisa galat pindah seluruhnya ke latar:

| kanal | P23 live | catatan |
|---|---|---|
| LATAR (`--tanpa-figur`) | 3,595 · sayap **6,799** | tidak tersentuh P23 |
| regresi sayap | klon = 0,9419 x asli **+2,498** | kontras kurang ~6 % |
| bias sayap | dR **+1,81** / dG +0,32 / dB +0,18 | merah berlebih |

Bandingkan **plate melawan plate** (skala ke panggung 1440x900): regresi sayap
klon = 0,9299 x asli + 1,950 — hampir sama persis dengan angka layar.
**Galat layar = galat plate**, bukan shader, bukan blend, bukan medan titik.

Rincian per pita luma di sayap (plate P18 yang tayang vs plate asli):

```
luma   0- 60  (86,3 % sayap)  dR +1,07  dG  +1,07  dB  +0,97   |d|  4,36
luma  60-120  ( 9,1 %)        dR +0,02  dG  -5,45  dB  -6,81   |d| 13,44
luma 120-180  ( 3,5 %)        dR -3,07  dG -14,39  dB -13,22   |d| 17,71
luma 180-255  ( 1,1 %)        dR -9,02  dG -14,03  dB -10,99   |d| 14,87
```

## 2 Jalan buntu yang sudah diuji (jangan diulang)

- **Kurva nada per-kanal** (`tools/p22-plate.py`, ide "P22-2"): memburukkan plate pada
  SEMUA jumlah simpul — K=12 3,845 · K=16 3,709 · K=24 3,529 · K=32 3,500 · K=48 3,401 ·
  K=64 3,420, melawan basis **3,358** (diukur in-memory, tanpa penalti encode ulang).
  Sebabnya bias bukan fungsi global nilai piksel: pita gelap +1,07 sementara pita terang −14.
- **Encode ulang WebP**: menyalin-ulang plate q92 menambah +0,24 MAE. Setiap kandidat harus
  dihasilkan dalam **satu** kali encode.
- **Iterasi Richardson lebih banyak** (iter 2→24): datar, 3,358 → 3,361. Sudah konvergen.
- **Tukar ku↔kv pada anggaran tetap**: ku 836/kv 553 → 3,685 · ku 1000/kv 462 → 3,954 ·
  ku 1200/kv 385 → 4,438 · ku 560/kv 825 → 3,955. Semua lebih buruk.

## 3 Akar: kepadatan knot mengikuti lebar band, bukan piksel

Model span p14/p18 memakai koordinat ternormalisasi `u=(x−cx(y))/half(y)` dengan kisi tetap
`ku x kv`. Karena `kv` = jumlah baris band, **v memetakan 1:1 ke baris citra** — jadi kisi itu
sebenarnya 663 kisi 1-D terpisah, dan kepadatan horizontalnya = `ku / lebar(y)`:

```
lebar band backdrop   3 px .. 1673 px
knot/piksel           205,1 (baris tersempit)  ..  0,42 (baris terlebar)
MAE baris (kuartil)   1,66 | 4,37 | 5,46 | 5,16     <- persis mengikuti kepadatan
```

Baris sempit memboroskan knot; baris lebar (pita pegunungan, yaitu sayap) kelaparan.

Bukti "headroom": menaikkan ku saja (melanggar anggaran) langsung menyembuhkan —
ku 836 (107,5 %) mae_sil 4,36 · ku 1000 (128 %) 3,43 · ku 1200 (153 %) 2,79.

## 4 Perbaikan: `tools/p24-plate.py` — knot per baris, anggaran tetap

`n(y) = anggaran × bobot(y)`, `bobot(y) ∝ lebar(y) × energi_gradien(y)^E`, lalu interpolasi
kubik 1-D per baris (tidak ada interpolasi vertikal yang hilang karena v memang 1:1).
Wilayah luar band tetap kisi `ge=96`. Jumlah parameter dihitung `Σn(y)×3 + ge²×3 + 2×span`.

Sapuan (semua ≤ 90 % pagar anggaran):

| alfa | energi | param | mae_full | mae_sil |
|---|---|---|---|---|
| — (P18 tayang) | — | 89,95 % | 3,358 | 5,261 |
| 0,50 | 0,5 | 88,32 % | 3,068 | 4,659 |
| 0,75 | 0,5 | 89,49 % | 2,934 | 4,381 |
| 1,00 | 0,0 | 89,88 % | 2,992 | 4,507 |
| **1,00** | **0,5** | **89,88 %** | **2,850** | **4,192** |
| 1,00 | 0,8 | 89,88 % | 2,836 | 4,148 |
| 1,00 | 1,0 | 89,89 % | 2,857 | 4,176 |

Dipilih **alfa=1,0 · energi=0,5 · iter=2 · ge=96** (energi 0,8 sedikit lebih rendah MAE-nya tetapi
`r_grad` turun 0,9765 → 0,9743 dan IoU 0,9888 → 0,9888/0,9884; 0,5 paling seimbang).

Hasil aset: `mae_full 3,358 → 2,850 (−15,1 %)` · `mae_sil 5,261 → 4,192 (−20,3 %)` ·
`r_grad 0,9660 → 0,9765` · IoU 0,9888 · knot/baris min/median/maks 8/826/1084 ·
**param 1.414.197 = 89,88 %** (pagar 90 %). Regenerasi **deterministik** (sha sama tiap jalan).

## 5 Bukti layar (build lokal, kode identik P23, hanya plate berbeda)

Basis lokal = produksi: bundel `index-CZmeACB8.js`, kanal latar lokal 3,604 vs live 3,595 (Δ 0,01).

| ukuran | P23 basis | **P24** | Δ |
|---|---|---|---|
| kanal LATAR — MAE | 3,604 | **3,220** | −0,38 |
| kanal LATAR — sayap | 6,803 | **5,617** | −1,19 |
| kanal LATAR — tengah | 2,569 | **2,316** | −0,25 |
| regresi sayap a / b | 0,9422 / +2,502 | 0,9496 / **+2,033** | |
| bias sayap dR/dG/dB | +1,82/+0,34/+0,19 | **+1,66/+0,05/−0,11** | |
| gerbang fase **sayap** (adegan penuh) | 7,507 | **6,393** | −1,11 |
| gerbang fase **luar kolom figur** | 5,175 | **4,631** | −0,54 |
| adegan penuh — sayap median | 6,426 | **5,173** | −1,25 |

### Catatan metrologi penting
Gerbang adegan penuh "tengah" **tidak bisa dipakai** untuk menilai perubahan latar: wilayah itu
didominasi percikan partikel figur. Antara dua median klon yang kodenya identik, 15,0 % piksel
tengah berbeda >12 level (p50 = 0, maks 228); pada piksel "tenang" keduanya setara
(2,997 vs 3,044). Konfigurasi yang sama persis pun terukur 7,016 / 7,345 / 7,639 pada tiga
pengukuran berbeda. Karena itu P24 dinilai dengan **kanal latar** dan **gerbang per-wilayah**.

## 6 Risiko

Aset murni, nol baris kode, nol knob. Ukuran berkas 308.022 → 321.796 B (+4,5 %; asli 312.166 B).
Statistik mask medan titik (`r>b×1,25 && r>100`) nyaris tak berubah: 29.373 → 29.294 piksel lolos
(asli 31.131), rata luma 113,91 → 114,26 (asli 114,57) — jumlah dan warna titik tetap stabil.
Pembalikan = pasang ulang berkas lama (`terapkan.sh --batal`).
