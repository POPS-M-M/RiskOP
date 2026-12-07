"""RISK OP — kit PIERRE D'AIMANT (Lodestar, île 25).
[C] dernière île indiquée par le Log Pose, où convergent les routes de Grand Line ; l'œuvre ne montre pas son décor
(OP Fanpage « Lodestar Island Mystery », Sportskeeda, consultés le 06/12/2026).
[I] tout : aiguilles de magnétite veinées de rouille, mines (étais, rails, wagonnets), rose des vents dallée (motif générique),
observatoire à coupole et lunette, maisons d'escale, auberges, cabanes, entrepôts, quais, navires marchands génériques.
Aucun personnage, aucun Jolly Roger, aucune inscription, aucun navire identifiable.
Repère : x est, y sud, z haut (jeu) ; Frame de rk_port (v = façade avant).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad, prism_x, hip, maison as maison_port, MURS, TOITS
from rk_retrofutur import torus, revolve, coupole

H = C.hexc
G = C.g2b
MAGN, MAGN2, ROUILLE, BOIS, FER = H('#34363c'), H('#4a4c54'), H('#a0522d'), H('#7a5634'), H('#2e3036')


def aiguille(B, x, y, z0, h, r, rnd):
    """[I] aiguille de magnétite : prisme à 5 pans, pointe biseautée, veines de rouille"""
    n = 5; a0 = rnd.random() * 6; tilt = (rnd.uniform(-.25, .25), rnd.uniform(-.25, .25))
    bot = [G(x + math.cos(a0 + k / n * 2 * math.pi) * r, y + math.sin(a0 + k / n * 2 * math.pi) * r, z0 - .5) for k in range(n)]
    mid = [G(x + tilt[0] * h * .7 + math.cos(a0 + k / n * 2 * math.pi) * r * .7, y + tilt[1] * h * .7 + math.sin(a0 + k / n * 2 * math.pi) * r * .7, z0 + h * .75) for k in range(n)]
    top = G(x + tilt[0] * h, y + tilt[1] * h, z0 + h)
    vb = [B.bm.verts.new(p) for p in bot]; vm = [B.bm.verts.new(p) for p in mid]; vt = B.bm.verts.new(top)
    for k in range(n):
        B.bm.faces.new((vb[k], vb[(k + 1) % n], vm[(k + 1) % n], vm[k])); B.bm.faces.new((vm[k], vm[(k + 1) % n], vt))
    B.paint(vb + vm + [vt], lambda co: ROUILLE if (math.sin(co.z * 2.3 + co.x * 1.7) > .82) else C.mix(MAGN, MAGN2, .5 + .5 * math.sin(co.x * 3 + co.y * 2)), .03)


def mine(B, x, y, z0, ang, rnd):
    """[I] entrée de mine : cadre d'étais, bouche sombre, rails, deux wagonnets de minerai"""
    F = Frame(x, y, z0, ang)
    quad(B, F, [(-.7, .0, 0), (.7, .0, 0), (.7, .0, 1.4), (-.7, .0, 1.4)], H('#141416'), .01)
    for s in (-1, 1): box(B, F, s * .8 - .1, s * .8 + .1, -.1, .1, -.3, 1.6, BOIS, .03)
    box(B, F, -1.0, 1.0, -.12, .12, 1.5, 1.7, BOIS, .03)
    for s in (-.3, .3): box(B, F, s - .03, s + .03, .1, 4.0, -.02, .05, FER, .02)
    for v in (1.3, 2.8):
        box(B, F, -.32, .32, v - .4, v + .4, .1, .55, ROUILLE, .03)
        vs = C.bm_ico(B.bm, F.p(0, v, .62), .3, 1, (1, 1.2, .5), .2, v); B.paint(vs, MAGN, .04)


def rose_des_vents(B, cx, cy, z, r):
    """[I] rose des vents dallée : disque clair, étoile à 8 branches (motif générique, sans inscription)"""
    vs = [B.bm.verts.new(G(cx + math.cos(a) * r, cy + math.sin(a) * r, z)) for a in [k / 48 * 2 * math.pi for k in range(48)]]
    B.bm.faces.new(vs); B.paint(vs, H('#e8dcc0'), .02)
    for k in range(8):
        a = k / 8 * 2 * math.pi; L_ = r * (.92 if k % 2 == 0 else .6); w = r * .14
        for s, col in ((1, H('#2a4a6a')), (-1, H('#b0402a'))):
            p = [G(cx, cy, z + .02), G(cx + math.cos(a) * L_, cy + math.sin(a) * L_, z + .02), G(cx + math.cos(a + s * math.pi / 2) * w, cy + math.sin(a + s * math.pi / 2) * w, z + .02)]
            v3 = [B.bm.verts.new(q) for q in p]; B.bm.faces.new(v3 if s > 0 else v3[::-1]); B.paint(v3, col, .02)


