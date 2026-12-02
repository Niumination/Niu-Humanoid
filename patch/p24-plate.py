#!/usr/bin/env python3
"""p24-plate.py — plate generasi ke-4: alokasi knot horizontal ADAPTIF per baris.

Temuan P24 (diukur pada backdrop v2/P18 yang tayang):
  * model span p14/p18 memakai kisi tetap ku x kv pada koordinat ternormalisasi
    u=(x-cx)/half, sehingga KEPADATAN knot per piksel fisik = ku/(2*half(y)).
  * lebar band backdrop berubah 3 px .. 1673 px, jadi baris sempit menerima
    205 knot/piksel (sia-sia) sementara baris lebar hanya 0,42 knot/piksel.
  * galat mengikuti kepadatan itu persis: baris sempit MAE 1,66 · baris lebar 5,16-5,46.
  * karena kv = jumlah baris band, v memetakan 1:1 ke baris citra -> tidak ada
    interpolasi vertikal sama sekali; kisi sebenarnya adalah 663 kisi 1-D terpisah.

Maka anggaran knot yang sama bisa dibagi ulang: n(y) sebanding lebar fisik (dan,
opsional, energi gradien baris), tanpa menambah satu pun parameter.

Pakai:
  python3 tools/p24-plate.py ASLI.webp KELUARAN.webp [--alfa 1.0] [--energi 0.0]
        [--anggaran 0.90] [--ge 96] [--span 600] [--iter 2] [--kmin 8] [--mode luma]
"""
import sys, importlib.util
import numpy as np
from PIL import Image

_spec = importlib.util.spec_from_file_location('p18', __file__.replace('p24-plate.py', 'p18-plate.py'))
p18 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(p18)
p14 = p18.p14
ndi = p14.ndi


def alokasi(w, energi_baris, total, alfa, eksp, kmin):
    """bagi `total` knot ke tiap baris: campuran seragam & sebanding lebar^1 * energi^eksp."""
    n = len(w)
    bobot_lebar = w / max(w.sum(), 1e-9)
    if eksp:
        e = np.power(np.maximum(energi_baris, 1e-6), eksp)
        bobot_lebar = bobot_lebar * e
        bobot_lebar /= bobot_lebar.sum()
    bobot = (1.0 - alfa) / n + alfa * bobot_lebar
    kn = np.maximum(np.round(bobot * total).astype(int), kmin)
    # jangan pernah melebihi jumlah piksel baris (tidak ada gunanya)
    kn = np.minimum(kn, np.maximum(np.ceil(w).astype(int), kmin))
    # rapikan agar total tidak melewati anggaran
    while kn.sum() > total:
        lebih = kn.sum() - total
        bisa = kn > kmin
        kn[bisa] -= np.maximum(1, (lebih // max(bisa.sum(), 1)))
        kn = np.maximum(kn, kmin)
        if lebih == kn.sum() - total:      # tidak bergerak lagi
            break
    return kn


def bangun(asli, keluaran, alfa=1.0, eksp=0.0, anggaran=0.90, ge=96, n_span=600,
           n_iter=2, langkah=1.0, kmin=8, mode='luma', thr=8.0, lapor=True):
    A = p14.baca(asli); H, W = A.shape[:2]
    kanal = 4 if mode == 'alpha' else 3
    nilai = A[..., :kanal].astype(np.float64)
    m2, cx, half, y0, y1 = p14.model_span(p14.siluet(A, mode, thr), n_span)
    rows = np.arange(y0, y1 + 1)
    lebar = np.maximum(2.0 * half[rows], 1.0)

    # energi gradien horizontal per baris (dalam band) untuk opsi --energi
    lum = nilai[..., :3].mean(axis=2)
    gx = np.abs(np.diff(lum, axis=1, prepend=lum[:, :1]))
    energi = np.array([gx[r][m2[r]].mean() if m2[r].any() else 0.0 for r in rows])

    sisa = int(anggaran * H * W) - (ge * ge * kanal + 2 * n_span)
    total_knot = sisa // kanal
    kn = alokasi(lebar, energi, total_knot, alfa, eksp, kmin)

    xx = np.arange(W, dtype=np.float64)
    out = np.empty((H, W, kanal), np.float64)

    for i, y in enumerate(rows):
        m = m2[y]
        if not m.any():
            continue
        u = (xx[m] - cx[y]) / half[y]
        k = int(kn[i])
        fu = np.clip((u + 1.0) * 0.5 * (k - 1), 0, k - 1)
        idx = np.clip(np.round(fu).astype(int), 0, k - 1)
        baris = nilai[y][m]
        cnt = np.bincount(idx, minlength=k).astype(np.float64)
        g = np.zeros((k, kanal))
        for c in range(kanal):
            g[:, c] = np.bincount(idx, weights=baris[:, c], minlength=k)
        nz = cnt > 0
        g[nz] /= cnt[nz, None]
        if (~nz).any():                      # isi knot kosong dari tetangga terdekat
            ind = ndi.distance_transform_edt(~nz, return_distances=False, return_indices=True)
            g = g[tuple(ind)]
        for _ in range(n_iter):              # Richardson 1-D
            R = np.stack([ndi.map_coordinates(g[:, c], fu[None, :], order=3, mode='nearest')
                          for c in range(kanal)], -1)
            res = baris - R
            dg = np.zeros((k, kanal))
            for c in range(kanal):
                dg[:, c] = np.bincount(idx, weights=res[:, c], minlength=k)
            dg[nz] /= cnt[nz, None]
            g = g + langkah * dg
        R = np.stack([ndi.map_coordinates(g[:, c], fu[None, :], order=3, mode='nearest')
                      for c in range(kanal)], -1)
        out[y][m] = R

    luar = ~m2
    yyg, xxg = np.mgrid[0:H, 0:W].astype(np.float32)
    eg = p18.kisi_luar(nilai, luar, yyg, xxg, H, W, ge, kanal)
    for _ in range(n_iter):
        eg = eg + langkah * p18.kisi_luar(nilai - p18.render_luar(eg, yyg, xxg, H, W, ge, kanal),
                                          luar, yyg, xxg, H, W, ge, kanal)
    E = p18.render_luar(eg, yyg, xxg, H, W, ge, kanal)
    out = np.clip(np.where(m2[..., None], out, E), 0, 255)
    Image.fromarray(out.astype(np.uint8), 'RGB' if kanal == 3 else 'RGBA').save(
        keluaran, 'WEBP', quality=92, method=4)

    npar = int(kn.sum()) * kanal + ge * ge * kanal + 2 * n_span
    if lapor:
        print(f'param={npar} ({npar / (H * W) * 100:.2f}% dari {H*W} piksel) '
              f'alfa={alfa} energi={eksp} knot/baris min/med/max='
              f'{kn.min()}/{int(np.median(kn))}/{kn.max()} iter={n_iter} -> {keluaran}')
    return npar


def main():
    a = sys.argv
    def opt(n, d, t=float):
        return t(a[a.index(n) + 1]) if n in a else d
    bangun(a[1], a[2], alfa=opt('--alfa', 1.0), eksp=opt('--energi', 0.0),
           anggaran=opt('--anggaran', 0.90), ge=opt('--ge', 96, int),
           n_span=opt('--span', 600, int), n_iter=opt('--iter', 2, int),
           kmin=opt('--kmin', 8, int), mode=('alpha' if '--mode' in a and a[a.index('--mode')+1] == 'alpha' else 'luma'))


if __name__ == '__main__':
    main()
