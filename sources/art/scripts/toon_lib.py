"""RISK OP — rendu « style animé » des îles avec la bibliothèque de l'utilisateur (D:\\Claude\\Assets\\RiskOP_Bibliotheque.blend) :
groupe de nœuds RO_Toon (ombre en aplat teintée, liseré de lumière), matériau RO_Contour (trait d'encre), ciel RO_Ciel_Toon,
textures PBR (Poly Haven / ambientCG) utilisées seulement comme DÉTAIL de valeur (grain du sable, brins d'herbe, strates de roche)
sous les couleurs peintes du jeu, pour rester dans un rendu dessiné et pas photo-réaliste.
Moteur : EEVEE (le nœud « Shader to RGB » de RO_Toon n'existe pas dans Cycles).
S'applique à une scène déjà préparée par ultra_ile.py (matériaux UL_Sol, UL_Bati, UL_Vegetal). Valeurs artistiques : [I]."""
import os
import bpy

BIBLIO = os.environ.get('RK_BIBLIO', r'D:\Claude\Assets\RiskOP_Bibliotheque.blend')
# texture de détail par type de sol (matériau de la bibliothèque, échelle de répétition en unités de carte)
DETAIL = {'sable': ('RO_coast_sand_01', 7.0), 'herbe': ('RO_Grass004', 5.0), 'roche': ('RO_rock_face_03', 9.0), 'pave': ('RO_Ground054', 6.0)}
OMBRE = (.60, .54, .80)       # ombre teintée violette (comme l'essai test_rendu_toon de la bibliothèque) [I]


def charger():
    """ajoute au fichier ouvert le groupe RO_Toon, le contour, le ciel et les matériaux PBR qui portent les images"""
    want_m = ['RO_Contour'] + [v[0] for v in DETAIL.values()]
    with bpy.data.libraries.load(BIBLIO, link=False) as (a, b):
        b.node_groups = [n for n in ['RO_Toon'] if n in a.node_groups and n not in bpy.data.node_groups]
        b.materials = [n for n in want_m if n in a.materials and n not in bpy.data.materials]
        b.worlds = [n for n in ['RO_Ciel_Toon'] if n in a.worlds and n not in bpy.data.worlds]
    for m in bpy.data.materials:
        if m.name == 'RO_Contour': m.use_backface_culling = True


def _diffuse(matname):
    """image de couleur (diffuse) du matériau PBR et sa luminance moyenne"""
    m = bpy.data.materials.get(matname)
    if not m: return None, .5
    for n in m.node_tree.nodes:
        if n.bl_idname == 'ShaderNodeTexImage' and n.image and any(k in n.image.name.lower() for k in ('diff', 'color')):
            im = n.image
            try:
                import numpy as np
                px = np.empty(im.size[0] * im.size[1] * im.channels, dtype=np.float32); im.pixels.foreach_get(px)
                px = px.reshape(-1, im.channels)[::97, :3]; lum = float((px @ np.array([.2126, .7152, .0722])).mean())
            except Exception:
                lum = .45
            return im, lum
    return None, .5


class T_:
    def __init__(s, m): s.nt = m.node_tree; s.N = s.nt.nodes; s.L = s.nt.links; s.x = -1600
    def n(s, t, **kw):
        nd = s.N.new(t); nd.location = (s.x, 0); s.x += 160
        for k, v in kw.items():
            if k.startswith('i_'): nd.inputs[k[2:].replace('_', ' ')].default_value = v
            else: setattr(nd, k, v)
        return nd
    def l(s, a, b): s.L.new(a, b)


def _mix(T, fac, a, b, mode='MIX'):
    m = T.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
    for sock, v in ((m.inputs[0], fac), (m.inputs[6], a), (m.inputs[7], b)):
        if isinstance(v, (int, float)): sock.default_value = v
        elif isinstance(v, tuple): sock.default_value = v
        else: T.l(v, sock)
    return m.outputs[2]


def _detail(T, matname, rep, k=.16):
    """facteur de valeur autour de 1 tiré de la texture PBR (± k), en coordonnées objet vues de dessus"""
    im, lum = _diffuse(matname)
    if im is None: return None
    tc = T.n('ShaderNodeTexCoord'); mp = T.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / rep, 1 / rep, 1 / rep)
    T.l(tc.outputs['Object'], mp.inputs['Vector'])
    tx = T.n('ShaderNodeTexImage', image=im, projection='BOX', projection_blend=.3); T.l(mp.outputs[0], tx.inputs['Vector'])
    bw = T.n('ShaderNodeRGBToBW'); T.l(tx.outputs['Color'], bw.inputs[0])
    mr = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=lum - .22, i_From_Max=lum + .22, i_To_Min=1 - k, i_To_Max=1 + k)
    T.l(bw.outputs[0], mr.inputs['Value'])
    cmb = T.n('ShaderNodeCombineColor'); [T.l(mr.outputs[0], cmb.inputs[i]) for i in range(3)]
    return cmb.outputs[0]


