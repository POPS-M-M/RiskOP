"""RISK OP — kit ÎLE DU TEMPS (Weatheria, île 42).
[C] étude du temps ; techniques à base de ballons et de bulles (navires à ballon, parapluies à ballon) ; Weather Balls cultivées
en jardin (One Piece Wiki, « Weatheria », consulté le 06/12/2026).
[I] formes et couleurs : centre de recherche à coupole et instruments, mâts d'anémomètres et girouettes, petits labos ronds avec
ballon captif, hangars, navires à ballon génériques, boules de temps (beau temps, nuage, pluie, orage) sur tiges.
Aucun personnage, emblème ni inscription.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, prism_x, window
from rk_retrofutur import coupole

H = C.hexc
G = C.g2b
BLANC = [H('#f8f8fa'), H('#eef0f4'), H('#e2e6ec')]
BLEU = [H('#5a8ac8'), H('#3e6ab0'), H('#8ab0e0')]
CUIVRE = H('#c08048')
FER = H('#4a4c54')
BALLON = [H('#f0d040'), H('#e86a4a'), H('#6ab0e8'), H('#f4f4f4'), H('#8ad08a')]
BOULES = {'beau': H('#ffd860'), 'nuage': H('#f4f6fa'), 'pluie': H('#7aa8d8'), 'orage': H('#6a6a80')}


def ballon(B, x, y, z, r, col, corde=1.2):
    vs = C.bm_ico(B.bm, G(x, y, z + corde + r), r, 2, (1, 1, 1.12)); B.paint(vs, col, .03)
    vs = C.bm_cyl(B.bm, G(x, y, z), G(x, y, z + corde + .05), .02, .02, 3); B.paint(vs, FER, .02)


def boule(B, x, y, z, kind, rnd):
    """[C] Weather Ball sur sa tige"""
    h = .5 + .3 * rnd.random()
    vs = C.bm_cyl(B.bm, G(x, y, z - .1), G(x, y, z + h), .03, .02, 4); B.paint(vs, H('#5a8a3a'), .03)
    vs = C.bm_ico(B.bm, G(x, y, z + h + .18), .2, 1); B.paint(vs, BOULES[kind], .03)
    if kind == 'orage':
        vs = C.bm_cyl(B.bm, G(x, y, z + h), G(x + .1, y, z + h - .25), .03, .01, 3); B.paint(vs, H('#ffe060'), .02)


def centre(B, x, y, z0, rnd):
    """[C] étude du temps ; [I] centre de recherche : rotonde blanche, grande coupole bleue, ailes, instruments sur le toit"""
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .4), G(x, y, z0 + 2.6), 2.4, 2.4, 20); B.paint(vs, BLANC[0], .02)
    for k in range(10):
        a = k / 10 * 2 * math.pi; F = Frame(x + math.cos(a) * 2.4, y + math.sin(a) * 2.4, z0, a); window(B, F, 0, 0, 1.6, .28, .6)
    coupole(B, x, y, z0 + 2.6, 2.5, BLEU[1], 20, 6)
    vs = C.bm_cyl(B.bm, G(x, y, z0 + 5.0), G(x, y, z0 + 6.4), .06, .04, 4); B.paint(vs, FER, .02)
    anemometre(B, x, y, z0 + 6.3, .8)
    for s in (-1, 1):
        F = Frame(x + s * 3.4, y, z0, 0)
        box(B, F, -1.0, 1.0, -1.4, 1.4, -.4, 1.8, BLANC[1], .02)
        coupole(B, x + s * 3.4, y, z0 + 1.8, .9, BLEU[0], 12, 4)
    ballon(B, x - 1.4, y + 2.6, z0 + 2.6, .7, BALLON[0], 2.4)
    return 6.4 + 1.0


def anemometre(B, x, y, z, s=1.0):
    """[I] coupelles en croix et girouette"""
    for k in range(4):
        a = k / 4 * 2 * math.pi
        vs = C.bm_cyl(B.bm, G(x, y, z), G(x + math.cos(a) * .5 * s, y + math.sin(a) * .5 * s, z), .02, .02, 3); B.paint(vs, FER, .02)
        vs = C.bm_ico(B.bm, G(x + math.cos(a) * .55 * s, y + math.sin(a) * .55 * s, z), .11 * s, 1); B.paint(vs, CUIVRE, .03)
    vs = C.bm_cyl(B.bm, G(x - .6 * s, y, z + .35 * s), G(x + .6 * s, y, z + .35 * s), .03, .03, 3); B.paint(vs, FER, .02)
    F = Frame(x - .55 * s, y, z + .35 * s, 0); box(B, F, -.02, .02, -.22 * s, .02, -.15 * s, .15 * s, CUIVRE, .02)


def mat_anemo(B, x, y, z0, rnd):
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .3), G(x, y, z0 + 5.5), .1, .06, 6); B.paint(vs, FER, .02)
    for zz in (1.5, 3.5): F = Frame(x, y, z0 + zz, 0); box(B, F, -.4, .4, -.04, .04, -.02, .02, FER, .02)
    anemometre(B, x, y, z0 + 5.5)


def labo(B, x, y, z0, ang, w, d, rnd):
    """[I] petit laboratoire rond à coupole, ballon captif"""
    r = min(w, d) * .55
    vs = C.bm_cyl(B.bm, G(x, y, z0 - .4), G(x, y, z0 + 1.1), r, r, 12); B.paint(vs, BLANC[rnd.randrange(3)], .02)
    coupole(B, x, y, z0 + 1.1, r * 1.02, BLEU[rnd.randrange(3)], 12, 4)
    F = Frame(x, y, z0, ang); window(B, F, 0, r, .6, .22, .3)
    ballon(B, x + r * .7, y, z0 + 1.0, .32, BALLON[rnd.randrange(5)], 1.4)


def hangar(B, x, y, z0, ang, w, d, rnd):
    """[I] hangar à ballons : voûte claire, grande porte"""
    F = Frame(x, y, z0, ang)
    box(B, F, -w / 2, w / 2, -d / 2, d / 2, -.4, 1.0, BLANC[2], .02)
    for k in range(6):
        a0, a1 = k / 6 * math.pi, (k + 1) / 6 * math.pi
        vs = [B.bm.verts.new(F.p(*p)) for p in ((-w / 2 - .05, -d / 2 + d * (1 - math.cos(a0)) / 2, 1.0 + math.sin(a0) * d * .45), (w / 2 + .05, -d / 2 + d * (1 - math.cos(a0)) / 2, 1.0 + math.sin(a0) * d * .45),
                                               (w / 2 + .05, -d / 2 + d * (1 - math.cos(a1)) / 2, 1.0 + math.sin(a1) * d * .45), (-w / 2 - .05, -d / 2 + d * (1 - math.cos(a1)) / 2, 1.0 + math.sin(a1) * d * .45))]
        B.bm.faces.new(vs); B.paint(vs, BLEU[2], .03)
    box(B, F, -w / 3, w / 3, d / 2, d / 2 + .02, -.2, .85, H('#7a7a84'), .02)


def navire_ballon(B, x, y, z, ang, rnd):
    """[C] navire à ballon ; [I] petite coque de bois, deux ballons au-dessus, aucune figure ni emblème"""
    F = Frame(x, y, z, ang)
    box(B, F, -.45, .45, -1.3, 1.3, -.2, .35, H('#8a6440'), .04)
    box(B, F, -.3, .3, 1.3, 1.6, -.1, .35, H('#7a5434'), .04)
    for v in (-.6, .6):
        px, py = F.x + v * F.f[0], F.y + v * F.f[1]; ballon(B, px, py, z + .35, .7, BALLON[rnd.randrange(5)], 1.6)
