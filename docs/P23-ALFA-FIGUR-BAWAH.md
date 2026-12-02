# P23 — Akar galat blok bawah APEX: kanvas 2D harus menggambar `fig.shadow`, bukan figur 2D

Tanggal: 2 Des 2026 · lingkup: **IDLE APEX** · acuan: `apex-humanoid.vercel.app` (`index-BD7VNgkM.js`)
Klon: `niu-humanoid.vercel.app` (`index-aL5DA5KL.js` = P22, tayang) · ukur 1440x900 DPR1, `?auto=1`.

## 1 Ringkasan

Galat terbesar yang tersisa sesudah P22 terkumpul di **pita bawah adegan** (blok puncak **20,5**).
Penyebabnya bukan warna, bukan plate, bukan shader — melainkan **lapisan mana yang menggambar apa**.

Situs asli memakai **tiga** kanvas bertumpuk, bukan dua:

| idx | jenis | ukuran | peran | status klon (pra-P23) |
|---|---|---|---|---|
| 0 | webgl | 1440x900 | backdrop medan titik | ≡ asli (beres di P22) |
| 1 | 2d | 900x900 | **mask oklusi** (siluet hitam beralfa) di `humanoid-portrait-frame` | **MELESET** |
| 2 | webgl | 900x900 | figur partikel (`figure-canvas`) | ≡ asli (alfa 0,07…0,54 sama persis) |

Kanvas-1 pada asli **tidak menggambar figur**; ia hanya menempelkan siluet `fig.shadow` yang
memblokir medan titik latar di belakang figur. Klon justru masih melukis figur 2D
(`drawState` + `siluetMask`, warisan F-155/F-157) sehingga alas bawah tidak pernah pekat dan
titik latar menembus badan/alas figur.

## 2 Bukti ukur — profil alfa kanvas-1

`tools/probe-lapisan2.js` (live, solo-render tiap kanvas di atas latar putih → alfa efektif),
pita per baris y, kolom 300..1140:

```
          y0    100   200   300   400   500   600   700   800
asli    0.10  0.33  0.41  0.41  0.37  0.32  0.59  0.96  1.00    rata 0,304 · alfa=1 pada 28,4 %
klon    0.05  0.27  0.28  0.41  0.37  0.29  0.44  0.39  0.19    rata 0,180 · alfa=1 pada 13,3 %
P23     0.08  0.32  0.41  0.41  0.37  0.32  0.58  0.96  1.00    rata 0,300 · alfa=1 pada 28,3 %
```

Selisih terbesar persis di y700–y800 (0,39/0,19 vs 0,96/1,00) — sama dengan lokasi blok galat 20,5.

## 3 Sebab di bundel asli

Saat jalur 3D hidup, bundel asli memutus jalur gambar 2D lebih awal:

```js
ot = () => !reduced && !!x.current?.fig && !window.__HUM_FORCE_2D
...
if (ot()) { ge.clearRect(0,0,_e,Te); ge.drawImage(fig.shadow,0,0,_e,Te); return }   // <- sebelum at()
```

Dua konsekuensi yang kita tiru: (a) tidak ada `drawState`/`drawTransition`, (b) `return` terjadi
**sebelum** `at()` sehingga **partikel tepi juga tidak digambar** di kanvas 2D.

Builder `fig.shadow` di klon (`src/lib/fig.ts`, offset bundel 1074188) **sudah verbatim identik**
dengan asli — selama ini dibangun tetapi tidak pernah dipakai.

## 4 Hipotesis yang DIBANTAH (jangan diulang)

- **Shader figur beda** — tidak: vertex/fragment/mote identik 100 % kecuali satu baris adaptasi
  proyeksi (`gl_Position = vec4(p.xy,0,1)` vs `projectionMatrix*modelViewMatrix`).
- **Plate `apex-idle-v1.webp` punya alfa gradien** — tidak: alfa 255 penuh di kedua versi.
- **CSS mask/gradient pada frame** — tidak ada di kedua situs.
- **Beda blend over-vs-additive** — tidak bisa menjelaskan jurang 0,19 vs 1,00.
- **Remap alfa di pass komposit (log/pow)** — justru **memperburuk** (`tools/sim-alfa2.py`).

