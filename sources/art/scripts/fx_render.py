"""RISK OP — effets de combat rendus dans Blender (EEVEE, aplats « dessin animé ») en planches d'images pour le jeu.
Chaque effet : N images carrées, fond transparent, caméra orthographique inclinée comme la caméra du jeu (≈ 50°).
Sortie : art/fx/<effet>/fNN.png puis art/fx/fx_atlas.webp + fx.json (assemblés par fx_vers_jeu.py).
usage : python3.11 fx_render.py [dossier_sortie] [effet ...]"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix

V = Vector
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('fx') else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fx')
QUOI = [a for a in sys.argv[1:] if a.startswith('fx')] or ['fx_explosion', 'fx_feu', 'fx_poussiere', 'fx_fumee', 'fx_impact']
PX = 256


def lin(c): return tuple(((x / 12.92) if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c)


def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'
    try: sc.eevee.taa_render_samples = 16
    except Exception: pass
    sc.render.film_transparent = True; sc.render.resolution_x = PX; sc.render.resolution_y = PX
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .35; sc.world = w
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(40), 0, math.radians(-35)); sc.collection.objects.link(sun)
    return sc


def camera(ortho, cible=(0, 0, 0), elev=50):
    sc = bpy.context.scene
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
    e = math.radians(elev); c = V(cible)
    cam.location = c + V((0, -math.cos(e), math.sin(e))) * 20
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
    return cam


def mat_fx(name, emis=False):
    """aplat 3 tons : couleur pilotée par « chaleur » (0 fumée froide → 1 cœur blanc), bord plus sombre, transparence
    par seuil de bruit (« dissolution ») ; emis=True : flamme qui ne prend pas l'ombre"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial')
    heat = N.new('ShaderNodeValue'); heat.name = 'chaleur'; heat.outputs[0].default_value = 1.0
    diss = N.new('ShaderNodeValue'); diss.name = 'dissolution'; diss.outputs[0].default_value = 0.0
    pal = N.new('ShaderNodeValue'); pal.name = 'palette'
    rp = N.new('ShaderNodeValToRGB'); rp.name = 'couleurs'; rp.color_ramp.interpolation = 'CONSTANT'
    L.new(heat.outputs[0], rp.inputs[0])
    # éclairage cel (2 tons) sauf flamme
    dif = N.new('ShaderNodeBsdfDiffuse'); s2r = N.new('ShaderNodeShaderToRGB'); L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new('ShaderNodeRGBToBW'); L.new(s2r.outputs[0], bw.inputs[0])
    st = N.new('ShaderNodeValToRGB'); st.color_ramp.interpolation = 'CONSTANT'
    st.color_ramp.elements[0].color = (.66, .6, .64, 1); st.color_ramp.elements[1].position = .42
    if emis: st.color_ramp.elements[0].color = (1, 1, 1, 1)
    L.new(bw.outputs[0], st.inputs[0])
    # bord (facing) plus sombre : contour « dessiné » de la masse
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35
    ed = N.new('ShaderNodeValToRGB'); ed.color_ramp.interpolation = 'CONSTANT'; ed.name = 'bord'
    ed.color_ramp.elements[0].color = (1, 1, 1, 1); ed.color_ramp.elements[1].position = .62; ed.color_ramp.elements[1].color = (.62, .45, .42, 1)
    L.new(lw.outputs['Facing'], ed.inputs[0])
    m1 = N.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; m1.inputs[0].default_value = 1
    L.new(rp.outputs[0], m1.inputs[6]); L.new(st.outputs[0], m1.inputs[7])
    m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs[0].default_value = 1
    L.new(m1.outputs[2], m2.inputs[6]); L.new(ed.outputs[0], m2.inputs[7])
    em = N.new('ShaderNodeEmission'); L.new(m2.outputs[2], em.inputs[0])
    # dissolution : bruit en coordonnées objet comparé au seuil
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.3; nz.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; L.new(nz.outputs['Fac'], gt.inputs[0]); L.new(diss.outputs[0], gt.inputs[1])
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(gt.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])
    return m


def couleurs(m, stops):
    rp = m.node_tree.nodes['couleurs'].color_ramp; E = rp.elements
    while len(E) > 1: E.remove(E[-1])
    E[0].position = stops[0][0]; E[0].color = lin(stops[0][1]) + (1,)
    for p, c in stops[1:]:
        e = E.new(p); e.color = lin(c) + (1,)


def setv(m, nom, v): m.node_tree.nodes[nom].outputs[0].default_value = v


