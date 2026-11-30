"""Rendu style « analyse pro » Dani blabla (reconstruction cloud).
usage: python3 pro_render.py spec.json outdir"""
import json, sys, subprocess, re, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

spec = json.load(open(sys.argv[1])); D = sys.argv[2]
W, H, FPS = 1080, 1920, 30
OR = (255, 140, 26); WHITE = (255, 255, 255); RED = (220, 38, 38); GREEN = (34, 197, 94)
F = "/usr/share/fonts/truetype/google-fonts/"
fnt = lambda n, s: ImageFont.truetype(F + n, s)
TITLE = fnt("Poppins-Bold.ttf", 84); SUB = fnt("Poppins-Medium.ttf", 42); TAG = fnt("Poppins-Bold.ttf", 30)
PILL = fnt("Poppins-Bold.ttf", 28); CARDB = fnt("Poppins-Bold.ttf", 96); CARDS = fnt("Poppins-Medium.ttf", 34)
CHECK = fnt("Poppins-Medium.ttf", 38); CAP = fnt("Poppins-Bold.ttf", 64)
GAP = 0.45

# ---------- audio : découpe + pauses courtes ----------
def run(c): return subprocess.run(c, shell=True, capture_output=True, text=True)
out = run(f"ffmpeg -hide_banner -i {D}/voix.wav -af silencedetect=noise=-40dB:d=0.9 -f null - 2>&1").stdout
st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]
en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
dur = float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {D}/voix.wav").stdout)
segs = []; s0 = 0.0
for a, b in zip(st, en):
    segs.append((max(0, s0 - 0.08), a + 0.12)); s0 = b
segs.append((max(0, s0 - 0.08), dur))
assert len(segs) == len(spec["scenes"]), (len(segs), len(spec["scenes"]))
for i, (a, b) in enumerate(segs):
    run(f"ffmpeg -y -v error -i {D}/voix.wav -ss {a:.3f} -to {b:.3f} -af apad=pad_dur={GAP} -ar 48000 -ac 1 {D}/t{i+1}.wav")
lst = "\n".join(f"file 't{i+1}.wav'" for i in range(len(segs)))
open(f"{D}/list.txt", "w").write(lst)
run(f"cd {D} && ffmpeg -y -v error -f concat -safe 0 -i list.txt -c pcm_s16le voix_cut.wav")
times = []; t = 0.0
for i in range(len(segs)):
    d = float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {D}/t{i+1}.wav").stdout)
    times.append((t, t + d, d - GAP)); t += d
TOTAL = t + 0.6
json.dump(times, open(f"{D}/times.json", "w"))

# ---------- visuels ----------
bgcache = {}
def bgimg(name):
    if name not in bgcache:
        im = Image.open(f"{D}/{name}").convert("RGB")
        r = max(W * 1.18 / im.width, H * 1.18 / im.height)
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        bgcache[name] = ImageEnhance.Brightness(im).enhance(0.62)
    return bgcache[name]
shade = Image.new("RGBA", (W, H)); sd = ImageDraw.Draw(shade)
for y in range(H):
    a = 95 + int(95 * (abs(y - H * 0.5) / (H * 0.5)) ** 1.4)
    sd.line([(0, y), (W, y)], fill=(8, 10, 14, min(a, 205)))

def bg_frame(name, p, idx):
    im = bgimg(name); z = 1.0 + 0.10 * p  # léger zoom
    cw, ch = int(W * 1.18 / z), int(H * 1.18 / z)
    cw, ch = min(cw, im.width), min(ch, im.height)
    dx = (im.width - cw) * (0.5 + (0.12 if idx % 2 else -0.12) * p)
    dy = (im.height - ch) / 2
    fr = im.crop((int(dx), int(dy), int(dx) + cw, int(dy) + ch)).resize((W, H), Image.BILINEAR)
    return Image.alpha_composite(fr.convert("RGBA"), shade)

def wrap(d, words, f, maxw):
    lines, cur = [], []
    for w in words:
        if cur and d.textlength(" ".join(x[0] for x in cur + [w]), font=f) > maxw:
            lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    return lines

ease = lambda x: 1 - (1 - max(0, min(1, x))) ** 3
def alpha_layer(base, layer, a):
    if a <= 0: return
    if a < 1:
        r, g, b, al = layer.split(); al = al.point(lambda v: int(v * a)); layer = Image.merge("RGBA", (r, g, b, al))
    base.alpha_composite(layer)

def header(d, frac):
    d.rectangle([0, 0, int(W * frac), 9], fill=OR); d.rectangle([int(W * frac), 0, W, 9], fill=(70, 70, 70))
    d.rounded_rectangle([44, 70, 44 + 26 + d.textlength("DANI BLABLA  ·  " + spec["serie"], font=PILL) + 40, 124], 27, fill=(15, 17, 22, 200))
    d.ellipse([62, 89, 78, 105], fill=OR)
    d.text((90, 78), "DANI BLABLA", font=PILL, fill=WHITE)
    d.text((90 + d.textlength("DANI BLABLA  ", font=PILL), 78), "·  " + spec["serie"], font=PILL, fill=OR)

