#!/usr/bin/env python3
"""Render 1920x1080 native 60fps AUTHENTIC MINECRAFT IN-GAME GUI 2D Blueprints (MC-House5 · De-AI Scheme B):
  1. h5_blueprint_2d - Classic #C6C6C6 Minecraft GUI Window: Flat Starter Box (x) vs 1-Block Recessed Wall + 1-Block Overhang Roof (v)
  2. h5_recap_2d     - Classic Minecraft Crafting-Table / Inventory-Slot 5-Step Makeover Cheat Sheet!
ZERO dark neon cyber-AI templates — 100% warm, authentic Minecraft stone-bevel GUI & pixel block swatches!
"""
import argparse
import math
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 60

FONT_PATHS = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
]
FONT_CACHE = {}


def get_font(size):
    if size in FONT_CACHE:
        return FONT_CACHE[size]
    for p in FONT_PATHS:
        if os.path.exists(p):
            try:
                f = ImageFont.truetype(p, size)
                FONT_CACHE[size] = f
                return f
            except Exception:
                pass
    f = ImageFont.load_default()
    FONT_CACHE[size] = f
    return f


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease(u):
    u = clamp(u)
    return u * u * (3.0 - 2.0 * u)


def draw_mc_dirt_bg(d, t):
    """Authentic Minecraft menu dark-oak/dirt tiled backdrop (classic options/crafting screen feel!)."""
    tile = 64
    oy = int((t * 10) % tile)
    for y in range(-tile, H + tile, tile):
        for x in range(0, W + tile, tile):
            # Subtle warm Minecraft dirt/plank brick pattern
            h = ((x // tile) * 31 + (y // tile) * 17) % 5
            base_r, base_g, base_b = 58 + h * 3, 41 + h * 2, 28 + h * 2
            d.rectangle((x, y + oy, x + tile, y + oy + tile), fill=(base_r, base_g, base_b, 255))
            d.rectangle((x + 6, y + oy + 8, x + 22, y + oy + 20), fill=(base_r - 9, base_g - 7, base_b - 5, 255))
            d.rectangle((x + 36, y + oy + 36, x + 52, y + oy + 48), fill=(base_r + 7, base_g + 5, base_b + 3, 255))
            d.rectangle((x, y + oy, x + tile, y + oy + 2), fill=(44, 30, 20, 255))


def draw_mc_window(d, rect, bg=(198, 198, 198), border=4):
    """Classic Minecraft GUI beveled stone panel (#C6C6C6 + #FFFFFF top-left + #555555 bottom-right + #000000 outline)."""
    x0, y0, x1, y1 = rect
    d.rectangle((x0 - 4, y0 - 4, x1 + 4, y1 + 4), fill=(24, 24, 24, 255))
    d.rectangle((x0, y0, x1, y1), fill=(bg[0], bg[1], bg[2], 255))
    # Top & Left bright highlight bevel
    d.rectangle((x0, y0, x1, y0 + border), fill=(252, 252, 252, 255))
    d.rectangle((x0, y0, x0 + border, y1), fill=(252, 252, 252, 255))
    # Bottom & Right shadow bevel
    d.rectangle((x0, y1 - border, x1, y1), fill=(85, 85, 85, 255))
    d.rectangle((x1 - border, y0, x1, y1), fill=(85, 85, 85, 255))


def draw_mc_slot(d, rect, bg=(139, 139, 139)):
    """Classic Minecraft inset inventory slot (#373737 top-left shadow + #FFFFFF bottom-right highlight)."""
    x0, y0, x1, y1 = rect
    d.rectangle((x0, y0, x1, y1), fill=(bg[0], bg[1], bg[2], 255))
    d.rectangle((x0, y0, x1, y0 + 3), fill=(55, 55, 55, 255))
    d.rectangle((x0, y0, x0 + 3, y1), fill=(55, 55, 55, 255))
    d.rectangle((x0, y1 - 3, x1, y1), fill=(245, 245, 245, 255))
    d.rectangle((x1 - 3, y0, x1, y1), fill=(245, 245, 245, 255))


def draw_block(d, x, y, sz, kind):
    """Draw a crisp iconic Minecraft block swatch at (x, y) with pixel-art detail."""
    palettes = {
        "oak": ((176, 138, 79), (144, 108, 58), (194, 158, 98)),
        "log": ((104, 78, 46), (72, 52, 28), (124, 96, 58)),
        "cobble": ((124, 124, 128), (84, 84, 88), (156, 156, 160)),
        "mossy": ((108, 132, 92), (68, 106, 56), (144, 146, 148)),
        "spruce": ((108, 70, 38), (76, 48, 24), (128, 86, 48)),
        "glass": ((166, 214, 236), (118, 178, 208), (242, 250, 255)),
        "lantern": ((52, 56, 66), (255, 198, 72), (255, 242, 170)),
        "leaves": ((62, 134, 48), (40, 96, 30), (92, 168, 68)),
        "grass": ((82, 156, 52), (128, 92, 58), (108, 182, 70)),
    }
    c0, c1, c2 = palettes.get(kind, ((150, 150, 150), (100, 100, 100), (190, 190, 190)))
    d.rectangle((x, y, x + sz, y + sz), fill=c0, outline=(36, 36, 36))
    if kind in ("oak", "spruce"):
        for k in (1, 2, 3):
            ly = y + sz * k // 4
            d.line([(x + 1, ly), (x + sz - 1, ly)], fill=c1, width=2)
    elif kind == "log":
        for k in (1, 2, 3):
            lx = x + sz * k // 4
            d.line([(lx, y + 1), (lx, y + sz - 1)], fill=c1, width=2)
    elif kind in ("cobble", "mossy"):
        d.rectangle((x + 4, y + 4, x + sz // 2 - 2, y + sz // 2 - 2), fill=c2, outline=c1)
        d.rectangle((x + sz // 2, y + 6, x + sz - 4, y + sz // 2), fill=c1)
        d.rectangle((x + 6, y + sz // 2 + 2, x + sz - 6, y + sz - 4), fill=c2, outline=c1)
    elif kind == "lantern":
        p = sz // 5
        d.rectangle((x + p, y + p, x + sz - p, y + sz - p), fill=c1, outline=(30, 30, 34), width=2)
        d.rectangle((x + p * 2, y + p * 2, x + sz - p * 2, y + sz - p * 2), fill=c2)
    elif kind == "grass":
        d.rectangle((x + 1, y + sz // 3, x + sz - 1, y + sz - 1), fill=c1)
        d.rectangle((x + 1, y + 1, x + sz - 1, y + sz // 3), fill=c0)
    elif kind == "glass":
        d.line([(x + 6, y + sz - 8), (x + sz - 8, y + 6)], fill=c2, width=3)


def draw_stair_block(d, x, y, sz, kind, flip_x=False, inverted=False):
    """Draw a stepped Minecraft stair silhouette (normal or upside-down under-eave stair!)."""
    palettes = {"spruce": ((108, 70, 38), (64, 40, 20)), "cobble": ((132, 132, 136), (76, 76, 80))}
    fill_c, edge_c = palettes.get(kind, ((110, 72, 40), (60, 38, 20)))
    h = sz // 2
    if not inverted:
        # Full bottom half + half top
        d.rectangle((x, y + h, x + sz, y + sz), fill=fill_c, outline=edge_c, width=2)
        if not flip_x:
            d.rectangle((x + h, y, x + sz, y + h), fill=fill_c, outline=edge_c, width=2)
        else:
            d.rectangle((x, y, x + h, y + h), fill=fill_c, outline=edge_c, width=2)
    else:
        # Upside-down stair: full top half + half bottom!
        d.rectangle((x, y, x + sz, y + h), fill=fill_c, outline=edge_c, width=2)
        if not flip_x:
            d.rectangle((x + h, y + h, x + sz, y + sz), fill=fill_c, outline=edge_c, width=2)
        else:
            d.rectangle((x, y + h, x + h, y + sz), fill=fill_c, outline=edge_c, width=2)


# ==============================================================================
# BOARD 1: h5_blueprint_2d — Authentic Minecraft GUI Side-Elevation Blueprint!
# ==============================================================================
def render_h5_blueprint_2d(img, d, t, dur):
    draw_mc_dirt_bg(d, t)
    u = t / max(0.1, dur)

    # Outer classic #C6C6C6 Minecraft GUI Window!
    draw_mc_window(d, (88, 48, W - 88, 916))
    d.text((126, 72), "建筑工作台 · 侧面剖面蓝图（一眼看懂为什么不丑）", font=get_font(40), fill=(42, 42, 46, 255))
    d.text((W - 430, 82), "生存可直接抄作业", font=get_font(28), fill=(36, 122, 56, 255))

    # Left Inset Slot: Ugly Flat Box Cross-Section (x)
    draw_mc_slot(d, (124, 146, 896, 868), bg=(226, 224, 218))
    d.rectangle((128, 150, 892, 206), fill=(186, 52, 46, 255))
    d.text((156, 162), "× 常见火柴盒：柱墙齐平 + 平顶封死", font=get_font(30), fill=(255, 252, 248, 255))

    # Draw 2D pixel grid of Ugly Flat Starter Box (6 wide x 5 tall)
    bs = 52
    gx0, gy0 = 354, 676
    a1 = ease((u - 0.04) / 0.14)
    if a1 > 0.05:
        for col_i in range(6):
            for row_i in range(5):
                bx = gx0 + col_i * bs
                by = gy0 - row_i * bs
                if row_i == 4:
                    draw_block(d, bx, by, bs, "oak")
                elif col_i in (0, 5):
                    draw_block(d, bx, by, bs, "oak")
                elif col_i in (2, 3) and row_i in (1, 2):
                    draw_block(d, bx, by, bs, "glass")
                else:
                    draw_block(d, bx, by, bs, "oak")
        # Grass ground line
        for col_i in range(-1, 7):
            draw_block(d, gx0 + col_i * bs, gy0 + bs, bs, "grass")
        # Red problem callout
        d.rounded_rectangle((158, 766, 862, 840), radius=8, fill=(246, 214, 212, 255), outline=(186, 52, 46, 255), width=3)
        d.text((186, 786), "问题：整面全平没影子、屋顶没轮廓 → 像一块方砖头", font=get_font(26), fill=(154, 30, 26, 255))

    # Right Inset Slot: Pro Overhang + Recessed Wall Cross-Section (v)
    draw_mc_slot(d, (928, 146, W - 124, 868), bg=(224, 232, 224))
    d.rectangle((932, 150, W - 128, 206), fill=(42, 138, 66, 255))
    d.text((960, 162), "√ 脱胎换骨公式：墙缩 1 格 + 檐探 1 格 + 倒放楼梯", font=get_font(30), fill=(252, 255, 252, 255))

    # Draw Pro Cabin Side Elevation (8 wide: outer pillars + recessed wall + overhanging A-roof + inverted stairs!)
    rx0, ry0 = 1172, 676
    a2 = ease((u - 0.22) / 0.16)
    if a2 > 0.05:
        # Ground grass
        for ci in range(-2, 10):
            draw_block(d, rx0 + ci * bs, ry0 + bs, bs, "grass")
        # Recessed inner wall (cols 1..6, rows 0..3)
        for ci in range(1, 7):
            for ri in range(4):
                kind = "mossy" if (ri == 0 and ci in (2, 5)) else ("cobble" if ri == 0 else "oak")
                if ci in (3, 4) and ri in (1, 2):
                    kind = "glass"
                draw_block(d, rx0 + ci * bs, ry0 - ri * bs, bs, kind)
        # Outset oak log pillars on cols 0 & 7!
        if u > 0.30:
            for ci in (0, 7):
                for ri in range(5):
                    draw_block(d, rx0 + ci * bs, ry0 - ri * bs, bs, "log")
        # Overhanging A-Frame Roof (cols -1 .. 8!) + Inverted under-eave stairs!
        if u > 0.46:
            # Left slope rising from col -1 up to col 3
            for s in range(5):
                bx = rx0 + (-1 + s) * bs
                by = ry0 - (4 + s) * bs
                draw_stair_block(d, bx, by, bs, "spruce", flip_x=False, inverted=False)
                if s < 4 and u > 0.62:
                    draw_stair_block(d, bx + bs, by, bs, "spruce", flip_x=True, inverted=True)
            # Right slope rising from col 8 up to col 4
            for s in range(5):
                bx = rx0 + (8 - s) * bs
                by = ry0 - (4 + s) * bs
                draw_stair_block(d, bx, by, bs, "spruce", flip_x=True, inverted=False)
                if s < 4 and u > 0.62:
                    draw_stair_block(d, bx - bs, by, bs, "spruce", flip_x=False, inverted=True)
            # Lantern hanging cleanly under BOTH left and right eaves!
            if u > 0.70:
                draw_block(d, rx0 - bs + 10, ry0 - 3 * bs + 8, 32, "lantern")
                draw_block(d, rx0 + 8 * bs + 10, ry0 - 3 * bs + 8, 32, "lantern")

        # Callout annotations (clean Minecraft dark-ink labels, zero overlap!)
        if u > 0.38:
            d.rounded_rectangle((952, 560, 1136, 638), radius=8, fill=(255, 246, 206, 255), outline=(186, 126, 24, 255), width=3)
            d.text((968, 572), "立柱外扩 1 格", font=get_font(23), fill=(116, 70, 10, 255))
            d.text((968, 604), "墙体退后造影", font=get_font(20), fill=(86, 58, 22, 255))
        if u > 0.56:
            d.rounded_rectangle((1574, 260, 1776, 362), radius=8, fill=(214, 246, 222, 255), outline=(38, 132, 62, 255), width=3)
            d.text((1590, 274), "屋檐外探 1 格", font=get_font(24), fill=(24, 96, 44, 255))
            d.text((1590, 312), "+ 底下倒放楼梯", font=get_font(22), fill=(36, 112, 54, 255))
        # Bottom takeaway bar
        d.rounded_rectangle((960, 766, W - 156, 840), radius=8, fill=(212, 244, 220, 255), outline=(42, 138, 66, 255), width=3)
        d.text((990, 786), "记住这三笔：立柱外扩 + 屋檐出挑 + 倒放补锯齿，盖啥都好看！", font=get_font(26), fill=(22, 92, 42, 255))


# ==============================================================================
# BOARD 2: h5_recap_2d — Authentic Minecraft Inventory-Slot 5-Step Cheat Sheet!
# ==============================================================================
def render_h5_recap_2d(img, d, t, dur):
    draw_mc_dirt_bg(d, t)
    u = t / max(0.1, dur)

    draw_mc_window(d, (96, 48, W - 96, 916))
    d.text((134, 72), "火柴盒改造 · 五步随身速查表（直接截图存相册！）", font=get_font(40), fill=(40, 40, 46, 255))
    d.text((W - 360, 82), "新手 5 分钟抄作业", font=get_font(27), fill=(36, 122, 56, 255))

    rows = [
        ("01", "log", "骨架凸出来", "四角橡木原木柱 + 顶梁全部往外扩 1 格，墙面退进去立刻有立体光影"),
        ("02", "cobble", "下重上轻 + 立体窗", "底层换圆石托底；整玻璃换玻璃板 + 倒放楼梯窗台 + 云杉活板门百叶窗"),
        ("03", "spruce", "屋檐探出去", "A 字云杉楼梯屋顶四面外探 1 格，檐底倒放楼梯去锯齿 + 圆石包边"),
        ("04", "mossy", "随机混搭做旧", "圆石里随便掺苔石、石砖、安山岩；橡木墙里掺去皮原木，消除塑料感"),
        ("05", "lantern", "氛围加呼吸感", "门口铺草径小路、墙根堆树叶灌木、窗台放花盆、屋檐挂暖光灯笼"),
    ]
    for i, (num, blk, title, desc) in enumerate(rows):
        fa = ease((u - (0.04 + i * 0.08)) / 0.12)
        if fa <= 0.02:
            continue
        y = 148 + i * 124
        draw_mc_slot(d, (134, y, W - 134, y + 106), bg=(228, 224, 214))
        # Authentic Minecraft square item slot with actual pixel block icon!
        draw_mc_slot(d, (152, y + 15, 228, y + 91), bg=(139, 139, 139))
        draw_block(d, 162, y + 25, 56, blk)
        # Step badge + crisp dark-ink text
        d.rounded_rectangle((250, y + 24, 326, y + 82), radius=8, fill=(56, 134, 68, 255))
        d.text((266, y + 34), num, font=get_font(30), fill=(252, 255, 252, 255))
        d.text((348, y + 34), title, font=get_font(30), fill=(36, 36, 40, 255))
        d.text((642, y + 38), desc, font=get_font(25), fill=(66, 64, 60, 255))

    # Warm wooden-sign style genuine interaction footer
    fa_c = ease((u - 0.45) / 0.14)
    if fa_c > 0.02:
        draw_mc_slot(d, (134, 782, W - 134, 882), bg=(146, 108, 66))
        d.rectangle((142, 790, W - 142, 874), outline=(92, 64, 36, 255), width=3)
        d.text((196, 814), "你平常生存是老老实实盖火柴盒，还是直接挖山洞住到通关？评论区聊聊！",
               font=get_font(33), fill=(255, 250, 232, 255))


BOARD_RENDERERS = {
    "h5_blueprint_2d": render_h5_blueprint_2d,
    "h5_recap_2d": render_h5_recap_2d,
}


def render_board_video(board_id, duration, out_mp4):
    fn = BOARD_RENDERERS[board_id]
    n_frames = max(60, int(round(duration * FPS)))
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "11",
        "-pix_fmt", "yuv420p", "-video_track_timescale", "15360",
        out_mp4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for fi in range(n_frames):
        t = fi / FPS
        img = Image.new("RGBA", (W, H), (54, 38, 26, 255))
        d = ImageDraw.Draw(img, "RGBA")
        fn(img, d, t, duration)
        proc.stdin.write(img.convert("RGB").tobytes())
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed ({rc}) for {board_id}")
    print(f"[2D BOARD] {board_id}: {n_frames} frames ({duration:.2f}s) -> {out_mp4}", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--board", required=True, choices=list(BOARD_RENDERERS.keys()))
    p.add_argument("--duration", type=float, required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args()
    render_board_video(args.board, args.duration, args.out)


if __name__ == "__main__":
    main()
