"""RISK OP — arènes de combat à l'échelle des personnages (09/12/2026).
Demande : « recrée un environnement à part qui correspond à la DA des spritesheets et à l'île où se déroule le combat ; le combat se déroule
dans un environnement à la taille des persos ». Les planches de personnages sont des dessins animés en aplats (style OPTC) : les décors sont donc
modélisés ici puis RENDUS en images (même style : aplats 3 tons, trait d'encre) et posés dans le jeu comme les personnages (images face caméra),
sur un sol peint. 12 ambiances ; chaque île du jeu en reçoit une (src/essai/8j-arene.js). Tout est générique : aucun bâtiment, personnage,
logo ni navire identifiable. Formes, couleurs, tailles : [I].
Unités : celles du jeu (personnage ≈ 0,95 u à l'écran en combat ; maison ≈ 2,6 u ; case de combat 1,2 u).
Usage dans le Blender de l'utilisateur : import arene_kit as A; A.lancer(dossier)  (scène « RK_Arenes », une image par pas de minuterie)."""
import json
import math
import os
import random
import bpy
from mathutils import Vector, Matrix
import ui_icones2 as K

SC = 'RK_Arenes'
RES = 512
ELEV = math.radians(40)
AZ = math.radians(-24)

K.PAL.update({
    'gres': ((.93, .78, .55), (.70, .48, .42), (1, .92, .72)), 'gres2': ((.84, .64, .42), (.58, .38, .34), (.96, .80, .58)),
    'paille': ((.92, .78, .40), (.66, .48, .26), (1, .92, .62)), 'neige': ((.97, .98, 1.0), (.66, .74, .90), (1, 1, 1)),
    'basalte': ((.30, .28, .30), (.14, .12, .18), (.48, .45, .48)), 'lave': ((1.0, .45, .10), (.80, .18, .06), (1, .85, .40)),
    'metal': ((.62, .66, .72), (.34, .36, .46), (.90, .92, .96)), 'jaune': ((.98, .80, .18), (.70, .46, .10), (1, .95, .60)),
    'rose': ((.98, .62, .78), (.72, .34, .52), (1, .86, .92)), 'creme': ((1.0, .95, .84), (.80, .68, .66), (1, 1, .96)),
    'choco': ((.46, .26, .16), (.24, .12, .10), (.64, .40, .26)), 'menthe': ((.56, .90, .76), (.26, .58, .52), (.84, 1, .92)),
    'nuage': ((.98, .98, 1.0), (.74, .80, .94), (1, 1, 1)), 'ciel': ((.62, .80, .98), (.36, .52, .80), (.86, .94, 1)),
    'mousse': ((.36, .58, .28), (.16, .32, .24), (.56, .76, .38)), 'violet': ((.44, .34, .52), (.22, .16, .30), (.62, .52, .70)),
    'marais': ((.36, .38, .30), (.18, .18, .20), (.52, .54, .42)), 'tuile': ((.36, .42, .52), (.18, .20, .32), (.54, .62, .74)),
    'laque': ((.86, .18, .12), (.50, .06, .12), (1, .46, .34)), 'sakura': ((1.0, .76, .86), (.80, .48, .62), (1, .92, .96)),
    'sapin': ((.18, .46, .30), (.06, .24, .22), (.34, .64, .42)), 'paume': ((.30, .66, .26), (.12, .38, .24), (.54, .86, .38)),
    'bois3': ((.72, .52, .30), (.46, .28, .20), (.90, .72, .46)), 'vert2': ((.48, .70, .30), (.22, .42, .24), (.70, .88, .44)),
})
M, obj, boite, tour, sphere, tube, toit, pyramide = K.mat, K.obj, K.boite, K.tour, K.sphere, K.tube, K.toit, K.pyramide


# ---------- éléments ----------
def fenetres(C, x, y, w, d, h, z0=0.0, col='vitre', rz=0.0, n=2):
    for k in range(n):
        u = (k + .5) / n - .5
        boite('fen', C, col, .2, .05, .26, (x + u * w * .7, y - d / 2 - .02, z0 + h * .58), (0, 0, rz), bev=.015, ep=.02)


def maison(C, mur='mur', toit_c='toit_r', w=2.0, d=1.6, h=1.3, toit_h=.9, deux=False, chem=False, rz=0.0, neige=False):
    hh = h * (1.7 if deux else 1)
    boite('mur', C, mur, w, d, hh, (0, 0, hh / 2))
    boite('soubas', C, 'pierre', w + .06, d + .06, .22, (0, 0, .11), bev=.02)
    toit('toit', C, toit_c, w, d, toit_h, (0, 0, hh), deb=.16)
    if neige: toit('neige', C, 'neige', w * .98, d * 1.02, toit_h * .55, (0, 0, hh + toit_h * .5), deb=.17)
    boite('porte', C, 'bois2', .42, .05, .72, (0, -d / 2 - .02, .38), bev=.02, ep=.02)
    fenetres(C, 0, 0, w, d, h)
    if deux: fenetres(C, 0, 0, w, d, h, z0=h * .85)
    if chem: boite('chem', C, 'pierre', .26, .26, .7, (w * .28, d * .15, hh + toit_h * .45), bev=.02)


