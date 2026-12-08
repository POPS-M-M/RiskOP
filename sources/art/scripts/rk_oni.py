"""RISK OP — kit ÎLE DU CRÂNE (Onigashima, île 27).
[C] île bâtie autour du crâne d'un être gigantesque semblable à Oars ; épée immense plantée à côté (one-piece.com, « The Secret of
Onigashima!? », consulté le 06/12/2026). [C?] cornes au sommet du crâne, château au-dessus (de mémoire).
[I] formes, proportions, couleurs. Le crâne est un relief de l'île, pas un emblème : aucun Jolly Roger, aucune inscription,
aucun personnage, aucun navire identifiable. Le reste (maisons, château, torii, lanternes) vient de rk_wano.
Repère : x est, y sud, z haut (jeu).
"""
import math
import rk_common as C
from rk_port import Frame, box, quad
from rk_retrofutur import revolve, torus

H = C.hexc
G = C.g2b
OS, OS2, CREUX = H('#e6dcc4'), H('#c8bca0'), H('#1e1a18')


def crane(B, cx, cy, z0, r, rnd):
    """[C : crâne géant] boîte crânienne, orbites et fosse nasale creusées en sombre, arcade, mâchoire et dents, deux cornes [C?] ;
    face au sud ; renvoie l'altitude du sommet"""
    sz = r * 1.05
    vs = C.bm_ico(B.bm, G(cx, cy - r * .1, z0 + sz * .95), r, 3, (1.0, 1.05, .95), .02, 3)
    B.paint(vs, lambda co: C.mix(H('#a89c84'), OS, max(0, min(1, (co.z - z0) / (2 * sz)))) if math.sin(co.x * 2.3 + co.z * 1.7) < .9 else H('#8a7e68'), .03)
    yf = cy + r * .9                                                                        # face avant (sud)
    for s in (-1, 1):                                                                       # orbites
        ex = cx + s * r * .38; ez = z0 + sz * .95
        vs = C.bm_ico(B.bm, G(ex, yf - r * .12, ez), r * .27, 2, (1, .45, .85), 0, 1); B.paint(vs, CREUX, .02)
    p = [G(cx - r * .1, yf + .02, z0 + sz * .58), G(cx + r * .1, yf + .02, z0 + sz * .58), G(cx, yf + .02, z0 + sz * .78)]
    v3 = [B.bm.verts.new(q) for q in p]; B.bm.faces.new(v3); B.paint(v3, CREUX, .01)
    F = Frame(cx, yf - r * .3, z0, math.pi / 2)                                             # mâchoire et dents
    box(B, F, -r * .55, r * .55, -r * .25, r * .3, -.4, sz * .4, OS2, .03)
    for k in range(9):
        u = -r * .44 + k * r * .11; box(B, F, u - r * .045, u + r * .045, r * .28, r * .36, sz * .4, sz * .52, OS, .02)
    for s in (-1, 1):                                                                       # cornes [C?]
        pts = []
        for k in range(16):
            t = k / 15; a = s * (.35 + .9 * t)
            pts.append(G(cx + s * r * (.6 + .75 * math.sin(t * 1.4)), cy - r * .1, z0 + sz * (1.45 + 1.1 * t)))
        vs = C.bm_tube(B.bm, pts, lambda t: r * .26 * (1 - .92 * t) + .05, 10); B.paint(vs, lambda co: C.mix(H('#8a7a62'), H('#3a3230'), max(0, min(1, (co.z - z0 - sz * 1.4) / (sz * 1.2)))), .03)
    return z0 + sz * 1.9


def epee(B, x, y, z0, h, rnd):
    """[C : épée immense plantée] lame inclinée enfoncée dans le sol, garde ronde, poignée tressée, pommeau"""
    lean = (.08, .05); w = 1.0; th = .22
    def P_(t, du, dv): return G(x + lean[0] * h * t + du, y + lean[1] * h * t + dv, z0 - 1.0 + h * t)
    bot = [P_(0, -w / 2, -th / 2), P_(0, w / 2, -th / 2), P_(0, w / 2, th / 2), P_(0, -w / 2, th / 2)]
    top = [P_(.78, -w / 2, -th / 2), P_(.78, w / 2, -th / 2), P_(.78, w / 2, th / 2), P_(.78, -w / 2, th / 2)]
    vb = [B.bm.verts.new(p) for p in bot]; vt = [B.bm.verts.new(p) for p in top]
    for k in range(4): B.bm.faces.new((vb[k], vb[(k + 1) % 4], vt[(k + 1) % 4], vt[k]))
    B.paint(vb + vt, lambda co: C.mix(H('#9aa4ae'), H('#e8eef2'), .5 + .5 * math.sin(co.x * 4)), .02)
    g = P_(.78, 0, 0); g2 = P_(.81, 0, 0)
    vs = C.bm_cyl(B.bm, g, g2, 1.3, 1.3, 16); B.paint(vs, H('#b08a3a'), .02)
    vs = C.bm_cyl(B.bm, g2, P_(1.0, 0, 0), .32, .3, 8); B.paint(vs, lambda co: H('#2a2440') if int(co.z * 3) % 2 else H('#e8dcc0'), .02)
    vs = C.bm_ico(B.bm, P_(1.02, 0, 0), .45, 1, (1, 1, 1), 0, 0); B.paint(vs, H('#b08a3a'), .02)
    return z0 + h
