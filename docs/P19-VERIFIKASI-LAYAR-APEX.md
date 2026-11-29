# P19 — verifikasi layar kanal FIGUR (APEX)

Tanggal: 29 Nov 2026. Protokol v2: 1440×900 DPR1, `?auto=1`, 17 frame/set, `--gap 800`,
`--wait 11000`, kanal `--tanpa-latar` (latar + kanvas non-persegi disembunyikan, hanya figur
yang diukur). Alat ukur: `tools/ukur-fase.py` (Hausdorff rata-rata antar himpunan frame).

## Susunan uji

| Set | Sumber | Plate `apex-idle-v1.webp` |
|---|---|---|
| acuan `apex-asli-nolatar-L1` | `apex-humanoid.vercel.app` (asli) | aset asli |
| `apex-lokal-p14-nolatar` | build lokal `work/build/apex/dist` | P14 (`729247d29a27`, 265.972 B) |
| `apex-lokal-p19-nolatar` | build lokal yang sama, hanya plate ditukar | P19 (`00769c2c8b39`, 281.796 B) |

Hanya satu berkas yang berbeda antara dua set uji — tidak ada perubahan kode, build, atau
urutan render, sehingga selisih yang terukur murni berasal dari plate.

## Hasil

Sebaran internal acuan (frame vs frame): penuh 1,28–6,74 · tengah 2,80–17,06.

| Uji | penuh-fase | tengah-fase | penuh-pasang | tengah-pasang |
|---|---|---|---|---|
| P14 | 2,651 | 6,194 | 4,669 | 11,604 |
| **P19** | **2,478** | **5,738** | 4,700 | 11,659 |
| selisih | **−0,173** | **−0,456** | +0,031 | +0,055 |

- Metrik fase (yang dipakai gerbang) **membaik** di kedua jendela: −6,5 % penuh, −7,4 % tengah.
- Metrik pasang bergerak +0,03/+0,06 — di bawah 1 % dan jauh di dalam sebaran internal acuan
  (1,28–6,74), jadi dibaca sebagai **derau**, bukan regresi.
- Arah ini konsisten dengan gerbang plate: `mae_sil` 8,45 → 4,74, `r_grad` 0,935 → 0,974,
  dan tidak ada metrik plate yang mundur pada `apex-idle` (berbeda dengan `mira-idle`).

## Kesimpulan

`apex-idle-v1` v2 **lolos verifikasi layar** dan layak dikirim ke upstream sebagai paket aset
murni (`UPSTREAM-P19-APEX`). Determinisme dikonfirmasi: regenerasi ulang di sandbox baru
menghasilkan sha256 `00769c2c8b39…` yang identik dengan kandidat 28 Nov.

`mira-idle` dan `mira-hair` **belum** diverifikasi di layar (butuh acuan
`mira-asli-nolatar` + dua set lokal) dan sengaja **tidak** ikut paket ini.