def maison_plate(C, mur='gres', w=2.0, d=1.7, h=1.5, dome=False, auvent=None):
    boite('mur', C, mur, w, d, h, (0, 0, h / 2), bev=.06)
    boite('rebord', C, 'gres2', w + .1, d + .1, .14, (0, 0, h + .05), bev=.03)
    if dome: tour('dome', C, 'blanc', [(.62, 0), (.6, .3), (.45, .58), (.2, .74), (0, .78)], (w * .18, 0, h + .1), n=32)
    boite('porte', C, 'bois2', .44, .05, .8, (-.3, -d / 2 - .02, .42), bev=.03, ep=.02)
    boite('fen', C, 'noir', .3, .05, .32, (.45, -d / 2 - .02, .95), bev=.03, ep=.02)
    if auvent:
        boite('auvent', C, auvent, .9, .6, .05, (-.3, -d / 2 - .3, 1.0), (math.radians(-18), 0, 0), bev=.0, ep=.02)
        for s in (-1, 1): tube('pt', C, 'bois2', [(-.3 + s * .42, -d / 2 - .55, 0), (-.3 + s * .42, -d / 2 - .55, .92)], .03, n=6, ep=.012)


def hutte(C):
    for x in (-.7, .7):
        for y in (-.55, .55): tube('pilotis', C, 'bois2', [(x, y, 0), (x, y, .55)], .07, n=8)
    boite('plancher', C, 'bois3', 1.7, 1.4, .12, (0, 0, .6), bev=.02)
    boite('mur', C, 'bois3', 1.4, 1.1, .8, (0, 0, 1.06), bev=.03)
    tour('toit', C, 'paille', [(1.25, 0), (.9, .35), (.4, .75), (0, .95)], (0, 0, 1.4), n=10)
    boite('porte', C, 'noir', .36, .05, .55, (0, -.57, .95), bev=.02, ep=.02)


def chalet(C):
    maison(C, mur='bois3', toit_c='bois2', w=1.9, d=1.6, h=1.2, toit_h=.95, chem=True, neige=True)


def tour_fort(C, h=3.4):
    tour('tour', C, 'pierre', [(.85, 0), (.8, h * .9), (0, h * .9)], n=28)
    tour('creneau', C, 'pierre', [(.98, h * .9), (.98, h * .9 + .35), (0, h * .9 + .35)], n=28)
    for k in range(8):
        a = k * math.pi / 4; boite('mer', C, 'pierre', .26, .2, .24, (.9 * math.cos(a), .9 * math.sin(a), h * .9 + .47), (0, 0, a), bev=.02)
    boite('porte', C, 'bois2', .5, .1, .85, (0, -.82, .45), bev=.03, ep=.02)
    for z in (1.5, 2.4): boite('meur', C, 'noir', .12, .08, .38, (0, -.8, z), bev=.01, ep=.015)


def mur_fort(C):
    boite('mur', C, 'pierre', 2.6, .6, 1.4, (0, 0, .7), bev=.04)
    for k in range(5): boite('mer', C, 'pierre', .34, .62, .3, (-1.04 + k * .52, 0, 1.55), bev=.02)


def canon(C):
    for s in (-1, 1): tour('roue', C, 'bois2', [(0, -.05), (.32, -.05), (.32, .05), (0, .05)], (s * .3, 0, .32), (0, math.pi / 2, 0), n=16)
    boite('affut', C, 'bois', .45, .9, .22, (0, .05, .35), bev=.03)
    tube('fut', C, 'noir', [(0, .45, .55), (0, -.75, .72)], [.2, .14], n=16)


def maison_gateau(C, base='rose', creme='creme', h=1.6):
    tour('etage1', C, base, [(1.1, 0), (1.1, h * .6), (0, h * .6)], n=32)
    tour('glacage1', C, creme, [(1.16, h * .5), (1.16, h * .66), (0, h * .66)], n=32)
    tour('etage2', C, 'choco', [(.75, h * .66), (.75, h * 1.1), (0, h * 1.1)], n=32)
    tour('glacage2', C, creme, [(.8, h * 1.02), (.8, h * 1.16), (0, h * 1.16)], n=32)
    sphere('cerise', C, 'rouge', .22, (0, 0, h * 1.32))
    boite('porte', C, 'choco', .4, .1, .66, (0, -1.08, .34), bev=.04, ep=.02)
    for k in range(6):
        a = k * math.pi / 3; sphere('gout', C, creme, .1, (1.12 * math.cos(a), 1.12 * math.sin(a), h * .48), (1, 1, 1.6))


def maison_ronde(C, mur='blanc', toit_c='ciel'):
    tour('mur', C, mur, [(1.0, 0), (1.0, 1.25), (0, 1.25)], n=32)
    tour('toit', C, toit_c, [(1.15, 1.25), (.8, 1.65), (.3, 1.9), (0, 1.95)], n=32)
    boite('porte', C, 'bois3', .42, .1, .7, (0, -.98, .36), bev=.04, ep=.02)
    for a in (-.6, .6): boite('fen', C, 'vitre', .22, .08, .26, (math.sin(a) * 1.0, -math.cos(a) * 1.0, .82), (0, 0, a), bev=.02, ep=.015)


