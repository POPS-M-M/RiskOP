"""RISK OP — kit VILLAGE KUJA (Amazon Lily, île 32).
[C] architecture et décors de la Chine ancienne ; château qui ressemble au Temple suspendu de Hunyuan, accroché à une falaise
(ONE Esports, consulté le 06/12/2026). [C?] village dans un anneau de falaises, arène (de mémoire).
[I] toutes les formes et couleurs : colonnes rouges, murs blancs, toits de tuiles vernissées vertes et jaunes à coins relevés,
pavillons sur pilotis et passerelles du château, arène de pierre, portique de la brèche, pagode de guet.
Aucun personnage, aucun serpent ni animal, aucun emblème, aucune inscription, aucun navire identifiable.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad
from rk_wano import toit_jp
from rk_retrofutur import revolve

H = C.hexc
G = C.g2b
ROUGE, BLANC, VERT, JAUNE, BOIS, PIERRE = H('#b8322a'), H('#f4ecdc'), H('#3e8a5a'), H('#e0b030'), H('#6a4430'), H('#b0a690')


def pavillon(B, x, y, z0, ang, w, d, etages, rnd, toit=None):
    """[I] pavillon chinois : socle de pierre, colonnes rouges, murs blancs, toit vernissé à coins relevés (un par étage)"""
    F = Frame(x, y, z0, ang); z = 0; col = toit or (VERT if rnd.random() < .6 else JAUNE)
    box(B, F, -w / 2 - .1, w / 2 + .1, -d / 2 - .1, d / 2 + .1, -.6, .2, PIERRE, .04)
    for e in range(etages):
        he = .85; ww, dd = w * (1 - .12 * e), d * (1 - .12 * e)
        box(B, F, -ww / 2 + .08, ww / 2 - .08, -dd / 2 + .08, dd / 2 - .08, .2 + z, .2 + z + he, BLANC, .03)
        for u in (-ww / 2 + .06, ww / 2 - .06):
            for v in (-dd / 2 + .06, dd / 2 - .06): box(B, F, u - .06, u + .06, v - .06, v + .06, .2 + z, .2 + z + he, ROUGE, .02)
        quad(B, F, [(-.18, dd / 2 - .07, .2 + z), (.18, dd / 2 - .07, .2 + z), (.18, dd / 2 - .07, .2 + z + .6), (-.18, dd / 2 - .07, .2 + z + .6)], ROUGE, .02)
        top = toit_jp(B, F, -ww / 2, ww / 2, -dd / 2, dd / 2, .2 + z + he, col, .28, .34)
        z = top - .2 - z0 * 0 - .05
    return top


def chateau_suspendu(B, cx, cy, ang, z_pied, z_haut, rnd):
    """[C : château semblable au Temple suspendu, à flanc de falaise] pavillons à étages posés sur des plateformes portées par de
    longs poteaux plantés dans la paroi, reliés par des passerelles à garde-corps rouges ; ang = direction de la façade"""
    pts = []
    for k, (du, z, w) in enumerate(((-3.6, .55, 2.0), (-1.2, .75, 2.4), (1.4, .62, 2.2), (3.6, .45, 1.8), (0.0, .95, 2.6))):
        zz = z_pied + (z_haut - z_pied) * z
        F = Frame(cx, cy, 0, ang); p = F.p(du, 0, 0); x, y = p.x, -p.y
        Fp = Frame(x, y, zz, ang)
        box(B, Fp, -w / 2 - .3, w / 2 + .3, -1.4, 1.0, -.25, 0, BOIS, .03)                   # plateforme
        for u in (-w / 2, 0, w / 2):
            vs = C.bm_cyl(B.bm, Fp.p(u, .8, 0), Fp.p(u * .9, -1.0, -(zz - z_pied) * .55 - 1.0), .07, .07, 5); B.paint(vs, BOIS, .02)
        for u in [(-w / 2 - .25 + j * (w + .5) / 6) for j in range(7)]: box(B, Fp, u - .03, u + .03, .95, 1.0, 0, .35, ROUGE, .02)
        box(B, Fp, -w / 2 - .3, w / 2 + .3, .95, 1.0, .32, .38, ROUGE, .02)
        pavillon(B, x, y, zz, ang, w, 1.5, 2 if k == 4 else 1 + (k % 2), rnd, JAUNE if k == 4 else VERT)
        pts.append((x, y, zz))
    order = [0, 1, 4, 2, 3]
    for a, b in zip(order, order[1:]):                                                     # passerelles
        (x0, y0, z0), (x1, y1, z1) = pts[a], pts[b]; Fm = Frame((x0 + x1) / 2, (y0 + y1) / 2, 0, math.atan2(y1 - y0, x1 - x0) - math.pi / 2)
        L_ = math.hypot(x1 - x0, y1 - y0)
        vs = [B.bm.verts.new(G(x0 + math.cos(ang) * .3 + s * 0, y0 + math.sin(ang) * .3, z0 - .05)) for s in (0,)]
        q = [B.bm.verts.new(G(x0 + math.cos(ang + math.pi / 2) * .35 * s, y0 + math.sin(ang + math.pi / 2) * .35 * s, z0 - .05)) for s in (-1, 1)]
        q += [B.bm.verts.new(G(x1 + math.cos(ang + math.pi / 2) * .35 * s, y1 + math.sin(ang + math.pi / 2) * .35 * s, z1 - .05)) for s in (1, -1)]
        B.bm.faces.new(q); B.paint(q + vs, BOIS, .03)
    return max(p[2] for p in pts) + 4.0


def arene(B, cx, cy, z0, r, rnd):
    """[C? arène] piste de terre battue, mur rouge, gradins de pierre, deux portes à toit vernissé"""
    vs = [B.bm.verts.new(G(cx + math.cos(a) * r * .62, cy + math.sin(a) * r * .62, z0 + .05)) for a in [k / 32 * 2 * math.pi for k in range(32)]]
    B.bm.faces.new(vs); B.paint(vs, H('#c8a878'), .03)
    for j in range(3):
        rr = r * (.68 + j * .12); h = .4 + j * .38; n = 36
        for k in range(n):
            a = k / n * 2 * math.pi; F = Frame(cx + math.cos(a) * rr, cy + math.sin(a) * rr, z0, a)
            box(B, F, -rr * math.pi / n - .02, rr * math.pi / n + .02, -.2, .2, -.3, h, ROUGE if j == 0 else PIERRE, .03)
    for s in (-1, 1): pavillon(B, cx + s * r * 1.02, cy, z0, math.pi / 2 * (1 - s) / 1, .9, .7, 1, rnd, JAUNE)


def portique(B, x, y, z0, ang, w=3.2, h=3.0):
    """[I] portique (paifang) : quatre poteaux rouges, linteaux, petits toits verts"""
    F = Frame(x, y, z0, ang)
    for u in (-w / 2, -w / 6, w / 6, w / 2): box(B, F, u - .12, u + .12, -.12, .12, -.4, h, ROUGE, .02)
    box(B, F, -w / 2 - .2, w / 2 + .2, -.14, .14, h * .78, h * .86, ROUGE, .02)
    toit_jp(B, F, -w / 6 - .1, w / 6 + .1, -.3, .3, h, VERT, .25, .3)
    for s in (-1, 1): toit_jp(B, F, s * w / 3 - .5, s * w / 3 + .5, -.25, .25, h * .86, VERT, .2, .3)


def pagode(B, x, y, z0, rnd, n=5):
    """[I] pagode de guet à étages, toits verts"""
    z = z0; w = 1.8
    for k in range(n):
        F = Frame(x, y, z, math.pi / 2); box(B, F, -w / 2, w / 2, -w / 2, w / 2, -.3 if k == 0 else 0, .9, BLANC if k else ROUGE, .03)
        for u in (-w / 2, w / 2):
            for v in (-w / 2, w / 2): box(B, F, u - .05, u + .05, v - .05, v + .05, 0, .9, ROUGE, .02)
        z = z + toit_jp(B, F, -w / 2, w / 2, -w / 2, w / 2, .9, VERT, .3, .25) - .1; w *= .84
    vs = C.bm_cyl(B.bm, G(x, y, z), G(x, y, z + 1.4), .06, .03, 5); B.paint(vs, JAUNE, .02)
