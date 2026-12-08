"""Renderer de reels verticales para miratuplan (1080x1920, 30 fps)."""
import os, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONT_DIR = os.path.join(os.path.dirname(__file__), 'fonts')
BLUE = (22, 82, 240)
GREEN = (0, 194, 110)
WHITE = (255, 255, 255)
INK = (14, 28, 64)
AMBER = (255, 180, 0)
SOFT = (238, 243, 255)

_fonts = {}
def font(weight, size):
    k = (weight, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(os.path.join(FONT_DIR, f'Outfit-{weight}.ttf'), size)
    return _fonts[k]

def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3

def back(t):
    t = max(0.0, min(1.0, t))
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

# ---------- piezas pre-renderizadas ----------
def text_img(segments, weight, size, maxw=920):
    """segments: [(texto, color, weight opcional)] en una línea."""
    while True:
        parts = []
        total = 0
        for seg in segments:
            txt, col = seg[0], seg[1]
            wgt = seg[2] if len(seg) > 2 else weight
            f = font(wgt, size)
            w = f.getlength(txt)
            parts.append((txt, col, f, w))
            total += w
        if total <= maxw or size <= 40:
            break
        size -= 4
    asc, desc = font(weight, size).getmetrics()
    img = Image.new('RGBA', (int(total) + 8, asc + desc + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 2
    for txt, col, f, w in parts:
        d.text((x, 2), txt, font=f, fill=col + (255,))
        x += w
    return img

def chip_img(text, bg, fg, size=44, weight='700', padx=30, pady=16):
    f = font(weight, size)
    tw = f.getlength(text)
    asc, desc = f.getmetrics()
    w, h = int(tw + 2 * padx), asc + desc + 2 * pady
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg + (255,))
    d.text((padx, pady), text, font=f, fill=fg + (255,))
    return img

def circle_num(n, bg, fg, d_=150):
    s = 4
    img = Image.new('RGBA', (d_ * s, d_ * s), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    dr.ellipse((0, 0, d_ * s - 1, d_ * s - 1), fill=bg + (255,))
    f = font('800', int(d_ * 0.62) * s)
    tw = f.getlength(str(n)); asc, desc = f.getmetrics()
    dr.text(((d_ * s - tw) / 2, (d_ * s - asc - desc) / 2 - d_ * 0.02 * s), str(n), font=f, fill=fg + (255,))
    return img.resize((d_, d_), Image.LANCZOS)

def bez(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1-t)**3*p0[0] + 3*(1-t)**2*t*p1[0] + 3*(1-t)*t**2*p2[0] + t**3*p3[0]
        y = (1-t)**3*p0[1] + 3*(1-t)**2*t*p1[1] + 3*(1-t)*t**2*p2[1] + t**3*p3[1]
        pts.append((x, y))
    return pts

def logo_img(size, eye, dot, check, stroke=7.5):
    s = 4
    k = size * s / 96
    img = Image.new('RGBA', (size * s, size * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    sc = lambda p: (p[0] * k, p[1] * k)
    pts = [sc(p) for p in bez((6, 48), (24, 18), (72, 18), (90, 48)) + bez((90, 48), (72, 78), (24, 78), (6, 48))[1:]]
    sw = int(stroke * k)
    d.line(pts + [pts[1]], fill=eye + (255,), width=sw, joint='curve')
    for p in (pts[0], pts[len(pts)//2]):
        d.ellipse((p[0]-sw/2, p[1]-sw/2, p[0]+sw/2, p[1]+sw/2), fill=eye + (255,))
    r = 17 * k
    d.ellipse((48*k - r, 48*k - r, 48*k + r, 48*k + r), fill=dot + (255,))
    cw = int(5.5 * k)
    cp = [sc((40, 48)), sc((46, 54)), sc((57, 42))]
    d.line(cp, fill=check + (255,), width=cw, joint='curve')
    for p in (cp[0], cp[2]):
        d.ellipse((p[0]-cw/2, p[1]-cw/2, p[0]+cw/2, p[1]+cw/2), fill=check + (255,))
    return img.resize((size, size), Image.LANCZOS)

def wordmark(size, col):
    return text_img([('mira', col, '300'), ('tuplan', col, '700')], '700', size, maxw=1000)

# ---------- elementos animados ----------
class El:
    def __init__(self, img, x, y, t0, anim='up', dur=0.45, out=None, dim=None, center=False):
        self.img, self.x, self.y, self.t0, self.anim, self.dur = img, x, y, t0, anim, dur
        self.out = out          # segundo en que desaparece (fade)
        self.dim = dim          # (segundo, alpha final) para atenuar
        if center:
            self.x = (W - img.width) // 2

    def draw(self, frame, t):
        if t < self.t0:
            return
        p = (t - self.t0) / self.dur
        a = ease(p)
        img = self.img
        x, y = self.x, self.y
        if self.anim == 'up':
            y += int((1 - a) * 70)
        elif self.anim == 'left':
            x -= int((1 - a) * 120)
        elif self.anim == 'pop':
            sc = max(0.01, back(p))
            nw, nh = max(1, int(img.width * sc)), max(1, int(img.height * sc))
            cx, cy = x + img.width / 2, y + img.height / 2
            img = img.resize((nw, nh), Image.BILINEAR)
            x, y = int(cx - nw / 2), int(cy - nh / 2)
            a = min(1.0, p * 3)
        alpha = a
        if self.dim and t > self.dim[0]:
            q = ease((t - self.dim[0]) / 0.35)
            alpha *= 1 - q * (1 - self.dim[1])
        if self.out and t > self.out:
            alpha *= 1 - ease((t - self.out) / 0.3)
        if alpha <= 0.01:
            return
        if alpha < 0.999:
            img = img.copy()
            al = img.getchannel('A').point(lambda v: int(v * alpha))
            img.putalpha(al)
        frame.alpha_composite(img, (int(x), int(y)))

class Scene:
    def __init__(self, dur, bg, els, deco=None):
        self.dur, self.bg, self.els, self.deco = dur, bg, els, deco

    def render(self, path):
        tmp = path[:-4] + '.part.mp4'
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
               '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
               '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        n = int(round(self.dur * FPS))
        base = Image.new('RGBA', (W, H), self.bg + (255,))
        for i in range(n):
            t = i / FPS
            fr = base.copy()
            if self.deco:
                self.deco(fr, t, self.dur)
            for e in self.els:
                e.draw(fr, t)
            pr.stdin.write(fr.convert('RGB').tobytes())
        pr.stdin.close()
        if pr.wait() == 0:
            os.replace(tmp, path)
        else:
            raise RuntimeError('ffmpeg failed ' + path)

    def still(self, t, path):
        fr = Image.new('RGBA', (W, H), self.bg + (255,))
        if self.deco:
            self.deco(fr, t, self.dur)
        for e in self.els:
            e.draw(fr, t)
        fr.convert('RGB').save(path)

# decoración: ojo grande y tenue que respira en una esquina
def make_deco(col, alpha=28, size=900, pos=(430, 1180)):
    big = logo_img(size, col, col, col, stroke=6)
    al = big.getchannel('A').point(lambda v: v * alpha // 255)
    big.putalpha(al)
    def deco(fr, t, dur):
        sc = 1 + 0.04 * math.sin(t * 1.3)
        nw = int(size * sc)
        im = big.resize((nw, nw), Image.BILINEAR)
        fr.alpha_composite(im, (int(pos[0] - (nw - size) / 2), int(pos[1] - (nw - size) / 2)))
    return deco

# progreso: barrita verde abajo de la zona segura (indica avance del reel)
def lines(spec, x, y0, t0, step=0.22, gap=18, weight='800', size=104):
    els = []
    y = y0
    for i, segs in enumerate(spec):
        im = text_img(segs, weight, size)
        els.append(El(im, x, y, t0 + i * step))
        y += im.height + gap
    return els, y

def end_card(cta_word, l1segs=None, l2txt='15 minutos · sin compromiso'):
    els = []
    lg = logo_img(300, WHITE, GREEN, BLUE)
    els.append(El(lg, 0, 360, 0.0, 'pop', 0.6, center=True))
    wm = wordmark(130, WHITE)
    els.append(El(wm, 0, 700, 0.25, center=True))
    l1 = text_img(l1segs or [('Revisión ', WHITE, '500'), ('gratis', GREEN, '800'), (' de tu plan', WHITE, '500')], '500', 70)
    els.append(El(l1, 0, 920, 0.5, center=True))
    l2 = text_img([(l2txt, SOFT, '300')], '300', 56)
    els.append(El(l2, 0, 1020, 0.65, center=True))
    ch = chip_img(f'Escríbeme "{cta_word}" por DM', GREEN, INK, size=56, weight='800', padx=48, pady=26)
    els.append(El(ch, 0, 1180, 0.9, 'pop', 0.55, center=True))
    return Scene(3.8, BLUE, els, make_deco(WHITE, 22, 700, (190, 1350)))

def build(name, scenes, outdir):
    os.makedirs(outdir, exist_ok=True)
    files = []
    for i, sc in enumerate(scenes):
        p = os.path.join(outdir, f'{name}_s{i}.mp4')
        sc.render(p)
        files.append(p)
    lst = os.path.join(outdir, f'{name}_list.txt')
    with open(lst, 'w') as f:
        for p in files:
            f.write(f"file '{os.path.abspath(p)}'\n")
    out = os.path.join(outdir, f'{name}.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
                    '-c', 'copy', '-movflags', '+faststart', out], check=True)
    return out
