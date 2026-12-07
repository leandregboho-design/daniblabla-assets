"""Repere les visages des personnages en dessin anime a plat (style toontribe) sans IA payante :
les yeux sont des ovales blancs cernes de noir avec une pupille sombre. Deux yeux voisins = un visage.
Renvoie pour chaque visage : yeux (boites), centre, ecart des yeux, position estimee de la bouche.
"""
import numpy as np, cv2


def eye_blobs(img):
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    white = ((hsv[..., 2] > 185) & (hsv[..., 1] < 55)).astype(np.uint8)
    white = cv2.morphologyEx(white, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(white, 8)
    dark = hsv[..., 2] < 80
    out = []
    A = h * w
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        if not (A * 0.00002 < area < A * 0.01): continue
        if not (0.35 < bw / max(bh, 1) < 2.2): continue
        if area / (bw * bh) < 0.45: continue
        # bord sombre autour (contour de l'oeil) et pupille sombre dedans ou collee
        pad = max(2, bw // 6)
        x0, y0, x1, y1 = max(0, x - pad), max(0, y - pad), min(w, x + bw + pad), min(h, y + bh + pad)
        box_dark = dark[y0:y1, x0:x1].mean()
        if box_dark < 0.08: continue
        # le blanc ne doit pas toucher un grand aplat blanc (mur, chemise) : bbox compacte
        out.append(dict(x=x, y=y, w=bw, h=bh, cx=cen[i][0], cy=cen[i][1], area=area))
    return out


def faces(img, ref=2160):
    """Detection toujours faite a une largeur de reference (resultats remis a l'echelle de l'image)."""
    k = ref / img.shape[1]
    if abs(k - 1) > 0.02:
        im2 = cv2.resize(img, (ref, int(round(img.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        res = _faces(im2)
        for f in res:
            for e in f['eyes']:
                for key in ('x', 'y', 'w', 'h', 'cx', 'cy'): e[key] = e[key] / k
            f['cx'] /= k; f['cy'] /= k; f['d'] /= k
            f['mouth'] = (f['mouth'][0] / k, f['mouth'][1] / k)
            f['head'] = tuple(v / k for v in f['head'])
            for e in f['eyes']:
                for key in ('x', 'y', 'w', 'h'): e[key] = int(round(e[key]))
        return res
    return _faces(img)


def _faces(img):
    eyes = eye_blobs(img)
    used, res = set(), []
    eyes.sort(key=lambda e: -e['area'])
    for i, a in enumerate(eyes):
        if i in used: continue
        best, bj = None, None
        for j, b in enumerate(eyes):
            if j == i or j in used: continue
            r = a['area'] / b['area']
            if not (0.4 < r < 2.5): continue
            dx, dy = abs(a['cx'] - b['cx']), abs(a['cy'] - b['cy'])
            s = (a['w'] + b['w']) / 2
            if not (1.0 * s < dx < 4.5 * s) or dy > 0.8 * (a['h'] + b['h']) / 2: continue
            score = dy + abs(dx - 2 * s) * 0.3
            if best is None or score < best: best, bj = score, j
        if bj is None: continue
        b = eyes[bj]; used |= {i, bj}
        l, r = (a, b) if a['cx'] < b['cx'] else (b, a)
        d = r['cx'] - l['cx']
        cx, cy = (l['cx'] + r['cx']) / 2, (l['cy'] + r['cy']) / 2
        res.append(dict(eyes=[l, r], cx=cx, cy=cy, d=d,
                        mouth=(cx, cy + 1.05 * d),           # bouche sous les yeux
                        head=(cx - 1.3 * d, cy - 1.6 * d, 2.6 * d, 3.2 * d)))
    res.sort(key=lambda f: f['cx'])
    return res


if __name__ == '__main__':
    import sys
    for f in sys.argv[1:]:
        im = cv2.imread(f)
        fs = faces(im)
        print(f, [(int(q['cx']), int(q['cy']), int(q['d'])) for q in fs])
        for q in fs:
            for e in q['eyes']:
                cv2.rectangle(im, (e['x'], e['y']), (e['x'] + e['w'], e['y'] + e['h']), (0, 255, 0), 4)
            cv2.circle(im, (int(q['mouth'][0]), int(q['mouth'][1])), int(q['d'] * 0.25), (0, 0, 255), 5)
        cv2.imwrite(f.replace('.png', '_faces.jpg'), cv2.resize(im, (540, 960)))