def maison_japon(C):
    boite('socle', C, 'pierre', 2.2, 1.8, .25, (0, 0, .12), bev=.03)
    boite('mur', C, 'creme', 1.9, 1.5, 1.05, (0, 0, .77), bev=.02)
    for x in (-.95, -.32, .32, .95): boite('poteau', C, 'bois2', .1, 1.55, 1.08, (x, 0, .79), bev=.01, ep=.02)
    bm_t = toit('toit', C, 'tuile', 2.1, 1.7, .7, (0, 0, 1.3), deb=.32)
    boite('shoji', C, 'blanc', .7, .05, .62, (0, -.77, .7), bev=.01, ep=.02)


def torii(C):
    for s in (-1, 1): tube('pilier', C, 'laque', [(s * .8, 0, 0), (s * .78, 0, 2.2)], .1, n=12)
    boite('nuki', C, 'laque', 2.0, .14, .14, (0, 0, 1.7), bev=.02)
    tube('kasagi', C, 'noir', [(-1.25, 0, 2.38), (0, 0, 2.28), (1.25, 0, 2.38)], .12, n=10, sc=(1, .7))


def lanterne_pierre(C):
    tour('l', C, 'pierre', [(.32, 0), (.3, .12), (.1, .2), (.1, .7), (.3, .72), (.28, .95), (.36, 1.0), (.1, 1.2), (0, 1.25)], n=8)
    boite('feu', C, 'jaune', .2, .2, .16, (0, 0, .82), bev=.01, ep=.01)


def maison_penchee(C):
    b = boite('mur', C, 'violet', 1.6, 1.4, 1.9, (0, 0, .95), (0, math.radians(6), 0))
    toit('toit', C, 'noir', 1.6, 1.4, 1.1, (.1, 0, 1.9), deb=.2).rotation_euler = (0, math.radians(9), 0)
    boite('porte', C, 'noir', .4, .05, .8, (-.05, -.72, .42), bev=.02, ep=.02)
    for z in (.95, 1.5): boite('fen', C, 'jaune', .24, .05, .3, (.35, -.72, z), bev=.01, ep=.015)


def maison_labo(C):
    boite('bloc', C, 'metal', 2.4, 1.7, 1.5, (0, 0, .75), bev=.05)
    boite('bande', C, 'jaune', 2.42, 1.72, .2, (0, 0, .25), bev=.01)
    tour('cuve', C, 'blanc', [(.42, 0), (.42, 1.0), (.3, 1.15), (0, 1.2)], (.6, .2, 1.5), n=24)
    boite('porte', C, 'noir', .6, .05, .9, (-.5, -.86, .45), bev=.02, ep=.02)


# arbres
def arbre_rond(C, h=2.4, feuille='feuille', tronc='bois2'):
    tube('tronc', C, tronc, [(0, 0, 0), (.05, 0, h * .55)], [.17, .12], n=10)
    for i, (dx, dy, dz, r) in enumerate([(0, 0, .72, .62), (.32, .1, .6, .45), (-.3, -.08, .62, .46), (0, .05, .95, .42), (.1, -.25, .7, .4)]):
        sphere('feuil', C, feuille, r * h / 2.4, (dx * h / 2.4, dy * h / 2.4, dz * h))


def palmier(C, h=3.0, courbe=.6):
    pts = [(courbe * (u ** 1.6), 0, h * u) for u in [i / 8 for i in range(9)]]
    tube('stipe', C, 'bois3', pts, [.15 - .05 * i / 8 for i in range(9)], n=10)
    top = Vector(pts[-1])
    for k in range(7):
        a = k * 2 * math.pi / 7; fx, fy = math.cos(a), math.sin(a)
        fr = [top + Vector((fx * 1.3 * u, fy * 1.3 * u, .25 * u - .9 * u * u)) for u in [i / 6 for i in range(7)]]
        tube('palme', C, 'paume', [tuple(v) for v in fr], [.05, .2, .26, .24, .18, .1, .01], n=8, sc=(1, .18))
    for k in range(3): sphere('coco', C, 'bois2', .1, (top.x + .1 * math.cos(k * 2.1), .1 * math.sin(k * 2.1), top.z - .15))


def sapin(C, h=3.0, neige=False):
    tube('tronc', C, 'bois2', [(0, 0, 0), (0, 0, .5)], .14, n=8)
    for k in range(4):
        z = .35 + k * h * .2; r = (1.0 - k * .2) * h * .3
        tour('etage', C, 'sapin', [(r, z), (r * .55, z + h * .14), (0, z + h * .3)], n=12)
        if neige: tour('neige', C, 'neige', [(r * .72, z + h * .1), (r * .4, z + h * .2), (0, z + h * .3)], n=12)


