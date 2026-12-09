"""RISK OP — kit « ville portuaire » commun (09/12/2026) : phare, digue de pierre, jetées de bois, quais.
Sert à donner aux îles habitées un vrai port (plusieurs jetées, navires amarrés, digue et phare) et des côtes rocheuses.
[I] formes, couleurs, proportions (aucun phare, navire ou bâtiment identifiable de l'œuvre).
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port.
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, bitte, barque, navire
from rk_retrofutur import revolve

H = C.hexc
PIERRE, PIERRE2, BOIS, BOIS2 = H('#cfc6b2'), H('#a89c86'), H('#8a6040'), H('#6a4a30')
BLANC, ROUGE, VITRE = H('#f2eee6'), H('#c0392b'), H('#ffd77a')


def fxy(F, u, v): return (F.x + u * F.t[0] + v * F.f[0], F.y + u * F.t[1] + v * F.f[1])


def phare(B, x, y, z0, h=5.6, r=.62):
    """phare : socle de pierre, fût à bandes blanches et rouges, galerie, lanterne vitrée, toit conique"""
    revolve(B, x, y, [(r * 1.55, z0 - .6), (r * 1.55, z0 + .5), (r * 1.25, z0 + .5)], PIERRE2, 14, False)
    n = 4; dz = h / n
    for k in range(n):
        revolve(B, x, y, [(r * (1 - .14 * k / n), z0 + .5 + k * dz), (r * (1 - .14 * (k + 1) / n), z0 + .5 + (k + 1) * dz)], BLANC if k % 2 == 0 else ROUGE, 14, False)
    zt = z0 + .5 + h; rt = r * .86
    revolve(B, x, y, [(rt * 1.45, zt), (rt * 1.45, zt + .14), (0, zt + .14)], PIERRE2, 14)          # galerie
    revolve(B, x, y, [(rt * .78, zt + .14), (rt * .78, zt + .9)], VITRE, 12, False)                  # lanterne
    revolve(B, x, y, [(rt * .95, zt + .9), (0, zt + 1.6)], ROUGE, 12)                              # toit
    return zt + 1.6


def digue(B, pts, w=1.1, z=.55, col=PIERRE2):
    """digue de pierre (brise-lames) le long d'une polyligne posée sur la mer ; dessus clair, flancs jusqu'au fond"""
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-3: continue
        a = math.atan2(y1 - y0, x1 - x0); F = Frame((x0 + x1) / 2, (y0 + y1) / 2, 0, a)
        box(B, F, -w / 2, w / 2, -L / 2 - w * .3, L / 2 + w * .3, -1.9, z, col, .06)
        box(B, F, -w / 2 + .12, w / 2 - .12, -L / 2, L / 2, z, z + .06, PIERRE, .03)
        if i % 2 == 0: bitte(B, *fxy(F, w / 2 - .2, 0), z + .06)


def jetee(B, x, y, ang, L_, w=.9, z=.42):
    """jetée de bois sur pilotis : tablier en planches, pieux, bittes ; part de (x, y) vers ang"""
    F = Frame(x, y, 0, ang)
    box(B, F, -w / 2, w / 2, 0, L_, z - .1, z, BOIS, .08)
    k = 0; v = .4
    while v < L_:
        for u in (-w / 2 + .08, w / 2 - .08): box(B, F, u - .07, u + .07, v - .07, v + .07, -1.6, z + (.22 if k % 2 == 0 else 0), BOIS2, .04)
        v += 1.2; k += 1
    for v in (L_ * .5, L_ - .3): bitte(B, *fxy(F, w / 2 - .1, v), z)


def flotte_amarree(B, x, y, ang, L_, cote, rnd, navire_L=3.8, voiles=None):
    """navire au mouillage le long d'une jetée : coque parallèle à la jetée, du côté « cote » (+1 / -1)"""
    F = Frame(x, y, 0, ang); px, py = fxy(F, cote * (.45 + navire_L * .2), L_ * .55)
    navire(B, px, py, ang, navire_L, rnd, mats=2 if navire_L > 3 else 1, **({'voiles': voiles} if voiles else {}))


def barques(B, x, y, ang, L_, rnd, n=3):
    """barques de pêche le long d'une jetée"""
    F = Frame(x, y, 0, ang)
    for k in range(n):
        v = L_ * (.25 + .6 * k / max(1, n - 1)); s = 1 if k % 2 == 0 else -1
        bx, by = fxy(F, s * .85, v); barque(B, bx, by, .08, ang + rnd.uniform(-.2, .2), 1.1 + .3 * rnd.random(), [H('#3d64b8'), H('#b5533c'), H('#4f8a6a'), H('#d8b84a')][k % 4])