## 5 Patch (2 berkas, kode murni, nol aset)

`src/components/Figure.tsx` — prop opsional `onFig?: (f: Fig) => void`, dipanggil sesudah
`setFig(buildFig(...))`:
`9dfde43c97ea…` → `e58f157d48ca…`

`src/components/HumanoidMode.tsx` — `figRef` menyimpan `fig`; di `drawSteady`:
```ts
const shadow = figRef.current?.shadow
const pakaiShadow = !reduce && !!shadow && !(window as any).__HUM_FORCE_2D
if (pakaiShadow) ge.drawImage(shadow, 0, 0, C, C)
else if (fade.p < 1) …drawTransition… else …drawState…
if (!reduce && !pakaiShadow) drawEdgeParticles(…)
```
`44ea66d41f67…` → `d98ac66a4863…`

Pelepas di layar tetap ada: `window.__HUM_FORCE_2D` (ada juga di bundel asli) dan
`prefers-reduced-motion` mengembalikan jalur gambar 2D lama tanpa deploy.

## 6 Angka A/B (lokal, kondisi identik, 9 frame tiap sisi, plate produksi)

Baseline lokal tanpa patch membangun ulang bundel `index-aL5DA5KL.js` **byte-identik** dengan
produksi → `src-current` terbukti = upstream, jadi A/B ini sah.

| metrik | P22 lokal | P23 lokal | Δ |
|---|---|---|---|
| gerbang fase penuh | 6,864 | **5,674** | −1,19 |
| gerbang fase tengah | 8,674 | **7,016** | −1,66 |
| pasang penuh / tengah | 8,767 / 13,750 | 7,651 / 12,300 | −1,12 / −1,45 |
| MAE median vs asli | 5,141 | **3,874** | −1,27 |
| MAE-blok total | 1,705 | **0,545** | |
| MAE-blok baris y700+ | 5,115 | **0,426** | blok puncak 19,5 → 0,2 |

Peta blok baris terbawah (|median klon − asli|, 12 kolom):

```
P22  6.2  9.7  6.3  4.0  13.5  20.7  10.5  5.6  6.7  10.8  2.1  2.9
P23  6.2  9.7  2.9  0.3   0.5   3.0   3.1   0.4  0.2   1.6  2.1  2.9
```

Lantai derau acuan (frame vs frame pada situs asli, 30 frame): penuh 1,73–8,07 · tengah 2,14–17,48.
Median P22 **live** mengukur 4,97 vs P22 **lokal** 5,14 → offset lokal-vs-live hanya 0,17,
sehingga proyeksi live P23 ≈ **5,45 / 6,37** (gerbang tengah ≤7,01 **lulus**; gerbang penuh ≤4,80
masih kurang ≈0,65 → lanjut P24).

## 7 Pagar flag

`tools/pagar-flag.py --periksa` sempat GAGAL **hanya** karena pergeseran nomor baris (+3) pada tiga
knob tanpa bawaan numerik di `HumanoidMode.tsx` (`auto` 69→72, `figonly` 79→82, `t` 142→145).
Tidak ada bawaan yang berubah dan jumlah knob tetap **118** (18 APEX + 100 MIRA).
Kunci ditulis ulang (`pagar-flag.py --tulis-kunci`) → `✅ pagar lulus — 118 knob cocok`.

## 8 Sisa galat sesudah P23 (kandidat P24)

Baris bawah selesai (≤0,3). Sisa terbesar tersebar di tubuh adegan: y200 x540/x720 (0,8/0,9),
y400 x180–x1260 (0,7–1,4), y500 x360 (1,7), y600 x0/x900 (1,5/1,7). Rata baris y0–600 hampir tak
berubah (0,730 → 0,579) ⇒ sisa ini **bukan** efek P23; perlu dekomposisi kanal ulang pasca-P23
sebelum menebak penyebabnya.

Tertunda terpisah: **F-159 / P23M (MIRA)** — asli mengomposit seluruh Canvas panggung
`mixBlendMode:"plus-lighter"` di atas lapisan kabut terpisah; klon tanpa blend dan kabut menyatu
→ bias gelap −7,80.