def arbre_mort(C, h=2.6, col='bois2'):
    rnd = random.Random(4)
    tube('tronc', C, col, [(0, 0, 0), (.08, 0, h * .45), (-.05, .05, h * .8)], [.18, .11, .06], n=8)
    for k in range(5):
        a = rnd.uniform(0, 6.28); z = h * rnd.uniform(.4, .8); L = rnd.uniform(.5, .9)
        tube('branche', C, col, [(0, 0, z), (math.cos(a) * L * .6, math.sin(a) * L * .6, z + L * .3), (math.cos(a + .4) * L, math.sin(a + .4) * L, z + L * .55)], [.06, .035, .01], n=6)


def sucette(C, h=2.4, col='rose'):
    tube('baton', C, 'blanc', [(0, 0, 0), (0, 0, h * .7)], .06, n=8)
    tour('disque', C, col, [(0, -.12), (.62, -.12), (.66, 0), (.62, .12), (0, .12)], (0, 0, h * .7 + .5), (math.pi / 2, 0, 0), n=32)
    tour('spirale', C, 'blanc', [(.34, -.13), (.42, -.13), (.42, .13), (.34, .13)], (0, 0, h * .7 + .5), (math.pi / 2, 0, 0), n=32, ep=0)


def sucre_orge(C, h=1.8):
    pts = [(0, 0, 0), (0, 0, h * .8), (.1, 0, h * .95), (.35, 0, h), (.55, 0, h * .9), (.6, 0, h * .78)]
    tube('canne', C, 'rouge', pts, .11, n=12)


def macaron(C):
    for k, (z, col) in enumerate([(0, 'menthe'), (.26, 'creme'), (.4, 'menthe')]):
        tour('m%d' % k, C, col, [(0, 0), (.55, 0), (.6, .07), (.55, .16), (0, .17)] if col != 'creme' else [(0, 0), (.5, 0), (.5, .1), (0, .1)], (0, 0, z), n=32)


def nuage(C, s=1.0):
    for i, (dx, dy, dz, r) in enumerate([(0, 0, .5, .6), (.55, .1, .4, .45), (-.55, -.05, .42, .46), (.2, -.3, .7, .38), (-.15, .25, .75, .4)]):
        sphere('nuage', C, 'nuage', r * s, (dx * s, dy * s, dz * s), (1, 1, .8))


def colonne(C, h=2.2, casse=True):
    tour('col', C, 'blanc', [(.36, 0), (.3, .2), (.26, .25), (.24, h), (0, h)], n=16)
    if not casse: tour('chap', C, 'blanc', [(.36, h), (.36, h + .2), (0, h + .2)], n=16)


def champignon(C, h=1.8, col='rouge'):
    tube('pied', C, 'creme', [(0, 0, 0), (0, 0, h * .6)], [.22, .16], n=12)
    tour('chapeau', C, col, [(.9, h * .55), (.75, h * .8), (.4, h * .97), (0, h)], n=24)
    for k in range(5):
        a = k * 1.3; sphere('point', C, 'blanc', .1, (.55 * math.cos(a), .55 * math.sin(a), h * .86), (1, 1, .4))


def arbre_geant(C, h=4.2):
    tube('tronc', C, 'bois', [(0, 0, 0), (0, 0, h * .6)], [.55, .4], n=14)
    for k in range(4):
        a = k * math.pi / 2 + .4; tube('racine', C, 'bois', [(0, 0, .5), (.55 * math.cos(a), .55 * math.sin(a), .15), (.9 * math.cos(a), .9 * math.sin(a), 0)], [.2, .14, .05], n=8)
    for i, (dx, dy, dz, r) in enumerate([(0, 0, .72, 1.25), (.75, .2, .62, .9), (-.7, -.1, .64, .95), (0, .1, .95, .85)]):
        sphere('feuil', C, 'mousse', r * h / 4.2, (dx * h / 4.2, dy * h / 4.2, dz * h))


def cabane(C):
    for k in range(5): tube('rondin', C, 'bois3', [(-1.0, -.7, .15 + k * .26), (1.0, -.7, .15 + k * .26)], .13, n=10)
    boite('mur', C, 'bois3', 1.9, 1.3, 1.3, (0, 0, .65), bev=.03)
    toit('toit', C, 'mousse', 1.9, 1.4, .8, (0, 0, 1.3), deb=.2)
    boite('porte', C, 'bois2', .42, .05, .7, (0, -.86, .36), bev=.02, ep=.02)


def souche(C):
    tour('souche', C, 'bois', [(.5, 0), (.42, .35), (.4, .45), (0, .45)], n=16)
    tour('cerne', C, 'bois3', [(.38, .45), (.38, .46), (0, .46)], n=16, ep=0)


def tombe(C, croix=False):
    if croix:
        boite('v', C, 'pierre', .16, .12, .9, (0, 0, .45), bev=.02); boite('h', C, 'pierre', .55, .12, .14, (0, 0, .66), bev=.02)
    else:
        boite('st', C, 'pierre', .55, .16, .75, (0, 0, .37), bev=.06); tour('haut', C, 'pierre', [(.275, 0), (.275, .08), (0, .3)], (0, 0, .74), (math.pi / 2, 0, 0), n=16)
    boite('terre', C, 'marais', .7, .9, .08, (0, -.3, .04), bev=.03, ep=.02)


