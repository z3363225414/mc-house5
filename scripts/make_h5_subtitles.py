#!/usr/bin/env python3
"""Generate Friendly Bilibili Gamer-Style ASS + SRT subtitles for MC-House5 (De-AI Scheme B).
Drops permanent CCTV top-left dual badges — uses brief 2.8s crisp step tags only at scene entry!"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ass_time(t):
    t = max(0.0, float(t))
    h, m, s = int(t // 3600), int((t % 3600) // 60), int(t % 60)
    cs = int(round((t - math.floor(t)) * 100))
    if cs >= 100:
        cs = 0; s += 1
        if s >= 60: s = 0; m += 1
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def srt_time(t):
    t = max(0.0, float(t))
    h, m, s = int(t // 3600), int((t % 3600) // 60), int(t % 60)
    ms = int(round((t - math.floor(t)) * 1000))
    if ms >= 1000:
        ms = 0; s += 1
        if s >= 60: s = 0; m += 1
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


STEP_FLASH = {
    "h5_step1_3d": "第 1 步 · 立柱外扩 1 格",
    "h5_step2_3d": "第 2 步 · 圆石底座 + 立体窗",
    "h5_step3_3d": "第 3 步 · A 字挑檐大屋顶",
    "h5_step4_3d": "第 4 步 · 随机混搭做旧",
    "h5_step5_3d": "第 5 步 · 小路绿植 + 暖光灯笼",
}


def main(ep="mc-house5"):
    epdir = os.path.join(ROOT, ep)
    tl = json.load(open(os.path.join(epdir, "data", "timeline.json"), encoding="utf-8"))
    out_dir = os.path.join(epdir, "out")
    os.makedirs(out_dir, exist_ok=True)
    ass_lines = [
        "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        # Warm friendly Bilibili gaming UP subtitle: crisp warm white, bold dark espresso outline
        "Style: Narrator,Noto Sans CJK SC Bold,48,&H00F4FAFF,&H000000FF,&H0012161E,&H880A0C12,-1,0,0,0,100,100,1.0,0,1,3.8,1.5,2,88,88,48,1",
        # Brief 2.8s chapter flash (no permanent plastered documentary box!)
        "Style: StepTag,Noto Sans CJK SC Bold,36,&H0064E4FF,&H000000FF,&H0012161E,&HA00A0C12,-1,0,0,0,100,100,1.0,0,1,3.4,1.6,7,66,66,46,1",
        "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    srt_items = []
    for sc in tl["scenes"]:
        sid = sc["id"]
        if sid in STEP_FLASH:
            s0 = sc["start"] + 0.15
            s1 = min(sc["end"] - 0.2, s0 + 3.0)
            ass_lines.append(f"Dialogue: 1,{ass_time(s0)},{ass_time(s1)},StepTag,,0,0,0,,{{\\fad(220,300)}}{STEP_FLASH[sid]}")
    idx = 1
    for ln in tl.get("lines", []):
        st, et, txt = ln["start"], ln["end"], ln["sub"].strip()
        ass_lines.append(f"Dialogue: 2,{ass_time(st)},{ass_time(et)},Narrator,,0,0,0,,{{\\fad(60,60)}}{txt}")
        srt_items.append(f"{idx}\n{srt_time(st)} --> {srt_time(et)}\n{txt}\n")
        idx += 1
    ass_p = os.path.join(out_dir, "mc-house5.ass")
    srt_p = os.path.join(out_dir, "mc-house5-1080p60-完整.srt")
    open(ass_p, "w", encoding="utf-8").write("\n".join(ass_lines) + "\n")
    open(srt_p, "w", encoding="utf-8").write("\n".join(srt_items))
    print(f"[SUBS] Wrote {idx - 1} lines -> {ass_p} & {srt_p}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "mc-house5")