def scene_layers(sc, lt):
    """renvoie liste (layer, t_apparition)"""
    layers = []; y = 330
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    col = {"red": RED, "orange": OR, "green": GREEN}[sc.get("tagc", "orange")]
    w = d.textlength(sc["tag"], font=TAG)
    d.rounded_rectangle([60, y, 60 + w + 34, y + 52], 9, fill=col)
    d.text((77, y + 7), sc["tag"], font=TAG, fill=(20, 20, 20) if col == OR else WHITE)
    layers.append((L, 0.05)); y += 78
    hl = set(x.lower() for x in sc.get("hl", []))
    words = [(w, re.sub(r"[^\wÀ-ÿ'-]", "", w).lower() in hl) for w in sc["title"].replace(" ?", "\u00a0?").split(" ")]
    for line in wrap(d, words, TITLE, W - 130):
        L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L); x = 60
        for w_, h in line:
            d.text((x + 3, y + 4), w_, font=TITLE, fill=(0, 0, 0, 120))
            d.text((x, y), w_, font=TITLE, fill=OR if h else WHITE); x += d.textlength(w_ + " ", font=TITLE)
        layers.append((L, 0.15 + 0.12 * len(layers))); y += 102
    y += 22
    if sc.get("sub"):
        L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
        for line in wrap(d, [(w, 0) for w in sc["sub"].split()], SUB, W - 130):
            d.text((60, y), " ".join(x for x, _ in line), font=SUB, fill=(235, 235, 235)); y += 56
        layers.append((L, 0.6)); y += 20
    card = None
    if sc.get("card"):
        c = sc["card"]; card = (y, c); y += 240
    for k, txt in enumerate(sc.get("checks", [])):
        L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
        lines = wrap(d, [(w, 0) for w in txt.split()], CHECK, W - 290); hgt = 50 * len(lines) + 54
        d.rounded_rectangle([60, y, W - 60, y + hgt], 20, fill=(20, 22, 28, 225))
        d.ellipse([88, y + hgt // 2 - 24, 136, y + hgt // 2 + 24], fill=GREEN)
        d.line([(100, y + hgt // 2), (110, y + hgt // 2 + 11), (126, y + hgt // 2 - 12)], fill=WHITE, width=7)
        yy = y + 27
        for line in lines:
            d.text((160, yy), " ".join(x for x, _ in line), font=CHECK, fill=WHITE); yy += 50
        layers.append((L, 0.9 + 0.9 * k * (lt / 6))); y += hgt + 22
    assert y < 1300, ("débordement", sc["title"], y)
    return layers, card

def draw_card(base, y, c, p):
    L = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(L)
    d.rounded_rectangle([60, y, W - 60, y + 215], 24, fill=(20, 22, 28, 230)); d.rectangle([60, y + 22, 70, y + 193], fill=OR)
    v = c["to"]; fr = c.get("from")
    cur = int(round((fr if fr is not None else 0) + (v - (fr if fr is not None else 0)) * ease(p)))
    s = c.get("pre", "") + (f"{fr}  >  " if fr is not None else "") + f"{cur}" + c.get("suf", "")
    d.text((100, y + 18), s, font=CARDB, fill=WHITE)
    d.text((100, y + 150), c["label"], font=CARDS, fill=(215, 215, 215))
    return L

def caption(base, txt, p):
    words = txt.split(); n = len(words)
    chunks = [words[i:i + 3] for i in range(0, n, 3)]
    if len(chunks) > 1 and len(chunks[-1]) == 1: chunks[-2] += chunks.pop()
    lens = [sum(len(w) for w in c) + 1 for c in chunks]; tot = sum(lens); acc = 0; k = 0
    for k, l in enumerate(lens):
        acc += l
        if p * tot <= acc: break
    ch = chunks[k]; d = ImageDraw.Draw(base)
    s = " ".join(ch).upper()
    while d.textlength(s, font=CAP) > W - 100 and len(ch) > 1:
        ch = ch[:-1]; s = " ".join(ch).upper()
    x = (W - d.textlength(s, font=CAP)) / 2
    for w in s.split():
        isnum = bool(re.search(r"\d", w)) or w.strip(",.?!").lower() in spec.get("caphl", [])
        d.text((x, 1480), w, font=CAP, fill=OR if isnum else WHITE, stroke_width=6, stroke_fill=(0, 0, 0))
        x += d.textlength(w + " ", font=CAP)

# ---------- boucle de rendu ----------
pre = []
for i, sc in enumerate(spec["scenes"]):
    pre.append(scene_layers(sc, times[i][1] - times[i][0]))
N = int(TOTAL * FPS)
ff = subprocess.Popen(f"ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p {D}/video_noaudio.mp4", shell=True, stdin=subprocess.PIPE)
for f in range(N):
    t = f / FPS
    i = max(k for k in range(len(times)) if times[k][0] <= t or k == 0)
    a, b, sp = times[i]; lt = t - a; p = lt / (b - a)
    sc = spec["scenes"][i]
    fr = bg_frame(sc["photo"], min(p, 1), i)
    if lt < 0.25 and i > 0:  # fondu au noir court entre scènes
        fr = Image.blend(fr, Image.new("RGBA", (W, H), (0, 0, 0, 255)), 1 - lt / 0.25)
    d = ImageDraw.Draw(fr); header(d, t / TOTAL)
    layers, card = pre[i]
    for L, ta in layers:
        alpha_layer(fr, L, ease((lt - ta) / 0.35))
    if card:
        alpha_layer(fr, draw_card(fr, card[0], card[1], (lt - 0.7) / 1.2), ease((lt - 0.7) / 0.3))
    if lt <= sp + 0.1:
        caption(fr, sc["say"], min(lt / max(sp, 0.1), 0.999))
    ff.stdin.write(fr.convert("RGB").tobytes())
ff.stdin.close(); ff.wait()
print("frames", N, "total", TOTAL)