def cerisier(C, h=2.6):
    arbre_rond(C, h, feuille='sakura', tronc='bois2')


def rocher(C, col='roche', s=1.0, rnd=None):
    rnd = rnd or random.Random(1)
    for k, (dx, dy, r) in enumerate([(0, 0, .75), (.6, .2, .48), (-.5, .25, .42)]):
        o = sphere('roc', C, col, r * s, (dx * s, dy * s, r * s * .35), (1.1, .95, .8), (rnd.uniform(0, .4), rnd.uniform(0, .4), rnd.uniform(0, 3)))
        o.modifiers.new('dec', 'DECIMATE').ratio = .12
        o.modifiers.move(len(o.modifiers) - 1, 0)


def buisson(C, col='feuille', s=1.0):
    for i, (dx, dy, dz, r) in enumerate([(0, 0, .3, .38), (.3, .1, .24, .28), (-.28, -.06, .25, .3)]):
        sphere('b', C, col, r * s, (dx * s, dy * s, dz * s), (1, 1, .85))


def caisse(C, col='bois3'):
    boite('caisse', C, col, .7, .7, .7, (0, 0, .35), bev=.03)
    for s in (-1, 1): boite('lat', C, 'bois2', .72, .05, .12, (0, -.36, .35 + s * .22), bev=.01, ep=.015)


def tonneau(C, col='bois'):
    tour('t', C, col, [(.3, 0), (.36, .2), (.38, .4), (.36, .6), (.3, .8), (0, .8)], n=20)
    for z in (.16, .64): tour('cercle', C, 'noir', [(.355, z - .03), (.37, z), (.355, z + .03)], n=20, ep=0)


def jarre(C):
    tour('j', C, 'gres2', [(0, 0), (.22, 0), (.38, .25), (.4, .45), (.26, .7), (.18, .78), (.22, .84), (0, .84)], n=20)


def barriere(C, col='bois3'):
    for x in (-.9, 0, .9): boite('pieu', C, col, .1, .1, .7, (x, 0, .35), bev=.015)
    for z in (.28, .55): boite('lisse', C, col, 2.0, .06, .09, (0, 0, z), bev=.01)


def lampadaire(C):
    tube('mat', C, 'noir', [(0, 0, 0), (0, 0, 1.9)], [.06, .04], n=8)
    boite('lanterne', C, 'jaune', .2, .2, .26, (0, 0, 2.02), bev=.02, ep=.02)
    pyramide('chap', C, 'noir', .2, .16, (0, 0, 2.23))


def borne_danger(C):
    boite('b', C, 'jaune', .7, .4, .6, (0, 0, .3), bev=.04)
    for k in range(3): boite('r', C, 'noir', .14, .42, .62, (-.22 + k * .22, 0, .3), (0, math.radians(30), 0), bev=0, ep=0)


def fougere(C):
    for k in range(7):
        a = k * 2 * math.pi / 7
        fr = [(math.cos(a) * .7 * u, math.sin(a) * .7 * u, .05 + .6 * u - .45 * u * u) for u in [i / 5 for i in range(6)]]
        tube('fronde', C, 'paume', fr, [.03, .12, .14, .12, .07, .01], n=8, sc=(1, .2))


def drapeau_blanc(C):
    tube('mat', C, 'bois2', [(0, 0, 0), (0, 0, 2.6)], .04, n=8)
    import bmesh
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in [(0, 0, 2.55), (.9, 0, 2.45), (.85, 0, 1.95), (0, 0, 2.0)]]; bm.faces.new(vs)
    obj('drap', bm, C, 'blanc', .015, lisse=False)


# ---------- ambiances : sol (couleurs) et décors (nom, fonction, classe : grand = case bloquée, petit = couvert, bord = pourtour) ----------
def _r(f, *a, **k): return lambda C: f(C, *a, **k)


