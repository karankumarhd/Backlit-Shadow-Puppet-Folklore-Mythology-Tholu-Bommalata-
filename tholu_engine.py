#!/usr/bin/env python3
"""5-Layer Jewel-Toned Tholu Bommalata Procedural Engine (1080x1920, 30 fps)."""

import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1080, 1920

PALETTE = {
    "ink": (12, 12, 12),
    "charcoal": (43, 43, 43),
    "crimson": (139, 0, 0),
    "ruby": (209, 25, 62),
    "amber": (255, 140, 0),
    "gold": (212, 175, 55),
    "firoza": (0, 168, 150),
    "emerald": (9, 121, 105),
    "ochre": (196, 154, 69),
    "cream": (244, 235, 208),
}

def load_font(size: int):
    for p in (
        os.environ.get("THOLU_FONT_PATH", ""),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ):
        if p and os.path.isfile(p):
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()

def render_backlit_parchment(t: float, surge: float = 1.0) -> Image.Image:
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    flicker = (1.0 + 0.035 * math.sin(t * 7.1) + 0.02 * math.sin(t * 16.7)) * surge
    dx = (xx / WIDTH - 0.5) * 1.15
    dy = (yy / HEIGHT - 0.48) * 1.40
    d = np.clip(np.sqrt(dx * dx + dy * dy) / max(0.8, flicker), 0.0, 1.35)
    c0 = np.array(PALETTE["cream"], dtype=np.float32)
    c1 = np.array(PALETTE["amber"], dtype=np.float32)
    c2 = np.array(PALETTE["crimson"], dtype=np.float32)
    c3 = np.array((26, 8, 8), dtype=np.float32)
    w1 = np.clip(d / 0.40, 0.0, 1.0)[..., None]
    w2 = np.clip((d - 0.40) / 0.52, 0.0, 1.0)[..., None]
    w3 = np.clip((d - 0.92) / 0.43, 0.0, 1.0)[..., None]
    rgb = c0 * (1 - w1) + c1 * w1
    rgb = rgb * (1 - w2) + c2 * w2
    rgb = rgb * (1 - w3) + c3 * w3
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")

def draw_articulated_warrior(draw: ImageDraw.ImageDraw, cx: float, cy: float, sc: float, t: float, jewel: str = "ruby") -> None:
    ink = PALETTE["ink"]
    gem = PALETTE.get(jewel, PALETTE["ruby"])
    gold = PALETTE["gold"]
    sway = math.sin(t * 2.4) * 7.0 * sc
    # Ornate dhoti with jewel-toned stained leather inlay
    draw.polygon([(cx-65*sc, cy+35*sc), (cx+65*sc, cy+35*sc), (cx+95*sc, cy+265*sc), (cx-95*sc, cy+265*sc)], fill=ink)
    draw.polygon([(cx-42*sc, cy+60*sc), (cx+42*sc, cy+60*sc), (cx+64*sc, cy+235*sc), (cx-64*sc, cy+235*sc)], fill=gem)
    # Torso & crown
    draw.polygon([(cx-54*sc+sway*0.2, cy-118*sc), (cx+54*sc+sway*0.2, cy-118*sc), (cx+62*sc, cy+45*sc), (cx-62*sc, cy+45*sc)], fill=ink)
    hx, hy = cx + sway * 0.4, cy - 178 * sc
    draw.ellipse([hx-46*sc, hy-48*sc, hx+46*sc, hy+48*sc], fill=ink)
    draw.polygon([(hx-44*sc, hy-38*sc), (hx, hy-125*sc), (hx+44*sc, hy-38*sc)], fill=ink)
    # Perforated gold filigree cutouts
    draw.polygon([(hx-22*sc, hy-50*sc), (hx, hy-102*sc), (hx+22*sc, hy-50*sc)], fill=gold)
    draw.ellipse([hx+14*sc, hy-10*sc, hx+26*sc, hy+2*sc], fill=gold)
    # Celestial bow silhouette
    bx = cx + 125 * sc + sway
    draw.arc([bx-75*sc, cy-210*sc, bx+75*sc, cy+90*sc], 275, 85, fill=ink, width=max(5, int(12*sc)))
    draw.line([(bx, cy-205*sc), (bx, cy+85*sc)], fill=gold, width=max(2, int(4*sc)))

def draw_embers(draw: ImageDraw.ImageDraw, t: float, count: int = 34) -> None:
    for i in range(count):
        seed = i * 83.17
        ex = (math.sin(seed) * 0.5 + 0.5) * WIDTH + math.sin(t * 1.8 + i) * 32.0
        ey = HEIGHT - ((t * (55 + (i % 5) * 20) + seed * 23) % (HEIGHT + 90))
        r = 2 + (i % 4)
        col = PALETTE["gold"] if i % 3 else PALETTE["cream"]
        draw.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)

def draw_caption(draw: ImageDraw.ImageDraw, speaker: str, text: str) -> None:
    if not text:
        return
    font = load_font(54)
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=4)
    tx = (WIDTH - (bbox[2] - bbox[0])) // 2
    ty = int(HEIGHT * 0.78)
    draw.text((tx, ty), text, font=font, fill=PALETTE["gold"], stroke_width=4, stroke_fill=PALETTE["ink"])

def render_frame(t: float, speaker: str = "NARRATOR", caption: str = "", jewel: str = "ruby", pan_x: float = 0.0) -> Image.Image:
    frame = render_backlit_parchment(t)
    draw = ImageDraw.Draw(frame, "RGB")
    # Layer 1 distant temple horizon
    by = int(HEIGHT * 0.72)
    draw.rectangle([0, by, WIDTH, HEIGHT], fill=PALETTE["charcoal"])
    draw_articulated_warrior(draw, cx=WIDTH * 0.46 - pan_x, cy=HEIGHT * 0.54, sc=1.18, t=t, jewel=jewel)
    draw_embers(draw, t)
    draw_caption(draw, speaker, caption)
    return frame
