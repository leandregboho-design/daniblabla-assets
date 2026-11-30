import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1080, 1920
D = sys.argv[1]
OR = (255, 140, 26)
WHITE = (255, 255, 255)
CARD = (22, 24, 30, 225)
F = "/usr/share/fonts/truetype/google-fonts/"
def font(name, size):
    return ImageFont.truetype(F + name, size)
TITLE = font("Poppins-Bold.ttf", 92)
SUB = font("Poppins-Medium.ttf", 44)
TAG = font("Poppins-Bold.ttf", 32)
PILL = font("Poppins-Bold.ttf", 30)
CARDB = font("Poppins-Bold.ttf", 64)
CARDS = font("Poppins-Medium.ttf", 34)
CHECK = font("Poppins-Medium.ttf", 40)
SMALL = font("Poppins-Medium.ttf", 26)

def bg(path):
    im = Image.open(path).convert("RGB")
    r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((l, t, l + W, t + H))
    im = ImageEnhance.Brightness(im).enhance(0.55)
    ov = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(ov)
    for y in range(H):
        a = int(120 + 80 * abs(y - H * 0.55) / (H * 0.55))
        d.line([(0, y), (W, y)], fill=(8, 10, 14, min(a, 200)))
    return Image.alpha_composite(im.convert("RGBA"), ov)

def wrap(d, words, fnt, maxw):
    lines, cur = [], []
    for w in words:
        test = " ".join(x[0] for x in cur + [w])
        if d.textlength(test, font=fnt) > maxw and cur:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    if cur: lines.append(cur)
    return lines

def header(d, n, tot, serie):
    d.rectangle([0, 0, W * n // tot, 10], fill=OR)
    d.rectangle([W * n // tot, 0, W, 10], fill=(60, 60, 60))
    d.ellipse([60, 92, 80, 112], fill=OR)
    d.text((96, 83), "DANI BLABLA", font=PILL, fill=WHITE)
    x = 96 + d.textlength("DANI BLABLA", font=PILL)
    d.text((x + 14, 83), "·  " + serie, font=PILL, fill=OR)
    d.text((W - 120, 83), f"{n}/{tot}", font=PILL, fill=(200, 200, 200))

def tag(d, y, txt, col):
    w = d.textlength(txt, font=TAG)
    d.rounded_rectangle([60, y, 60 + w + 36, y + 56], 10, fill=col)
    d.text((78, y + 8), txt, font=TAG, fill=WHITE if col != OR else (20, 20, 20))
    return y + 80

def title(d, y, txt, hl):
    words = [(w, w.strip(" ,?.").lower() in hl) for w in txt.split()]
    for line in wrap(d, words, TITLE, W - 120):
        x = 60
        for w, h in line:
            d.text((x, y), w, font=TITLE, fill=OR if h else WHITE)
            x += d.textlength(w + " ", font=TITLE)
        y += 112
    return y + 20

def para(d, y, txt, fnt=SUB, col=WHITE, maxw=W - 120, x0=60, lh=60):
    for line in wrap(d, [(w, 0) for w in txt.split()], fnt, maxw):
        d.text((x0, y), " ".join(w for w, _ in line), font=fnt, fill=col)
        y += lh
    return y

def card(base, y, big, small):
    ov = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ov)
    hgt = 170
    d.rounded_rectangle([60, y, W - 60, y + hgt], 22, fill=CARD)
    d.rectangle([60, y + 18, 70, y + hgt - 18], fill=OR)
    base.alpha_composite(ov)
    d = ImageDraw.Draw(base)
    d.text((100, y + 20), big, font=CARDB, fill=WHITE)
    d.text((100, y + 108), small, font=CARDS, fill=(210, 210, 210))
    return y + hgt + 26

def check(base, y, txt):
    ov = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle([60, y, W - 60, y + 110], 20, fill=CARD)
    base.alpha_composite(ov)
    d = ImageDraw.Draw(base)
    d.ellipse([90, y + 30, 140, y + 80], fill=(34, 197, 94))
    d.line([(103, y + 56), (113, y + 67), (129, y + 42)], fill=WHITE, width=7)
    para(d, y + 26, txt, CHECK, WHITE, W - 260, 165, 50)
    return y + 136

def footer(d, txt):
    para(d, H - 190, txt, SMALL, (190, 190, 190), W - 120, 60, 36)

SERIE = "EUROPE"
T = 4
# 1
im = bg(f"{D}/p1.jpg"); d = ImageDraw.Draw(im); header(d, 1, T, SERIE)
y = tag(d, 520, "ESPAGNE", (220, 38, 38))
y = title(d, y, "L'Espagne bascule à droite", {"droite"})
y = para(d, y, "La droite et le parti Vox ont ensemble la majorité absolue au Parlement.")
d.text((60, H - 330), "Glisse pour les chiffres  >>", font=SUB, fill=OR)
footer(d, "Législatives du 29 novembre 2026. Résultats provisoires.")
im.convert("RGB").save(f"{D}/c1.jpg", quality=92)
# 2
im = bg(f"{D}/p2.jpg"); d = ImageDraw.Draw(im); header(d, 2, T, SERIE)
y = tag(d, 330, "LES CHIFFRES", OR)
y = title(d, y, "Qui gagne quoi ?", {"quoi"})
y = card(im, y, "133 à 134 sièges", "Parti populaire (PP), environ 33 %")
y = card(im, y, "116 sièges", "Parti socialiste (PSOE) de Pedro Sánchez")
y = card(im, y, "33  >  52 à 53", "Députés Vox, de 2023 à 2026")
y = card(im, y, "176 sièges", "Majorité absolue, dépassée par PP + Vox")
d = ImageDraw.Draw(im)
footer(d, "Dépouillement provisoire. Sources, ministère de l'Intérieur via Demócrata, Le Petit Journal Madrid.")
im.convert("RGB").save(f"{D}/c2.jpg", quality=92)
# 3
im = bg(f"{D}/p3.jpg"); d = ImageDraw.Draw(im); header(d, 3, T, SERIE)
y = tag(d, 420, "RIEN N'EST SIGNÉ", (220, 38, 38))
y = title(d, y, "Ce qui reste à négocier", {"négocier"})
for t in ["Vox au gouvernement ou simple soutien ?",
          "Le roi consulte les partis",
          "1er vote, majorité absolue de 176",
          "2e vote, majorité simple"]:
    y = check(im, y, t)
d = ImageDraw.Draw(im)
footer(d, "Source, Le Petit Journal Madrid, Constitution espagnole (art. 99).")
im.convert("RGB").save(f"{D}/c3.jpg", quality=92)
# 4
im = bg(f"{D}/p4.jpg"); d = ImageDraw.Draw(im); header(d, 4, T, SERIE)
y = tag(d, 560, "À TOI", OR)
y = title(d, y, "Changement ou danger pour l'Europe ?", {"danger"})
y = para(d, y, "Dis-le en commentaire. Aucune consigne de vote, juste ton avis.")
d.text((60, H - 330), "Abonne-toi à Dani blabla", font=SUB, fill=OR)
footer(d, "Photos Unsplash.")
im.convert("RGB").save(f"{D}/c4.jpg", quality=92)
