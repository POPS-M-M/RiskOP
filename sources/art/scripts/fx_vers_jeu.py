"""Assemble les images d'effets rendues par fx_render.py en un atlas et écrit src/essai/8b-fx-donnees.js
(entrées TRP_DATA au même format que les planches de troupes : img {a, c}, anim, conv, ombre, atlas en data URL WebP).
usage : python3 fx_vers_jeu.py <dossier_rendus>"""
import sys, os, json, glob, base64, io
from PIL import Image

SRC = sys.argv[1]; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
TRP_H = .54
# hauteur à l'écran (unités du monde) de la boîte utile, position de l'ancre (fraction de la boîte, 0 = haut), cadence, boucle
REG = {'fx_explosion': (1.9, .82, 16, False), 'fx_feu': (.95, .93, 14, True), 'fx_poussiere': (.85, .78, 14, False),
       'fx_fumee': (1.5, .9, 12, False), 'fx_impact': (.62, .5, 18, False)}
out = {}
for nom, (haut, ay, ips, boucle) in REG.items():
    fs = sorted(glob.glob(os.path.join(SRC, nom, 'f*.png')))
    ims = [Image.open(f).convert('RGBA') for f in fs]
    bb = None
    for im in ims:
        b = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
        if b: bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    x0, y0, x1, y1 = bb; x0 = max(0, x0 - 2); y0 = max(0, y0 - 2); x1 = min(ims[0].width, x1 + 2); y1 = min(ims[0].height, y1 + 2)
    w, h = x1 - x0, y1 - y0
    # réduction : au plus 150 px de haut par image (l'effet fait < 2 u à l'écran)
    k = min(1.0, 150 / h); W, H = max(1, round(w * k)), max(1, round(h * k))
    cols = max(1, min(len(ims), 2048 // (W + 2))); rows = (len(ims) + cols - 1) // cols
    pot = lambda v: 1 << (v - 1).bit_length()   # WebGL 1 : mipmaps seulement sur des tailles en puissance de 2
    at = Image.new('RGBA', (pot(cols * (W + 2) + 4), pot(rows * (H + 2) + 4)), (0, 0, 0, 0))
    img = {}
    for i, im in enumerate(ims):
        c = im.crop((x0, y0, x1, y1)).resize((W, H), Image.LANCZOS)
        px, py = (i % cols) * (W + 2), (i // cols) * (H + 2)
        at.alpha_composite(c, (px, py)); img['i%02d' % i] = {'a': [px, py, W, H], 'c': [round(W / 2, 1), round(H * ay, 1)]}
    img['ombre'] = {'a': [at.width - 3, at.height - 3, 2, 2], 'c': [1, 1]}     # ombre vide (les effets n'en ont pas)
    buf = io.BytesIO(); at.save(buf, 'WEBP', quality=88, method=6, exact=True)
    out[nom] = {'conv': {'version': 1, 'hauteur_ref_u': TRP_H, 'hauteur_ref_px': round(H * TRP_H / haut, 3), 'note': 'effet Blender : boîte utile = %.2f u' % haut},
                'img': img, 'anim': {'joue': {'i': ['i%02d' % i for i in range(len(ims))], 'ips': ips, 'b': boucle}, 'garde': {'i': ['i00'], 'ips': 0, 'b': False}},
                'ombre': 'ombre', 'atlas': 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()}
    os.makedirs(os.path.join(ROOT, 'art', 'fx'), exist_ok=True); at.save(os.path.join(ROOT, 'art', 'fx', nom + '.png'))
    print(nom, len(ims), 'images', W, 'x', H, 'atlas', at.size, len(buf.getvalue()) // 1024, 'Ko')
js = ('/* ================= EFFETS DE COMBAT RENDUS DANS BLENDER (données) — produit par art/scripts/fx_vers_jeu.py, ne pas modifier à la main =================\n'
      '   Rendus : art/scripts/fx_render.py (EEVEE, aplats « dessin animé »). Même format que les planches de troupes (TRP_DATA). */\n'
      'Object.assign(TRP_DATA,' + json.dumps(out, separators=(',', ':')) + ');\n')
open(os.path.join(ROOT, 'src', 'essai', '8b-fx-donnees.js'), 'w').write(js)
print('écrit', len(js) // 1024, 'Ko')
