"""Pixel-art planet card rendering and a tiny stdlib PNG writer."""
from __future__ import annotations

import hashlib
import random
import struct
import zlib

from .core import PALETTES, SUN_COLOURS, Planet

# 3x5 pixel font, rows top to bottom, '#' is ink.
_FONT = {
    "A": ".#./#.#/###/#.#/#.#", "B": "##./#.#/##./#.#/##.", "C": ".##/#../#../#../.##",
    "D": "##./#.#/#.#/#.#/##.", "E": "###/#../##./#../###", "F": "###/#../##./#../#..",
    "G": ".##/#../#.#/#.#/.#.", "H": "#.#/#.#/###/#.#/#.#", "I": "###/.#./.#./.#./###",
    "J": "..#/..#/..#/#.#/.#.", "K": "#.#/#.#/##./#.#/#.#", "L": "#../#../#../#../###",
    "M": "#.#/###/###/#.#/#.#", "N": "#.#/###/###/#.#/#.#",
    "O": ".#./#.#/#.#/#.#/.#.", "P": "##./#.#/##./#../#..", "Q": ".#./#.#/#.#/##./.##",
    "R": "##./#.#/##./#.#/#.#", "S": ".##/#../.#./..#/##.", "T": "###/.#./.#./.#./.#.",
    "U": "#.#/#.#/#.#/#.#/.#.", "V": "#.#/#.#/#.#/#.#/.#.", "W": "#.#/#.#/###/###/#.#",
    "X": "#.#/#.#/.#./#.#/#.#", "Y": "#.#/#.#/.#./.#./.#.", "Z": "###/..#/.#./#../###",
    "0": "###/#.#/#.#/#.#/###", "1": ".#./##./.#./.#./###", "2": "##./..#/.#./#../###",
    "3": "##./..#/.#./..#/##.", "4": "#.#/#.#/###/..#/..#", "5": "###/#../##./..#/##.",
    "6": ".##/#../##./#.#/.#.", "7": "###/..#/.#./.#./.#.", "8": ".#./#.#/.#./#.#/.#.",
    "9": ".#./#.#/.##/..#/##.", " ": ".../.../.../.../...", "-": ".../.../###/.../...",
    ":": ".../.#./.../.#./...", "/": "..#/..#/.#./#../#..", ".": ".../.../.../.../.#.",
    "'": ".#./.#./.../.../...",
}
def _chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def write_png(path: str, width: int, height: int, pixels: list[tuple[int, int, int]]) -> None:
    raw = b"".join(
        b"\x00" + b"".join(bytes(pixels[y * width + x]) for x in range(width))
        for y in range(height)
    )
    png = (b"\x89PNG\r\n\x1a\n"
           + _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
           + _chunk(b"IDAT", zlib.compress(raw, 9))
           + _chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def _text(px, w, x, y, s, colour, scale=2):
    cx = x
    for ch in s.upper():
        glyph = _FONT.get(ch, _FONT[" "]).split("/")
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "#":
                    for dy in range(scale):
                        for dx in range(scale):
                            xx, yy = cx + gx * scale + dx, y + gy * scale + dy
                            if 0 <= xx < w and 0 <= yy < len(px) // w:
                                px[yy * w + xx] = colour
        cx += 4 * scale


def render_card(planet: Planet, path: str) -> str:
    """Render a 320x400 museum-plate style card for one planet."""
    w, h = 320, 400
    palette = dict(PALETTES)[planet.palette]
    sun = {name: rgb for name, _p, rgb in SUN_COLOURS}[planet.sun_colour]
    if planet.anomaly == "monochrome":
        palette = [(40, 40, 40), (95, 95, 95), (165, 165, 165), (240, 240, 240)]
    rng = random.Random(int.from_bytes(hashlib.sha256(planet.seed.encode()).digest()[:8], "big"))
    px = [(10, 10, 22)] * (w * h)
    for _ in range(260):  # stars
        px[rng.randrange(h) * w + rng.randrange(w)] = (rng.choice([90, 140, 200]),) * 3
    # Sun glow, top right.
    for y in range(h):
        for x in range(w):
            d = ((x - 282) ** 2 + (y - 44) ** 2) ** 0.5
            if d < 26:
                t = 1 - d / 26
                px[y * w + x] = tuple(int(sun[i] * (0.35 + 0.65 * t)) for i in range(3))
    cx, cy = 160, 168
    radius = {"dwarf": 52, "terrestrial": 78, "giant": 98}[planet.size]
    # Value-noise continents, quantised to the pixel grid with dithered bands.
    grid = [[rng.random() for _ in range(24)] for _ in range(24)]
    for y in range(h):
        for x in range(w):
            dx, dy = x - cx, y - cy
            d = (dx * dx + dy * dy) ** 0.5
            if planet.rings:  # ring ellipse behind/in front by y
                e = ((dx / (radius * 1.55)) ** 2 + (dy / (radius * 0.34)) ** 2) ** 0.5
                if 0.92 < e < 1.08 and (dy > 0 or d > radius):
                    px[y * w + x] = palette[3] if (x + y) % 3 else palette[2]
            if d <= radius:
                if planet.anomaly == "split" and abs(dx) < 5:
                    px[y * w + x] = (8, 8, 14)
                    continue
                gx, gy = int((dx / radius + 1) * 11.5), int((dy / radius + 1) * 11.5)
                n = grid[max(0, min(23, gy))][max(0, min(23, gx))]
                light = 0.45 + 0.55 * max(0.0, (dx * 0.7 - dy * 0.7) / radius * 0.5 + 0.5)
                band = min(3, int(n * 3 + (0.5 if (x + y) % 2 else 0)))
                if planet.anomaly == "glitching" and y % 17 < 2:
                    band = (band + 2) % 4
                base = palette[band]
                px[y * w + x] = tuple(min(255, int(c * light)) for c in base)
                if d > radius - 3 and dx > 0:  # atmosphere rim on the sun side
                    px[y * w + x] = sun
    for i in range(planet.moons):  # moons
        mx, my = 36 + i * 34, 52 + (i % 2) * 26
        for y in range(my - 9, my + 10):
            for x in range(mx - 9, mx + 10):
                if (x - mx) ** 2 + (y - my) ** 2 <= 81:
                    px[y * w + x] = (190, 190, 200) if x > mx else (110, 110, 125)
    # Card frame and text plate.
    for x in range(w):
        px[x] = px[(h - 1) * w + x] = palette[2]
    for y in range(h):
        px[y * w] = px[y * w + w - 1] = palette[2]
    _text(px, w, 18, 292, planet.name, (245, 245, 240), 3)
    _text(px, w, 18, 316, f"{planet.size} {planet.composition}", palette[3], 2)
    _text(px, w, 18, 334, f"{planet.rarity_tier} 1 IN {planet.rarity_one_in}", sun, 2)
    _text(px, w, 18, 352, f"seed {planet.seed}"[:34], (170, 170, 185), 2)
    extra = planet.anomaly or ("life" if planet.life else planet.palette)
    _text(px, w, 18, 370, extra, palette[3], 2)
    write_png(path, w, h, px)
    return path
