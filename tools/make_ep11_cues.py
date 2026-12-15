#!/usr/bin/env python3
"""Minecraft Building Foley & Cozy Cheer-Score Cues Builder for MC-House5."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(ep):
    epdir = os.path.join(ROOT, ep)
    tl = json.load(open(os.path.join(epdir, "data", "timeline.json"), encoding="utf-8"))
    cues = []
    # Cozy upbeat cheer-music arrangements (warm, friendly MC builder channel vibe!)
    moods = ["bloom", "beyond", "chain", "beyond", "chain", "beyond", "peak", "outro"]

    def add(t, sfx, scene, name=None):
        item = {"t": round(float(t), 3), "sfx": sfx, "scene": scene}
        if name:
            item["name"] = name
        cues.append(item)

    n = len(tl["scenes"])
    for idx, sc in enumerate(tl["scenes"]):
        sid = sc["id"]
        t0, t1 = float(sc["start"]), float(sc["end"])
        dur = max(1.0, t1 - t0)
        mood = "outro" if idx == n - 1 else moods[min(idx, len(moods) - 2)]
        add(max(0.15, t0 + 0.08), "score", sid, mood)

        if idx > 0:
            add(max(0.0, t0 - 0.10), "whoosh", sid)

        if sid == "h5_hook_3d":
            add(t0 + 0.6, "pluck", sid)
            add(t0 + dur * 0.42, "ding", sid)
        elif sid in ("h5_step1_3d", "h5_step2_3d", "h5_step3_3d", "h5_step4_3d"):
            # Authentic rhythmic Minecraft block-placement sound bursts as blocks animate in!
            add(t0 + 0.35, "pop", sid)
            for k in range(5):
                add(t0 + 2.2 + k * 0.34, "place", sid)
            add(t0 + dur * 0.55, "place", sid)
            add(t0 + dur * 0.58, "place", sid)
            add(t0 + dur * 0.62, "ding", sid)
        elif sid == "h5_blueprint_2d":
            add(t0 + 0.35, "click", sid)
            add(t0 + dur * 0.45, "pop", sid)
            add(t0 + dur * 0.78, "ding", sid)
        elif sid == "h5_step5_3d":
            # Lantern placement + cozy golden sunset reveal sparkle!
            for k in range(4):
                add(t0 + 1.8 + k * 0.40, "place", sid)
            add(t0 + dur * 0.55, "ding", sid)
            add(t0 + dur * 0.68, "confetti", sid)
        elif sid == "h5_recap_2d":
            add(t0 + 0.3, "pluck", sid)
            add(t0 + dur * 0.5, "pop", sid)

    cues.sort(key=lambda c: c["t"])
    out_p = os.path.join(epdir, "data", "cues.json")
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    with open(out_p, "w", encoding="utf-8") as f:
        json.dump(cues, f, ensure_ascii=False, indent=1)
    print(f"[CUES] Generated {len(cues)} cozy MC building cues -> {out_p}")


if __name__ == "__main__":
    main(sys.argv[1])
