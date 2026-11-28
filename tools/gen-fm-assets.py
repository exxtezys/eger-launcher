#!/usr/bin/env python3
"""Generate FancyMenu assets for Eger 1939 - paper, buttons, brass, stamp, bg.

The menu background is the 1939 reception room. The window shows an animated
ruined industrial district: broken skyline, smoke, embers and a red banner.
Everything is kept low-contrast so the paper UI stays readable on top.
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "src", "main", "resources", "config", "fancymenu", "assets")
THEME = os.path.join(ROOT, "theme", "scene.png")
os.makedirs(ASSETS, exist_ok=True)

random.seed(1939)

def hex_rgba(h, a=255):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

CREAM = hex_rgba("#F5E8C6")
CREAM_D = hex_rgba("#E8D7AE")
PAPER = hex_rgba("#EFE0C0")
INK = hex_rgba("#211812")
ACCENT = hex_rgba("#8B2E22")
ACCENT_H = hex_rgba("#A63B2C")
BRASS = hex_rgba("#C9A96E")
BRASS_D = hex_rgba("#8A7248")
MUTED = hex_rgba("#A88866")
DARK = hex_rgba("#2A2018")

def noise(img, amt=12, alpha=False):
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            p = px[x, y]
            n = random.randint(-amt, amt)
            if alpha:
                px[x, y] = (max(0, min(255, p[0]+n)), max(0, min(255, p[1]+n)),
                            max(0, min(255, p[2]+n)), p[3])
            else:
                px[x, y] = (max(0, min(255, p[0]+n)), max(0, min(255, p[1]+n)),
                            max(0, min(255, p[2]+n)))
    return img

def paper_texture(w, h, base_col=PAPER, edge_dark=True):
    img = Image.new("RGBA", (w, h), base_col)
    draw = ImageDraw.Draw(img, "RGBA")
    for i in range(0, h, 4):
        a = random.randint(3, 8)
        draw.line((0, i, w, i), fill=(180, 160, 130, a))
    for i in range(0, w, 6):
        a = random.randint(2, 6)
        draw.line((i, 0, i, h), fill=(180, 160, 130, a))
    # very soft age spots, close to the paper colour so they do not read as blobs
    for _ in range(max(2, (w*h)//120000)):
        cx, cy = random.randint(0, w), random.randint(0, h)
        r = random.randint(12, 32)
        for rr in range(r, 0, -2):
            a = int(9*(1-rr/r))
            draw.ellipse((cx-rr, cy-rr, cx+rr, cy+rr), fill=(202, 178, 140, a))
    img = noise(img, 6, alpha=True)
    if edge_dark:
        v = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        vd = ImageDraw.Draw(v)
        for i in range(30):
            a = int(40*(1-i/30))
            vd.rectangle((i, i, w-i, h-i), outline=(80, 60, 40, a))
        img = Image.alpha_composite(img, v)
    return img

def make_button(w, h, normal=True):
    bg = ACCENT if normal else ACCENT_H
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, "RGBA")
    draw.rectangle((0, 0, w-1, h-1), fill=bg)
    border = BRASS if normal else hex_rgba("#E0C080")
    draw.rectangle((0, 0, w-1, h-1), outline=border)
    draw.rectangle((1, 1, w-2, h-2), outline=(border[0], border[1], border[2], 120))
    draw.line((2, 2, w-3, 2), fill=(255, 230, 180, 50))
    draw.line((2, h-3, w-3, h-3), fill=(0, 0, 0, 40))
    img = noise(img, 6, alpha=True)
    return img

def make_brass_strip(w, h):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, "RGBA")
    for x in range(w):
        t = x/max(1, w-1)
        g = int(160 + 60*math.sin(t*math.pi))
        r = min(255, int(g*1.05))
        g2 = min(255, int(g*0.88))
        b = min(255, int(g*0.55))
        draw.line((x, 0, x, h), fill=(r, g2, b, 255))
    draw.line((0, 0, w, 0), fill=(255, 235, 190, 200))
    draw.line((0, h-1, w, h-1), fill=(60, 40, 20, 180))
    for rx in range(12, w-12, max(40, w//8)):
        draw.ellipse((rx-3, h//2-3, rx+3, h//2+3), fill=(90, 70, 40, 220))
        draw.ellipse((rx-2, h//2-2, rx+2, h//2+2), fill=(200, 170, 110, 220))
    return noise(img, 5, alpha=True)

def make_stamp(size=128):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, "RGBA")
    cx, cy = size//2, size//2
    r = size//2 - 6
    for i in range(4):
        draw.ellipse((cx-r+i, cy-r+i, cx+r-i, cy+r-i), outline=(139, 46, 34, 200-i*30))
    r2 = r-10
    draw.ellipse((cx-r2, cy-r2, cx+r2, cy+r2), outline=(139, 46, 34, 140))
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
        font2 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 10)
    except Exception:
        font = ImageFont.load_default()
        font2 = font
    draw.text((cx, cy-8), "ЕГЕРЬ", fill=(139, 46, 34, 210), font=font, anchor="mm")
    draw.text((cx, cy+12), "1939", fill=(139, 46, 34, 170), font=font2, anchor="mm")
    for _ in range(200):
        x, y = random.randint(0, size-1), random.randint(0, size-1)
        if img.getpixel((x, y))[3] > 0:
            img.putpixel((x, y), (0, 0, 0, 0))
    return img.rotate(-12, expand=False, resample=Image.BICUBIC)

# ---------------------------------------------------------------------------
# Background: reception room with an animated ruined district behind the glass
# ---------------------------------------------------------------------------

def lerp(a, b, t):
    return a + (b-a)*t

def lerp_rgb(c1, c2, t):
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))

def clamp(x, a=0, b=255):
    return max(a, min(b, int(x)))

def vgrad(w, h, stops):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    stops = sorted(stops)
    for y in range(h):
        t = y/(h-1)
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                tt = (t-t0)/max(1e-6, (t1-t0))
                d.line((0, y, w, y), fill=lerp_rgb(c0, c1, tt))
                break
    return img

def window_scene(w, h, f, N):
    """Ruined industrial view, local coordinates of the window glass."""
    img = vgrad(w, h, [
        (0.00, (7, 9, 15)),
        (0.42, (18, 20, 28)),
        (0.64, (44, 28, 26)),
        (0.80, (78, 42, 28)),
        (1.00, (30, 20, 18)),
    ])
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(1939)

    # moon
    mx, my, mr = 31, 29, 11
    for r in range(mr+6, 0, -1):
        a = int(22*(1-r/(mr+6)))
        d.ellipse((mx-r, my-r, mx+r, my+r), fill=(232, 224, 198, a))
    d.ellipse((mx-mr, my-mr, mx+mr, my+mr), fill=(232, 224, 198, 255))
    for cx, cy, cr in [(-4, -3, 3), (3, 2, 2), (-1, 5, 1)]:
        d.ellipse((mx+cx-cr, my+cy-cr, mx+cx+cr, my+cy+cr), fill=(198, 188, 164, 255))

    # stars
    for i in range(58):
        sx = rnd.randint(0, w-1)
        sy = rnd.randint(0, int(h*0.62))
        tw = 0.45 + 0.55*math.sin(f*0.7 + i*1.9)
        a = int(70*tw)
        d.point((sx, sy), fill=(220, 214, 194, a))

    # far skyline
    base = int(h*0.78)
    x = -8
    while x < w+10:
        bw = rnd.randint(12, 30)
        bh = rnd.randint(18, 48)
        top = base-bh
        d.rectangle((x, top, x+bw, base+8), fill=(14, 13, 15, 255))
        # jagged broken roof
        pts = [(x, top)]
        rx = x
        while rx < x+bw:
            step = rnd.randint(3, 8)
            pts.append((min(x+bw, rx+step), top-rnd.randint(0, 9)))
            rx += step
        pts += [(x+bw, top+4), (x, top+4)]
        d.polygon(pts, fill=(14, 13, 15, 255))
        # chimney
        if rnd.random() < 0.45:
            cx = x + rnd.randint(2, max(3, bw-6))
            ch = rnd.randint(8, 20)
            d.rectangle((cx, top-ch, cx+3, top+2), fill=(12, 11, 13, 255))
        x += bw + rnd.randint(1, 5)

    # near ruin on the right: broken facade with a few lit windows
    fx0, fy0 = int(w*0.58), int(h*0.30)
    d.polygon([(fx0, fy0+16), (fx0+12, fy0), (fx0+34, fy0+7), (fx0+50, fy0-6),
               (w, fy0+4), (w, h), (fx0-4, h)], fill=(18, 16, 16, 255))
    d.polygon([(fx0+16, fy0+8), (fx0+34, fy0+2), (fx0+50, fy0+12),
               (fx0+52, fy0+30), (fx0+16, fy0+34)], fill=(10, 9, 10, 230))
    for row in range(3):
        for col in range(4):
            wx = fx0 + 6 + col*13
            wy = fy0 + 16 + row*15
            if rnd.random() < 0.22:
                fl = 0.45 + 0.55*math.sin(f*0.19 + wx*0.1 + wy*0.07)
                d.rectangle((wx, wy, wx+5, wy+7), fill=(232, 130, 40, int(190*fl)))
            else:
                d.rectangle((wx, wy, wx+5, wy+7), fill=(8, 7, 8, 220))

    # red banner on the ruin, small and worn
    bx, by = int(w*0.78), int(h*0.22)
    wave = f*0.42
    bw, bh = 17, 26
    left, right = [], []
    for i in range(bh+1):
        t = i/bh
        xo = int(2.2*math.sin(wave + t*2.6))
        tear = 0 if i < bh-6 else int((i-(bh-6))*0.8)
        left.append((bx+xo, by+i))
        right.append((bx+bw+xo-int(2*t)-tear, by+i))
    d.polygon(left + right[::-1], fill=(148, 26, 32, 240))
    for k in range(1, 4):
        xx = bx + int(bw*k/4)
        xo = int(2.2*math.sin(wave + k*0.5))
        d.line((xx+xo, by+2, xx+xo-1, by+bh-2), fill=(82, 12, 16, 90), width=1)
    d.rectangle((bx-1, by-2, bx+bw+1, by), fill=(52, 38, 30, 255))
    # tiny gold star
    sx, sy = bx+8, by+9
    sp = []
    for si in range(10):
        ang = math.radians(-90 + si*36)
        rr = 4 if si % 2 == 0 else 1.8
        sp.append((sx + rr*math.cos(ang), sy + rr*math.sin(ang)))
    d.polygon(sp, fill=(222, 184, 82, 230))

    # smoke plumes, low alpha and narrow so they never become a fog wall
    for sx, sy, sr in [(int(w*0.20), base-6, 5), (int(w*0.36), base-12, 6),
                       (int(w*0.52), base-4, 4), (int(w*0.72), base-18, 5)]:
        for p in range(5):
            tt = ((f/N) + p*0.19 + (sx % 7)*0.01) % 1.0
            px = sx + int(10*math.sin(tt*2.2 + sx*0.03) + tt*9)
            py = sy - int(tt*46)
            pr = int(sr*(0.5 + tt*0.9))
            a = int(24*(1-tt)**1.5)
            d.ellipse((px-pr, py-int(pr*0.7), px+pr, py+int(pr*0.7)),
                      fill=(104, 96, 88, a))

    # fire glow near the base of the left ruin
    gx, gy = int(w*0.28), base-2
    for r in range(34, 0, -3):
        t = r/34
        a = int(26*(1-t)**1.7)
        d.ellipse((gx-r, gy-int(r*0.45), gx+r, gy+int(r*0.45)),
                  fill=(220, 92, 30, a))

    # embers drifting up
    for i in range(22):
        ex = (rnd.randint(0, w-1) + f*1.1 + i*7) % w
        ey = (base - 8 - (f*1.9 + i*11) % (base+6))
        fl = 0.35 + 0.65*math.sin(f*0.9 + i*2.1)
        r = 0.7 + (i % 3)*0.35
        d.ellipse((ex-r, ey-r, ex+r, ey+r), fill=(255, 138, 48, int(150*fl)))

    # airship, slow drift above the ruins
    ax = int(-36 + (f/N)*(w+80)) % (w+80) - 36
    ay = int(h*0.16 + 3*math.sin(f*0.4))
    d.ellipse((ax, ay, ax+26, ay+8), fill=(22, 20, 22, 230))
    d.polygon([(ax-2, ay+4), (ax+4, ay+1), (ax+4, ay+7)], fill=(22, 20, 22, 230))
    d.rectangle((ax+9, ay+7, ax+17, ay+10), fill=(16, 14, 16, 230))
    for wx in range(ax+5, ax+21, 5):
        d.point((wx, ay+4), fill=(240, 190, 100, 190))

    # foreground rubble
    d.polygon([(0, h), (0, int(h*0.86)), (int(w*0.22), int(h*0.92)),
               (int(w*0.40), int(h*0.87)), (int(w*0.62), int(h*0.94)),
               (int(w*0.82), int(h*0.88)), (w, int(h*0.93)), (w, h)],
              fill=(12, 11, 12, 255))
    for i in range(26):
        rx = rnd.randint(0, w-2)
        ry = rnd.randint(int(h*0.86), h-2)
        rw = rnd.randint(2, 8)
        rh = rnd.randint(1, 4)
        d.rectangle((rx, ry, rx+rw, ry+rh), fill=(24, 21, 20, 230))

    return img

def room_glow(w, h, f):
    """Small warm lamp glow + dust motes, kept away from the window."""
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    flick = 0.78 + 0.22*math.sin(f*0.7) + 0.08*math.sin(f*2.3)
    gx, gy = 322, 76
    for r in range(20, 0, -1):
        a = int(30*flick*(1-r/20)**1.4)
        d.ellipse((gx-r, gy-r, gx+r, gy+r), fill=(255, 196, 120, a))
    rnd = random.Random(77)
    for i in range(18):
        x = (rnd.randint(30, 370) + f*0.45 + i*13) % 390 + 10
        y = (rnd.randint(90, 220) - f*0.35 + i*7) % 150 + 70
        r = 0.5 + (i % 3)*0.35
        a = int(34 + 26*math.sin(f*0.8 + i*1.7))
        d.ellipse((x-r, y-r, x+r, y+r), fill=(245, 228, 190, max(0, a)))
    return layer

def make_bg():
    W, H = 640, 360
    N = 24
    room = ImageOps.fit(Image.open(THEME).convert("RGB"), (W, H), method=Image.LANCZOS)
    # glass rect measured on the 640x360 room
    GX, GY, GW, GH = 387, 10, 202, 148
    MULL_X = [73, 141]
    MULL_Y = 66

    frames = []
    for f in range(N):
        img = room.copy()
        img.paste(window_scene(GW, GH, f, N), (GX, GY))

        # restore the window bars over the new view
        d = ImageDraw.Draw(img, "RGBA")
        for mx in MULL_X:
            d.rectangle((GX+mx, GY, GX+mx+4, GY+GH), fill=(74, 50, 30, 255))
            d.line((GX+mx, GY, GX+mx, GY+GH), fill=(122, 88, 52, 170), width=1)
            d.line((GX+mx+4, GY, GX+mx+4, GY+GH), fill=(38, 26, 18, 220), width=1)
        d.rectangle((GX, GY+MULL_Y, GX+GW, GY+MULL_Y+4), fill=(74, 50, 30, 255))
        d.line((GX, GY+MULL_Y, GX+GW, GY+MULL_Y), fill=(122, 88, 52, 170), width=1)
        d.line((GX, GY+MULL_Y+4, GX+GW, GY+MULL_Y+4), fill=(38, 26, 18, 220), width=1)
        # brass latch on the centre bar
        d.rectangle((GX+135, GY+62, GX+143, GY+74), fill=(188, 150, 78, 255))
        d.rectangle((GX+136, GY+63, GX+142, GY+73), fill=(216, 180, 100, 255))
        d.line((GX+138, GY+64, GX+138, GY+72), fill=(120, 90, 48, 200), width=1)

        img = Image.alpha_composite(img.convert("RGBA"), room_glow(W, H, f)).convert("RGB")

        # gentle vignette, no hard black bands
        vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        vd = ImageDraw.Draw(vig)
        for i in range(90):
            a = int(58*(1-i/90)**1.8)
            vd.rectangle((i, i, W-i, H-i), outline=(6, 5, 5, a))
        img = Image.alpha_composite(img.convert("RGBA"), vig).convert("RGB")

        img = ImageEnhance.Brightness(img).enhance(0.94)
        img = ImageEnhance.Contrast(img).enhance(1.05)
        img = ImageEnhance.Color(img).enhance(0.96)
        frames.append(img)

    # one shared palette keeps colours stable between frames
    sheet = Image.new("RGB", (W, H*len(frames)))
    for i, fr in enumerate(frames):
        sheet.paste(fr, (0, i*H))
    pal = sheet.quantize(colors=144, method=Image.MEDIANCUT)
    pframes = [fr.quantize(palette=pal, dither=Image.NONE) for fr in frames]

    out = os.path.join(ASSETS, "anim_bg.gif")
    pframes[0].save(out, save_all=True, append_images=pframes[1:], duration=110,
                    loop=0, optimize=True, disposal=2)
    print("bg", out, os.path.getsize(out))

if __name__ == "__main__":
    paper_texture(512, 512).save(os.path.join(ASSETS, "paper.png"))
    paper_texture(512, 512, base_col=hex_rgba("#E6D5B0")).save(os.path.join(ASSETS, "paper_dark.png"))
    make_button(200, 40, True).save(os.path.join(ASSETS, "btn_normal.png"))
    make_button(200, 40, False).save(os.path.join(ASSETS, "btn_hover.png"))
    make_brass_strip(512, 24).save(os.path.join(ASSETS, "brass_strip.png"))
    make_stamp(128).save(os.path.join(ASSETS, "stamp_eger.png"))
    make_bg()
    print("assets done")