def observatoire(B, x, y, z0, ang, rnd):
    """[I] observatoire du cap : tour ronde de pierre, coupole fendue, lunette tournée vers le large"""
    revolve(B, x, y, [(2.0, z0 - .5), (2.0, z0 + .6), (1.6, z0 + .6), (1.5, z0 + 5.0)], H('#d8d0bc'), 18, False)
    torus(B, x, y, z0 + 5.0, 1.55, .12, H('#8a7a5a'), 20, 4)
    coupole(B, x, y, z0 + 5.0, 1.5, H('#7a8a9a'), 18, 5, 1.0)
    p0 = G(x, y, z0 + 5.9); p1 = G(x + math.cos(ang) * 2.4, y + math.sin(ang) * 2.4, z0 + 7.3)
    vs = C.bm_cyl(B.bm, p0, p1, .22, .16, 8); B.paint(vs, H('#b08a3a'), .02)
    for k in range(6):
        a = k / 6 * 2 * math.pi; F = Frame(x + math.cos(a) * 1.52, y + math.sin(a) * 1.52, z0, a)
        quad(B, F, [(-.12, 0, 3.2), (.12, 0, 3.2), (.12, 0, 3.9), (-.12, 0, 3.9)], H('#2a3440'), .02)
    F = Frame(x, y, z0, ang); box(B, F, -1.4, 1.4, 1.6, 2.8, -.4, .25, H('#b8b0a0'), .03)


def maison(B, x, y, z0, ang, w, d, etages, rnd):
    """[I] maison d'escale : murs enduits clairs ou bois, toits variés"""
    mur = [MURS['creme'], MURS['ocre'], MURS['blanc'], H('#c8a27a'), MURS['ciel']][rnd.randrange(5)]
    couv = [TOITS['tuile'], TOITS['ardoise'], TOITS['sarcelle'], H('#6a4a3a')][rnd.randrange(4)]
    maison_port(B, x, y, z0, ang, w, d, etages, 'pignon' if rnd.random() < .7 else 'croupe', mur, couv, rnd, balcon=rnd.random() < .2, hfloor=.85)


def auberge(B, x, y, z0, ang, w, d, etages, rnd):
    """[I] auberge des équipages : façade de bois, balcon, enseigne vierge, lanterne"""
    maison_port(B, x, y, z0, ang, w, d, etages, 'croupe', H('#a87a52'), H('#5a3a2a'), rnd, balcon=True, hfloor=.85)
    F = Frame(x, y, z0, ang); box(B, F, w / 2 - .2, w / 2 + .3, d / 2 + .02, d / 2 + .08, 1.0, 1.35, H('#e8d8b0'), .02)


def cabane(B, x, y, z0, ang, s, rnd):
    """[I] cabane de mineur : rondins, toit à deux pans"""
    F = Frame(x, y, z0, ang); w = s * 1.6
    box(B, F, -w / 2, w / 2, -w * .35, w * .35, -.4, .7, BOIS, .05); prism_x(B, F, -w / 2 - .1, w / 2 + .1, -w * .4, w * .4, .7, .45, H('#4a3a2e'))
    quad(B, F, [(-.12, w * .35 + .02, 0), (.12, w * .35 + .02, 0), (.12, w * .35 + .02, .5), (-.12, w * .35 + .02, .5)], H('#2a1e16'), .02)


def pin(B, x, y, z, s, rnd):
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + .5 * s), .08 * s, .07 * s, 5); B.paint(vs, H('#5a4030'), .03)
    for k in range(3):
        vs = C.bm_cyl(B.bm, G(x, y, z + (.4 + k * .5) * s), G(x, y, z + (1.2 + k * .5) * s), (.6 - k * .15) * s, .02, 7); B.paint(vs, C.mix(H('#24583c'), H('#3e7a4a'), k / 3), .05)


def arbre_rond(B, x, y, z, s, rnd):
    vs = C.bm_cyl(B.bm, G(x, y, z - .2), G(x, y, z + .8 * s), .08 * s, .07 * s, 5); B.paint(vs, H('#6a4a34'), .03)
    vs = C.bm_ico(B.bm, G(x, y, z + 1.25 * s), .6 * s, 1, (1, 1, .9), .12, rnd.random() * 9); B.paint(vs, H('#4f8e3e'), .06)