THEMES = {
    'village': {'sol': [(.47, .74, .30), (.40, .66, .26), (.58, .82, .36)], 'sol2': [(.80, .66, .44), (.70, .55, .36), (.88, .76, .54)], 'sable': (.93, .86, .64),
                'props': [('maison_r', _r(maison, 'mur', 'toit_r', chem=True), 'grand'), ('maison_b', _r(maison, 'mur2', 'toit_b'), 'grand'), ('maison_o', _r(maison, 'mur', 'toit_o', deux=True), 'grand'),
                          ('arbre', _r(arbre_rond), 'grand'), ('arbre2', _r(arbre_rond, 2.0, 'vert2'), 'grand'), ('rocher', _r(rocher), 'grand'),
                          ('buisson', _r(buisson), 'petit'), ('caisse', _r(caisse), 'petit'), ('tonneau', _r(tonneau), 'petit'), ('barriere', _r(barriere), 'petit')]},
    'jungle': {'sol': [(.30, .58, .22), (.24, .48, .20), (.42, .68, .28)], 'sol2': [(.52, .40, .26), (.42, .30, .20), (.62, .50, .32)], 'sable': (.94, .86, .62),
               'props': [('hutte', _r(hutte), 'grand'), ('palmier', _r(palmier), 'grand'), ('palmier2', _r(palmier, 2.5, -.5), 'grand'), ('arbre', _r(arbre_rond, 2.8, 'mousse'), 'grand'),
                         ('rocher', _r(rocher, 'mousse'), 'grand'), ('fougere', _r(fougere), 'petit'), ('buisson', _r(buisson, 'mousse'), 'petit'), ('tonneau', _r(tonneau), 'petit')]},
    'desert': {'sol': [(.94, .80, .54), (.86, .70, .44), (1.0, .88, .64)], 'sol2': [(.86, .70, .50), (.76, .60, .42), (.94, .80, .60)], 'sable': (.98, .88, .64),
               'props': [('maison', _r(maison_plate, auvent='rouge'), 'grand'), ('maison_dome', _r(maison_plate, 'gres2', dome=True), 'grand'), ('palmier', _r(palmier), 'grand'),
                         ('rocher', _r(rocher, 'gres2'), 'grand'), ('jarre', _r(jarre), 'petit'), ('caisse', _r(caisse), 'petit'), ('tonneau', _r(tonneau), 'petit')]},
    'neige': {'sol': [(.94, .96, 1.0), (.82, .88, .96), (1, 1, 1)], 'sol2': [(.76, .84, .94), (.66, .74, .88), (.86, .92, 1)], 'sable': (.86, .90, .96),
              'props': [('chalet', _r(chalet), 'grand'), ('sapin', _r(sapin, 3.0, True), 'grand'), ('sapin2', _r(sapin, 2.4, True), 'grand'), ('rocher', _r(rocher, 'pierre'), 'grand'),
                        ('tonneau', _r(tonneau), 'petit'), ('caisse', _r(caisse), 'petit'), ('lampadaire', _r(lampadaire), 'petit')]},
    'volcan': {'sol': [(.34, .30, .30), (.26, .22, .24), (.44, .40, .38)], 'sol2': [(.90, .40, .12), (.70, .22, .08), (1, .66, .26)], 'sable': (.40, .36, .34),
               'props': [('labo', _r(maison_labo), 'grand'), ('rocher', _r(rocher, 'basalte'), 'grand'), ('rocher2', _r(rocher, 'basalte', 1.3), 'grand'), ('mort', _r(arbre_mort, 2.6, 'basalte'), 'grand'),
                         ('borne', _r(borne_danger), 'petit'), ('caisse', _r(caisse, 'metal'), 'petit'), ('tonneau', _r(tonneau, 'metal'), 'petit')]},
    'ville': {'sol': [(.74, .72, .68), (.62, .60, .58), (.84, .82, .78)], 'sol2': [(.86, .76, .60), (.74, .64, .50), (.94, .86, .70)], 'sable': (.90, .84, .68),
              'props': [('maison', _r(maison, 'mur', 'tuile', deux=True), 'grand'), ('maison2', _r(maison, 'mur2', 'toit_r', deux=True, chem=True), 'grand'), ('maison3', _r(maison, 'pierre', 'toit_b', deux=True), 'grand'),
                        ('arbre', _r(arbre_rond, 2.2), 'grand'), ('lampadaire', _r(lampadaire), 'petit'), ('caisse', _r(caisse), 'petit'), ('tonneau', _r(tonneau), 'petit')]},
    'forteresse': {'sol': [(.70, .70, .70), (.58, .58, .60), (.82, .82, .82)], 'sol2': [(.50, .70, .34), (.40, .60, .28), (.62, .80, .42)], 'sable': (.90, .86, .74),
                   'props': [('tour', _r(tour_fort), 'grand'), ('mur', _r(mur_fort), 'grand'), ('maison', _r(maison, 'blanc', 'toit_b', deux=True), 'grand'), ('drapeau', _r(drapeau_blanc), 'grand'),
                             ('canon', _r(canon), 'petit'), ('caisse', _r(caisse), 'petit'), ('tonneau', _r(tonneau), 'petit')]},
    'bonbon': {'sol': [(.98, .74, .84), (.90, .60, .74), (1, .88, .92)], 'sol2': [(.56, .34, .22), (.44, .24, .16), (.68, .46, .30)], 'sable': (1, .92, .80),
               'props': [('gateau', _r(maison_gateau), 'grand'), ('gateau2', _r(maison_gateau, 'menthe', 'creme', 1.9), 'grand'), ('sucette', _r(sucette), 'grand'), ('sucette2', _r(sucette, 2.0, 'menthe'), 'grand'),
                         ('canne', _r(sucre_orge), 'petit'), ('macaron', _r(macaron), 'petit')]},
    'ciel': {'sol': [(.97, .97, 1.0), (.86, .90, .98), (1, 1, 1)], 'sol2': [(.76, .88, .98), (.64, .78, .94), (.88, .95, 1)], 'sable': (.94, .96, 1),
             'props': [('maison', _r(maison_ronde), 'grand'), ('maison2', _r(maison_ronde, 'creme', 'jaune'), 'grand'), ('nuage', _r(nuage, 1.3), 'grand'), ('colonne', _r(colonne), 'grand'), ('palmier', _r(palmier, 2.6), 'grand'),
                      ('nuage_p', _r(nuage, .6), 'petit'), ('buisson', _r(buisson, 'vert2'), 'petit')]},
    'foret': {'sol': [(.36, .60, .28), (.28, .50, .24), (.48, .70, .34)], 'sol2': [(.44, .52, .26), (.34, .42, .22), (.56, .62, .32)], 'sable': (.84, .80, .58),
              'props': [('geant', _r(arbre_geant), 'grand'), ('cabane', _r(cabane), 'grand'), ('champi', _r(champignon), 'grand'), ('rocher', _r(rocher, 'mousse'), 'grand'), ('arbre', _r(arbre_rond, 2.8, 'mousse'), 'grand'),
                        ('souche', _r(souche), 'petit'), ('buisson', _r(buisson, 'mousse'), 'petit'), ('fougere', _r(fougere), 'petit')]},
    'marais': {'sol': [(.40, .38, .42), (.30, .28, .34), (.50, .48, .52)], 'sol2': [(.32, .38, .28), (.24, .30, .22), (.42, .48, .36)], 'sable': (.56, .52, .50),
               'props': [('maison', _r(maison_penchee), 'grand'), ('mort', _r(arbre_mort, 2.8, 'noir'), 'grand'), ('mort2', _r(arbre_mort, 2.2, 'violet'), 'grand'), ('rocher', _r(rocher, 'violet'), 'grand'),
                         ('tombe', _r(tombe), 'petit'), ('croix', _r(tombe, True), 'petit'), ('tonneau', _r(tonneau, 'bois2'), 'petit')]},
    'japon': {'sol': [(.84, .74, .56), (.74, .64, .48), (.92, .84, .66)], 'sol2': [(.74, .74, .72), (.62, .62, .62), (.84, .84, .82)], 'sable': (.92, .86, .70),
              'props': [('maison', _r(maison_japon), 'grand'), ('cerisier', _r(cerisier), 'grand'), ('torii', _r(torii), 'grand'), ('rocher', _r(rocher, 'pierre'), 'grand'), ('sapin', _r(sapin, 2.6), 'grand'),
                        ('lanterne', _r(lanterne_pierre), 'petit'), ('tonneau', _r(tonneau), 'petit'), ('buisson', _r(buisson), 'petit')]},
}