def boule(name, m, seed, sub=3, disp=.25, nscale=1.6):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    tx = bpy.data.textures.new(name + '_t', 'CLOUDS'); tx.noise_scale = 1 / nscale; tx.noise_depth = 1
    d = o.modifiers.new('bosses', 'DISPLACE'); d.texture = tx; d.strength = disp; d.mid_level = .5; d.texture_coords = 'LOCAL'
    me.materials.append(m); o['seed'] = seed
    return o, d


def rendre(dossier, i):
    os.makedirs(dossier, exist_ok=True)
    sc = bpy.context.scene; sc.render.filepath = os.path.join(dossier, 'f%02d.png' % i)
    bpy.ops.render.render(write_still=True)


def ease(t): return 1 - (1 - t) ** 2.2


# ------------------------------------------------------------------ effets
FEU = [(0.0, (.46, .43, .43)), (.18, (.70, .66, .63)), (.36, (.85, .20, .08)), (.55, (1.0, .45, .07)), (.75, (1.0, .78, .18)), (.9, (1.0, .97, .78))]


def fx_explosion(d, n=16):
    """boulet qui touche le sable : éclair blanc, boule de feu en grappe, puis fumée qui monte et se dissout ; éclats de sable"""
    scene(); camera(4.8, (0, 0, 1.55))
    rnd = random.Random(5); blobs = []
    for k in range(13):
        m = mat_fx('feu%d' % k); couleurs(m, FEU)
        o, dm = boule('b%d' % k, m, k, 3, .35, 1.4)
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .55) if k else 0
        blobs.append((o, m, dm, V((math.cos(a) * r, math.sin(a) * r * .6, rnd.uniform(.0, .5))), rnd.uniform(.45, .75), rnd.uniform(-.1, .1), rnd.uniform(-.2, .25)))
    debris = []
    for k in range(10):
        m = mat_fx('sab%d' % k); couleurs(m, [(0, (.62, .5, .35)), (.5, (.86, .74, .52))])
        o, dm = boule('d%d' % k, m, k, 1, .2, 3); a = rnd.uniform(0, 6.28)
        debris.append((o, m, V((math.cos(a), math.sin(a) * .5, 0)) * rnd.uniform(.9, 1.6), rnd.uniform(1.5, 2.6), rnd.uniform(.06, .11)))
    for i in range(n):
        t = i / (n - 1)
        for (o, m, dm, off, s, ph, hv) in blobs:
            g = ease(min(1, t * 2.6)); sz = s * (.25 + .95 * g) * (1 + .25 * t)
            o.location = off * (.4 + 1.2 * g) + V((0, 0, .4 + 1.3 * t * t * (1 + off.z) + off.z * g))
            o.scale = (sz, sz, sz * .92)
            dm.texture.noise_scale = .7; o.modifiers['bosses'].strength = .3 + .2 * t
            o.rotation_euler = (ph * 9 * t, ph * 7 * t, ph * 11 * t)
            heat = max(0.0, 1.05 - t * 1.5 - off.length * .45 + hv + .25 * (off.z - .25)) if t > .06 else 1.0
            setv(m, 'chaleur', heat); setv(m, 'dissolution', max(0.0, (t - .5) * 2.0) ** 1.3)
        for (o, m, v, up, s) in debris:
            tt = t * 1.6; o.location = v * tt + V((0, 0, .2 + up * tt - 2.6 * tt * tt)); o.scale = (s, s, s)
            o.hide_render = o.location.z < 0 or t > .62
        rendre(d, i)
    return {'ancre': (.5, .86), 'haut_u': 1.9, 'ips': 16, 'boucle': False}


def fx_feu(d, n=12):
    """flammes qui ondulent (boucle) : langues de feu étirées vers le haut, cœur jaune, bord rouge"""
    scene(); camera(2.0, (0, 0, .8))
    rnd = random.Random(9); L = []
    for k in range(9):
        m = mat_fx('fl%d' % k, emis=True); couleurs(m, FEU)
        o, dm = boule('fl%d' % k, m, k, 3, .3, 1.8)
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .25)
        L.append((o, m, dm, V((math.cos(a) * r, math.sin(a) * r * .5, 0)), rnd.uniform(.0, 1.0), rnd.uniform(.7, 1.15)))
    for i in range(n):
        t = i / n
        for (o, m, dm, off, ph, s) in L:
            u = (t + ph) % 1.0                    # chaque langue monte puis s'éteint, en boucle
            o.location = off + V((math.sin(u * 6.28 + ph * 5) * .06, 0, .1 + 1.05 * u))
            w = s * .32 * (1 - u * .75); o.scale = (w, w * .8, s * .55 * (1 - u * .35))
            dm.texture.noise_scale = .6; o.modifiers['bosses'].strength = .25
            o.rotation_euler = (0, 0, u * 3 + ph)
            setv(m, 'chaleur', max(.38, .98 - u * .6)); setv(m, 'dissolution', max(0.0, (u - .55) * 1.2))
        rendre(d, i)
    return {'ancre': (.5, .9), 'haut_u': 1.0, 'ips': 14, 'boucle': True}


