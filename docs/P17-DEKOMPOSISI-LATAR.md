# P17 — Dekomposisi latar vs figur (protokol v2, tanpa-figur)

Tanggal: 28 Nov 2026. Alat: `tangkap.js --tanpa-figur` (opsi baru), `ukur-fase.py`.

## Metode
`--tanpa-figur` menyembunyikan **kanvas panggung figur** (kanvas persegi, 900x900) lewat
`style.visibility='hidden'` setelah halaman dimuat, sementara `<img backdrop-v1.webp>` dan
kanvas 1440x900 tetap tampil. Verifikasi: `canvas: ["1440x900","900x900(hidden)","900x900(hidden)"]`,
31,7 % piksel berubah terhadap frame penuh (figur + sebaran bloom-nya hilang).

Capture: 1440x900 DPR1, 17 frame per set. **Catatan waktu (penting):** biaya screenshot nyata
±6 dtk/frame di sandbox ini, jadi jarak antar-frame efektif ±7 dtk — jauh di atas `--gap 800 ms`.
Jendela efektif 17 frame ≈ **119 dtk**, jauh melebihi syarat protokol v2 (≥ 24 dtk).

## Hasil 1 — lantai derau adegan tanpa figur (asli vs asli)

| Pasangan | penuh-fase | tengah-fase | penuh-pasang | tengah-pasang |
|---|---|---|---|---|
| `apex-asli-nofig-L1` vs `apex-asli-nofig-L2` | **0,574** | **0,497** | 1,692 | 1,306 |

Sebaran internal acuan L1: penuh 0,41–1,88 · tengah 0,27–1,36.

**Tafsir.** Tanpa figur, adegan nyaris diam dan sangat terulang: lantai derau turun dari
**2,80 / 4,51** (adegan penuh) menjadi **0,57 / 0,50**. Artinya hampir seluruh derau pengukuran
pada protokol v2 berasal dari **animasi figur**, bukan dari latar. Konsekuensinya, kanal
"tanpa-figur" punya resolusi jauh lebih tajam (≈ ±0,1), sehingga selisih latar antara klon dan
asli — bila ada — akan terbaca jelas dan tidak tenggelam dalam derau.

## Hasil 2 — klon vs asli, tanpa figur

| Uji | acuan | penuh-fase | tengah-fase | penuh-pasang | tengah-pasang |
|---|---|---|---|---|---|
| `apex-klon-nofig` | `apex-asli-nofig-L1` | 5,429 | 4,128 | 5,457 | 4,200 |
| `apex-klon-nofig` | `apex-asli-nofig-L2` | 5,283 | 3,981 | 5,313 | 4,055 |
| **rata-rata** | | **5,36** | **4,05** | 5,39 | 4,13 |

Angka "fase" dan "pasang" nyaris sama (5,43 vs 5,46) — konfirmasi bahwa adegan tanpa figur
praktis diam, jadi pergeseran fase tidak berperan. Dua acuan berbeda hanya 0,15 — stabil.

## Hasil 3 — dekomposisi

| Kanal | klon vs asli | lantai derau | selisih di atas lantai |
|---|---|---|---|
| Adegan penuh (figur + latar) | 8,18 / 9,93 | 2,80 / 4,51 | **5,38 / 5,42** |
| Latar saja (tanpa figur) | 5,36 / 4,05 | 0,57 / 0,50 | **4,79 / 3,55** |
| Sisa yang dapat dikaitkan ke figur | — | — | **≈ 0,6 / ≈ 1,9** |

**Kesimpulan strategis — prioritas harus dibalik.** Pada bingkai penuh, **latar** menyumbang
hampir seluruh deviasi yang dapat dikoreksi (4,79 dari 5,38). Porsi figur hanya menyisakan
≈ 0,6 pada bingkai penuh dan ≈ 1,9 di kotak tengah. Bandingkan dengan perolehan terbaik
sapuan bloom P17: **−0,32 / −0,82**. Artinya menyetel bloom tidak akan membawa paritas melewati
gerbang; yang menentukan adalah **plate `backdrop-v1.webp` (P18)**.

## Hasil 4 — peta spasial selisih latar (median 17 frame)

MAE latar keseluruhan **4,72** · p95 21,7 · maks 188 · piksel selisih > 12: **10,1 %**
(kotak y 198..899; sepertiga atas bersih).

Peta MAE 3x3 (baris atas → bawah):

```
  0.60    0.57    0.63     <- langit: identik, di bawah lantai derau
  9.47    2.87    9.34     <- sayap kiri & kanan pita tengah: SUMBER UTAMA
  6.87    5.88    6.21     <- dasar lereng: sedang
```

Luma rata-rata asli **17,30** vs klon **17,36** (selisih 0,06) → **tidak ada galat kecerahan global**;
deviasi murni **struktural/posisional pada kontur lereng**, terkonsentrasi di sayap kiri-kanan
pita tengah (y ≈ 300–600) dan menyebar lebih lemah ke dasar (y ≈ 600–900).
Baris terburuk: y = 531–534, 595–597, 704 (MAE 12,1–13,1).

Berkas bukti: `cap-nofig/median-apex-asli-nofig.png`, `median-apex-klon-nofig.png`,
`median-selisih-nofig-x6.png` (selisih dikali 6 agar terlihat).

## Rekomendasi langkah berikutnya

1. **P18 didahulukan** — regenerasi ulang `backdrop-v1.webp` dengan penekanan pada kontur lereng
   sayap kiri/kanan (y 300–600). Anggaran parameter tetap ≤ 90 % piksel sesuai keputusan user;
   saat ini plate backdrop memakai 87,96 %, jadi ruang tersisa tipis — perbaikan harus datang dari
   **penempatan** parameter (mis. kerapatan knot lebih tinggi di pita y 300–600), bukan dari jumlahnya.
2. **P17 tetap dipaketkan** namun sebagai perbaikan kecil (bloom K ≈ 0,5, −0,32 / −0,82), bukan
   sebagai jalur utama menuju gerbang.
3. Ulangi dekomposisi ini setelah P18 untuk memverifikasi porsi latar turun ke dekat lantai 0,57 / 0,50.

## Catatan alat (berdampak pada anggaran giliran)

Biaya screenshot nyata **±6 dtk/frame** (render perangkat lunak swiftshader), sehingga:
- `--gap` praktis tidak menentukan jarak antar-frame; jarak efektif ±7 dtk.
- Capture 30 frame ≈ **4 menit** → melebihi anggaran giliran dan **inilah penyebab utama
  giliran capture terputus** selama ini. Standar baru: **17 frame per set** (jendela ≈ 119 dtk,
  tetap jauh di atas syarat ≥ 24 dtk), `timeout 220`, maksimal 2 capture per giliran.
