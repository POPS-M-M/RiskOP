"""RISK OP — chaîne « Ultra » : pousse le détail graphique d'une île Blender au maximum (Cycles), SANS modifier sa scène source.

Ce module est générique (toutes les îles) ; ce qui dépend de l'île (zones, masques, vues) est dans ultra_<slug>.py.
Principes :
  - la scène source art/blender/islands/<slug>.blend n'est jamais réécrite : la version Ultra est enregistrée à part
    (art/blender/islands_ultra/<slug>_ultra.blend) ;
  - l'albédo peint « Col » reste la référence de couleur (même identité que dans le jeu) ; l'Ultra ajoute par-dessus
    le détail de surface (grain, ondulations, strates, briques), le biseau des arêtes, la salissure des creux,
    une vraie mer (fond graduel, écume), un ciel physique, et des milliers de petits éléments dispersés ;
  - le soleil garde la direction du jeu (R3_SUN) pour que les images restent cohérentes avec la carte.
Blender 5.0 (module bpy). Toutes les valeurs de matériaux sont des choix artistiques [I].
"""
import bpy, bmesh, math, random, os, time
from mathutils import Vector, Matrix, noise
from mathutils.kdtree import KDTree
import rk_common as C

ULTRA_DIR = os.path.join(C.ART, 'blender', 'islands_ultra')


# ------------------------------------------------------------------ petits outils de nœuds (shader)
class NT:
    """aide à la construction d'un arbre de nœuds : n('Type', x, y, **props), l(sortie, entrée)"""
    def __init__(self, tree):
        self.t = tree; self.N = tree.nodes; self.L = tree.links

    def n(self, typ, **kw):
        nd = self.N.new(typ)
        for k, v in kw.items():
            if k.startswith('i_'):
                key = k[2:].replace('_', ' ')
                nd.inputs[key].default_value = v
            else:
                setattr(nd, k, v)
        return nd

    def l(self, a, b):
        self.L.new(a, b); return b

    def math(self, op, a, b=None, clamp=False):
        nd = self.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for k, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): nd.inputs[k].default_value = v
            else: self.l(v, nd.inputs[k])
        return nd.outputs[0]

    def mixc(self, fac, a, b, blend='MIX'):
        nd = self.n('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        for sock, v in ((nd.inputs[0], fac), (nd.inputs[6], a), (nd.inputs[7], b)):
            if isinstance(v, (int, float)): sock.default_value = v
            elif isinstance(v, tuple): sock.default_value = v
            else: self.l(v, sock)
        return nd.outputs[2]

    def ramp(self, src, stops):
        nd = self.n('ShaderNodeValToRGB'); el = nd.color_ramp.elements
        while len(el) > 2: el.remove(el[-1])
        for k, (p, col) in enumerate(stops):
            e = el[k] if k < 2 else el.new(p); e.position = p; e.color = col
        self.l(src, nd.inputs[0]); return nd.outputs[0]


def _new_mat(name):
    m = bpy.data.materials.get(name)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name); m.use_nodes = True
    C.principled(m)
    return m, NT(m.node_tree)


def _bsdf(T):
    return T.N['Principled BSDF']


# ------------------------------------------------------------------ matériaux Ultra
def mat_bati(name='UL_Bati', bevel=.035, grime=.42, bump=.25, rough=.82):
    """bâtiments, monuments, accessoires : albédo peint + biseau des arêtes (Cycles) + salissure des creux (AO)
    + enduit irrégulier (bruit fin) + coulures verticales légères"""
    m, T = _new_mat(name); B = _bsdf(T)
    col = T.n('ShaderNodeVertexColor', layer_name='Col').outputs['Color']
    tc = T.n('ShaderNodeTexCoord').outputs['Object']
    nz = T.n('ShaderNodeTexNoise', i_Scale=38.0, i_Detail=8.0, i_Roughness=.62)
    T.l(tc, nz.inputs['Vector'])
    nzb = T.n('ShaderNodeTexNoise', i_Scale=4.0, i_Detail=3.0)
    T.l(tc, nzb.inputs['Vector'])
    # variation de teinte (taches d'enduit, patine)
    var = T.math('MULTIPLY_ADD', nzb.outputs['Fac'], .32)
    var.node.inputs[2].default_value = .84
    c1 = T.mixc(1.0, col, var, 'MULTIPLY')
    # coulures : bruit étiré verticalement
    mp = T.n('ShaderNodeMapping', vector_type='POINT'); mp.inputs['Scale'].default_value = (14, 14, 1.6)
    T.l(tc, mp.inputs['Vector'])
    st = T.n('ShaderNodeTexNoise', i_Scale=6.0, i_Detail=4.0); T.l(mp.outputs[0], st.inputs['Vector'])
    stf = T.ramp(st.outputs['Fac'], [(.55, (1, 1, 1, 1)), (.75, (.80, .76, .70, 1))])
    c2 = T.mixc(.55, c1, stf, 'MULTIPLY')
    # salissure des creux
    ao = T.n('ShaderNodeAmbientOcclusion', samples=8, i_Distance=.35)
    T.l(c2, ao.inputs['Color'])
    aof = T.ramp(ao.outputs['AO'], [(0.0, (.38, .34, .32, 1)), (.85, (1, 1, 1, 1))])
    c3 = T.mixc(grime, c2, aof, 'MULTIPLY')
    T.l(c3, B.inputs['Base Color'])
    rr = T.math('MULTIPLY_ADD', nz.outputs['Fac'], .25); rr.node.inputs[2].default_value = rough - .12
    T.l(rr, B.inputs['Roughness'])
    B.inputs['Specular IOR Level'].default_value = .32
    bv = T.n('ShaderNodeBevel', samples=6, i_Radius=bevel)
    bp = T.n('ShaderNodeBump', i_Strength=bump, i_Distance=.02)
    T.l(nz.outputs['Fac'], bp.inputs['Height']); T.l(bv.outputs['Normal'], bp.inputs['Normal'])
    T.l(bp.outputs['Normal'], B.inputs['Normal'])
    return m


