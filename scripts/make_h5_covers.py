#!/usr/bin/env python3
"""Generate Real Diagonal BEFORE -> AFTER Split-Screen Bilibili Covers (16:9 & 4:3) in Cloud!
Zero robotic twin-pill templates — pure Before (Ugly Starter Box) -> After (Sunset Lantern Cabin) visual shock!"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

FONT_PATHS = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
]


def get_font(sz):
    for p in FONT_PATHS:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def crop_fill(im, w, h):
    bw, bh = im.size
    tar = w / h
    if bw / bh > tar:
        nw = int(bh * tar); x0 = (bw - nw) // 2; im = im.crop((x0, 0, x0 + nw, bh))
    else:
        nh = int(bw / tar); y0 = (bh - nh) // 2; im = im.crop((0, y0, bw, y0 + nh))
    return im.resize((w, h), Image.Resampling.LANCZOS)


def draw_stroke_text(d, pos, text, font, fill, stroke=(14, 10, 8, 250), sw=6):
    x, y = pos
    for dx in (-sw, -sw // 2, 0, sw // 2, sw):
        for dy in (-sw, -sw // 2, 0, sw // 2, sw):
            if dx != 0 or dy != 0:
                d.text((x + dx, y + dy), text, font=font, fill=stroke)
    d.text((x, y), text, font=font, fill=fill)


def build_split_cover(before_png, after_png, out_png, w, h):
    im_b = crop_fill(Image.open(before_png).convert("RGBA"), w, h)
    im_a = crop_fill(Image.open(after_png).convert("RGBA"), w, h)

    # Diagonal split mask: Left side = Ugly Starter Box, Right side = Sunset Pro Cabin!
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    x_top = int(w * 0.52)
    x_bot = int(w * 0.44)
    md.polygon([(x_top, 0), (w, 0), (w, h), (x_bot, h)], fill=255)
    comp = Image.composite(im_a, im_b, mask)

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")

    # Subtle bottom dark gradient so bold title pops cleanly without hiding the houses
    for y in range(int(h * 0.62), h):
        f = max(0.0, (y - h * 0.62) / (h * 0.38))
        d.line([(0, y), (w, y)], fill=(12, 10, 8, int(218 * (f ** 1.15))))

    # Crisp diagonal golden-white divider slash
    d.line([(x_top, 0), (x_bot, h)], fill=(18, 14, 10, 255), width=16)
    d.line([(x_top, 0), (x_bot, h)], fill=(255, 226, 98, 255), width=8)

    # Bold central "→" arrow badge right across the slash (instant Before -> After read!)
    cx, cy = int(w * 0.48), int(h * 0.44)
    r = int(h * 0.068)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(242, 168, 28, 250), outline=(255, 252, 240, 255), width=6)
    # Draw crisp right-pointing arrow polygon inside circle
    aw = int(r * 0.56)
    ah = int(r * 0.24)
    d.polygon([
        (cx - aw, cy - ah), (cx + int(aw * 0.1), cy - ah), (cx + int(aw * 0.1), cy - int(r * 0.50)),
        (cx + aw, cy), (cx + int(aw * 0.1), cy + int(r * 0.50)), (cx + int(aw * 0.1), cy + ah),
        (cx - aw, cy + ah),
    ], fill=(255, 252, 242, 255))

    # Minimal authentic corner labels (NOT SaaS pills — clean bold outlined gamer tags!)
    f_tag = get_font(int(h * 0.052))
    draw_stroke_text(d, (int(w * 0.036), int(h * 0.042)), "改造前", f_tag, fill=(255, 118, 106, 255), sw=5)
    tb_r = d.textbbox((0, 0), "5步改完!", font=f_tag)
    draw_stroke_text(d, (w - int(w * 0.036) - (tb_r[2] - tb_r[0]), int(h * 0.042)),
                     "5步改完!", f_tag, fill=(116, 255, 152, 255), sw=5)

    # Huge punchy Bilibili headline anchored cleanly at bottom center!
    f_big = get_font(int(h * 0.118))
    f_sub = get_font(int(h * 0.048))
    title = "火柴盒变大神木屋！"
    sub = "不用复杂模组 · 记住这 5 招直接抄作业"
    tb1 = d.textbbox((0, 0), title, font=f_big)
    tb2 = d.textbbox((0, 0), sub, font=f_sub)
    draw_stroke_text(d, ((w - (tb1[2] - tb1[0])) // 2, int(h * 0.695)), title, f_big, fill=(255, 224, 72, 255), sw=7)
    draw_stroke_text(d, ((w - (tb2[2] - tb2[0])) // 2, int(h * 0.858)), sub, f_sub, fill=(252, 252, 248, 255), sw=4)

    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    Image.alpha_composite(comp, ov).convert("RGB").save(out_png, quality=96)
    print(f"[COVER] {w}x{h} -> {out_png}")


def main():
    before_png, after_png, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
    build_split_cover(before_png, after_png, os.path.join(out_dir, "cover.png"), 1920, 1080)
    build_split_cover(before_png, after_png, os.path.join(out_dir, "cover-4x3.png"), 1440, 1080)


if __name__ == "__main__":
    main()
