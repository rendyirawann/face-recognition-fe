"""Ikon peluncur baru: matahari terbit ("Sinar") di dalam bingkai pindai.

Siswa : latar toska gelap, matahari kuning, bingkai putih.
Kios  : latar kuning-oranye, matahari & bingkai biru tua.
"""
import math
import os
import sys
from PIL import Image, ImageDraw

S = 1024  # kanvas kerja; diperkecil dengan LANCZOS agar tepi halus

TEMA = {
    'siswa': dict(bg=((14, 77, 76), (8, 38, 48)), sun=(255, 190, 46), ray=(255, 214, 102),
                  frame=(236, 248, 246), horizon=(236, 248, 246)),
    'kios': dict(bg=((255, 196, 61), (245, 140, 32)), sun=(22, 33, 62), ray=(22, 33, 62),
                 frame=(22, 33, 62), horizon=(22, 33, 62)),
}


def latar(t, ukuran):
    a, b = t['bg']
    im = Image.new('RGB', (ukuran, ukuran))
    d = ImageDraw.Draw(im)
    for y in range(ukuran):
        k = y / (ukuran - 1)
        d.line([(0, y), (ukuran, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3)))
    return im


def lambang(t, skala=1.0):
    """Lambang di kanvas transparan S x S; `skala` < 1 untuk zona aman ikon adaptif."""
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    u = S * 0.40 * skala          # setengah lebar bingkai
    w = int(S * 0.045 * skala)    # tebal garis
    L = u * 0.42                  # panjang sudut bingkai

    # Bingkai pindai: empat sudut, ujung membulat.
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, y0 = c + sx * u, c + sy * u
            d.line([(x0, y0), (x0 - sx * L, y0)], fill=t['frame'], width=w)
            d.line([(x0, y0), (x0, y0 - sy * L)], fill=t['frame'], width=w)
            for px, py in ((x0, y0), (x0 - sx * L, y0), (x0, y0 - sy * L)):
                d.ellipse([px - w / 2, py - w / 2, px + w / 2, py + w / 2], fill=t['frame'])

    # Matahari terbit: setengah lingkaran di atas garis cakrawala.
    hy = c + u * 0.34              # cakrawala
    r = u * 0.42
    d.pieslice([c - r, hy - r, c + r, hy + r], 180, 360, fill=t['sun'])

    # Sinar: tujuh berkas memancar dari pusat matahari.
    for i in range(7):
        sudut = math.radians(180 + 15 + i * 25)
        r0, r1 = r * 1.28, r * 1.78
        p0 = (c + r0 * math.cos(sudut), hy + r0 * math.sin(sudut))
        p1 = (c + r1 * math.cos(sudut), hy + r1 * math.sin(sudut))
        d.line([p0, p1], fill=t['ray'], width=int(w * 0.8))
        for px, py in (p0, p1):
            rr = w * 0.4
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=t['ray'])

    # Cakrawala.
    hw = r * 1.55
    d.line([(c - hw, hy + w * 0.9), (c + hw, hy + w * 0.9)], fill=t['horizon'], width=int(w * 0.8))
    for px in (c - hw, c + hw):
        rr = w * 0.4
        d.ellipse([px - rr, hy + w * 0.9 - rr, px + rr, hy + w * 0.9 + rr], fill=t['horizon'])
    return im


def ikon_penuh(t):
    """Ikon lama (Android 7-): persegi membulat berisi latar + lambang."""
    im = latar(t, S).convert('RGBA')
    im.alpha_composite(lambang(t))
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=255)
    out = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


LEGACY = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}
ADAPTIF = {'mdpi': 108, 'hdpi': 162, 'xhdpi': 216, 'xxhdpi': 324, 'xxxhdpi': 432}


def tulis(res, nama, t):
    penuh = ikon_penuh(t)
    # Lapisan depan adaptif: lambang di zona aman (66% tengah dari 108dp).
    depan = lambang(t, skala=0.62)
    for k, px in LEGACY.items():
        os.makedirs(f'{res}/mipmap-{k}', exist_ok=True)
        penuh.resize((px, px), Image.LANCZOS).save(f'{res}/mipmap-{k}/ic_launcher.png')
    for k, px in ADAPTIF.items():
        depan.resize((px, px), Image.LANCZOS).save(f'{res}/mipmap-{k}/ic_launcher_foreground.png')
    os.makedirs(f'{res}/mipmap-anydpi-v26', exist_ok=True)
    with open(f'{res}/mipmap-anydpi-v26/ic_launcher.xml', 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n'
                '<!-- Ikon adaptif (Android 8+). Dibuat oleh skrip logo; lihat assets/brand. -->\n'
                '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
                '    <background android:drawable="@drawable/ic_launcher_background" />\n'
                '    <foreground android:drawable="@mipmap/ic_launcher_foreground" />\n'
                '    <monochrome android:drawable="@mipmap/ic_launcher_foreground" />\n'
                '</adaptive-icon>\n')
    os.makedirs(f'{res}/drawable', exist_ok=True)
    latar(t, 432).save(f'{res}/drawable/ic_launcher_background.png')
    return penuh


if __name__ == '__main__':
    fe, out = sys.argv[1], sys.argv[2]
    siswa = tulis(f'{fe}/android/app/src/main/res', 'siswa', TEMA['siswa'])
    kios = tulis(f'{fe}/kiosk/android/app/src/main/res', 'kios', TEMA['kios'])
    siswa.resize((512, 512), Image.LANCZOS).save(f'{fe}/assets/brand/jargon-icon-512.png')
    siswa.resize((192, 192), Image.LANCZOS).save(f'{fe}/assets/brand/jargon-icon.png')
    # Tanda di halaman login: lambang saja di atas latar transparan.
    # Ikon utuh, bukan lambang saja: bingkai putihnya hilang di tema terang.
    siswa.resize((512, 512), Image.LANCZOS).save(f'{fe}/assets/brand/jargon-mark.png')
    pratinjau = Image.new('RGBA', (1100, 540), (240, 242, 246, 255))
    pratinjau.alpha_composite(siswa.resize((500, 500), Image.LANCZOS), (20, 20))
    pratinjau.alpha_composite(kios.resize((500, 500), Image.LANCZOS), (580, 20))
    pratinjau.save(out)
    print('ok')
