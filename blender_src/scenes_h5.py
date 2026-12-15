"""All 6 Authentic Minecraft Block-by-Block Cabin Makeover 3D Scenes (MC-House5 · De-AI Scheme B):
  1. h5_hook_3d  - Side-by-Side Reveal: Ugly Flat 7x9 Starter Box (Left) -> Smooth Glide to Finished Golden-Hour Cabin (Right)!
  2. h5_step1_3d - Step 1: Four Corner Oak Log Pillars & Top Beams Pop Outward 1 Block Off Recessed Walls
  3. h5_step2_3d - Step 2: Cobblestone Base Foundation + Recessed Glass Panes + Inverted Stair Sills + Spruce Trapdoor Shutters
  4. h5_step3_3d - Step 3: Full Overhanging A-Frame Spruce Stair Roof + Under-Eave Inverted Stairs + Cobblestone Trim
  5. h5_step4_3d - Step 4: Random Texture Weathering (Mossy Cobble, Stone Bricks, Andesite, Stripped Oak) Close-Up
  6. h5_step5_3d - Step 5: Winding Grass Path, Oak Leaf Bushes, Flower Pots & Warm Golden-Sunset Lantern Glow!
"""
import math
import random
import bpy

from textures_ep11 import _make_img, _h, make_pbr_mat
from voxel_kit import (
    add_box, add_light, add_empty,
    set_world_sky, keyframe_steadicam,
)


def _crisp_pixel_mat(name, img, roughness=0.72, metallic=0.0, bump_strength=0.14,
                     coat=0.0, emission_color=None, emission_strength=0.0):
    mat = make_pbr_mat(
        name, img, roughness=roughness, metallic=metallic,
        bump_strength=bump_strength, coat=coat,
        emission_color=emission_color, emission_strength=emission_strength,
    )
    # Switch Image Texture nodes to 'Closest' for razor-sharp authentic 16x16 Minecraft pixels!
    if mat.use_nodes and mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type == 'TEX_IMAGE':
                n.interpolation = 'Closest'
    return mat


