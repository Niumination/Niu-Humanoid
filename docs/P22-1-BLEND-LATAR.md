# P22-1 — AKAR GALAT LATAR APEX: blend kanvas titik (`plus-lighter` → `screen`)

Tanggal: 2 Des · Lingkup: APEX IDLE · Tanpa commit/push/deploy oleh agen.

## 1 Ringkas

Sisa galat latar yang tertinggal sesudah P18 **bukan** soal gamma, eksposur, anggaran plate,
atau geometri. Penyebabnya satu baris CSS: kanvas titik latar di klon dikomposit dengan
`mixBlendMode: plus-lighter`, sedangkan **bundel asli memakai `screen`**.

- `plus-lighter` = penjumlahan murni → pita pegunungan terang ikut naik rata.
- `screen` = `a + b − a·b` → kenaikan mengecil justru di area yang sudah terang.

Itu persis bentuk sisa yang terukur di P22-0: suku **aditif** `klon = 0,9990 × asli + 2,477`
di sayap, langit (gelap) nyaris nol.

## 2 Bukti kode (bundel produksi, bukan tebakan)

| | asli `index-BD7VNgkM.js` | klon `index-C8ZQaN2s.js` |
|---|---|---|
| pembangun medan titik | `vU()`, grid `$i=780` | `Fh()`, grid `ke=780` |
| konstanta pembangun | 126 angka | **118 angka pertama identik** (sisanya shader) |
| vertex/fragment shader | identik (uRest/uPulse/wander/breath) | identik |
| blending GL | three `AdditiveBlending` | `blendFunc(SRC_ALPHA, ONE)` — setara |
| **komposit kanvas (CSS)** | **`mixBlendMode: "screen"`** | **`plus-lighter`** ← beda |
| `<img>` plate | `objectFit:cover`, `objectPosition:center 42%`, tanpa blend | sama, tanpa blend |

Medan titik, warna, ukuran, fase, dan RNG (LCG 48271/16807) **sama persis**. Satu-satunya
perbedaan di seluruh rantai latar adalah mode komposit kanvas.

## 3 Sapuan hook (klon live, `?auto=1`, `--tanpa-figur`, 6–9 frame, vs `median-apex-asli-nofig`)

| titik | MAE penuh | MAE sayap | dR | dG | dB |
|---|---|---|---|---|---|
| bawaan (REST 0,22 · PULSE 2,6) | 4,094 | 7,814 | +2,98 | +1,83 | +1,76 |
| REST 0,11 | 4,049 | 7,679 | +2,79 | +1,54 | +1,47 |
| REST 0,00 | 3,897 | 7,445 | +2,24 | +1,25 | +1,07 |
| REST 0,22 · PULSE 1,3 | 3,605 | 6,784 | +1,57 | +0,47 | +0,35 |
| lapisan dimatikan penuh | 3,334 | 6,184 | +0,49 | −1,28 | −1,37 |
| **`?bgb=screen` (bawaan lain tetap)** | **3,593** | **6,702** | **+1,83** | **−0,07** | **−0,04** |

Bacaan: menurunkan REST/PULSE hanya menukar galat positif jadi negatif (lapisan jadi kurang
terang, bukan lebih mirip). `screen` **menghapus bias hijau/biru sampai nol** tanpa mematikan
lapisan — tanda bahwa bentuk dan posisi titik sudah benar, hanya cara penumpukannya yang salah.

## 4 Gerbang layar (adegan penuh, 17 frame, `?auto=1`, vs `apex-asli-L1`)

| kondisi | penuh-fase | tengah-fase |
|---|---|---|
| produksi sekarang (P19 live) | 6,957 | 8,252 |
| **`?bgb=screen`** | **6,601** | **7,947** |
| ambang lulus P22 | ≤ 4,80 | ≤ 7,01 |

Perbaikan **−0,356 / −0,305** dari satu nilai. Sisa ke ambang: −1,80 / −0,94.

## 5 Sisa yang masih terbuka (urutan dugaan)

1. **Merah sayap +1,83** sesudah `screen`. Plate P18 vs aset asli di sayap: offset
   R +0,84 / G −0,22 / B −0,35, tetapi per pita kecerahan melenceng di ujung terang
   (lum 180+: dR −3,70 · dG −12,61 · dB −11,21). Plate v3 dengan koreksi per pita adalah
   kandidat P22-2 (**aset saja, nol kode**).
2. Mask pemilih titik asli = `r > b×1,25 && r > 100` → kesalahan plate di pita terang
   ikut mengubah **jumlah dan warna titik**, jadi perbaikan plate menyentuh dua kanal sekaligus.
3. Figur bawah-tengah (13,8/21,2 di P22-0) belum disentuh; dikerjakan sesudah latar tutup.

## 6 Temuan sampingan — MIRA (F-159, untuk jalur MIRA, belum dikerjakan)

Bundel **asli MIRA** mengomposit seluruh Canvas panggung dengan
`mixBlendMode: plus-lighter` (knob `?blend=0` mematikannya), di atas lapisan kabut terpisah.
Bundel **klon MIRA** tidak punya `mixBlendMode` sama sekali (0 kemunculan) dan menggambar
kabut + figur di satu kanvas. Ini cocok dengan temuan MIRA "bias terang −7,80, puncak −19,83"
(klon lebih gelap). Perbaikannya struktural (pisah lapisan kabut, kanvas panggung aditif),
jadi dicatat dulu sebagai P23M, bukan ditempel ke paket ini.

## 7 Status tindakan

- Paket `paket/UPSTREAM-P22-APEX/` siap: **satu nilai berubah** di `src/components/Backdrop.tsx:284`
  (+4 baris komentar diganti di blok yang sama; jumlah baris berkas tetap, jadi
  `pagar-flag.lock.json` tetap sah — `--periksa` diuji lulus 118/118).
- Knob `?bgb=` tetap ada, jadi hasilnya bisa dibalik di layar tanpa deploy.
- Tidak ada commit, push, atau deploy oleh agen.
