#!/usr/bin/env python3
"""p18-plate.py — generator plate generasi ke-3 (backdrop v2).

Dua perbaikan terhadap p14, keduanya TANPA menambah jumlah parameter:

  1) `--kv auto` : kv disetel = jumlah baris siluet (y1-y0+1), sehingga tiap baris knot
     memetakan 1:1 ke satu baris citra. Pada p14 backdrop memakai kv=941 untuk siluet
     663 baris = oversample 1,42x; ~400 ribu parameter terbuang untuk meniru baris yang
     sudah ada, sementara arah horizontal kekurangan sampel (downsample 3,49x).

  2) `--iter N` : nilai knot tidak lagi sekadar rata-rata sel, melainkan hasil
     penghalusan residual (iterasi Richardson) agar hasil interpolasi bikubik-nya
     paling dekat ke citra asli. Rata-rata sel + interpolasi selalu memburamkan
     detail frekuensi tinggi; iterasi ini mengompensasi balik tanpa biaya parameter.

Pakai: python3 p18-plate.py ASLI.webp KELUARAN.webp [--ku N] [--kv auto|N] [--ge N]
                            [--span N] [--iter N] [--langkah F] [--mode luma|alpha] [--thr N]
"""
import sys, importlib.util
import numpy as np
from PIL import Image

_spec = importlib.util.spec_from_file_location('p14', __file__.replace('p18-plate.py', 'p14-plate.py'))
p14 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(p14)
baca, siluet, model_span, kisi_dari, sampel_kisi = (
    p14.baca, p14.siluet, p14.model_span, p14.kisi_dari, p14.sampel_kisi)


def perhalus(g, nilai, mask, u, v, ku, kv, n_iter, langkah):
    """Richardson: dorong nilai knot agar interpolasinya mendekati citra asli."""
    for _ in range(n_iter):
        R = sampel_kisi(g, u, v)
        g = g + langkah * kisi_dari(nilai - R, mask, u, v, ku, kv)
    return g


def kisi_luar(nilai, luar, yy, xx, H, W, ge, kanal):
    gy = np.clip((yy / (H - 1) * (ge - 1)).round().astype(int), 0, ge - 1)
    gx = np.clip((xx / (W - 1) * (ge - 1)).round().astype(int), 0, ge - 1)
    k = (gy * ge + gx)[luar]
    cnt = np.bincount(k, minlength=ge * ge).astype(np.float64)
    eg = np.zeros((ge * ge, kanal))
    for c in range(kanal):
        eg[:, c] = np.bincount(k, weights=nilai[luar][:, c], minlength=ge * ge)
    nz = cnt > 0
    eg[nz] /= cnt[nz, None]
    return eg.reshape(ge, ge, kanal).astype(np.float32)


def render_luar(eg, yy, xx, H, W, ge, kanal):
    co = np.stack([(yy / (H - 1) * (ge - 1)).ravel(), (xx / (W - 1) * (ge - 1)).ravel()])
    return np.stack([p14.ndi.map_coordinates(eg[..., c], co, order=3, mode='nearest').reshape(H, W)
                     for c in range(kanal)], -1)


def bangun(asli, keluaran, ku, kv, ge, n_span, mode='luma', thr=8.0,
           n_iter=0, langkah=1.0, lapor=True):
    A = baca(asli); H, W = A.shape[:2]
    m2, cx, half, y0, y1 = model_span(siluet(A, mode, thr), n_span)
    if kv == 'auto':
        kv = int(y1 - y0 + 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = (xx - cx[:, None]) / half[:, None]
    v = (yy - y0) / max(y1 - y0, 1)

    kanal = 4 if mode == 'alpha' else 3
    nilai = A[..., :kanal]

    g = kisi_dari(nilai, m2, u, v, ku, kv)
    if n_iter:
        g = perhalus(g, nilai, m2, u, v, ku, kv, n_iter, langkah)
    R = sampel_kisi(g, u, v)

    luar = ~m2
    eg = kisi_luar(nilai, luar, yy, xx, H, W, ge, kanal)
    if n_iter:
        for _ in range(n_iter):
            eg = eg + langkah * kisi_luar(nilai - render_luar(eg, yy, xx, H, W, ge, kanal),
                                          luar, yy, xx, H, W, ge, kanal)
    E = render_luar(eg, yy, xx, H, W, ge, kanal)

    out = np.clip(np.where(m2[..., None], R, E), 0, 255)
    Image.fromarray(out.astype(np.uint8), 'RGB' if kanal == 3 else 'RGBA').save(
        keluaran, 'WEBP', quality=92, method=4)

    npar = ku * kv * kanal + ge * ge * kanal + 2 * n_span
    if lapor:
        print(f'param={npar} ({npar / (H * W) * 100:.2f}% dari {H*W} piksel) '
              f'ku={ku} kv={kv} ge={ge} span={n_span} iter={n_iter} -> {keluaran}')
    return npar


if __name__ == '__main__':
    a = sys.argv
    def opt(n, d, t=int):
        return t(a[a.index(n) + 1]) if n in a else d
    kv = a[a.index('--kv') + 1] if '--kv' in a else 'auto'
    bangun(a[1], a[2], opt('--ku', 697), 'auto' if kv == 'auto' else int(kv),
           opt('--ge', 96), opt('--span', 600), opt('--mode', 'luma', str),
           opt('--thr', 8, float), opt('--iter', 0), opt('--langkah', 1.0, float))
