"""Vues de contrôle et de présentation d'une île (Cycles, caméra perspective), depuis sa scène détaillée.
Usage : python3 render_vues_ile.py <slug> [rapide] [vues…] → art/out/<slug>/presentation/vue_*.png (ou $RK_OUT)
Ces vues servent à juger les détails de près ; les captures DANS LE JEU restent la référence de la planche."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
import rk_common as C
slug = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else [a for a in sys.argv[1:] if not a.startswith('-')][0]
rapide = 'rapide' in sys.argv


def vues(slug):
    if slug == 'impel_down':
        import id_plan as P
        tx, ty = P.TOUR
        return {
            'generale': ((0, 0, 4), (100, 40), 125, 45),
            'tour': ((tx, ty, 10), (80, 22), 52, 45),
            'porte': ((tx + 9, ty, 3), (20, 20), 30, 45),
            'garnison': ((-12, 6, 2), (150, 36), 30, 45),
            'portes_justice': (P.at_coast(P.PORTES, 1.15) + (5,), (60, 18), 40, 45),
            'cheminees': ((-8, 2, 4), (-150, 30), 32, 45),
        }
    if slug == 'lodestar':
        import ls_plan as P
        px, py = P.PITON[:2]
        return {
            'generale': ((0, 0, 4), (100, 40), 125, 45),
            'piton': ((px, py, 10), (70, 24), 46, 45),
            'place': ((P.PLACE[0], P.PLACE[1], 2), (100, 40), 26, 45),
            'port': (P.at_coast(P.PORT_A, .85) + (1,), (80, 30), 28, 45),
            'observatoire': (P.at_coast(P.OBS_A, .86) + (4,), (150, 24), 24, 45),
            'mines': ((P.MINES[0][0], P.MINES[0][1], 4), (60, 26), 26, 45),
        }
    if slug == 'ile_de_dawn':
        import dw_plan as P
        gx, gy = P.GOA
        return {
            'generale': ((0, 0, 4), (100, 40), 150, 45),
            'goa': ((gx, gy, 4), (90, 34), 44, 45),
            'chateau': ((gx, gy, 6), (60, 24), 24, 45),
            'gray': (P.GRAY[:2] + (2,), (120, 30), 28, 45),
            'fuchsia': (P.FUCHSIA[:2] + (2,), (60, 30), 28, 45),
            'colubo': (P.COLUBO[:2] + (6,), (130, 26), 40, 45),
        }
    if slug == 'onigashima':
        import og_plan as P
        cx, cy, cr = P.CRANE
        return {
            'generale': ((0, 0, 4), (100, 40), 105, 45),
            'crane': ((cx, cy, 8), (90, 14), 40, 45),
            'chateau': ((cx, cy, 14), (60, 28), 26, 45),
            'epee': (P.EPEE + (9,), (60, 14), 40, 45),
            'ville': ((-8, 9, 2), (120, 36), 26, 45),
            'port': (P.at_coast(P.PORT_A, .85) + (1,), (180, 30), 26, 45),
        }
    if slug == 'punk_hazard':
        import ph_plan as P
        return {
            'generale': ((0, 0, 4), (100, 40), 125, 45),
            'labo': (P.LABO + (2,), (100, 30), 30, 45),
            'volcan': (P.VOLCAN[:2] + (6,), (60, 30), 36, 45),
            'fondue': (P.BASE_FONDUE[:2] + (1,), (80, 34), 24, 45),
            'glace': (P.GLACE[0][:2] + (5,), (160, 26), 38, 45),
            'port': (P.at_coast(P.PORT_A, .9) + (1,), (190, 28), 26, 45),
        }
    if slug == 'karai_bari':
        import kb_plan as P
        return {
            'generale': ((0, 0, 4), (100, 40), 125, 45),
            'qg': (P.QG[:2] + (4,), (80, 28), 30, 45),
            'arene': (P.ARENE[:2] + (1,), (60, 36), 24, 45),
            'ville': ((-8, 10, 2), (110, 36), 28, 45),
            'port': (P.at_coast(P.PORT_A, .85) + (1,), (120, 30), 28, 45),
            'flotte': (P.at_coast(math.radians(-40), 1.1) + (1,), (-60, 24), 40, 45),
        }
    if slug == 'royaume_de_sorbet':
        import so_plan as P
        return {
            'generale': ((0, 0, 4), (100, 40), 130, 45),
            'capitale': (P.CAPITALE[:2] + (2,), (100, 36), 30, 45),
            'palais': (P.PALAIS[:2] + (7,), (80, 26), 26, 45),
            'eglise': (P.EGLISE + (4,), (60, 28), 18, 45),
            'campagne': ((-12, 8, 2), (140, 34), 34, 45),
            'port': (P.at_coast(P.PORT_A, .85) + (1,), (60, 30), 26, 45),
        }
    if slug == 'lulusia':
        import lu_plan as P
        cx, cy = P.COLLINE[:2]
        return {
            'generale': ((0, 0, 4), (100, 40), 130, 45),
            'capitale': ((cx, cy, 4), (100, 32), 44, 45),
            'palais': ((cx, cy, 9), (70, 24), 22, 45),
            'escalier': ((cx - 8, cy, 3), (180, 22), 22, 45),
            'campagne': ((-12, -2, 2), (150, 34), 36, 45),
            'port': (P.at_coast(P.PORT_A, .85) + (1,), (-80, 30), 26, 45),
        }
    if slug == 'amazon_lily':
        import al_plan_amazon as P
        vx, vy = P.VILLAGE; cx, cy = vx + math.cos(P.CHATEAU_A) * (P.RI_ - .6), vy + math.sin(P.CHATEAU_A) * (P.RI_ - .6)
        return {
            'generale': ((0, 0, 4), (100, 40), 130, 45),
            'village': ((vx, vy, 3), (100, 50), 46, 45),
            'chateau': ((cx, cy, 6), (90, 18), 26, 45),
            'arene': (P.ARENE[:2] + (2,), (70, 40), 20, 45),
            'jungle': ((14, 2, 3), (100, 30), 36, 45),
            'port': (P.at_coast(P.PORTE_A, .85) + (2,), (180, 26), 30, 45),
        }
    if slug == 'whole_cake':
        import wc_plan as P
        return {
            'generale': ((0, 1, 2), (60, 42), 100, 45),
            'chateau': ((P.CHATEAU[0], P.CHATEAU[1], 8), (200, 24), 36, 45),
            'sweet_city': ((P.CITY[0], P.CITY[1], 2), (120, 40), 32, 45),
            'bois': ((P.CASCADE[0] - 2, P.CASCADE[1] + 2, 3), (240, 28), 30, 45),
            'lac': ((P.LAC[0] + 4, P.LAC[1], 1), (70, 30), 34, 45),
            'meringue': (P.at_coast(math.radians(135), .9) + (1,), (150, 28), 30, 45),
        }
    if slug == 'zou':
        import zu_plan as P
        bx, by = P.BALEINE
        return {
            'generale': ((0, 1, 13), (60, 42), 112, 45),
            'baleine': ((bx, by, 29), (20, 18), 44, 45),
            'kurau': ((P.KURAU[0], P.KURAU[1], 21), (-60, 40), 34, 45),
            'porte': ((P.PORTE[0], P.PORTE[1], 21), (-90, 26), 34, 45),
            'tete': ((0, 26, 12), (95, 12), 62, 45),
            'patte': ((P.PATTES[0][0], P.PATTES[0][1], 6), (140, 10), 42, 45),
        }
    if slug == 'baterilla':
        import bt_plan as P
        return {
            'generale': ((0, 0, 2), (100, 40), 115, 45),
            'maison': (P.MAISON + (6,), (80, 26), 18, 45),
            'village': (P.VILLAGE + (1,), (100, 34), 26, 45),
            'lagon': (P.LAGON[:2] + (0,), (60, 34), 26, 45),
            'plage': ((-14, 18, 0), (120, 30), 20, 45),
            'colline': (P.COLLINE[:2] + (3,), (95, 24), 36, 45),
        }
    if slug == 'shells_town':
        import st_plan as P
        return {
            'generale': ((0, -2, 2), (100, 40), 110, 45),
            'base': ((P.BASE[0], P.BASE[1], 4), (90, 30), 30, 45),
            'tour': (P.TOUR + (8,), (60, 22), 22, 45),
            'cour': (P.POTEAU + (3,), (110, 50), 12, 45),
            'ville': (P.PLACE + (1,), (100, 34), 30, 45),
            'port': ((P.PORT[0] + 2, P.PORT[1] + 2, 0), (40, 30), 22, 45),
        }
    if slug == 'long_ring_long_land':
        import ll_plan as P
        return {
            'generale': ((0, 2, 2), (100, 45), 110, 45),
            'poteau': (P.POTEAU + (7,), (70, 20), 26, 45),
            'anneau': ((0, 3, 0), (100, 60), 55, 45),
            'campement': (P.CAMP + (1,), (110, 34), 18, 45),
            'yourtes': (P.YOURTES + (1,), (60, 34), 16, 45),
            'gue': (P.centre_ile(0.5) if False else ((P.centre_ile(0)[0] + P.centre_ile(1)[0]) / 2, (P.centre_ile(0)[1] + P.centre_ile(1)[1]) / 2, 0), (60, 30), 16, 45),
        }
    if slug == 'green_bit':
        import gb_plan as P
        return {
            'generale': ((0, 0, 3), (100, 40), 115, 45),
            'pont': (((P.PONT_A[0] + P.PONT_B[0]) / 2, (P.PONT_A[1] + P.PONT_B[1]) / 2, P.PONT_Z), (130, 24), 30, 45),
            'jungle': ((P.COLLINE[0], P.COLLINE[1], 4), (100, 30), 26, 45),
            'epave': (P.EPAVE[:2] + (1,), (120, 34), 14, 45),
            'entrees': ((6, 12, 1), (80, 40), 12, 45),
            'crique': ((12, -16, 0), (60, 28), 30, 45),
        }
    if slug == 'whisky_peak':
        import wp_plan as P
        return {
            'generale': ((0, -2, 4), (100, 40), 125, 45),
            'cactus': ((P.CACTUS[1][0], P.CACTUS[1][1], 10), (95, 18), 44, 45),
            'tombes': ((P.CACTUS[0][0], P.CACTUS[0][1], 14), (60, 34), 14, 45),
            'ville': (P.VILLE + (1,), (100, 36), 30, 45),
            'taverne': (P.TAVERNE + (2,), (90, 24), 14, 45),
            'riviere': ((P.RIV[1][0], P.RIV[1][1], 0), (40, 30), 26, 45),
        }
    if slug == 'archipel_des_boin':
        import bo_plan as P
        return {
            'generale': ((0, 0, 2), (100, 40), 115, 45),
            'fleur': (P.COEUR + (6,), (80, 22), 26, 45),
            'foret': ((P.FORET[0], P.FORET[1], 1), (110, 34), 22, 45),
            'iles': ((P.FLEURS[2][0], P.FLEURS[2][1], 1), (70, 40), 22, 45),
            'cabane': (P.CABANE + (1,), (60, 30), 12, 45),
            'canaux': ((-10, 14, 0), (120, 36), 30, 45),
        }
    if slug == 'rusukaina':
        import ru_plan as P
        return {
            'generale': ((0, 0, 3), (100, 40), 115, 45),
            'arbre': (P.ARBRE + (6,), (90, 22), 30, 45),
            'saisons': ((0, -4, 3), (100, 50), 60, 45),
            'ruines': (P.RUINES + (1,), (120, 34), 24, 45),
            'sommets': ((0, -11, 6), (95, 24), 50, 45),
            'camp': (P.CAMP + (1,), (60, 34), 16, 45),
        }
    if slug == 'tequila_wolf':
        import tw_plan as P
        return {
            'generale': ((0, -2, 3), (100, 40), 120, 45),
            'pont': ((-8, P.BY, P.DECK), (80, 28), 34, 45),
            'chantier': ((P.X1 + 3, P.BY, P.DECK - 2), (60, 24), 24, 45),
            'carriere': (P.CARRIERE + (1,), (110, 40), 22, 45),
            'baraques': ((0, 0, 1), (90, 34), 28, 45),
            'escalier': (P.RAMPE + (3,), (70, 20), 18, 45),
        }
    if slug == 'cap_des_jumeaux':
        import cj_plan as P
        return {
            'generale': ((0, 0, 3), (100, 40), 125, 45),
            'phare': (P.PHARE + (5,), (60, 22), 26, 45),
            'redline': ((6, -20, 7), (95, 18), 52, 45),
            'canal': ((P.canal_x(8), 8, 1), (110, 32), 36, 45),
            'mouillage': (P.MOUILLAGE + (1,), (130, 34), 26, 45),
            'jardin': (P.JARDIN + (1,), (40, 40), 14, 45),
        }
    if slug == 'baratie':
        import ba_plan as P
        return {
            'generale': ((0, 0, 2), (100, 40), 120, 45),
            'restaurant': (P.BARATIE[:2] + (4,), (40, 26), 40, 45),
            'tete': ((14.5, 4.5, 2.6), (25, 16), 17, 45),                    # tête de poisson en proue [C]
            'pont': (P.BARATIE[:2] + (5,), (100, 55), 26, 45),
            'ilots': (P.ILOTS[2][:2] + (1,), (130, 30), 24, 45),
            'annexes': ((1.1, -3.7, 1), (-60, 24), 16, 45),
            'lagon': ((0, 2, 0), (-90, 30), 50, 45),
        }
    if slug == 'ile_de_karakuri':
        import kr_plan as P
        return {
            'generale': ((0, 0, 4), (100, 40), 120, 45),
            'boulons': (P.MONT[:2] + (8,), (110, 22), 40, 45),
            'labo': (P.LABO + (3,), (80, 26), 22, 45),
            'ville': (P.VILLE[:2] + (2,), (90, 34), 28, 45),
            'port': (P.at_coast(P.PORT_A, .9) + (1,), (130, 30), 22, 45),
            'montagne': (P.MONT[:2] + (10,), (-60, 30), 36, 45),
        }
    if slug == 'weatheria':
        import we_plan as P
        return {
            'generale': ((0, 0, 4), (100, 40), 120, 45),
            'centre': (P.CENTRE + (6,), (100, 24), 24, 45),
            'jardin': (P.JARDIN[:2] + (4,), (90, 40), 16, 45),
            'village': (P.VILLAGE[:2] + (4,), (90, 34), 26, 45),
            'quai': (P.at_coast(P.QUAI_A, .95) + (3,), (60, 24), 22, 45),
            'nuages': ((-20, 12, 2), (130, 18), 30, 45),
        }
    if slug == 'flevance':
        import fl_plan as P
        return {
            'generale': ((0, 0, 3), (100, 40), 125, 45),
            'ville': (P.VILLE[:2] + (2,), (90, 34), 30, 45),
            'hopital': (P.HOPITAL + (2,), (90, 28), 16, 45),
            'palais': (P.PALAIS[:2] + (6,), (60, 26), 24, 45),
            'mines': (P.COLLINE[:2] + (5,), (130, 30), 30, 45),
            'port': (P.at_coast(P.PORT_A, .9) + (1,), (120, 30), 22, 45),
        }
    if slug == 'little_garden':
        import lgd_plan as P
        return {
            'generale': ((0, 0, 4), (100, 40), 125, 45),
            'volcan': (P.VOLCAN[:2] + (9,), (100, 26), 32, 45),
            'monts': (P.MONTS[0][:2] + (9,), (60, 20), 40, 45),
            'duel': (P.DUEL[:2] + (2,), (90, 34), 26, 45),
            'camp': (P.CAMPS[1] + (2,), (150, 52), 24, 45),
            'cire': (P.CIRE + (2,), (80, 28), 16, 45),
        }
    if slug == 'jaya':
        import jy_plan as P
        return {
            'generale': ((0, 0, 3), (100, 40), 125, 45),
            'mock_town': (P.MOCK[:2] + (2,), (100, 34), 30, 45),
            'cricket': (P.at_coast(P.CRICKET_A, .86) + (3,), (-12, 18), 22, 45),
            'baie': ((8, -14, 0), (-90, 40), 40, 45),
            'south_grave': (P.SOUTH_GRAVE[:2] + (3,), (90, 30), 34, 45),
            'port': (P.at_coast(P.PORT_A, .9) + (1,), (-150, 30), 22, 45),
        }
    if slug == 'ile_de_kuraigana':
        import kg_plan as P
        return {
            'generale': ((0, 0, 3), (100, 40), 120, 45),
            'chateau': (P.BUTTE[:2] + (9,), (100, 24), 26, 45),
            'volutes': (P.VOLUTES[0][:2] + (5,), (60, 20), 34, 45),
            'ruines': (P.RUINES[:2] + (1,), (90, 34), 28, 45),
            'potager': (P.POTAGER[:2] + (1,), (60, 36), 16, 45),
            'foret': ((-18, -4, 2), (150, 28), 28, 45),
        }
    if slug == 'royaume_de_germa':
        import gm_plan as P
        return {
            'generale': ((0, 0, 3), (100, 40), 140, 45),
            'chateau': (P.CHATEAU[:2] + (6,), (95, 26), 34, 45),
            'plateformes': ((-14, 10, 2), (110, 30), 34, 45),
            'labo': (P.CELLS[0] + (2,), (80, 32), 20, 45),
            'mats': ((-20, -14, 2), (150, 30), 30, 45),
            'passerelles': ((14, -12, 2), (60, 30), 30, 45),
        }
    if slug == 'ile_de_drum':
        import dm_plan as P
        return {
            'generale': ((0, 0, 6), (100, 40), 135, 45),
            'chateau': (P.DRUM_ROCK[:2] + (21,), (100, 24), 28, 45),
            'rockies': (P.DRUM_ROCK[:2] + (8,), (60, 22), 62, 45),
            'bighorn': (P.VILLES['bighorn'][:2] + (2,), (110, 34), 26, 45),
            'telepherique': (P.GARE_BAS + (8,), (60, 20), 34, 45),
            'gyasta': (P.VILLES['gyasta'][:2] + (1,), (30, 34), 26, 45),
        }
    if slug == 'ile_de_sphinx':
        import sp_plan as P
        return {
            'generale': ((0, 0, 4), (100, 40), 125, 45),
            'cascade': (P.BASSIN[:2] + (4,), (90, 18), 26, 45),
            'village': (P.VILLAGE[:2] + (2,), (80, 34), 28, 45),
            'ruines': (P.RUINES[:2] + (1,), (40, 34), 24, 45),
            'plateau': ((-8, -14, 9), (120, 30), 36, 45),
            'phare': (P.at_coast(P.PHARE_A, .9) + (9,), (150, 24), 20, 45),
        }
    if slug == 'thriller_bark':
        import th_plan as P
        return {
            'generale': ((0, 0, 5), (100, 40), 130, 45),
            'mat': (P.MAT + (11,), (110, 22), 48, 45),
            'manoir': (P.MANOIR + (4,), (95, 24), 34, 45),
            'porte': (P.at_coast(P.PORTE_A, .9) + (3,), (115, 22), 28, 45),
            'cimetiere': (P.CIMETIERE[:2] + (1,), (60, 38), 24, 45),
            'foret': ((-16, -8, 2), (130, 26), 30, 45),
        }
    if slug == 'ile_de_winner':
        import wi_plan as P
        return {
            'generale': ((0, 0, 4), (100, 40), 125, 45),
            'montagne': (P.MONT[:2] + (8,), (70, 26), 40, 45),
            'coupe': (P.MONT[:2] + (10,), (100, 55), 26, 45),
            'sommet': (P.SOMMET + (4,), (160, 24), 24, 45),
            'village': (P.VILLAGE[:2] + (2,), (90, 36), 26, 45),
            'phare': (P.at_coast(P.PHARE_A, .9) + (3,), (-20, 26), 20, 45),
        }
    if slug == 'loguetown':
        import lg_plan as P
        return {  # nom : (cible x, y, z du jeu), (azimut depuis la cible en degrés du jeu, élévation), distance, focale
            'generale': ((0, -1, 2), (100, 40), 120, 45),
            'place': ((P.PL[0] - 2, P.PL[1] - 1, 3), (95, 30), 30, 45),
            'cathedrale': ((P.DOME[0], P.DOME[1] + 2, 5), (60, 26), 30, 45),
            'ville': ((-6, -14, 2), (150, 36), 26, 45),
            'port': ((P.BASSIN[0] + 1, P.BASSIN[1] - 1, 1), (70, 34), 30, 45),
            'villa': ((P.VILLA[0] + 2, P.VILLA[1] + 3, 3), (130, 42), 26, 45),
            'collines': ((19, -14, 4), (70, 32), 30, 45),
        }
    if slug == 'wano':
        import wa_plan as P
        cx, cy = P.CHATEAU; ox, oy = P.at_q(P.ODEN[1], P.ODEN[0]); gx, gy = P.at_q(P.CIMETIERE[1], P.CIMETIERE[0]); mx, my = P.at_q(.9, P.MOGURA[0])
        return {
            'generale': ((0, 0, 5), (100, 42), 130, 45),
            'capitale': ((cx - 2, cy, 10), (100, 30), 30, 45),
            'fuji': ((P.FUJI[0], P.FUJI[1], 12), (80, 22), 42, 45),
            'kuri': ((ox, oy - 2, 8), (95, 30), 30, 45),
            'ringo': ((gx, gy, 7), (-90, 36), 28, 45),
            'mogura': ((mx, my, 4), (-40, 30), 30, 45),
            'cascade': (P.at_q(.96, P.RIVIERES[3]) + (3,), (65, 18), 22, 45),
        }
    if slug == 'alabasta':
        import al_plan as P
        return {
            'generale': ((0, 0, 3), (100, 42), 125, 45),
            'alubarna': ((P.ALUBARNA[0], P.ALUBARNA[1], 8), (110, 32), 30, 45),
            'escaliers': ((P.ALUBARNA[0] - 7, P.ALUBARNA[1], 6), (175, 26), 26, 45),
            'rainbase': ((P.RAINBASE[0], P.RAINBASE[1], 3), (80, 32), 24, 45),
            'nanohana': ((P.NANOHANA[0], P.NANOHANA[1], 2), (60, 32), 26, 45),
            'fleuve': ((-1.5, 4, 2), (90, 24), 30, 45),
            'yuba': ((P.YUBA[0], P.YUBA[1], 2), (120, 34), 20, 45),
        }
    if slug == 'syrup':
        import sy_plan as P
        return {
            'generale': ((0, 0, 3), (100, 42), 120, 45),
            'manoir': ((P.MANOIR[0], P.MANOIR[1], 8), (120, 30), 24, 45),
            'village': ((P.VILLAGE[0], P.VILLAGE[1], 3), (90, 34), 26, 45),
            'pente_sud': (P.at_coast(P.PENTE_S, .8) + (2,), (60, 24), 24, 45),
            'pente_nord': (P.at_coast(P.PENTE_N, .8) + (2,), (-60, 28), 24, 45),
            'champs': ((12, 6, 3), (60, 30), 26, 45),
            'cascade': (P.at_coast(math.atan2(P.RUISSEAU[-1][1], P.RUISSEAU[-1][0]), .95) + (2,), (20, 18), 18, 45),
        }
    if slug == 'cocoyasi':
        import co_plan as P
        return {
            'generale': ((0, 0, 3), (100, 42), 120, 45),
            'village': ((P.VILLAGE[0], P.VILLAGE[1], 2), (80, 34), 26, 45),
            'temple': ((P.TEMPLE[0], P.TEMPLE[1], 2), (60, 26), 16, 45),
            'rizieres': ((P.COLLINE[0], P.COLLINE[1] + 2, 6), (100, 30), 30, 45),
            'arlong': ((P.ARLONG[0] - 1.5, P.ARLONG[1], 1), (40, 24), 18, 45),
            'gosa': ((P.GOSA[0], P.GOSA[1], 2), (120, 34), 20, 45),
            'quai': (P.at_coast(P.QUAI_A, .9) + (1,), (150, 26), 20, 45),
        }
    if slug == 'laugh_tale':
        import lt_plan as P
        return {
            'generale': ((0, 0, 4), (100, 42), 130, 45),
            'fjord': ((P.PORTE[0] + 4, P.PORTE[1], 2), (5, 20), 30, 45),
            'citadelle': ((P.CITADELLE[0], P.CITADELLE[1], 6), (135, 30), 26, 45),
            'terrasses': ((P.TERRASSES[0], P.TERRASSES[1], 4), (85, 30), 24, 45),
            'camp': ((P.FOND[0] - 1, P.FOND[1], 1), (-25, 32), 16, 45),
            'sommet': ((P.SOMMET[0], P.SOMMET[1], 10), (-80, 22), 30, 45),
            'falaises': (P.at_coast(math.radians(80), .95) + (2,), (80, 12), 32, 45),
        }
    if slug == 'mary_geoise':
        import mg_plan as P
        T = P.TOP
        return {
            'generale': ((0, 0, 5), (100, 42), 120, 45),
            'chateau': ((P.CHATEAU[0], P.CHATEAU[1], T + 3), (135, 30), 26, 45),
            'domaine': ((-8, -8, T + 1), (180, 34), 22, 45),
            'carrefour': ((0, 0, T + 1), (90, 30), 22, 45),
            'port_est': (P.at_coast(0, .85) + (3,), (0, 22), 28, 45),
            'escalier': (P.at_coast(math.radians(89), .88) + (3,), (90, 14), 26, 45),
            'foret': ((P.FORET[0], P.FORET[1], T + 1), (-135, 30), 24, 45),
        }
    if slug == 'elbaph':
        import eb_plan as P
        sx, sy, sr, sz, sa = P.plateforme('source'); wx, wy, wr, wz, wa = P.plateforme('ouest'); ex, ey, er, ez, ea = P.plateforme('est')
        return {
            'generale': ((0, 0, 8), (100, 38), 150, 45),
            'arbre': ((0, 3, 9), (90, 20), 50, 45),
            'village_ouest': ((wx - 2, wy, wz + 1), (180, 30), 30, 45),
            'source': ((sx, sy, sz + 2), (85, 30), 28, 45),
            'aurust': ((ex + 3, ey, ez + 3), (0, 22), 24, 45),
            'road': ((P.ROAD[0], P.ROAD[1], 8), (-135, 26), 28, 45),
            'underworld': ((14, 12, 4), (45, 22), 30, 45),
        }
    if slug == 'egghead':
        import eg_plan as P
        nx, ny, nr, nz = P.NUAGE; px, py, pr = P.PLACE; ux, uy = P.USINE; lx, ly = P.PAS_DE_TIR
        return {
            'generale': ((0, 0, 6), (100, 42), 140, 45),
            'oeuf': ((nx, ny, 11), (90, 24), 36, 45),
            'frontier': ((nx, ny, 7), (10, 14), 36, 45),
            'ville': ((px, py, 1.5), (90, 34), 32, 45),
            'usine': ((ux, uy, 2), (0, 28), 20, 45),
            'fusee': ((lx, ly, 4), (-45, 22), 24, 45),
            'icebergs': (P.at_coast(math.radians(180), 1.0) + (2,), (180, 18), 34, 45),
        }
    if slug == 'la_ruche':
        import lr_plan as P
        cx, cy, Rk = P.CRANE; ax, ay, ar = P.ARENE
        return {
            'generale': ((0, 0, 6), (100, 42), 140, 45),
            'crane': ((cx, cy, 9), (90, 16), 38, 45),
            'mer': ((cx, cy, 6.5), (80, 4), 62, 45),
            'fissure': ((cx, cy, 12), (15, 34), 26, 45),
            'ville': ((10, 12, 2), (55, 32), 28, 45),
            'palmiers': ((cx - 8, cy, 6), (180, 18), 30, 45),
            'arene': ((ax, ay, 2), (-90, 34), 20, 45),
        }
    if slug == 'hommes_poissons':
        import hp_plan as P
        ax, ay, ar = P.PALAIS; az = P.z_bulle(ax, ay); px, py, pr = P.PLACE
        return {
            'generale': ((0, 0, 6), (100, 42), 140, 45),
            'palais': ((ax, ay, az + 2), (80, 18), 30, 45),
            'place': ((px, py, 2), (90, 34), 30, 45),
            'port': (P.at_coast(P.PORT_A, .82) + (1,), (90, 26), 26, 45),
            'moulins': ((P.MOULINS[0], P.MOULINS[1], 1.5), (-90, 30), 26, 45),
            'recif': ((-23, 8, 1), (180, 22), 26, 45),
        }
    if slug == 'marineford':
        import mf_plan as P
        qx, qy = P.QG; ex, ey = P.ECHAFAUD; bx, by, br, bg = P.BAIE
        return {
            'generale': ((0, 0, 6), (100, 42), 140, 45),
            'qg': ((qx, qy, 5), (90, 16), 30, 45),
            'echafaud': ((ex, ey + 2, 2.5), (90, 22), 22, 45),
            'baie': ((bx, by, 1), (90, 34), 34, 45),
            'ville': ((15, 0, 1.5), (0, 30), 26, 45),
            'canons': ((-24, 6, 1), (180, 20), 22, 45),
        }
    if slug == 'ohara':
        import oh_plan as P
        ax, ay, ar, ah = P.ARBRE; lx, ly, lr = P.LAC
        return {
            'generale': ((0, 0, 6), (100, 42), 145, 45),
            'arbre': ((ax, ay, 9), (90, 14), 42, 45),
            'bibliotheque': ((ax, ay + 3, 4), (90, 8), 20, 45),
            'lac': ((lx, ly, 1), (0, 30), 26, 45),
            'village': ((ax - 9, ay + 8, 1.5), (135, 30), 24, 45),
            'port': (P.at_coast(P.PORT_A, .85) + (1,), (90, 26), 26, 45),
        }
    if slug == 'god_valley':
        import gv_plan as P
        mx, my = P.MONT
        return {
            'generale': ((0, -2, 16), (92, 14), 175, 45),
            'aiguilles': ((mx, my, 22), (90, 6), 105, 45),
            'fente': ((mx, my + 9, 12), (90, 4), 42, 45),
            'ville': (P.at_coast(P.PORT_A, .8) + (1,), (90, 22), 30, 45),
            'avancee': ((20, 7, 4), (-30, 14), 34, 45),
            'palais': ((P.PALAIS[0], P.PALAIS[1], 3), (120, 22), 24, 45),
        }
    if slug == 'sabaody':
        import sb_plan as P
        g = lambda n: P.grove(n)
        return {
            'generale': ((0, 0, 4), (100, 40), 120, 45),
            'parc': ((g(33)[1] + 2, g(33)[2] + 1, 5), (10, 28), 30, 45),
            'groves': ((g(44)[1], g(44)[2] - 2, 9), (90, 12), 60, 45),
            'encheres': ((g(1)[1], g(1)[2] + 1.5, 3), (180, 32), 24, 45),
            'port': ((g(55)[1] + 2, g(55)[2] + 2, 2), (60, 32), 26, 45),
            'marine': ((g(66)[1], g(66)[2], 3), (120, 34), 24, 45),
        }
    if slug == 'kamabakka':
        import km_plan as P
        return {
            'generale': ((0, 0, 3), (100, 42), 115, 45),
            'palais': ((P.PALAIS[0], P.PALAIS[1] + 1, 7), (95, 26), 30, 45),
            'village': ((P.VILLAGE[0], P.VILLAGE[1], 2), (100, 34), 26, 45),
            'theatre': ((P.THEATRE[0], P.THEATRE[1], 2), (80, 32), 20, 45),
            'lagon': ((P.LAGON[0], P.LAGON[1], 2), (40, 30), 24, 45),
            'base': ((P.BASE[0], P.BASE[1], 2), (130, 34), 20, 45),
        }
    if slug == 'nouveau_marineford':
        import nm_plan as P
        fx, fy = P.FORT
        return {
            'generale': ((0, -2, 5), (100, 40), 130, 45),
            'qg': ((fx, fy, 9), (90, 18), 48, 45),
            'arche': ((fx + 8, fy, 7), (30, 20), 32, 45),
            'entree': ((fx, fy - 8, 3), (-90, 22), 30, 45),
            'ville': ((0, 8, 1), (100, 34), 30, 45),
            'port': (P.at_coast(P.PORT_A, .85) + (1,), (80, 30), 26, 45),
        }
    if slug == 'enies_lobby':
        import el_plan as P
        return {
            'generale': ((0, 0, 1), (100, 44), 115, 45),
            'justice': ((P.JUSTICE[0], P.JUSTICE[1], 4), (95, 26), 26, 45),
            'tribunal': ((P.TRIBUNAL[0] + 5, P.TRIBUNAL[1] - 1, 4), (80, 22), 30, 45),
            'vide': ((-14, 10, -2), (130, 30), 26, 45),
            'portes': ((P.PORTES_J[0], P.PORTES_J[1], 6), (60, 14), 34, 45),
            'entree': ((0, 17, 2), (90, 26), 26, 45),
        }
    if slug == 'dressrosa':
        import dr_plan as P
        px, py = P.PLATEAU[:2]
        return {
            'generale': ((0, 0, 3), (100, 40), 135, 45),
            'plateau': ((px, py, 9), (95, 20), 40, 45),
            'palais': ((px, py, 13), (110, 32), 22, 45),
            'colisee': ((P.COLISEE[0], P.COLISEE[1], 3), (120, 32), 26, 45),
            'fleurs': ((P.FLEURS[0], P.FLEURS[1], 3), (160, 30), 22, 45),
            'ville': ((5, 17, 1), (80, 30), 24, 45),
            'carta': ((P.CARTA[0], P.CARTA[1], 2), (20, 32), 24, 45),
        }
    if slug == 'skypiea':
        import sk_plan as P
        jx, jy = P.JACK
        return {
            'generale': ((0, -2, 6), (100, 36), 140, 45),
            'haricot': ((jx, jy, 16), (90, 10), 60, 45),
            'cloche': ((jx + 2.6, jy - 2.6, 31), (100, 20), 22, 45),
            'shandora': ((jx, jy + 2, 3), (110, 30), 22, 45),
            'anges': ((P.ANGES[0], P.ANGES[1], 2), (80, 34), 24, 45),
            'shandia': ((P.SHANDIA[0], P.SHANDIA[1], 2), (120, 34), 18, 45),
        }
    raise KeyError(slug)


V = vues(slug)
bpy.ops.wm.open_mainfile(filepath=os.path.join(C.ART, 'blender', 'islands', slug + '.blend'))
OUT = os.environ.get('RK_OUT') or os.path.join(C.ART, 'out', slug, 'presentation'); os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
C.render_settings(16 if rapide else 48); C.light_rig(sheared=False)
sc.render.film_transparent = False
w = sc.world or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.36, .62, .74, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
bpy.ops.mesh.primitive_plane_add(size=170, location=(0, 0, -.15)); mer = bpy.context.object
mat = bpy.data.materials.new('Mer'); mat.use_nodes = True; bs = mat.node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value = (.12, .45, .62, 1); bs.inputs['Roughness'].default_value = .25; mer.data.materials.append(mat)
cam = bpy.data.cameras.new('Cam'); co = bpy.data.objects.new('Cam', cam); sc.collection.objects.link(co); sc.camera = co
only = [a for a in sys.argv[1:] if a in V]
for nm, (tg, (az, el), dist, foc) in V.items():
    if only and nm not in only: continue
    t = C.g2b(*tg); a = math.radians(az); e = math.radians(el)
    off = Vector((math.cos(a) * math.cos(e), -math.sin(a) * math.cos(e), math.sin(e))) * dist
    co.location = t + off; co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.lens = foc
    sc.render.resolution_x, sc.render.resolution_y = (960, 600) if rapide else (1600, 1000); sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, 'vue_%s.png' % nm); sc.render.line_thickness = 1.2
    bpy.ops.render.render(write_still=True); print('VUE', nm, sc.render.filepath)