def mat_vegetal(name='UL_Vegetal'):
    """feuillage et troncs peints : albédo + translucidité (lumière qui traverse les palmes) + nervures"""
    m, T = _new_mat(name); B = _bsdf(T)
    col = T.n('ShaderNodeVertexColor', layer_name='Col').outputs['Color']
    tc = T.n('ShaderNodeTexCoord').outputs['Object']
    nz = T.n('ShaderNodeTexNoise', i_Scale=26.0, i_Detail=6.0); T.l(tc, nz.inputs['Vector'])
    var = T.math('MULTIPLY_ADD', nz.outputs['Fac'], .45); var.node.inputs[2].default_value = .78
    c1 = T.mixc(1.0, col, var, 'MULTIPLY')
    ao = T.n('ShaderNodeAmbientOcclusion', samples=8, i_Distance=.5); T.l(c1, ao.inputs['Color'])
    aof = T.ramp(ao.outputs['AO'], [(0.0, (.30, .34, .26, 1)), (.9, (1, 1, 1, 1))])
    c2 = T.mixc(.55, c1, aof, 'MULTIPLY')
    T.l(c2, B.inputs['Base Color'])
    B.inputs['Roughness'].default_value = .62; B.inputs['Specular IOR Level'].default_value = .35
    B.inputs['Subsurface Weight'].default_value = .18
    B.inputs['Subsurface Radius'].default_value = (.4, .6, .2)
    B.inputs['Subsurface Scale'].default_value = .05
    bp = T.n('ShaderNodeBump', i_Strength=.35, i_Distance=.02); T.l(nz.outputs['Fac'], bp.inputs['Height'])
    T.l(bp.outputs['Normal'], B.inputs['Normal'])
    return m


