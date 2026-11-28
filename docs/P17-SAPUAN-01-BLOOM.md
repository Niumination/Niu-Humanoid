# P17 — sapuan 1: intensitas bloom figur APEX

Tanggal: 2026-11-26 · Protokol **v2** (24 frame × 1000 ms, metrik `ukur-fase.py`).
Acuan: `apex-asli-L1` & `apex-asli-L2` (30 frame × 800 ms, situs asli, bundel `index-BD7VNgkM.js`).
Lantai derau hari ini: **2,80 / 4,51**.

## Cara sapuan

`tools/tangkap.js` kini punya opsi `--hook NAMA=nilai` (disuntik lewat `addInitScript`
sebelum halaman dimuat). Jadi satu variabel bisa diuji **tanpa build ulang**.
Variabel sapuan ini: `__HUM_BLOOM_K` — faktor pengali intensitas bloom di
`src/components/Figure.tsx` → `bloom.composite({ intensity: (0.25 + 1.3·surge) · bk, … })`.

## Hasil (penuh-fase / tengah-fase)

| bloom K | vs L1 | vs L2 | rata-rata | Δ vs baseline |
|---|---|---|---|---|
| **1,00** (baseline P16, terpasang live) | 8,037 / 9,655 | 7,997 / 9,385 | **8,02 / 9,52** | — |
| 0,75 | 7,725 / 8,837 | 7,813 / 8,826 | **7,77 / 8,83** | −0,25 / **−0,69** |
| 0,60 | 7,641 / 8,618 | 7,813 / 8,912 | **7,73 / 8,77** | −0,29 / **−0,76** |
| **0,50** | 7,584 / 8,462 | 7,822 / 8,943 | **7,70 / 8,70** | −0,32 / **−0,82** |
| 0,35 | 7,608 / 8,541 | 7,700 / 8,612 | **7,65 / 8,58** | −0,37 / **−0,94** |

Semua kandidat menurunkan **penuh dan tengah sekaligus** — syarat simpan terpenuhi.
Kurvanya datar antara 0,35 dan 0,60 (selisih ≤ 0,12, di bawah resolusi protokol ±0,3),
jadi optimum berada di **sekitar 0,5 ± 0,15** dan belum perlu dipersempit lagi.

## Tafsir

Bloom klon terlalu kuat. Kelebihan cahaya aditif inilah yang membuat lantai tengah-bawah
lebih terang daripada situs asli (diagnosa P16: +3,7…+6,3 pada y > 720, puncak +9,3).
Menurunkan intensitas ke ~0,5 memangkas hampir separuh kelebihan itu.

## Posisi setelah sapuan 1

| | penuh-fase | tengah-fase |
|---|---:|---:|
| lantai derau | 2,80 | 4,51 |
| klon live sekarang | 8,18 | 9,93 |
| kandidat terbaik (bk 0,35–0,5, lokal) | **7,65–7,70** | **8,58–8,70** |
| gerbang "lulus" (lantai + 2,0 / + 2,5) | ≤ 4,80 | ≤ 7,01 |

Masih **+2,9 / +4,1** di atas lantai → perbaikan nyata tetapi belum cukup untuk lulus;
sisa selisih diperkirakan dari kontur lereng latar (P18) dan ambang bloom/threshold.

## Berikutnya pada sapuan 2

1. `threshold` bloom (sekarang `0,62 − 0,34·surge`) — variabel kedua, belum punya hook;
   perlu hook baru atau build terpisah.
2. `__HUM_RIM` (0,9) dan `__HUM_DOT` (0,32) — ketajaman tepi/butiran.
3. Setelah dua variabel itu: kunci kombinasi terbaik, baru dibuatkan patch P17 untuk upstream.

**Belum ada perubahan kode.** Sapuan ini murni hook runtime; tidak ada commit/push/deploy.