def build_h5_materials():
    def px_grass_top(x, y, s):
        n = _h(x, y, 1)
        return (0.26 + 0.08 * n, 0.56 + 0.12 * n, 0.16 + 0.05 * n, 1.0)

    def px_dirt(x, y, s):
        n = _h(x, y, 2)
        pebble = 0.72 if _h(x, y, 91) > 0.86 else 1.0
        return (0.44 * pebble + 0.08 * n, 0.30 * pebble + 0.06 * n, 0.19 * pebble + 0.04 * n, 1.0)

    def px_grass_path(x, y, s):
        n = _h(x, y, 3)
        return (0.64 + 0.10 * n, 0.54 + 0.08 * n, 0.30 + 0.06 * n, 1.0)

    def px_oak_planks(x, y, s):
        n = _h(x, y, 4)
        row = y // 4
        seam = 0.68 if (y % 4 == 0 or (row % 2 == 0 and x == 8) or (row % 2 == 1 and x == 0)) else 1.0
        grain = 0.94 + 0.12 * _h(x // 2, y, 14)
        return (0.64 * seam * grain + 0.04 * n, 0.49 * seam * grain + 0.03 * n, 0.28 * seam * grain + 0.02 * n, 1.0)

    def px_oak_log(x, y, s):
        n = _h(x, y, 5)
        stripe = 0.76 + 0.28 * _h(x, y // 2, 15)
        return (0.36 * stripe + 0.04 * n, 0.26 * stripe + 0.03 * n, 0.15 * stripe + 0.02 * n, 1.0)

    def px_stripped_oak(x, y, s):
        n = _h(x, y, 6)
        stripe = 0.90 + 0.16 * _h(x, y // 3, 16)
        return (0.72 * stripe + 0.03 * n, 0.57 * stripe + 0.03 * n, 0.34 * stripe + 0.02 * n, 1.0)

    def px_spruce_planks(x, y, s):
        n = _h(x, y, 7)
        row = y // 4
        seam = 0.64 if (y % 4 == 0 or (row % 2 == 0 and x == 9) or (row % 2 == 1 and x == 2)) else 1.0
        return (0.38 * seam + 0.04 * n, 0.24 * seam + 0.03 * n, 0.13 * seam + 0.02 * n, 1.0)

    def px_spruce_trapdoor(x, y, s):
        border = (x <= 1 or x >= 14 or y <= 1 or y >= 14)
        slat = (y in (5, 10))
        hinge = (x in (2, 3) and y in (3, 12))
        n = _h(x, y, 8)
        if hinge:
            return (0.20, 0.20, 0.22, 1.0)
        f = 0.78 if border else (0.58 if slat else 0.96)
        return (0.34 * f + 0.04 * n, 0.22 * f + 0.03 * n, 0.12 * f + 0.02 * n, 1.0)

    def px_cobble(x, y, s):
        n = _h(x, y, 9)
        mortar = (y % 4 == 0) or ((x + (y // 4) * 3) % 5 == 0)
        v = 0.24 if mortar else (0.44 + 0.18 * _h(x // 2, y // 2, 19) + 0.06 * n)
        return (v, v, v * 1.02, 1.0)

    def px_mossy_cobble(x, y, s):
        r, g, b, a = px_cobble(x, y, s)
        if _h(x // 2, y // 2, 29) > 0.58:
            return (r * 0.55 + 0.06, g * 0.72 + 0.24, b * 0.45 + 0.04, 1.0)
        return (r, g, b, a)

    def px_stone_brick(x, y, s):
        n = _h(x, y, 10)
        row = y // 8
        mortar = (y % 8 == 0) or (row == 0 and x == 0) or (row == 1 and x == 8)
        v = 0.26 if mortar else (0.48 + 0.09 * n)
        return (v, v, v * 1.03, 1.0)

    def px_andesite(x, y, s):
        n = _h(x, y, 11)
        v = 0.46 + 0.12 * n + 0.06 * _h(x // 2, y // 2, 31)
        return (v, v, v * 1.01, 1.0)

    def px_leaves(x, y, s):
        n = _h(x, y, 12)
        dark = 0.65 if _h(x, y, 42) < 0.28 else 1.0
        return (0.14 * dark + 0.05 * n, 0.44 * dark + 0.14 * n, 0.11 * dark + 0.04 * n, 1.0)

    def px_glass(x, y, s):
        frame = (x == 0 or x == 15 or y == 0 or y == 15)
        shine = ((x, y) in {(3, 12), (4, 11), (5, 10), (11, 5), (12, 4)})
        if frame:
            return (0.72, 0.86, 0.94, 1.0)
        if shine:
            return (0.94, 0.98, 1.0, 1.0)
        return (0.52, 0.74, 0.88, 1.0)

    def px_oak_door(x, y, s):
        border = (x <= 1 or x >= 14 or y <= 1 or y >= 14)
        handle = (x == 12 and y in (7, 8))
        panel = (x in (4, 11) or y == 8)
        if handle:
            return (0.22, 0.22, 0.24, 1.0)
        f = 0.72 if border else (0.80 if panel else 1.0)
        n = _h(x, y, 13)
        return (0.56 * f + 0.04 * n, 0.40 * f + 0.03 * n, 0.22 * f + 0.02 * n, 1.0)

    mats = {
        "grass": _crisp_pixel_mat("M_H5_Grass", _make_img("T_H5_Grass", 16, px_grass_top), roughness=0.78),
        "dirt": _crisp_pixel_mat("M_H5_Dirt", _make_img("T_H5_Dirt", 16, px_dirt), roughness=0.86),
        "path": _crisp_pixel_mat("M_H5_Path", _make_img("T_H5_Path", 16, px_grass_path), roughness=0.82),
        "oak": _crisp_pixel_mat("M_H5_Oak", _make_img("T_H5_Oak", 16, px_oak_planks), roughness=0.68),
        "oak_log": _crisp_pixel_mat("M_H5_OakLog", _make_img("T_H5_OakLog", 16, px_oak_log), roughness=0.80),
        "stripped_oak": _crisp_pixel_mat("M_H5_StrOak", _make_img("T_H5_StrOak", 16, px_stripped_oak), roughness=0.64),
        "spruce": _crisp_pixel_mat("M_H5_Spruce", _make_img("T_H5_Spruce", 16, px_spruce_planks), roughness=0.66),
        "trapdoor": _crisp_pixel_mat("M_H5_Trapdoor", _make_img("T_H5_Trapdoor", 16, px_spruce_trapdoor), roughness=0.62),
        "cobble": _crisp_pixel_mat("M_H5_Cobble", _make_img("T_H5_Cobble", 16, px_cobble), roughness=0.76),
        "mossy": _crisp_pixel_mat("M_H5_Mossy", _make_img("T_H5_Mossy", 16, px_mossy_cobble), roughness=0.78),
        "stone_brick": _crisp_pixel_mat("M_H5_StBrick", _make_img("T_H5_StBrick", 16, px_stone_brick), roughness=0.68),
        "andesite": _crisp_pixel_mat("M_H5_Andesite", _make_img("T_H5_Andesite", 16, px_andesite), roughness=0.74),
        "leaves": _crisp_pixel_mat("M_H5_Leaves", _make_img("T_H5_Leaves", 16, px_leaves), roughness=0.76),
        "glass": _crisp_pixel_mat("M_H5_Glass", _make_img("T_H5_Glass", 16, px_glass), roughness=0.10, metallic=0.15, coat=0.7),
        "warm_glass": _crisp_pixel_mat("M_H5_WarmGlass", _make_img("T_H5_WGlass", 16, px_glass), roughness=0.12,
                                       emission_color=(1.0, 0.72, 0.30), emission_strength=2.2),
        "door": _crisp_pixel_mat("M_H5_Door", _make_img("T_H5_Door", 16, px_oak_door), roughness=0.64),
        "iron_dark": make_pbr_mat("M_H5_Iron", None, base_color=(0.16, 0.18, 0.22, 1.0), roughness=0.35, metallic=0.85),
        "lantern_glow": make_pbr_mat("M_H5_LanternGlow", None, base_color=(1.0, 0.78, 0.28, 1.0), roughness=0.15,
                                     emission_color=(1.0, 0.68, 0.18), emission_strength=7.5),
        "pot": make_pbr_mat("M_H5_Pot", None, base_color=(0.56, 0.28, 0.18, 1.0), roughness=0.76),
        "poppy": make_pbr_mat("M_H5_Poppy", None, base_color=(0.90, 0.14, 0.12, 1.0), roughness=0.55),
        "dandelion": make_pbr_mat("M_H5_Dand", None, base_color=(0.98, 0.84, 0.12, 1.0), roughness=0.55),
        "cloud": make_pbr_mat("M_H5_Cloud", None, base_color=(0.98, 0.97, 0.95, 1.0), roughness=0.95,
                              emission_color=(0.95, 0.94, 0.92), emission_strength=0.18),
        "cobble_btn": make_pbr_mat("M_H5_Btn", None, base_color=(0.54, 0.56, 0.58, 1.0), roughness=0.72),
    }
    return mats


def _fresh_h5(dusk=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    col_w = bpy.data.collections.new("World")
    col_h = bpy.data.collections.new("Hero")
    col_l = bpy.data.collections.new("LightsCam")
    for c in (col_w, col_h, col_l):
        scene.collection.children.link(c)
    if dusk:
        set_world_sky(
            scene,
            horizon_col=(0.96, 0.48, 0.22),
            zenith_col=(0.12, 0.16, 0.38),
            strength=0.95,
            mist_start=24.0, mist_depth=120.0,
            mist_col=(0.58, 0.34, 0.24), mist_fac=0.22,
        )
    else:
        set_world_sky(
            scene,
            horizon_col=(0.64, 0.84, 0.99),
            zenith_col=(0.18, 0.46, 0.88),
            strength=1.18,
            mist_start=28.0, mist_depth=135.0,
            mist_col=(0.56, 0.76, 0.94), mist_fac=0.18,
        )
    return scene, col_w, col_h, col_l, build_h5_materials()


def _add_voxel_meadow(mats, col_w, dusk=False):
    # Lush sunlit grass meadow + stepped Minecraft rolling hills + oak trees + blocky clouds!
    add_box("MeadowMain", (0, 8, -0.5), (180, 180, 1.0), mats["grass"], col_w)
    # Stepped voxel hills in background (real MC terrace feel)
    hills = [
        (-26, 26, 20, 16, 3), (-24, 30, 14, 12, 5),
        (24, 28, 22, 18, 3), (27, 33, 15, 12, 6),
        (0, 42, 34, 18, 4), (4, 46, 22, 12, 7),
    ]
    for i, (hx, hy, hw, hd, hh) in enumerate(hills):
        add_box(f"Hill_{i}", (hx, hy, hh * 0.5), (hw, hd, hh), mats["grass"], col_w)
    # Classic blocky Minecraft Oak Trees framing the valley
    trees = [(-13, 8, 0), (-16, 16, 0), (14, 9, 0), (17, 18, 0), (-6, 22, 0), (9, 24, 0)]
    for i, (tx, ty, tz) in enumerate(trees):
        add_box(f"TreeTrunk_{i}", (tx, ty, tz + 2.0), (1.0, 1.0, 4.0), mats["oak_log"], col_w)
        add_box(f"TreeLeaf1_{i}", (tx, ty, tz + 4.5), (5.0, 5.0, 2.0), mats["leaves"], col_w)
        add_box(f"TreeLeaf2_{i}", (tx, ty, tz + 6.0), (3.0, 3.0, 1.0), mats["leaves"], col_w)
    # Iconic flat blocky Minecraft clouds floating high in sky!
    clouds = [(-22, 22, 18, 12, 6), (8, 30, 20, 16, 8), (28, 18, 19, 10, 6), (-4, 12, 21, 9, 5)]
    for i, (cx, cy, cz, cw, cd) in enumerate(clouds):
        add_box(f"Cloud_{i}", (cx, cy, cz), (cw, cd, 0.8), mats["cloud"], col_w)


def _add_lantern(name, x, y, z, mats, col, col_l=None, light_power=0.0):
    add_box(f"{name}_chain", (x, y, z + 0.42), (0.08, 0.08, 0.45), mats["iron_dark"], col)
    add_box(f"{name}_cap", (x, y, z + 0.16), (0.38, 0.38, 0.12), mats["iron_dark"], col)
    add_box(f"{name}_core", (x, y, z - 0.04), (0.34, 0.34, 0.34), mats["lantern_glow"], col)
    add_box(f"{name}_bot", (x, y, z - 0.24), (0.40, 0.40, 0.08), mats["iron_dark"], col)
    if col_l is not None and light_power > 0:
        add_light(f"{name}_pt", "POINT", (x, y, z - 0.30), light_power, (1.0, 0.70, 0.26), col_l, size=0.8)


def _add_flower_pot(name, x, y, z, flower_mat, mats, col):
    add_box(f"{name}_pot", (x, y, z + 0.18), (0.34, 0.34, 0.36), mats["pot"], col)
    add_box(f"{name}_stem", (x, y, z + 0.46), (0.08, 0.08, 0.28), mats["leaves"], col)
    add_box(f"{name}_flw", (x, y, z + 0.64), (0.24, 0.24, 0.22), flower_mat, col)


def _build_cabin(prefix, ox, oy, stage, mats, col, col_l=None, dusk=False):
    """Build the exact 7x9 Minecraft house at progression stage 0..5!
    Returns a dict of animated-group empties so individual scenes can animate blocks popping in!
    House local footprint: X in [-3..3] (width 7), Y in [-4..4] (depth 9), front faces -Y.
    """
    rng = random.Random(42)
    groups = {}

    def wall_mat(x, y, z):
        if stage >= 2 and z == 0:
            if stage >= 4:
                r = rng.random()
                if r < 0.26: return mats["mossy"]
                if r < 0.48: return mats["stone_brick"]
                if r < 0.64: return mats["andesite"]
            return mats["cobble"]
        if stage >= 4 and rng.random() < 0.24:
            return mats["stripped_oak"]
        return mats["oak"]

    # 1. Core 7x9 Walls (z=0..3, height 4 blocks), leaving door (x=0, y=-4, z=0..1) and windows!
    front_win_xs = (-2, 2)
    side_win_ys = (-2, -1, 1, 2)
    win_mat = mats["warm_glass"] if dusk else mats["glass"]
    for z in range(4):
        for x in range(-3, 4):
            for y in (-4, 4):
                # Corner slots skipped if stage==0? No, keep solid walls!
                if y == -4 and x == 0 and z in (0, 1):
                    continue  # Front door cutout
                if y == -4 and x in front_win_xs and z in (1, 2):
                    continue  # Front windows
                if y == 4 and x in (-1, 0, 1) and z in (1, 2):
                    continue  # Back window
                add_box(f"{prefix}_w_{x}_{y}_{z}", (ox + x, oy + y, z + 0.5), (1.0, 1.0, 1.0), wall_mat(x, y, z), col)
        for y in range(-3, 4):
            for x in (-3, 3):
                if y in side_win_ys and z in (1, 2):
                    continue  # Side windows
                add_box(f"{prefix}_sw_{x}_{y}_{z}", (ox + x, oy + y, z + 0.5), (1.0, 1.0, 1.0), wall_mat(x, y, z), col)

    # Interior floor & dark cozy interior backstop so windows look real
    add_box(f"{prefix}_floor", (ox, oy, 0.1), (6.8, 8.8, 0.2), mats["spruce"], col)
    # Front Door (recessed slightly)
    add_box(f"{prefix}_door", (ox, oy - 3.82, 1.0), (0.96, 0.18, 1.98), mats["door"], col)
    # Windows (Full flush glass blocks at stage 0-1, recessed thin glass panes at stage 2+!)
    g_thick = 0.20 if stage >= 2 else 0.96
    for wx in front_win_xs:
        add_box(f"{prefix}_fg_{wx}", (ox + wx, oy - 4.0, 2.0), (0.98, g_thick, 1.98), win_mat, col)
    for wx in (-1, 0, 1):
        add_box(f"{prefix}_bg_{wx}", (ox + wx, oy + 4.0, 2.0), (0.98, g_thick, 1.98), win_mat, col)
    for sx in (-3, 3):
        for wy in side_win_ys:
            add_box(f"{prefix}_sg_{sx}_{wy}", (ox + sx, oy + wy, 2.0), (g_thick, 0.98, 1.98), win_mat, col)

    # Flat ugly roof ONLY for stages 0..2!
    if stage < 3:
        add_box(f"{prefix}_flatroof", (ox, oy, 4.5), (7.0, 9.0, 1.0), mats["oak"], col)

    # STAGE 1+: Outset Oak Log Pillars (1 block OUTSIDE corners: x=+-4, y=+-5!) + Connecting Top Beams!
    if stage >= 1:
        g1 = add_empty(f"{prefix}_Step1", (ox, oy, 0), col)
        groups["step1"] = g1
        for px in (-4, 4):
            for py in (-5, 5):
                add_box(f"{prefix}_pil_{px}_{py}", (px, py, 2.5), (1.0, 1.0, 5.0), mats["oak_log"], col).parent = g1
        # Mid-side support pillars on long 9-block sides for rich framing
        for px in (-4, 4):
            add_box(f"{prefix}_mpil_{px}", (px, 0, 2.5), (1.0, 1.0, 5.0), mats["oak_log"], col).parent = g1
        # Horizontal top perimeter oak log beams at z=4.5
        for py in (-5, 5):
            add_box(f"{prefix}_hbeam_x_{py}", (0, py, 4.5), (9.0, 1.0, 1.0), mats["oak_log"], col).parent = g1
        for px in (-4, 4):
            add_box(f"{prefix}_hbeam_y_{px}", (px, 0, 4.5), (1.0, 11.0, 1.0), mats["oak_log"], col).parent = g1

    # STAGE 2+: 3D Windowsills (inverted oak stairs) + Spruce Trapdoor Shutters + Door Porch Step!
    if stage >= 2:
        g2 = add_empty(f"{prefix}_Step2", (ox, oy, 0), col)
        groups["step2"] = g2
        # Front window sills + shutters
        for wx in front_win_xs:
            add_box(f"{prefix}_fsill_{wx}", (wx, -4.62, 0.72), (1.2, 0.56, 0.44), mats["spruce"], col).parent = g2
            add_box(f"{prefix}_fshL_{wx}", (wx - 0.65, -4.56, 2.0), (0.22, 0.16, 1.96), mats["trapdoor"], col).parent = g2
            add_box(f"{prefix}_fshR_{wx}", (wx + 0.65, -4.56, 2.0), (0.22, 0.16, 1.96), mats["trapdoor"], col).parent = g2
            add_box(f"{prefix}_fhead_{wx}", (wx, -4.58, 3.12), (1.24, 0.44, 0.24), mats["spruce"], col).parent = g2
        # Side window sills + shutters
        for sx in (-3, 3):
            out = -1 if sx < 0 else 1
            for grp_y in (-1.5, 1.5):
                add_box(f"{prefix}_ssill_{sx}_{grp_y}", (sx + out * 0.62, grp_y, 0.72), (0.56, 2.2, 0.44), mats["spruce"], col).parent = g2
                add_box(f"{prefix}_ssh1_{sx}_{grp_y}", (sx + out * 0.56, grp_y - 1.15, 2.0), (0.16, 0.22, 1.96), mats["trapdoor"], col).parent = g2
                add_box(f"{prefix}_ssh2_{sx}_{grp_y}", (sx + out * 0.56, grp_y + 1.15, 2.0), (0.16, 0.22, 1.96), mats["trapdoor"], col).parent = g2
        # Front cobble porch step + awning
        add_box(f"{prefix}_step", (0, -4.85, 0.25), (2.4, 1.1, 0.5), mats["stone_brick"], col).parent = g2
        add_box(f"{prefix}_awning", (0, -4.9, 3.25), (2.6, 1.2, 0.34), mats["spruce"], col).parent = g2

    # STAGE 3+: Full Overhanging A-Frame Spruce Stair Roof (extending 1 block past pillars!) + Cobble Edge Trim + Gable Fill!
    if stage >= 3:
        g3 = add_empty(f"{prefix}_Step3", (ox, oy, 0), col)
        groups["step3"] = g3
        # Stepped A-frame roof rising from x=+-5 (z=4.2) up to ridge x=0 (z=9.2), spanning y in [-6..6] (13 blocks deep!)
        for step_i in range(6):
            z_step = 4.2 + step_i * 0.92
            x_off = 5.0 - step_i * 0.96
            for side in (-1, 1):
                if step_i == 5 and side == 1:
                    continue  # single ridge beam
                cx = 0.0 if step_i == 5 else side * x_off
                # Main spruce stair body across inner span y in [-5..5]
                add_box(f"{prefix}_rf_{step_i}_{side}", (cx, 0.0, z_step), (1.15, 11.2, 0.96), mats["spruce"], col).parent = g3
                # Cobblestone edge trim on front (y=-6) and back (y=6) gable overhang!
                for gy in (-5.95, 5.95):
                    trim_m = mats["mossy"] if (stage >= 4 and step_i % 2 == 1) else mats["cobble"]
                    add_box(f"{prefix}_rtrim_{step_i}_{side}_{gy}", (cx, gy, z_step + 0.06), (1.22, 1.05, 1.02), trim_m, col).parent = g3
                    # Under-eave inverted stair fill smoothing the sawtooth!
                    if step_i < 5:
                        add_box(f"{prefix}_runder_{step_i}_{side}_{gy}", (cx - side * 0.32, gy, z_step - 0.56), (0.68, 0.92, 0.58), mats["spruce"], col).parent = g3
        # Gable triangular oak-plank infill on front (y=-4) & back (y=4) + attic small window!
        for gy in (-4.0, 4.0):
            add_box(f"{prefix}_g1_{gy}", (0, gy, 5.5), (6.8, 0.95, 1.0), mats["oak"], col).parent = g3
            add_box(f"{prefix}_g2_{gy}", (0, gy, 6.5), (4.8, 0.95, 1.0), mats["oak"], col).parent = g3
            add_box(f"{prefix}_g3_{gy}", (0, gy, 7.5), (2.8, 0.95, 1.0), mats["oak"], col).parent = g3
            add_box(f"{prefix}_gwin_{gy}", (0, gy - (0.05 if gy < 0 else -0.05), 6.2), (1.0, 0.30, 1.2), win_mat, col).parent = g3
        # Cozy stone-brick chimney rising through right roof slope!
        add_box(f"{prefix}_chimney", (2.6, 1.5, 8.6), (1.4, 1.4, 3.8), mats["stone_brick"], col).parent = g3
        add_box(f"{prefix}_chimcap", (2.6, 1.5, 10.6), (1.7, 1.7, 0.35), mats["cobble"], col).parent = g3

    # STAGE 5: Winding Grass Path, Oak Leaf Bushes, Flower Pots, Hanging Warm Lanterns!
    if stage >= 5:
        g5 = add_empty(f"{prefix}_Step5", (ox, oy, 0), col)
        groups["step5"] = g5
        # Winding Grass Path & Coarse Dirt stepping stones from front door (-Y)
        path_pts = [(0, -6.0), (0.4, -7.2), (-0.3, -8.4), (-0.8, -9.6), (-0.2, -10.8), (0.6, -12.0)]
        for i, (px, py) in enumerate(path_pts):
            pm = mats["path"] if i % 3 != 1 else mats["dirt"]
            add_box(f"{prefix}_path_{i}", (px, py, 0.04), (1.6, 1.35, 0.10), pm, col).parent = g5
            if i % 2 == 0:
                add_box(f"{prefix}_peb_{i}", (px + 0.55, py - 0.25, 0.12), (0.28, 0.22, 0.10), mats["cobble_btn"], col).parent = g5
        # Lush Oak Leaf Bushes hugging the foundation corners
        bushes = [(-4.4, -4.6, 0.55, 1.3), (-3.5, -5.0, 0.45, 0.95), (4.4, -4.6, 0.55, 1.3),
                  (3.6, -5.1, 0.45, 1.0), (-4.6, 1.5, 0.55, 1.2), (4.6, -1.2, 0.55, 1.2)]
        for i, (bx, by, bz, bs) in enumerate(bushes):
            add_box(f"{prefix}_bush_{i}", (bx, by, bz), (bs, bs, bs * 0.95), mats["leaves"], col).parent = g5
        # Flower pots sitting right on the front windowsills!
        _add_flower_pot(f"{prefix}_flwL", ox - 2.0, oy - 4.62, 0.94, mats["poppy"], mats, col)
        _add_flower_pot(f"{prefix}_flwR", ox + 2.0, oy - 4.62, 0.94, mats["dandelion"], mats, col)
        # Warm glowing hanging Lanterns under the front porch & gable eaves!
        lp = 360.0 if dusk else 160.0
        _add_lantern(f"{prefix}_lanL", ox - 1.25, oy - 5.1, 2.75, mats, col, col_l, light_power=lp)
        _add_lantern(f"{prefix}_lanR", ox + 1.25, oy - 5.1, 2.75, mats, col, col_l, light_power=lp)
        _add_lantern(f"{prefix}_lanTop", ox, oy - 6.1, 7.6, mats, col, col_l, light_power=lp * 0.8)
        _add_lantern(f"{prefix}_lanSide", ox - 4.8, oy - 1.5, 3.6, mats, col, col_l, light_power=lp * 0.7)

    return groups


# ==============================================================================
# SCENE 1: h5_hook_3d — Left Ugly Flat Starter Box -> Smooth Glide to Right Pro Cabin!
# ==============================================================================
def build_h5_hook_3d(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_h5(dusk=False)
    _add_voxel_meadow(mats, col_w, dusk=False)
    # Left (-8.5, 0): Ugly Flat Oak Starter Box (stage 0)
    _build_cabin("BoxL", -8.5, 0.0, stage=0, mats=mats, col=col_h)
    # Right (+8.5, 0): Full Pro Masterpiece Cabin (stage 5, warm glowing lanterns!)
    _build_cabin("ProR", 8.5, 0.0, stage=5, mats=mats, col=col_h, col_l=col_l, dusk=False)

    add_light("DaySun", "SUN", (-22, -18, 28), 4.6, (1.0, 0.94, 0.80), col_l, size=3.0, rot=(0.76, -0.18, 0.62))

    # First 1.2s frames the Ugly Box clearly (also clean 'before.png' frame for cover!), then glides to Hero Pro Cabin!
    def cam_pos(u):
        if u < 0.25:
            p = u / 0.25
            return (-9.5 + p * 1.5, -15.0 + p * 0.6, 5.2)
        p = (u - 0.25) / 0.75
        p = p * p * (3 - 2 * p)
        return (-8.0 + p * 17.5, -14.4 - 4.0 * math.sin(p * math.pi), 5.2 + 1.8 * p)

    def cam_tgt(u):
        if u < 0.25:
            return (-8.5, 0.0, 2.4)
        p = (u - 0.25) / 0.75
        p = p * p * (3 - 2 * p)
        return (-8.5 + p * 17.0, 0.0, 2.4 + 1.8 * p)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 32.0 + 3.0 * u)
    return scene


# ==============================================================================
# SCENE 2: h5_step1_3d — Outset Oak Log Pillars Popping Outward 1 Block!
# ==============================================================================
def build_h5_step1_3d(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_h5(dusk=False)
    _add_voxel_meadow(mats, col_w)
    groups = _build_cabin("S1", 0.0, 0.0, stage=1, mats=mats, col=col_h)
    g1 = groups["step1"]
    add_light("DaySun", "SUN", (-20, -18, 26), 4.8, (1.0, 0.94, 0.80), col_l, size=2.8, rot=(0.78, -0.18, 0.65))

    # Animate Step 1 pillars & beams popping cleanly out from scale 0.01 -> 1.0 between u=0.22..0.42!
    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        if u < 0.22:
            sc = 0.001
            dz = -1.5
        elif u < 0.42:
            k = (u - 0.22) / 0.20
            k = 1.0 - (1.0 - k) ** 3
            sc = 0.001 + 0.999 * k
            dz = -1.5 * (1.0 - k)
        else:
            sc, dz = 1.0, 0.0
        g1.scale = (sc, sc, sc)
        g1.location = (0.0, 0.0, dz)
        g1.keyframe_insert("scale", frame=fr)
        g1.keyframe_insert("location", frame=fr)

    def cam_pos(u):
        ang = -2.15 + u * 0.95
        r = 16.5 - 2.0 * u
        return (math.cos(ang) * r, math.sin(ang) * r, 5.8 - 0.8 * u)

    def cam_tgt(u):
        return (0.0, 0.0, 2.6)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 34.0)
    return scene


# ==============================================================================
# SCENE 3: h5_step2_3d — Heavy Cobblestone Base + Recessed Windows + Shutters!
# ==============================================================================
def build_h5_step2_3d(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_h5(dusk=False)
    _add_voxel_meadow(mats, col_w)
    groups = _build_cabin("S2", 0.0, 0.0, stage=2, mats=mats, col=col_h)
    g2 = groups["step2"]
    add_light("DaySun", "SUN", (-20, -18, 26), 4.8, (1.0, 0.94, 0.80), col_l, size=2.8, rot=(0.78, -0.18, 0.65))

    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        if u < 0.35:
            sc = 0.001
        elif u < 0.55:
            k = (u - 0.35) / 0.20
            sc = 0.001 + 0.999 * (1.0 - (1.0 - k) ** 3)
        else:
            sc = 1.0
        g2.scale = (sc, sc, sc)
        g2.keyframe_insert("scale", frame=fr)

    def cam_pos(u):
        # Close-up hero angle sweeping across the front cobblestone base & shuttered windows!
        return (-7.5 + 14.0 * u, -13.5 + 2.5 * math.sin(u * math.pi), 3.6 + 1.0 * u)

    def cam_tgt(u):
        return (-1.5 + 3.0 * u, -3.5, 2.0)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 36.0)
    return scene


# ==============================================================================
# SCENE 4: h5_step3_3d — Overhanging A-Frame Spruce Stair Roof + Cobble Trim!
# ==============================================================================
def build_h5_step3_3d(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_h5(dusk=False)
    _add_voxel_meadow(mats, col_w)
    groups = _build_cabin("S3", 0.0, 0.0, stage=3, mats=mats, col=col_h)
    g3 = groups["step3"]
    add_light("DaySun", "SUN", (-20, -18, 26), 4.8, (1.0, 0.94, 0.80), col_l, size=2.8, rot=(0.76, -0.18, 0.62))

    # Roof descends cleanly onto the cabin between u=0.18..0.44!
    for fr in range(1, total_frames + 1, 2):
        u = (fr - 1) / max(1, total_frames - 1)
        if u < 0.18:
            dz, sc = 6.0, 0.001
        elif u < 0.44:
            k = (u - 0.18) / 0.26
            k = 1.0 - (1.0 - k) ** 3
            dz, sc = 6.0 * (1.0 - k), 0.35 + 0.65 * k
        else:
            dz, sc = 0.0, 1.0
        g3.location = (0.0, 0.0, dz)
        g3.scale = (sc, sc, sc)
        g3.keyframe_insert("location", frame=fr)
        g3.keyframe_insert("scale", frame=fr)

    def cam_pos(u):
        ang = -2.25 + u * 1.15
        r = 19.5 - 2.5 * u
        return (math.cos(ang) * r, math.sin(ang) * r, 7.6 + 2.4 * u)

    def cam_tgt(u):
        return (0.0, 0.0, 5.2)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 32.0 + 3.0 * u)
    return scene


# ==============================================================================
# SCENE 5: h5_step4_3d — Random Texture Weathering Close-Up (Mossy + Stone Brick + Stripped Oak)
# ==============================================================================
def build_h5_step4_3d(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_h5(dusk=False)
    _add_voxel_meadow(mats, col_w)
    _build_cabin("S4", 0.0, 0.0, stage=4, mats=mats, col=col_h)
    add_light("WarmSun", "SUN", (-22, -16, 20), 4.6, (1.0, 0.88, 0.68), col_l, size=2.8, rot=(0.92, -0.15, 0.68))

    def cam_pos(u):
        # Smooth architectural close-up tracking along front & side walls showing rich pixel weathering!
        ang = -2.55 + u * 1.35
        r = 12.2 + 2.5 * u
        return (math.cos(ang) * r, math.sin(ang) * r, 3.2 + 1.8 * u)

    def cam_tgt(u):
        return (0.0, -1.0, 2.6 + 0.8 * u)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 38.0 - 4.0 * u)
    return scene


# ==============================================================================
# SCENE 6: h5_step5_3d — Cozy Golden Sunset Lantern-Lit Masterpiece Reveal! (Hero 'after.png'!)
# ==============================================================================
def build_h5_step5_3d(total_frames):
    scene, col_w, col_h, col_l, mats = _fresh_h5(dusk=True)
    _add_voxel_meadow(mats, col_w, dusk=True)
    _build_cabin("S5", 0.0, 0.0, stage=5, mats=mats, col=col_h, col_l=col_l, dusk=True)
    # Warm golden-hour sunset sun casting long cozy shadows + glowing amber interior/lantern radiance!
    add_light("SunsetSun", "SUN", (-28, -10, 12), 4.2, (1.0, 0.56, 0.24), col_l, size=3.5, rot=(1.22, -0.12, 0.95))
    add_light("CozyFill", "POINT", (0.0, -7.5, 4.2), 480.0, (1.0, 0.68, 0.30), col_l, size=2.4)

    def cam_pos(u):
        # Starts near front garden path & flowers, pulls back into a sweeping golden-hour cinematic hero angle!
        ang = -1.95 + u * 0.72
        r = 12.5 + 6.5 * u
        return (math.cos(ang) * r, math.sin(ang) * r, 2.8 + 4.4 * u)

    def cam_tgt(u):
        return (0.0, -0.5, 3.2 + 1.2 * u)

    keyframe_steadicam(scene, col_l, total_frames, cam_pos, cam_tgt, lens_fn=lambda u: 34.0 - 2.0 * u)
    return scene


SCENE_BUILDERS = {
    "h5_hook_3d": build_h5_hook_3d,
    "h5_step1_3d": build_h5_step1_3d,
    "h5_step2_3d": build_h5_step2_3d,
    "h5_step3_3d": build_h5_step3_3d,
    "h5_step4_3d": build_h5_step4_3d,
    "h5_step5_3d": build_h5_step5_3d,
}
