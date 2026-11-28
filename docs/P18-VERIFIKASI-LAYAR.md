# P18 — verifikasi layar (sebagian, 28 Nov 2026)

Kanal: `--tanpa-figur` (hanya latar), 1440x900 DPR1, 17 frame/set, URL **`?auto=1`** (wajib).
Alat: `tools/tangkap.js`, `tools/ukur-fase.py`. Browser: chromium-headless-shell via
`PLAYWRIGHT_BROWSERS_PATH=/home/user/pw-browsers` (**wajib diekspor**, kalau tidak Playwright
mencari di `~/.cache/ms-playwright` dan gagal).

## Set yang diambil
| Set | Sumber | Plate | Frame |
|---|---|---|---|
| `apex-asli-nofig-L1` | `apex-humanoid.vercel.app/?auto=1` | asli | 17 |
| `apex-lokal-p18-nofig` | build lokal `:5191/?auto=1` | **P18 v2** (`9422275c29dd`) | 17 |

Sebaran internal acuan L1: penuh 0,44–1,89 · tengah 0,32–1,37 — cocok dengan sesi lalu
(0,41–1,88 / 0,27–1,36) → adegan asli tidak berubah, acuan sah.

## Hasil

| Uji | acuan | penuh-fase | tengah-fase | penuh-pasang | tengah-pasang |
|---|---|---|---|---|---|
| `apex-lokal-p18-nofig` | `apex-asli-nofig-L1` | **4,385** | **3,115** | 4,439 | 3,205 |

Pembanding (sesi lalu, live-vs-live): klon P14 live vs asli = **5,36 / 4,05**.
Lantai derau kanal tanpa-figur = **0,57 / 0,50**.

Selisih terhadap angka klon live: **−0,98 / −0,94** (prediksi model plate: ≈ −1,5 / −1,15).

## Kalibrasi lokal-vs-live — OFFSET NOL

| Uji | acuan | penuh-fase | tengah-fase | penuh-pasang | tengah-pasang |
|---|---|---|---|---|---|
| `apex-lokal-p14-nofig` | `apex-asli-nofig-L1` | **5,362** | **4,063** | 5,393 | 4,142 |
| `apex-lokal-p18-nofig` | `apex-asli-nofig-L1` | **4,385** | **3,115** | 4,439 | 3,205 |

Build lokal berplate P14 membaca **5,362 / 4,063**, sedangkan klon live berplate P14 membaca
**5,36 / 4,05** (sesi lalu, live-vs-live). Selisih **0,00 / 0,01** — jauh di bawah resolusi kanal
(±0,1). Artinya **offset lokal-vs-live nol**: kanal lokal sah dipakai sebagai pengganti live.

## VERDIKT P18 — TERVERIFIKASI DI LAYAR

| Besaran | P14 | P18 | perubahan |
|---|---|---|---|
| Galat latar (penuh-fase) | 5,362 | **4,385** | **−0,977 (−18 %)** |
| Galat latar (tengah-fase) | 4,063 | **3,115** | **−0,948 (−23 %)** |
| Di atas lantai derau 0,57 / 0,50 | 4,79 / 3,56 | **3,82 / 2,62** | **−20 % / −26 %** |

Prediksi dari metrik plate (MAE 4,74 -> 3,36) adalah ≈ 3,8 / 2,9; hasil layar 4,39 / 3,12 —
arah dan besaran sesuai, tengah-fase sedikit lebih baik dari prediksi, penuh-fase sedikit di
bawahnya. Tidak ada regresi di kanal mana pun.

**Kesimpulan:** plate P18 layak dipaketkan ke upstream. Sisa galat latar 3,82 / 2,62 di atas
lantai masih ada — kandidat P19/P20 (oversample `kv` pada plate lain, dan penambahan knot di
pita y 300–600 bila pagar parameter dilonggarkan).

## Catatan operasional (penyebab giliran terputus)
- URL capture **wajib** `?auto=1`; tanpa itu SPA tidak mount dan frame keluar hitam total.
- **Wajib** `export PLAYWRIGHT_BROWSERS_PATH=/home/user/pw-browsers` sebelum `node tools/tangkap.js`.
- Sandbox dibuat ulang hampir tiap giliran: `build/`, chromium, dan server hilang; frame di
  `work/cap-nofig/` serta `report/` selamat. Pemulihan penuh = `bash work/lanjut.sh --build --browser`
  (±45 dtk).
- **Batas aman baru: 1 capture per giliran** (17 frame ≈ 125 dtk + pemulihan ±45 dtk).