def mat_sol(name='UL_Sol'):
    """terrain : albédo peint « Col » + détail par masques (attributs de sommets) :
       m_sable (grain, ondulations du vent, éclats), m_herbe (touffes, brins), m_roche (strates, fissures),
       m_pave (dalles), m_humide (sol mouillé assombri près de l'eau). La pente forte bascule vers la roche."""
    m, T = _new_mat(name); B = _bsdf(T)
    col = T.n('ShaderNodeVertexColor', layer_name='Col').outputs['Color']
    tc = T.n('ShaderNodeTexCoord').outputs['Object']
    A = lambda n: T.n('ShaderNodeAttribute', attribute_name=n, attribute_type='GEOMETRY').outputs['Fac']
    sable, herbe, roche, pave, humide = A('m_sable'), A('m_herbe'), A('m_roche'), A('m_pave'), A('m_humide')
    # pente (normale géométrique) : falaises → roche
    geo = T.n('ShaderNodeNewGeometry')
    sep = T.n('ShaderNodeSeparateXYZ'); T.l(geo.outputs['Normal'], sep.inputs[0])
    raide = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=.78, i_From_Max=.55)
    T.l(sep.outputs['Z'], raide.inputs['Value'])
    roche2 = T.math('MAXIMUM', roche, raide.outputs[0])

    # --- sable : grain + ondulations (vague déformée), crêtes claires
    wv = T.n('ShaderNodeTexWave', wave_type='BANDS', bands_direction='DIAGONAL', i_Scale=3.4, i_Distortion=7.5,
             i_Detail=3.0, i_Detail_Scale=1.4)
    T.l(tc, wv.inputs['Vector'])
    gr = T.n('ShaderNodeTexNoise', i_Scale=180.0, i_Detail=2.0); T.l(tc, gr.inputs['Vector'])
    big = T.n('ShaderNodeTexNoise', i_Scale=.35, i_Detail=4.0); T.l(tc, big.inputs['Vector'])
    sand_var = T.ramp(big.outputs['Fac'], [(.3, (.86, .80, .72, 1)), (.7, (1.08, 1.03, .96, 1))])
    c_s = T.mixc(1.0, col, sand_var, 'MULTIPLY')
    rid = T.ramp(wv.outputs['Fac'], [(.0, (.93, .91, .88, 1)), (.55, (1, 1, 1, 1)), (1.0, (1.06, 1.05, 1.02, 1))])
    c_s = T.mixc(1.0, c_s, rid, 'MULTIPLY')
    spk = T.ramp(gr.outputs['Fac'], [(.6, (1, 1, 1, 1)), (.75, (1.12, 1.1, 1.05, 1))])
    c_s = T.mixc(1.0, c_s, spk, 'MULTIPLY')
    # --- herbe : touffes (voronoi) + brins (bruit fin)
    vo = T.n('ShaderNodeTexVoronoi', i_Scale=14.0); T.l(tc, vo.inputs['Vector'])
    hb = T.n('ShaderNodeTexNoise', i_Scale=90.0, i_Detail=4.0); T.l(tc, hb.inputs['Vector'])
    gvar = T.ramp(vo.outputs['Distance'], [(0.0, (1.12, 1.12, .9, 1)), (.6, (.74, .82, .66, 1))])
    c_h = T.mixc(1.0, col, gvar, 'MULTIPLY')
    c_h = T.mixc(.5, c_h, T.ramp(hb.outputs['Fac'], [(.35, (.78, .84, .72, 1)), (.7, (1.1, 1.12, 1.0, 1))]), 'MULTIPLY')
    # --- roche : strates horizontales déformées + fissures
    mp = T.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.35, .35, 2.6); T.l(tc, mp.inputs['Vector'])
    sw = T.n('ShaderNodeTexWave', wave_type='BANDS', bands_direction='Z', i_Scale=2.2, i_Distortion=5.0, i_Detail=4.0)
    T.l(mp.outputs[0], sw.inputs['Vector'])
    cr = T.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i_Scale=7.0); T.l(tc, cr.inputs['Vector'])
    strat = T.ramp(sw.outputs['Fac'], [(0, (.78, .70, .62, 1)), (.45, (1.0, .97, .92, 1)), (.7, (.86, .78, .70, 1)), (1, (1.06, 1.0, .94, 1))])
    c_r = T.mixc(1.0, col, strat, 'MULTIPLY')
    crk = T.ramp(cr.outputs['Distance'], [(0.0, (.45, .40, .36, 1)), (.05, (1, 1, 1, 1))])
    c_r = T.mixc(1.0, c_r, crk, 'MULTIPLY')
    # --- dalles (villes) : briques
    bk = T.n('ShaderNodeTexBrick', i_Scale=5.0, i_Mortar_Size=.012, i_Bias=0.0)
    bk.inputs['Color1'].default_value = (1.0, .98, .95, 1); bk.inputs['Color2'].default_value = (.90, .87, .82, 1)
    bk.inputs['Mortar'].default_value = (.62, .58, .52, 1)
    T.l(tc, bk.inputs['Vector'])
    c_p = T.mixc(1.0, col, bk.outputs['Color'], 'MULTIPLY')

    c = T.mixc(sable, col, c_s)
    c = T.mixc(herbe, c, c_h)
    c = T.mixc(pave, c, c_p)
    c = T.mixc(roche2, c, c_r)
    # sol humide près de l'eau : plus sombre et plus lisse
    c = T.mixc(T.math('MULTIPLY', humide, .55), c, (.42, .38, .32, 1), 'MULTIPLY')
    # sous l'eau : même teinte de profondeur que le fond marin (mat_fond), pour que le talus se fonde dans la mer
    sz = T.n('ShaderNodeSeparateXYZ'); T.l(tc, sz.inputs[0])
    dz = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=-.2, i_From_Max=-7.5); T.l(sz.outputs['Z'], dz.inputs['Value'])
    c_eau = T.ramp(dz.outputs[0], [(0.0, (.78, .74, .56, 1)), (.12, (.30, .70, .66, 1)), (.35, (.06, .42, .55, 1)), (1.0, (.012, .09, .20, 1))])
    kz = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=-.08, i_From_Max=-.7); T.l(sz.outputs['Z'], kz.inputs['Value'])
    c = T.mixc(kz.outputs[0], c, c_eau)
    ao = T.n('ShaderNodeAmbientOcclusion', samples=8, i_Distance=.6); T.l(c, ao.inputs['Color'])
    aof = T.ramp(ao.outputs['AO'], [(0.0, (.45, .40, .38, 1)), (.9, (1, 1, 1, 1))])
    c = T.mixc(.6, c, aof, 'MULTIPLY')
    T.l(c, B.inputs['Base Color'])
    rough = T.math('MULTIPLY_ADD', humide, -.45); rough.node.inputs[2].default_value = .93
    T.l(rough, B.inputs['Roughness']); B.inputs['Specular IOR Level'].default_value = .3

    # relief de surface : somme pondérée des hauteurs de détail
    h_s = T.math('MULTIPLY', T.math('ADD', T.math('MULTIPLY', wv.outputs['Fac'], .8), T.math('MULTIPLY', gr.outputs['Fac'], .2)), sable)
    h_h = T.math('MULTIPLY', T.math('ADD', T.math('MULTIPLY', T.math('SUBTRACT', 1.0, vo.outputs['Distance']), .7), T.math('MULTIPLY', hb.outputs['Fac'], .5)), herbe)
    h_r = T.math('MULTIPLY', T.math('ADD', T.math('MULTIPLY', sw.outputs['Fac'], .9), T.math('MULTIPLY', T.math('MINIMUM', T.math('MULTIPLY', cr.outputs['Distance'], 12.0), 1.0), .9)), roche2)
    h_p = T.math('MULTIPLY', bk.outputs['Fac'], pave)
    hsum = T.math('ADD', T.math('ADD', h_s, h_h), T.math('ADD', h_r, T.math('MULTIPLY', h_p, -.6)))
    bp = T.n('ShaderNodeBump', i_Strength=.55, i_Distance=.045); T.l(hsum, bp.inputs['Height'])
    T.l(bp.outputs['Normal'], B.inputs['Normal'])
    return m