def _toon(T, col, seuil=.40, douceur=.025, rim=0.0, ombre=OMBRE):
    g = T.n('ShaderNodeGroup'); g.node_tree = bpy.data.node_groups['RO_Toon']
    T.l(col, g.inputs['Couleur'])
    T.l(_mix(T, 1.0, col, ombre + (1,), 'MULTIPLY'), g.inputs['Teinte ombre'])
    g.inputs['Seuil ombre'].default_value = seuil; g.inputs['Douceur ombre'].default_value = douceur
    g.inputs['Couleur rim'].default_value = (1, .97, .9, 1); g.inputs['Largeur rim'].default_value = .22
    g.inputs['Force rim'].default_value = rim; g.inputs['Luminosité'].default_value = 1.0
    out = T.n('ShaderNodeOutputMaterial'); T.l(g.outputs['Shader'], out.inputs['Surface'])
    return g


def _base(T, sat=1.12):
    col = T.n('ShaderNodeVertexColor', layer_name='Col').outputs['Color']
    hs = T.n('ShaderNodeHueSaturation', i_Saturation=sat, i_Value=1.0); T.l(col, hs.inputs['Color'])
    return hs.outputs['Color']


def _new(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); return m


def mat_sol(name='TO_Sol'):
    m = _new(name); T = T_(m); c = _base(T)
    # masques tirés de la couleur peinte (les sols n'ont pas d'attributs m_*) : vert → herbe, le reste → sable
    hsv = T.n('ShaderNodeSeparateColor', mode='HSV'); T.l(c, hsv.inputs[0])
    h1 = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=.14, i_From_Max=.2); T.l(hsv.outputs[0], h1.inputs['Value'])
    h2 = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=.5, i_From_Max=.42); T.l(hsv.outputs[0], h2.inputs['Value'])
    s1 = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=.15, i_From_Max=.3); T.l(hsv.outputs[1], s1.inputs['Value'])
    vert = T.n('ShaderNodeMath', operation='MULTIPLY'); T.l(h1.outputs[0], vert.inputs[0]); T.l(h2.outputs[0], vert.inputs[1])
    vert2 = T.n('ShaderNodeMath', operation='MULTIPLY'); T.l(vert.outputs[0], vert2.inputs[0]); T.l(s1.outputs[0], vert2.inputs[1])
    dS = _detail(T, *DETAIL['sable'], k=.14); dH = _detail(T, *DETAIL['herbe'], k=.2)
    if dS is not None: c = _mix(T, 1.0, c, dS, 'MULTIPLY')
    if dH is not None and dS is not None:
        # sur l'herbe : on retire le grain de sable et on met les brins
        c = _mix(T, vert2.outputs[0], c, _mix(T, 1.0, _mix(T, 1.0, c, dS, 'DIVIDE'), dH, 'MULTIPLY'))
    # pente forte → strates de roche
    geo = T.n('ShaderNodeNewGeometry'); sep = T.n('ShaderNodeSeparateXYZ'); T.l(geo.outputs['Normal'], sep.inputs[0])
    raide = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=.8, i_From_Max=.6); T.l(sep.outputs['Z'], raide.inputs['Value'])
    d = _detail(T, *DETAIL['roche'], k=.2)
    if d is not None: c = _mix(T, raide.outputs[0], c, _mix(T, 1.0, c, d, 'MULTIPLY'))
    tc = T.n('ShaderNodeTexCoord'); sz = T.n('ShaderNodeSeparateXYZ'); T.l(tc.outputs['Object'], sz.inputs[0])
    dz = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=-.05, i_From_Max=-1.6); T.l(sz.outputs['Z'], dz.inputs['Value'])
    rp = T.n('ShaderNodeValToRGB'); T.l(dz.outputs[0], rp.inputs[0]); E = rp.color_ramp.elements
    E[0].position = 0.0; E[0].color = (.86, .80, .58, 1); E[1].position = 1.0; E[1].color = (.28, .66, .64, 1)
    kz = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=-.03, i_From_Max=-.25); T.l(sz.outputs['Z'], kz.inputs['Value'])
    c = _mix(T, kz.outputs[0], c, rp.outputs[0])
    # modelé doux sous l'aplat : le relief (dunes, pentes) reste lisible, sans facettes
    df = T.n('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = T.n('ShaderNodeShaderToRGB'); T.l(df.outputs[0], s2r.inputs[0])
    bw = T.n('ShaderNodeRGBToBW'); T.l(s2r.outputs['Color'], bw.inputs[0])
    mr = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=.05, i_From_Max=.95, i_To_Min=.62, i_To_Max=1.1); T.l(bw.outputs[0], mr.inputs['Value'])
    cmb = T.n('ShaderNodeCombineColor'); [T.l(mr.outputs[0], cmb.inputs[i]) for i in range(3)]
    c = _mix(T, 1.0, c, cmb.outputs[0], 'MULTIPLY')
    _toon(T, c, seuil=.38, douceur=.03)
    return m


def mat_bati(name='TO_Bati', ombre=OMBRE):
    m = _new(name); T = T_(m); _toon(T, _base(T, 1.08), seuil=.42, douceur=.02, rim=.25, ombre=ombre); return m


