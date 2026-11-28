#!/usr/bin/env python3
"""p18-diagnosa.py — di mana anggaran plate backdrop terbuang / kurang."""
import sys, importlib.util, numpy as np
from PIL import Image

spec = importlib.util.spec_from_file_location('p14', 'tools/p14-plate.py')
p14 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p14)

ASLI, KAND = sys.argv[1], sys.argv[2]
KU, KV, GE, SPAN = 480, 941, 96, 600

A = p14.baca(ASLI); H, W = A.shape[:2]
m2, cx, half, y0, y1 = p14.model_span(p14.siluet(A, 'luma', 8.0), SPAN)
print(f'plate {W}x{H}  piksel={H*W}  pagar 90% = {int(0.9*H*W)}')
print(f'siluet: y0={y0} y1={y1} -> {y1-y0+1} baris ({(y1-y0+1)/H*100:.1f}% tinggi)')
print(f'kv={KV} knot baris untuk {y1-y0+1} baris efektif '
      f'-> {"OVERSAMPLE %.2fx"%(KV/(y1-y0+1)) if KV>(y1-y0+1) else "pas/kurang"}')
print(f'lebar interior 2*half: min={2*half.min():.0f} med={2*np.median(half):.0f} maks={2*half.max():.0f}')
print(f'ku={KU} sampel per baris -> rasio downsample di baris terlebar = {2*half.max()/KU:.2f}x')
print(f'piksel interior = {m2.sum()} ({m2.sum()/(H*W)*100:.1f}%)   eksterior = {(~m2).sum()}')

B = np.asarray(Image.open(KAND).convert('RGB')).astype(np.float32)
d = np.abs(A[..., :3] - B).mean(2)
print(f'\nMAE plate keseluruhan = {d.mean():.2f}   interior {d[m2].mean():.2f}   eksterior {d[~m2].mean():.2f}')

print('\nprofil galat per pita baris (plate):')
print('  pita-y      MAE   lebar_interior   galat*lebar  (bobot alokasi)')
NB = 12; bobot = []
for i in range(NB):
    a_, b_ = i*H//NB, (i+1)*H//NB
    mae = d[a_:b_].mean(); lw = 2*half[a_:b_].mean()
    bobot.append(mae*lw)
    print(f'  {a_:4d}-{b_:4d}  {mae:6.2f}   {lw:8.0f}        {mae*lw:9.0f}')
bobot = np.array(bobot); print(f'\nporsi galat 4 pita terburuk = {np.sort(bobot)[-4:].sum()/bobot.sum()*100:.0f}%')

gx = np.abs(np.diff(A[..., :3].mean(2), axis=1)).mean(1)
print('\ndetail horizontal (|dI/dx| rata-rata) per pita — penentu kebutuhan ku:')
for i in range(NB):
    a_, b_ = i*H//NB, (i+1)*H//NB
    print(f'  {a_:4d}-{b_:4d}  {gx[a_:b_].mean():6.3f}')