def mat_eau_douce(name='UL_EauDouce'):
    """fleuve et oasis : eau transparente teintée, rides de courant"""
    m, T = _new_mat(name); B = _bsdf(T)
    tc = T.n('ShaderNodeTexCoord').outputs['Object']
    B.inputs['Base Color'].default_value = (.12, .42, .40, 1)
    B.inputs['Transmission Weight'].default_value = .82; B.inputs['IOR'].default_value = 1.333
    B.inputs['Roughness'].default_value = .04; B.inputs['Specular IOR Level'].default_value = .6
    nz = T.n('ShaderNodeTexNoise', i_Scale=9.0, i_Detail=6.0); T.l(tc, nz.inputs['Vector'])
    bp = T.n('ShaderNodeBump', i_Strength=.18, i_Distance=.02); T.l(nz.outputs['Fac'], bp.inputs['Height'])
    T.l(bp.outputs['Normal'], B.inputs['Normal'])
    return m


def mat_mer(name='UL_Mer'):
    """surface de la mer : verre d'eau légèrement teinté ; la couleur turquoise → bleu profond vient du fond (mat_fond)
    vu à travers, plus l'écume de crête du modificateur Océan (attribut « ecume »)"""
    m, T = _new_mat(name); B = _bsdf(T)
    B.inputs['Base Color'].default_value = (.55, .85, .92, 1)
    B.inputs['Transmission Weight'].default_value = 1.0; B.inputs['IOR'].default_value = 1.333
    B.inputs['Roughness'].default_value = .025; B.inputs['Specular IOR Level'].default_value = .5
    fo = T.n('ShaderNodeAttribute', attribute_name='ecume', attribute_type='GEOMETRY').outputs['Fac']
    fr = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=.35, i_From_Max=.95); T.l(fo, fr.inputs['Value'])
    bw = T.n('ShaderNodeBsdfPrincipled'); bw.inputs['Base Color'].default_value = (.92, .95, .96, 1); bw.inputs['Roughness'].default_value = .6
    mx = T.n('ShaderNodeMixShader'); T.l(fr.outputs[0], mx.inputs[0]); T.l(B.outputs[0], mx.inputs[1]); T.l(bw.outputs[0], mx.inputs[2])
    out = T.N['Material Output']; T.l(mx.outputs[0], out.inputs['Surface'])
    return m