# ---------- sols peints (tuilables) ----------
def _bruit(n, freq, rnd):
    import numpy as np
    g = rnd.random((freq, freq)).astype(np.float32)
    x = np.arange(n) * freq / n; i0 = np.floor(x).astype(int); f = x - i0; f = f * f * (3 - 2 * f); i1 = (i0 + 1) % freq
    a = g[i0][:, i0] * (1 - f)[None, :] + g[i0][:, i1] * f[None, :]; b = g[i1][:, i0] * (1 - f)[None, :] + g[i1][:, i1] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]


def sol_image(cols, n=512, seed=1, motif='herbe'):
    import numpy as np
    rnd = np.random.default_rng(seed)
    v = .55 * _bruit(n, 4, rnd) + .3 * _bruit(n, 12, rnd) + .15 * _bruit(n, 32, rnd)
    base, omb, clair = [np.array(c, np.float32) for c in cols]
    t = np.where(v < .42, 0, np.where(v < .62, 1, 2))      # aplats : ombre / base / clair
    img = np.where((t == 0)[..., None], omb, np.where((t == 1)[..., None], base, clair))
    # petits traits (brins, cailloux, fissures) en motif tuilable
    yy, xx = np.mgrid[0:n, 0:n]
    for k in range(int(n * n / 900)):
        cx, cy = rnd.integers(0, n, 2); L = rnd.integers(4, 9); ang = rnd.uniform(-.6, .6) + (np.pi / 2 if motif == 'herbe' else rnd.uniform(0, 3.1))
        col = clair if rnd.random() < .5 else omb
        for s in range(L):
            px = (cx + int(np.cos(ang) * s)) % n; py = (cy - int(np.sin(ang) * s)) % n
            img[py, px] = col; img[py, (px + 1) % n] = col
    if motif == 'pave':
        cell = 32; gx = (xx % cell < 2) | (((yy // cell) % 2 == 0) & (((xx + cell // 2) % cell) < 2)) | (yy % cell < 2)
        img[gx] = omb * .85
    return np.clip(img, 0, 1)


MOTIF = {'village': ('herbe', 'terre'), 'jungle': ('herbe', 'terre'), 'desert': ('sable', 'pave'), 'neige': ('neige', 'neige'), 'volcan': ('terre', 'terre'),
         'ville': ('pave', 'pave'), 'forteresse': ('pave', 'herbe'), 'bonbon': ('sable', 'terre'), 'ciel': ('neige', 'sable'), 'foret': ('herbe', 'terre'),
         'marais': ('terre', 'herbe'), 'japon': ('terre', 'pave')}


def ecrire_png(arr, path):
    import numpy as np
    h, w = arr.shape[:2]; im = bpy.data.images.new('tmp_sol', w, h, alpha=False)
    a = np.concatenate([arr[::-1], np.ones((h, w, 1), np.float32)], -1)
    im.pixels.foreach_set(a.astype(np.float32).ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)


# ---------- rendu ----------
def scene():
    s = bpy.data.scenes.get(SC) or bpy.data.scenes.new(SC)
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: s.render.engine = e; break
        except TypeError: pass
    r = s.render; r.film_transparent = True; r.resolution_x = r.resolution_y = RES; r.resolution_percentage = 100; r.use_freestyle = False
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'Standard'
    try: s.eevee.taa_render_samples = 32
    except Exception: pass
    if not s.world: s.world = bpy.data.worlds.new('AR_Monde')
    w = s.world; w.use_nodes = True
    for n in w.node_tree.nodes:
        if n.bl_idname == 'ShaderNodeBackground': n.inputs[0].default_value = (.5, .52, .6, 1); n.inputs[1].default_value = .35
    return s


def preparer(fn):
    s = scene()
    for o in list(s.collection.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(s.collection.children): bpy.data.collections.remove(c)
    C = bpy.data.collections.new('AR'); s.collection.children.link(C)
    fn(C); bpy.context.view_layer.update()
    d = Vector((0, -math.cos(ELEV), math.sin(ELEV))); d.rotate(Matrix.Rotation(AZ, 3, 'Z'))
    fwd = -d; right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd).normalized()
    pts = [o.matrix_world @ Vector(v) for o in C.all_objects if o.type == 'MESH' for v in o.bound_box]
    xs = [p.dot(right) for p in pts]; ys = [p.dot(up) for p in pts]
    cxp, cyp = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; size = max(max(xs) - min(xs), max(ys) - min(ys)) * 1.1 + .1
    ctr = right * cxp + up * cyp
    cam = bpy.data.cameras.new('AR_cam'); cam.type = 'ORTHO'; cam.ortho_scale = size; cam.clip_end = 200
    co = bpy.data.objects.new('AR_cam', cam); C.objects.link(co); co.location = ctr + d * 40
    co.rotation_euler = fwd.to_track_quat('-Z', 'Y').to_euler(); s.camera = co
    sun = bpy.data.lights.new('AR_soleil', 'SUN'); sun.energy = 4.2; sun.angle = math.radians(5); sun.use_shadow = False
    so = bpy.data.objects.new('AR_soleil', sun); C.objects.link(so); so.rotation_euler = (math.radians(48), math.radians(-28), math.radians(-30))
    # point d'ancrage (origine au sol) en pixels de l'image, haut = 0
    ax = (0 - cxp) / size * RES + RES / 2; ay = RES / 2 - (0 - cyp) / size * RES
    larg = max(abs(p.x) for p in pts) * 2; haut = max(p.z for p in pts)
    return s, {'upp': size / RES, 'ax': ax, 'ay': ay, 'w': larg, 'h': haut}


def lancer(dossier, themes=None, montrer=True):
    """rend sols et décors de chaque ambiance dans dossier/<ambiance>/ ; méta dans dossier/arenes.json ; marqueur FINI"""
    os.makedirs(dossier, exist_ok=True)
    for f in ('FINI',):
        try: os.remove(os.path.join(dossier, f))
        except OSError: pass
    jobs = []
    for th in (themes or list(THEMES)):
        jobs.append(('sol', th, None, None))
        for (nom, fn, cl) in THEMES[th]['props']: jobs.append(('prop', th, nom, (fn, cl)))
    meta = {}
    mp = os.path.join(dossier, 'arenes.json')
    if os.path.exists(mp):
        try: meta = json.load(open(mp, encoding='utf-8'))
        except Exception: meta = {}
    if montrer:
        try: bpy.context.window.scene = scene()
        except Exception: pass

    def pas():
        if not jobs:
            json.dump(meta, open(mp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            open(os.path.join(dossier, 'FINI'), 'w').write('ok'); return None
        kind, th, nom, x = jobs.pop(0); D = os.path.join(dossier, th); os.makedirs(D, exist_ok=True)
        T = meta.setdefault(th, {'props': {}}); T['sable'] = THEMES[th]['sable']
        try:
            if kind == 'sol':
                m1, m2 = MOTIF[th]
                ecrire_png(sol_image(THEMES[th]['sol'], seed=sum(map(ord, th)), motif=m1), os.path.join(D, 'sol_a.png'))
                ecrire_png(sol_image(THEMES[th]['sol2'], seed=sum(map(ord, th)) + 7, motif=m2), os.path.join(D, 'sol_b.png'))
            else:
                fn, cl = x; s, info = preparer(fn); s.render.filepath = os.path.join(D, nom + '.png')
                bpy.ops.render.render(write_still=True, scene=s.name)
                info['classe'] = cl; T['props'][nom] = info
        except Exception:
            import traceback; open(os.path.join(dossier, 'ERREUR_%s_%s' % (th, nom)), 'w').write(traceback.format_exc())
        return .2
    bpy.app.timers.register(pas, first_interval=.2)
