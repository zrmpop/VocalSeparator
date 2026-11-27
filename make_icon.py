#!/usr/bin/env python3
"""Generate the VocalPeel macOS app icon (AppIcon.icns).

Design: a blue-violet gradient rounded square with a two-layer sound wave —
the upper (vocal) layer is lifted with a soft shadow to express "peeling".
Run: python3 make_icon.py
"""
from pathlib import Path
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
ICONSET = ROOT / "AppIcon.iconset"
S = 1024


def rounded_mask(size, radius):
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size - 1, size - 1), radius=radius, fill=255
    )
    return mask


def gradient(size, top_left, bottom_right):
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        ty = y / (size - 1)
        for x in range(size):
            tx = x / (size - 1)
            t = (tx * 0.55 + ty * 0.45)
            px[x, y] = tuple(
                round(top_left[i] + (bottom_right[i] - top_left[i]) * t)
                for i in range(3)
            )
    return img


def build_base():
    # Rounded body with diagonal gradient
    body = gradient(S, (36, 52, 168), (118, 48, 214)).convert("RGBA")
    # Soft top highlight and bottom shade
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-260, -420, S + 260, 380), fill=(255, 255, 255, 46))
    gd.ellipse((-200, 700, S + 200, S + 340), fill=(10, 8, 40, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    body = Image.alpha_composite(body, glow)

    # Inner rim light
    rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(rim).rounded_rectangle(
        (8, 8, S - 9, S - 9), radius=224, outline=(255, 255, 255, 60), width=5
    )
    body = Image.alpha_composite(body, rim)

    mask = rounded_mask(S, 224)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(body, (0, 0), mask)
    return out


def draw_wave(img):
    draw = ImageDraw.Draw(img)
    cx = S / 2
    # Seven bars, taller in the middle — a simple waveform silhouette
    heights = [196, 330, 470, 610, 470, 330, 196]
    gap = 14          # split gap between vocal / accompaniment layers
    lift = 20         # upper layer lifted to look "peeled off"
    bar_w = 42
    step = 86
    start_x = cx - step * 3

    # Shadows under the lifted vocal layer
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh = ImageDraw.Draw(shadow)
    for i, h in enumerate(heights):
        x = start_x + i * step
        half = h / 2
        sh.rounded_rectangle(
            (x - bar_w / 2, cx - half + 22, x + bar_w / 2, cx - gap / 2 + 22),
            radius=bar_w / 2, fill=(8, 6, 40, 150),
        )
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    img.alpha_composite(shadow)

    for i, h in enumerate(heights):
        x = start_x + i * step
        half = h / 2
        # Accompaniment layer (lower, soft cyan-white, semi transparent)
        draw.rounded_rectangle(
            (x - bar_w / 2, cx + gap / 2, x + bar_w / 2, cx + half),
            radius=bar_w / 2, fill=(196, 232, 255, 220),
        )
        # Vocal layer (upper, bright white, lifted)
        draw.rounded_rectangle(
            (x - bar_w / 2, cx - half - lift, x + bar_w / 2, cx - gap / 2 - lift),
            radius=bar_w / 2, fill=(255, 255, 255, 255),
        )
    return img


def main():
    if ICONSET.exists():
        shutil.rmtree(ICONSET)
    ICONSET.mkdir(parents=True)

    icon = draw_wave(build_base())
    icon.save(ROOT / "AppIcon.png")

    for size in (16, 32, 64, 128, 256, 512, 1024):
        icon.resize((size, size), Image.LANCZOS).save(
            ICONSET / f"icon_{size}x{size}.png"
        )
    for size in (16, 32, 64, 128, 256):
        icon.resize((size * 2, size * 2), Image.LANCZOS).save(
            ICONSET / f"icon_{size}x{size}@2x.png"
        )

    icns = ROOT / "AppIcon.icns"
    subprocess.run(["iconutil", "-c", "icns", str(ICONSET), "-o", str(icns)], check=True)
    print("wrote", icns)


if __name__ == "__main__":
    main()