def mat_fond(name='UL_Fond'):
    """fond marin : sable clair au bord, puis teinte de l'eau qui s'épaissit avec la profondeur (absorption imitée)"""
    m, T = _new_mat(name); B = _bsdf(T)
    tc = T.n('ShaderNodeTexCoord').outputs['Object']
    sep = T.n('ShaderNodeSeparateXYZ'); T.l(tc, sep.inputs[0])
    d = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=-.2, i_From_Max=-7.5); T.l(sep.outputs['Z'], d.inputs['Value'])
    c = T.ramp(d.outputs[0], [(0.0, (.78, .74, .56, 1)), (.12, (.30, .70, .66, 1)), (.35, (.06, .42, .55, 1)), (1.0, (.012, .09, .20, 1))])
    cs = T.n('ShaderNodeTexVoronoi', i_Scale=1.6); T.l(tc, cs.inputs['Vector'])   # caustiques imitées (cellules claires)
    cf = T.ramp(cs.outputs['Distance'], [(0, (1.22, 1.24, 1.2, 1)), (.35, (1, 1, 1, 1))])
    k = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=-3.0, i_From_Max=-.3); T.l(sep.outputs['Z'], k.inputs['Value'])
    c = T.mixc(k.outputs[0], c, T.mixc(1.0, c, cf, 'MULTIPLY'))
    T.l(c, B.inputs['Base Color']); B.inputs['Roughness'].default_value = .95
    em = T.N['Principled BSDF']
    return m


def mat_ecume(name='UL_Ecume'):
    """bande d'écume le long de la côte : blanc irrégulier qui s'effiloche vers le large (attribut « t » : 0 côte → 1 large)"""
    m, T = _new_mat(name); B = _bsdf(T)
    tc = T.n('ShaderNodeTexCoord').outputs['Object']
    t = T.n('ShaderNodeAttribute', attribute_name='t', attribute_type='GEOMETRY').outputs['Fac']
    nz = T.n('ShaderNodeTexNoise', i_Scale=4.5, i_Detail=10.0, i_Roughness=.7); T.l(tc, nz.inputs['Vector'])
    vo = T.n('ShaderNodeTexVoronoi', i_Scale=9.0); T.l(tc, vo.inputs['Vector'])
    pat = T.math('ADD', T.math('MULTIPLY', nz.outputs['Fac'], .8), T.math('MULTIPLY', vo.outputs['Distance'], .6))
    thr = T.math('ADD', T.math('MULTIPLY', t, .85), .28)
    a = T.math('SUBTRACT', pat, thr)
    al = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=0.0, i_From_Max=.12); T.l(a, al.inputs['Value'])
    fade = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=1.0, i_From_Max=.6); T.l(t, fade.inputs['Value'])
    alpha = T.math('MULTIPLY', al.outputs[0], fade.outputs[0])
    B.inputs['Base Color'].default_value = (.95, .97, .98, 1); B.inputs['Roughness'].default_value = .55
    T.l(alpha, B.inputs['Alpha'])
    return m


# ------------------------------------------------------------------ ciel, soleil, rendu
def sun_dir_blender():
    """direction VERS le soleil, repère Blender (le soleil du jeu R3_SUN, x est, y sud, z haut)"""
    return Vector((C.SUN_GAME[0], -C.SUN_GAME[1], C.SUN_GAME[2])).normalized()