def bouffees(d, n, pal, montee, large, nb, ortho, haut, seed, fin=.4):
    scene(); camera(ortho, (0, 0, haut * .4))
    rnd = random.Random(seed); B = []
    for k in range(nb):
        m = mat_fx('p%d' % k); couleurs(m, pal)
        o, dm = boule('p%d' % k, m, k, 2, .3, 1.3); a = rnd.uniform(0, 6.28)
        B.append((o, m, V((math.cos(a), math.sin(a) * .55, 0)) * rnd.uniform(.2, 1.0), rnd.uniform(.3, .55), rnd.uniform(0, .25)))
    for i in range(n):
        t = i / (n - 1)
        for (o, m, v, s, dl) in B:
            u = max(0.0, min(1.0, (t - dl) / (1 - dl))); g = ease(u)
            o.location = v * large * (.3 + g) + V((0, 0, s * .6 + montee * g))
            sz = s * (.4 + 1.1 * g); o.scale = (sz, sz, sz * .85); o.hide_render = t < dl
            setv(m, 'chaleur', .5); setv(m, 'dissolution', max(0.0, (u - fin) / (1 - fin)))
        rendre(d, i)


def fx_poussiere(d, n=12):
    """nuage de sable soulevé (pas de course lourde, chute, impact au sol) : bas et large"""
    bouffees(d, n, [(0, (.66, .56, .42)), (.45, (.86, .77, .60))], .35, 1.0, 9, 3.0, 1.0, 3)
    return {'ancre': (.5, .8), 'haut_u': 1.2, 'ips': 14, 'boucle': False}


def fx_fumee(d, n=14):
    """fumée grise qui monte (fumée de Smoker, restes d'explosion, couvert qui brûle)"""
    bouffees(d, n, [(0, (.38, .38, .42)), (.45, (.62, .62, .66))], 1.6, .55, 8, 3.2, 2.2, 7, fin=.3)
    return {'ancre': (.5, .88), 'haut_u': 1.6, 'ips': 12, 'boucle': False}


def fx_impact(d, n=8):
    """éclat de coup (manga) : étoile à pointes qui jaillit, cœur blanc, bord jaune, traits de vitesse"""
    scene(); camera(1.6, (0, 0, 0))
    rnd = random.Random(2)
    def etoile(name, rr, pts, col, z):
        bm = bmesh.new(); vs = []
        for k in range(pts * 2):
            a = k / (pts * 2) * math.tau; r = rr * (1.0 if k % 2 == 0 else .42) * (rnd.uniform(.75, 1.2) if k % 2 == 0 else 1)
            vs.append(bm.verts.new((math.cos(a) * r, 0, math.sin(a) * r)))
        bm.faces.new(vs); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
        for x in list(N): N.remove(x)
        em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = lin(col) + (1,); out = N.new('ShaderNodeOutputMaterial')
        m.node_tree.links.new(em.outputs[0], out.inputs[0]); me.materials.append(m)
        o.location.y = -z; o.rotation_euler = (math.radians(-40), 0, 0)
        return o
    s1 = etoile('e1', .7, 9, (1, .72, .15), 0); s2 = etoile('e2', .5, 9, (1, .97, .85), .01)
    for i in range(n):
        t = i / (n - 1); g = ease(min(1, t * 2.2))
        for o, k in ((s1, 1.0), (s2, .9)):
            sc_ = (.25 + .9 * g) * k * (1 - .35 * max(0, t - .5)); o.scale = (sc_, sc_, sc_)
            o.rotation_euler.y = t * .5; o.hide_render = t > .9 or (o is s2 and t > .6)
        rendre(d, i)
    return {'ancre': (.5, .5), 'haut_u': .9, 'ips': 18, 'boucle': False}


if __name__ == '__main__':
    import json
    meta = {}
    for q in QUOI:
        meta[q] = globals()[q](os.path.join(OUT, q))
        meta[q]['n'] = len([f for f in os.listdir(os.path.join(OUT, q)) if f.endswith('.png')])
    jp = os.path.join(OUT, 'fx_meta.json')
    old = json.load(open(jp)) if os.path.exists(jp) else {}
    old.update(meta); json.dump(old, open(jp, 'w'), indent=1)