def mat_veg(name='TO_Vegetal', ombre=(.50, .58, .78)):
    m = _new(name); T = T_(m); _toon(T, _base(T, 1.18), seuil=.36, douceur=.05, rim=.18, ombre=ombre); return m


def mat_mer(name='TO_Mer'):
    """surface de la mer en aplat animé : voile turquoise semi-transparent (le fond UL_Fond se voit dessous, donc lagons clairs
    et large profond), écume blanche des crêtes (attribut « ecume »), liseré clair en incidence rasante"""
    m = _new(name); T = T_(m)
    try: m.surface_render_method = 'BLENDED'
    except Exception: m.blend_method = 'BLEND'
    fo = T.n('ShaderNodeAttribute', attribute_name='ecume', attribute_type='GEOMETRY').outputs['Fac']
    fr = T.n('ShaderNodeMapRange', clamp=True, i_From_Min=.45, i_From_Max=.6); T.l(fo, fr.inputs['Value'])
    lw = T.n('ShaderNodeLayerWeight', i_Blend=.35)
    teinte = _mix(T, lw.outputs['Facing'], (.12, .62, .78, 1), (.55, .85, .95, 1))
    teinte = _mix(T, fr.outputs[0], teinte, (.96, .98, 1.0, 1))
    em = T.n('ShaderNodeEmission', i_Strength=1.0); T.l(teinte, em.inputs['Color'])
    tr = T.n('ShaderNodeBsdfTransparent')
    a = T.n('ShaderNodeMath', operation='MULTIPLY_ADD', i_Value=.25); T.l(lw.outputs['Facing'], a.inputs[0]); a.inputs[1].default_value = .3; a.inputs[2].default_value = .38
    a2 = T.n('ShaderNodeMath', operation='MAXIMUM'); T.l(a.outputs[0], a2.inputs[0]); T.l(fr.outputs[0], a2.inputs[1])
    mx = T.n('ShaderNodeMixShader'); T.l(a2.outputs[0], mx.inputs[0]); T.l(tr.outputs[0], mx.inputs[1]); T.l(em.outputs[0], mx.inputs[2])
    out = T.n('ShaderNodeOutputMaterial'); T.l(mx.outputs[0], out.inputs['Surface'])
    return m


def contour(o, ep):
    """trait d'encre par coque inversée (Solidify, normales retournées, faces arrière masquées)"""
    if o.type != 'MESH' or any(md.type == 'SOLIDIFY' and md.name == 'RO_Trait' for md in o.modifiers): return
    me = o.data
    if 'RO_Contour' not in [mm.name for mm in me.materials if mm]: me.materials.append(bpy.data.materials['RO_Contour'])
    idx = [mm.name if mm else '' for mm in me.materials].index('RO_Contour')
    md = o.modifiers.new('RO_Trait', 'SOLIDIFY'); md.thickness = ep; md.offset = 1.0; md.use_flip_normals = True
    md.use_rim = False; md.material_offset = idx; md.use_quality_normals = False


def appliquer(trait=True, ep=.08):
    """remplace les matériaux Ultra par les matériaux animés, contour d'encre sur bâti et végétation, EEVEE, ciel toon"""
    charger()
    sc = bpy.context.scene
    MS, MB, MV = mat_sol(), mat_bati(), mat_veg()
    rep = {'UL_Sol': MS, 'UL_Bati': MB, 'UL_Vegetal': MV}
    for o in bpy.data.objects:
        if o.type != 'MESH' or not o.data.materials: continue
        m0 = o.data.materials[0]
        if m0 and m0.name in rep:
            o.data.materials[0] = rep[m0.name]
            if m0.name == 'UL_Sol':
                try: o.data.shade_smooth()   # ombrage lissé : plus de facettes en marches sur les pentes
                except Exception: pass
            if trait and m0.name != 'UL_Sol':
                d = max(o.dimensions) if o.dimensions else 1
                contour(o, min(ep, .03 + .01 * d))
    mer = bpy.data.objects.get('UL_Mer')
    if mer:
        mer.data.materials.clear(); mer.data.materials.append(mat_mer())
        mer.location.z += .1   # cache le bord en marches du sol découpé sous l'eau (le « pixel » de la côte)
    if bpy.data.worlds.get('RO_Ciel_Toon'): sc.world = bpy.data.worlds['RO_Ciel_Toon']
    for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try: sc.render.engine = eng; break
        except Exception: pass
    ee = sc.eevee
    for k, v in (('taa_render_samples', 64), ('use_shadows', True), ('shadow_ray_count', 2), ('shadow_step_count', 8),
                 ('use_raytracing', False), ('shadow_resolution_scale', 1.0)):
        try: setattr(ee, k, v)
        except Exception: pass
    for l in bpy.data.lights:
        if l.type == 'SUN':
            l.angle = .02
            try: l.shadow_maximum_resolution = .002
            except Exception: pass
    vs = sc.view_settings; vs.view_transform = 'Standard'; vs.look = 'None'; vs.exposure = 0.0
    return MS, MB, MV