def sky_and_sun(strength=1.0, sun_energy=4.2, sky=True):
    sc = bpy.context.scene
    w = bpy.data.worlds.get('UL_Ciel') or bpy.data.worlds.new('UL_Ciel'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear(); T = NT(nt)
    L = sun_dir_blender(); el = math.asin(L.z); az = math.atan2(L.x, L.y)
    out = T.n('ShaderNodeOutputWorld'); bg = T.n('ShaderNodeBackground', i_Strength=strength)
    if sky:
        sk = T.n('ShaderNodeTexSky', sky_type='MULTIPLE_SCATTERING')
        try:
            sk.sun_elevation = el; sk.sun_rotation = (az + math.pi) % (2 * math.pi)
            sk.sun_disc = False; sk.altitude = 200.0; sk.air_density = 1.0; sk.aerosol_density = 1.4
        except Exception as e:
            print('ciel : réglage partiel', e)
        T.l(sk.outputs['Color'], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = strength * .22
    else:
        bg.inputs['Color'].default_value = (.55, .72, .9, 1)
    T.l(bg.outputs[0], out.inputs['Surface'])
    sun = bpy.data.lights.get('UL_Soleil') or bpy.data.lights.new('UL_Soleil', 'SUN')
    sun.energy = sun_energy; sun.angle = math.radians(1.2); sun.color = (1.0, .93, .82)
    o = bpy.data.objects.get('UL_Soleil') or bpy.data.objects.new('UL_Soleil', sun)
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    o.rotation_euler = (-L).to_track_quat('-Z', 'Y').to_euler()
    for ob in list(bpy.data.objects):            # l'ancien soleil de la chaîne 2.5D n'éclaire pas la version Ultra
        if ob.name == 'RK_Soleil': bpy.data.objects.remove(ob)
    return o


def cycles_ultra(samples=256, w=1600, h=1000, transparent=False):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles
    cy.device = 'CPU'; cy.samples = samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .012
    cy.use_denoising = True
    try: cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    cy.max_bounces = 8; cy.diffuse_bounces = 3; cy.glossy_bounces = 4; cy.transmission_bounces = 8; cy.transparent_max_bounces = 16
    cy.caustics_reflective = False; cy.caustics_refractive = False; cy.blur_glossy = 1.0
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent; sc.render.use_freestyle = False
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    sc.render.image_settings.color_depth = '8'
    vs = sc.view_settings
    try:
        vs.view_transform = 'AgX'
        for lk in ('AgX - Medium High Contrast', 'Medium High Contrast', 'AgX - Punchy', 'Punchy'):
            try: vs.look = lk; break
            except Exception: pass
    except Exception: vs.view_transform = 'Filmic'
    vs.exposure = 0.15
    sc.render.threads_mode = 'AUTO'
    return sc


# ------------------------------------------------------------------ mer : océan, fond, écume côtière
def build_sea(coast_r, ext=150.0, seabed_fn=None, seed=7, shore_r=None, start=.97, z0=-.15):
    """coast_r(theta_jeu) → rayon de la côte (unités). Repère Blender. Crée UL_Mer (océan animé figé), UL_Fond, UL_Ecume."""
    sc = bpy.context.scene
    col = bpy.data.collections.get('UL_MER') or bpy.data.collections.new('UL_MER')
    if col.name not in sc.collection.children: sc.collection.children.link(col)
    # surface : modificateur Océan (vagues courtes, mer calme d'archipel)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1)   # (sans opérateur : marche aussi depuis une minuterie)
    me = bpy.data.meshes.new('UL_Mer'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('UL_Mer', me); col.objects.link(o)
    md = o.modifiers.new('Ocean', 'OCEAN')
    md.geometry_mode = 'GENERATE'; md.resolution = 22; md.spatial_size = 60; md.repeat_x = 5; md.repeat_y = 5
    md.wave_scale = .55; md.wind_velocity = 9.0; md.wave_alignment = .35; md.choppiness = .9; md.random_seed = seed
    md.use_normals = True; md.use_foam = True; md.foam_coverage = .25; md.foam_layer_name = 'ecume'
    o.location = (-150, -150, .05)
    o.data.materials.append(mat_mer())
    o.visible_shadow = False          # sans caustiques, une surface d'eau qui ombre noircirait tout le fond
    # fond marin : disque radial qui descend depuis la côte
    bm = bmesh.new(); NA, NR = 256, 70; rings = []
    for j in range(NR):
        t = j / (NR - 1); ring = []
        for i in range(NA):
            th = i / NA * 2 * math.pi; r0 = coast_r(th) * start
            r = r0 + (t ** 1.6) * (ext - r0)
            z = seabed_fn(r - r0, th) if seabed_fn else z0 - (8.0 + z0) * (1 - math.exp(-(r - r0) / 9.0))
            ring.append(bm.verts.new(C.g2b(math.cos(th) * r, math.sin(th) * r, z)))
        rings.append(ring)
    for j in range(NR - 1):
        for i in range(NA):
            bm.faces.new((rings[j][i], rings[j][(i + 1) % NA], rings[j + 1][(i + 1) % NA], rings[j + 1][i]))
    me = bpy.data.meshes.new('UL_Fond'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    f = bpy.data.objects.new('UL_Fond', me); col.objects.link(f); f.data.materials.append(mat_fond()); C.normals_up(f)
    # écume côtière : anneau de la côte vers le large, attribut t
    bm = bmesh.new(); NA, NR = 512, 8; rings = []; tl = bm.verts.layers.float.new('t')
    rnd = random.Random(seed)
    for j in range(NR):
        t = j / (NR - 1); ring = []
        for i in range(NA):
            th = i / NA * 2 * math.pi; r0 = shore_r(th) if shore_r else coast_r(th)
            r = r0 - .25 + t * 1.9 + .25 * noise.noise(Vector((math.cos(th) * 3, math.sin(th) * 3, t)))
            v = bm.verts.new(C.g2b(math.cos(th) * r, math.sin(th) * r, .09 + .02 * t)); v[tl] = t; ring.append(v)
        rings.append(ring)
    for j in range(NR - 1):
        for i in range(NA):
            bm.faces.new((rings[j][i], rings[j][(i + 1) % NA], rings[j + 1][(i + 1) % NA], rings[j + 1][i]))
    me = bpy.data.meshes.new('UL_Ecume'); bm.to_mesh(me); bm.free()
    e = bpy.data.objects.new('UL_Ecume', me); col.objects.link(e); e.data.materials.append(mat_ecume()); C.normals_up(e)
    return col


# ------------------------------------------------------------------ dispersion (géométrie instanciée)
def _asset_coll():
    sc = bpy.context.scene
    c = bpy.data.collections.get('UL_ASSETS') or bpy.data.collections.new('UL_ASSETS')
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    c.hide_render = True; c.hide_viewport = True
    return c


def _asset_mat(name, base, var=.25, rough=.9, sss=0.0, bump=.4):
    """matériau d'élément dispersé : couleur de base variée par instance (Object Info › Random)"""
    m, T = _new_mat(name); B = _bsdf(T)
    oi = T.n('ShaderNodeObjectInfo')
    tc = T.n('ShaderNodeTexCoord').outputs['Object']
    v = T.ramp(oi.outputs['Random'], [(0, tuple(max(0, c * (1 - var)) for c in base[:3]) + (1,)), (1, tuple(min(1, c * (1 + var)) for c in base[:3]) + (1,))])
    nz = T.n('ShaderNodeTexNoise', i_Scale=14.0, i_Detail=5.0); T.l(tc, nz.inputs['Vector'])
    c = T.mixc(.35, v, T.ramp(nz.outputs['Fac'], [(.3, (.75, .75, .75, 1)), (.7, (1.1, 1.1, 1.1, 1))]), 'MULTIPLY')
    ao = T.n('ShaderNodeAmbientOcclusion', samples=6, i_Distance=.2); T.l(c, ao.inputs['Color'])
    c = T.mixc(.5, c, T.ramp(ao.outputs['AO'], [(0, (.4, .4, .4, 1)), (.9, (1, 1, 1, 1))]), 'MULTIPLY')
    T.l(c, B.inputs['Base Color']); B.inputs['Roughness'].default_value = rough
    if sss: B.inputs['Subsurface Weight'].default_value = sss; B.inputs['Subsurface Scale'].default_value = .03
    bp = T.n('ShaderNodeBump', i_Strength=bump, i_Distance=.03); T.l(nz.outputs['Fac'], bp.inputs['Height']); T.l(bp.outputs['Normal'], B.inputs['Normal'])
    return m


def _mk(name, bm, mat, coll, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.data.materials.append(mat); return o


def asset_rock(name, mat, coll, seed, r=1.0, flat=.6, sub=2, rough_amt=.32):
    rnd = random.Random(seed); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    off = Vector((rnd.uniform(0, 50), rnd.uniform(0, 50), rnd.uniform(0, 50)))
    sx, sy = rnd.uniform(.8, 1.3), rnd.uniform(.8, 1.3)
    for v in bm.verts:
        d = v.co.normalized(); k = 1 + rough_amt * noise.noise(d * 1.7 + off) + .12 * noise.noise(d * 5 + off)
        v.co = Vector((d.x * sx * k, d.y * sy * k, d.z * flat * k)) * r
        if v.co.z < -.15 * r: v.co.z = -.15 * r + (v.co.z + .15 * r) * .2
    return _mk(name, bm, mat, coll)


def asset_tuft(name, mat, coll, seed, blades=12, h=.28, spread=.09, curve=.35, w=.018):
    """touffe de brins : triangles fins courbés (vraie géométrie, pas de texture)"""
    rnd = random.Random(seed); bm = bmesh.new()
    for k in range(blades):
        a = rnd.uniform(0, 2 * math.pi); r = spread * math.sqrt(rnd.random()); x0, y0 = math.cos(a) * r, math.sin(a) * r
        hh = h * rnd.uniform(.55, 1.15); lean = rnd.uniform(.4, 1.0) * curve * hh; b = rnd.uniform(0, 2 * math.pi)
        dx, dy = math.cos(b), math.sin(b); px, py = -dy, dx; ww = w * rnd.uniform(.7, 1.3)
        pts = []
        for s in range(4):
            t = s / 3; zz = hh * t; off = lean * t * t
            wd = ww * (1 - t) + .002
            pts.append((Vector((x0 + dx * off - px * wd, y0 + dy * off - py * wd, zz)), Vector((x0 + dx * off + px * wd, y0 + dy * off + py * wd, zz))))
        vs = [(bm.verts.new(a_), bm.verts.new(b_)) for a_, b_ in pts]
        for s in range(3): bm.faces.new((vs[s][0], vs[s][1], vs[s + 1][1], vs[s + 1][0]))
    return _mk(name, bm, mat, coll)


def asset_shrub(name, mat, coll, seed, r=.22):
    """buisson sec du désert : boules irrégulières de branchettes (icosphères bruitées)"""
    rnd = random.Random(seed); bm = bmesh.new()
    for k in range(5):
        c = Vector((rnd.uniform(-r, r) * .6, rnd.uniform(-r, r) * .6, r * rnd.uniform(.4, .9)))
        g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * rnd.uniform(.45, .7))
        for v in g['verts']:
            v.co = v.co * (1 + .45 * noise.noise(v.co * 18 + Vector((k, seed, 0)))) + c
    return _mk(name, bm, mat, coll, smooth=False)


def scatter_object(name, points, asset_objs, coll):
    """points : liste (x, y, z, rot_z, scale, index) en repère Blender ; instancie asset_objs[index] par nœuds géométriques"""
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(points))
    me.vertices.foreach_set('co', [c for p in points for c in p[:3]])
    for nm_, ty_ in (('rot', 'FLOAT_VECTOR'), ('scl', 'FLOAT'), ('idx', 'INT')): me.attributes.new(nm_, ty_, 'POINT')
    a_rot, a_scl, a_idx = me.attributes['rot'], me.attributes['scl'], me.attributes['idx']   # relus après création (références invalidées sinon)
    a_rot.data.foreach_set('vector', [c for p in points for c in (p[6] if len(p) > 6 else 0.0, p[7] if len(p) > 7 else 0.0, p[3])])
    a_scl.data.foreach_set('value', [p[4] for p in points]); a_idx.data.foreach_set('value', [p[5] for p in points])
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    src = bpy.data.collections.new(name + '_src'); bpy.data.collections.get('UL_ASSETS').children.link(src)
    for a in asset_objs: src.objects.link(a)
    ng = bpy.data.node_groups.new(name + '_gn', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = src; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    ci.transform_space = 'ORIGINAL'
    io = N.new('GeometryNodeInstanceOnPoints'); io.inputs['Pick Instance'].default_value = True
    na_i = N.new('GeometryNodeInputNamedAttribute'); na_i.data_type = 'INT'; na_i.inputs['Name'].default_value = 'idx'
    na_r = N.new('GeometryNodeInputNamedAttribute'); na_r.data_type = 'FLOAT_VECTOR'; na_r.inputs['Name'].default_value = 'rot'
    na_s = N.new('GeometryNodeInputNamedAttribute'); na_s.data_type = 'FLOAT'; na_s.inputs['Name'].default_value = 'scl'
    e2r = N.new('FunctionNodeEulerToRotation')
    L.new(gi.outputs[0], io.inputs['Points']); L.new(ci.outputs[0], io.inputs['Instance'])
    L.new(na_i.outputs['Attribute'], io.inputs['Instance Index'])
    L.new(na_r.outputs['Attribute'], e2r.inputs[0]); L.new(e2r.outputs[0], io.inputs['Rotation'])
    L.new(na_s.outputs['Attribute'], io.inputs['Scale'])
    L.new(io.outputs[0], go.inputs[0])
    md = o.modifiers.new('Dispersion', 'NODES'); md.node_group = ng
    return o


# ------------------------------------------------------------------ caméra et post-traitement
def camera_view(tg, az, el, dist, foc, dof=True, fstop=5.6):
    sc = bpy.context.scene
    cam = bpy.data.cameras.get('UL_Cam') or bpy.data.cameras.new('UL_Cam')
    co = bpy.data.objects.get('UL_Cam') or bpy.data.objects.new('UL_Cam', cam)
    if co.name not in sc.collection.objects: sc.collection.objects.link(co)
    sc.camera = co
    t = C.g2b(*tg); a = math.radians(az); e = math.radians(el)
    off = Vector((math.cos(a) * math.cos(e), -math.sin(a) * math.cos(e), math.sin(e))) * dist
    co.location = t + off; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.lens = foc
    cam.clip_start = .05; cam.clip_end = 3000
    cam.dof.use_dof = dof; cam.dof.focus_distance = dist; cam.dof.aperture_fstop = fstop
    return co


def post(png_in, out_path, bloom=.18, vignette=.22, sharpen=True):
    """étalonnage final (hors Blender, numpy + PIL) : halo doux des hautes lumières, vignettage léger, netteté fine"""
    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(png_in).convert('RGB'); a = np.asarray(im).astype(np.float32) / 255
    lum = a.mean(axis=2, keepdims=True)
    hi = np.clip((a - .72) / .28, 0, 1) * (lum > .6)
    him = Image.fromarray((hi * 255).astype(np.uint8))
    bl = np.asarray(him.filter(ImageFilter.GaussianBlur(radius=max(4, im.width // 90)))).astype(np.float32) / 255
    a = a + bl * bloom
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a = a * (1 - vignette * np.clip(r - .55, 0, 1) ** 1.6)[..., None]
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if sharpen: out = out.filter(ImageFilter.UnsharpMask(radius=1.2, percent=45, threshold=2))
    out.save(out_path, quality=92) if out_path.endswith('.jpg') else out.save(out_path)
    return out_path
