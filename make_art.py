#!/usr/bin/env python3
"""Generate sprites and an arena background for Murim Arena.

Run from the project root:   python tools/make_art.py
Needs Pillow:                pip install pillow

Writes:
  assets/images/background.png
  assets/images/player/{idle,walk,jump,attack,block,hit,ko}.png
  assets/images/enemy/{...same...}.png

If murim/config.py can be imported, the background is drawn at your exact
WIDTH x HEIGHT and the floor is placed to match GROUND_Y.
Otherwise it falls back to 1280 x 720 with GROUND_Y = 600
(override: python tools/make_art.py WIDTH HEIGHT GROUND_Y).
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

SS = 4            # supersampling factor for smooth edges
FRAME = 256       # sprite frame size (square)
GROUND = 250      # y of the floor line inside a frame
OUTLINE = (18, 12, 16, 255)

PALETTES = {
    "player": dict(skin=(236, 192, 152), gi=(190, 40, 50), gi2=(138, 24, 34),
                   pants=(32, 32, 44), belt=(240, 235, 220), shoe=(26, 22, 22),
                   hair=(20, 16, 16), band=(240, 235, 220), style="band"),
    "enemy": dict(skin=(226, 180, 140), gi=(46, 92, 188), gi2=(30, 62, 136),
                  pants=(58, 58, 70), belt=(232, 190, 60), shoe=(26, 22, 22),
                  hair=(18, 18, 26), band=None, style="knot"),
}


# ----------------------------------------------------------------- helpers
def fk(p, ang, ln):
    """Point reached from p, going ln at ang degrees (0 = down, + = forward)."""
    a = math.radians(ang)
    return (p[0] + math.sin(a) * ln, p[1] + math.cos(a) * ln)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def limb(d, pts, width, color):
    for a, b in zip(pts, pts[1:]):
        d.line([a, b], fill=color, width=width)
    r = width / 2
    for p in pts:
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)


# --------------------------------------------------------------- the figure
def figure(pal, pose):
    """Draw one fighter facing right on a transparent (FRAME*SS)^2 canvas."""
    S = SS
    img = Image.new("RGBA", (FRAME * S, FRAME * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    sc = lambda p: (p[0] * S, p[1] * S)

    def leg_pts(hip, ang):
        knee = fk(hip, ang[0], 48)
        ankle = fk(knee, ang[1], 48)
        return [hip, knee, ankle]

    lean = pose.get("lean", 0)
    tilt = pose.get("tilt", 0)
    sway = pose.get("sway", 4)
    maxy = max(leg_pts((128, 0), pose["fl"])[2][1],
               leg_pts((128, 0), pose["bl"])[2][1])
    hip = (128, GROUND - 7 - maxy - pose.get("lift", 0))
    shoulder = (hip[0] + lean, hip[1] - 58)
    head = (shoulder[0] + lean * 0.25 + tilt, shoulder[1] - 27)

    def arm_pts(ang):
        elbow = fk(shoulder, ang[0], 36)
        hand = fk(elbow, ang[1], 34)
        return [shoulder, elbow, hand]

    def draw_arm(ang, dark):
        s, e, h = arm_pts(ang)
        gi = pal["gi2"] if dark else pal["gi"]
        skin = shade(pal["skin"], 0.88) if dark else pal["skin"]
        limb(d, [sc(s), sc(e)], 19 * S, gi)
        limb(d, [sc(e), sc(h)], 14 * S, skin)
        r = 8 * S
        hx, hy = sc(h)
        d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=skin)

    def draw_leg(ang, dark):
        h, k, a = leg_pts(hip, ang)
        col = shade(pal["pants"], 0.75) if dark else pal["pants"]
        limb(d, [sc(h), sc(k), sc(a)], 23 * S, col)
        toe = (a[0] + 15, a[1] + 1)
        limb(d, [sc((a[0] - 2, a[1] + 1)), sc(toe)], 13 * S, pal["shoe"])

    draw_arm(pose["ba"], True)
    draw_leg(pose["bl"], True)

    # torso, belt and collar
    limb(d, [sc(hip), sc(shoulder)], 36 * S, pal["gi"])
    nb = (shoulder[0] + 2, shoulder[1] - 8)
    limb(d, [sc((hip[0] - 18, hip[1] - 6)), sc((hip[0] + 18, hip[1] - 6))],
         10 * S, pal["belt"])
    d.line([sc((nb[0] - 8, nb[1])), sc((hip[0] + lean * 0.4 + 2, hip[1] - 22))],
           fill=pal["gi2"], width=4 * S)
    d.line([sc((nb[0] + 10, nb[1])), sc((hip[0] + lean * 0.4 + 2, hip[1] - 22))],
           fill=pal["gi2"], width=4 * S)
    # belt knot tails
    limb(d, [sc((hip[0] - 14, hip[1] - 4)), sc((hip[0] - 22, hip[1] + 14))],
         6 * S, pal["belt"])

    draw_leg(pose["fl"], False)

    # head
    hr = 17
    cx, cy = head
    d.ellipse([(cx - hr) * S, (cy - hr) * S, (cx + hr) * S, (cy + hr) * S],
              fill=pal["skin"])
    d.pieslice([(cx - hr - 1) * S, (cy - hr - 2) * S,
                (cx + hr + 1) * S, (cy + hr) * S], 180, 360, fill=pal["hair"])
    if pal["style"] == "knot":
        d.ellipse([(cx - 9) * S, (cy - hr - 13) * S, (cx + 5) * S, (cy - hr + 1) * S],
                  fill=pal["hair"])
    else:
        by = cy - 5
        d.line([sc((cx - hr, by)), sc((cx + hr, by))], fill=pal["band"], width=7 * S)
        limb(d, [sc((cx - hr, by)), sc((cx - hr - 16, by + sway)),
                 sc((cx - hr - 30, by + sway * 1.6 + 4))], 5 * S, pal["band"])
        limb(d, [sc((cx - hr, by + 1)), sc((cx - hr - 12, by + sway + 8)),
                 sc((cx - hr - 24, by + sway * 1.6 + 14))], 5 * S, pal["band"])
    # face
    d.ellipse([(cx + 6) * S, (cy + 1) * S, (cx + 11) * S, (cy + 6) * S], fill=(30, 20, 20))
    d.line([sc((cx + 3, cy - 3)), sc((cx + 14, cy - 1))], fill=(30, 20, 20), width=2 * S)

    draw_arm(pose["fa"], False)

    joints = dict(hand=arm_pts(pose["fa"])[2], shoulder=shoulder, head=head)
    return img, joints


def finalize(fig, fx=None, shadow=True):
    """Add soft ground shadow + dark outline + optional effects, downscale."""
    S = SS
    canvas = Image.new("RGBA", fig.size, (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", fig.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([(128 - 54) * S, (GROUND - 6) * S,
                                    (128 + 54) * S, (GROUND + 3) * S],
                                   fill=(0, 0, 0, 95))
        canvas = Image.alpha_composite(canvas, sh.filter(ImageFilter.GaussianBlur(3 * S)))
    grown = fig.split()[3].filter(ImageFilter.MaxFilter(4 * S + 1))
    ol = Image.new("RGBA", fig.size, OUTLINE)
    ol.putalpha(grown)
    canvas = Image.alpha_composite(canvas, ol)
    canvas = Image.alpha_composite(canvas, fig)
    if fx is not None:
        canvas = Image.alpha_composite(canvas, fx)
    return canvas.resize((FRAME, FRAME), Image.LANCZOS)


def overlay():
    img = Image.new("RGBA", (FRAME * SS, FRAME * SS), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


# --------------------------------------------------------------- the poses
def idle_pose(i):
    b = [0, 1, 2, 1][i]
    return dict(lean=4, fa=(70 + b * 3, 160 - b * 2), ba=(50, 170 + b),
                fl=(28 + b * 2, 2), bl=(-24 - b * 2, -10), sway=3 + b * 3)


WALK = [
    ((30, 5), (-30, -45)), ((8, -20), (-12, -5)),
    ((-30, -45), (30, 5)), ((-8, -5), (8, -20)),
]


def walk_pose(i):
    fl, bl = WALK[i]
    swing = [12, 0, -12, 0][i]
    return dict(lean=7, fa=(65 + swing, 150), ba=(48 - swing, 160),
                fl=fl, bl=bl, sway=[4, 8, 4, 0][i])


def jump_pose():
    return dict(lean=4, lift=48, fa=(105, 168), ba=(75, 150),
                fl=(78, -48), bl=(34, -72), sway=10)


def attack_pose(i):
    reach = [(78, 108), (88, 91), (88, 90), (72, 128)][i]
    lean = [8, 15, 16, 8][i]
    return dict(lean=lean, fa=reach, ba=(40, 172), fl=(48, 12), bl=(-38, -20),
                sway=[6, 12, 12, 6][i])


def block_pose():
    return dict(lean=-2, fa=(55, 176), ba=(40, 168), fl=(36, 10), bl=(-30, -16),
                sway=2)


def hit_pose():
    return dict(lean=-14, tilt=-8, fa=(24, 8), ba=(-28, -18), fl=(10, 0),
                bl=(-26, -12), sway=14)


def ko_pose():
    return dict(lean=0, fa=(14, 6), ba=(-10, -6), fl=(6, 0), bl=(-6, 0), sway=0)


# ----------------------------------------------------------- build sprites
def frame_for(pal, state, i):
    if state == "idle":
        fig, _ = figure(pal, idle_pose(i))
        return finalize(fig)
    if state == "walk":
        fig, _ = figure(pal, walk_pose(i))
        return finalize(fig)
    if state == "jump":
        fig, _ = figure(pal, jump_pose())
        return finalize(fig, shadow=False)
    if state == "attack":
        fig, j = figure(pal, attack_pose(i))
        fx = None
        if i in (1, 2):
            fx, fd = overlay()
            hx, hy = j["hand"]
            for dy in (-14, 0, 14):
                fd.line([(hx - 26) * SS, (hy + dy) * SS, (hx - 92) * SS, (hy + dy * 1.3) * SS],
                        fill=(255, 255, 255, 170), width=3 * SS)
            fd.arc([(hx - 34) * SS, (hy - 48) * SS, (hx + 34) * SS, (hy + 48) * SS],
                   -65, 65, fill=(255, 245, 200, 230), width=6 * SS)
        return finalize(fig, fx)
    if state == "block":
        fig, j = figure(pal, block_pose())
        fx, fd = overlay()
        sx, sy = j["shoulder"]
        fd.arc([(sx + 6) * SS, (sy - 62) * SS, (sx + 80) * SS, (sy + 62) * SS],
               -60, 60, fill=(130, 195, 255, 215), width=7 * SS)
        return finalize(fig, fx)
    if state == "hit":
        fig, j = figure(pal, hit_pose())
        fx, fd = overlay()
        sx, sy = j["shoulder"]
        cx, cy = sx + 34, sy + 6
        pts = []
        for k in range(16):
            r = 26 if k % 2 == 0 else 11
            a = math.pi * 2 * k / 16
            pts.append(((cx + r * math.cos(a)) * SS, (cy + r * math.sin(a)) * SS))
        fd.polygon(pts, fill=(255, 235, 120, 235), outline=(255, 255, 255, 255))
        return finalize(fig, fx)
    if state == "ko":
        fig, _ = figure(pal, ko_pose())
        rot = fig.rotate(90, resample=Image.BICUBIC)
        l, t, r, b = rot.split()[3].getbbox()
        canvas = Image.new("RGBA", rot.size, (0, 0, 0, 0))
        dx = (FRAME * SS - (r - l)) // 2 - l
        dy = GROUND * SS - 6 * SS - b
        canvas.paste(rot, (dx, dy), rot)
        return finalize(canvas)
    raise ValueError(state)


STATE_FRAMES = {"idle": 4, "walk": 4, "jump": 1, "attack": 4,
                "block": 1, "hit": 1, "ko": 1}


def build_sprites(out_dir):
    for name, pal in PALETTES.items():
        folder = os.path.join(out_dir, name)
        os.makedirs(folder, exist_ok=True)
        for state, n in STATE_FRAMES.items():
            strip = Image.new("RGBA", (FRAME * n, FRAME), (0, 0, 0, 0))
            for i in range(n):
                strip.paste(frame_for(pal, state, i), (i * FRAME, 0))
            strip.save(os.path.join(folder, state + ".png"))


# --------------------------------------------------------------- background
def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def ridge(rnd, W, base, amp, seed):
    ph = [rnd.random() * 6.28 for _ in range(4)]
    pts = []
    for x in range(0, W + 8, 8):
        t = x / W
        y = (math.sin(t * 5 + ph[0]) * 0.5 + math.sin(t * 11 + ph[1]) * 0.3
             + math.sin(t * 23 + ph[2]) * 0.15 + math.sin(t * 41 + ph[3]) * 0.05)
        pts.append((x, base - amp * (y + 1) / 2))
    return pts


def pagoda(d, cx, base_y, s, color):
    w = 150 * s
    y = base_y
    for tier in range(5):
        h = 44 * s
        d.rectangle([cx - w * 0.34, y - h, cx + w * 0.34, y], fill=color)
        yb, yt = y - h, y - h - 26 * s
        d.polygon([(cx - w / 2 - 24 * s, yb - 14 * s), (cx - w / 2 + 8 * s, yb + 2 * s),
                   (cx + w / 2 - 8 * s, yb + 2 * s), (cx + w / 2 + 24 * s, yb - 14 * s),
                   (cx + w / 2 - 14 * s, yb - 18 * s), (cx + 9 * s, yt),
                   (cx - 9 * s, yt), (cx - w / 2 + 14 * s, yb - 18 * s)], fill=color)
        y = yt + 8 * s
        w *= 0.8
    d.line([(cx, y - 4 * s), (cx, y - 46 * s)], fill=color, width=max(2, int(4 * s)))


def glow(img, center, radius, color, strength):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse([center[0] - radius, center[1] - radius,
                                   center[0] + radius, center[1] + radius],
                                  fill=color + (strength,))
    layer = layer.filter(ImageFilter.GaussianBlur(radius * 0.6))
    return Image.alpha_composite(img, layer)


def make_background(W, H, G):
    rnd = random.Random(7)
    floor_top = G - 70
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    top, mid, low = (18, 14, 44), (118, 52, 94), (238, 152, 112)
    for y in range(floor_top):
        t = y / floor_top
        d.line([(0, y), (W, y)],
               fill=lerp(top, mid, t / 0.6) if t < 0.6 else lerp(mid, low, (t - 0.6) / 0.4))
    for _ in range(150):
        x, y = rnd.randrange(W), rnd.randrange(int(floor_top * 0.5))
        b, r = rnd.randint(150, 255), rnd.choice([1, 1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 10)))
    img = img.convert("RGBA")

    mx, my, mr = int(W * 0.72), int(floor_top * 0.3), int(H * 0.11)
    img = glow(img, (mx, my), mr * 2, (255, 225, 170), 150)
    d = ImageDraw.Draw(img)
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(252, 236, 205))
    for cx, cy, cr in ((-0.3, -0.2, 0.22), (0.25, 0.1, 0.3), (-0.1, 0.4, 0.16)):
        d.ellipse([mx + cx * mr - cr * mr, my + cy * mr - cr * mr,
                   mx + cx * mr + cr * mr, my + cy * mr + cr * mr], fill=(236, 216, 186))

    for base, amp, col in ((floor_top - 60, floor_top * 0.30, (74, 44, 96)),
                           (floor_top - 20, floor_top * 0.22, (48, 30, 72)),
                           (floor_top + 4, floor_top * 0.14, (30, 20, 50))):
        pts = ridge(rnd, W, base, amp, 0)
        d.polygon([(0, floor_top + 6)] + pts + [(W, floor_top + 6)], fill=col)
    pagoda(d, int(W * 0.22), floor_top + 4, H / 720 * 0.95, (22, 14, 36))
    pagoda(d, int(W * 0.84), floor_top + 4, H / 720 * 0.6, (30, 18, 46))

    mist = Image.new("RGBA", img.size, (0, 0, 0, 0))
    md = ImageDraw.Draw(mist)
    for k in range(60):
        a = int(110 * (1 - k / 60))
        md.line([(0, floor_top - k), (W, floor_top - k)], fill=(235, 190, 190, a // 3))
    img = Image.alpha_composite(img, mist)
    d = ImageDraw.Draw(img)

    # stone courtyard
    f0, f1 = (110, 100, 108), (50, 44, 56)
    for y in range(floor_top, H):
        d.line([(0, y), (W, y)], fill=lerp(f0, f1, (y - floor_top) / (H - floor_top)))
    vx, vy = W / 2, floor_top - 260
    line_col = (38, 32, 46)
    for xb in range(-2 * W, 3 * W, 150):
        xt = vx + (xb - vx) * (floor_top - vy) / (H - vy)
        d.line([(xt, floor_top), (xb, H)], fill=line_col, width=2)
    n = 9
    for k in range(1, n):
        y = floor_top + (H - floor_top) * (k / n) ** 1.7
        d.line([(0, y), (W, y)], fill=line_col, width=2)
    d.line([(0, floor_top), (W, floor_top)], fill=(170, 150, 150), width=3)

    ring = Image.new("RGBA", img.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rx, ry = int(W * 0.34), 40
    rd.ellipse([W / 2 - rx, G - ry, W / 2 + rx, G + ry], outline=(225, 190, 120, 190), width=4)
    rd.ellipse([W / 2 - rx + 18, G - ry + 7, W / 2 + rx - 18, G + ry - 7],
               outline=(225, 190, 120, 90), width=2)
    img = Image.alpha_composite(img, ring)

    # pillars + lanterns on both sides
    d = ImageDraw.Draw(img)
    for side in (0, 1):
        px = int(W * 0.045) if side == 0 else int(W * 0.955)
        pw = int(W * 0.036)
        d.rectangle([px - pw, 0, px + pw, floor_top + 40], fill=(132, 28, 36))
        d.rectangle([px - pw, 0, px - pw + pw // 2, floor_top + 40], fill=(168, 40, 46))
        d.rectangle([px - pw - 8, 0, px + pw + 8, 18], fill=(48, 30, 30))
        d.rectangle([px - pw - 8, floor_top + 36, px + pw + 8, floor_top + 52], fill=(48, 30, 30))
        lx = px + (pw + 40 if side == 0 else -(pw + 40))
        ly = int(H * 0.17)
        d.line([(lx, 0), (lx, ly - 30)], fill=(40, 28, 28), width=3)
        img = glow(img, (lx, ly), 60, (255, 160, 60), 170)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([lx - 20, ly - 30, lx + 20, ly + 30], radius=14, fill=(232, 96, 40))
        d.line([(lx - 20, ly), (lx + 20, ly)], fill=(150, 50, 24), width=2)
        d.line([(lx, ly - 30), (lx, ly + 30)], fill=(150, 50, 24), width=2)
        d.rectangle([lx - 12, ly - 36, lx + 12, ly - 30], fill=(40, 28, 28))
        d.rectangle([lx - 12, ly + 30, lx + 12, ly + 36], fill=(40, 28, 28))

    # darken the top so the health bars and text stay readable
    scrim = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(160):
        sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * (1 - y / 160) ** 1.5)))
    img = Image.alpha_composite(img, scrim)

    # soft vignette
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rectangle([W * 0.06, H * 0.06, W * 0.94, H * 0.94], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(min(W, H) * 0.12))
    dark = Image.new("RGBA", img.size, (0, 0, 0, 95))
    dark.putalpha(mask.point(lambda v: int((255 - v) * 95 / 255)))
    img = Image.alpha_composite(img, dark)
    return img.convert("RGB")


# --------------------------------------------------------------------- main
def settings():
    if len(sys.argv) == 4:
        return int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    sys.path.insert(0, os.getcwd())
    try:
        from murim import config
        return config.WIDTH, config.HEIGHT, int(config.GROUND_Y)
    except Exception:
        return 1280, 720, 600


def main():
    out = os.path.join("assets", "images")
    os.makedirs(out, exist_ok=True)
    W, H, G = settings()
    print(f"Background {W}x{H}, floor line at y={G}")
    make_background(W, H, G).save(os.path.join(out, "background.png"))
    build_sprites(out)
    print("Done. Files are in", out)


if __name__ == "__main__":
    main()
