"""Vues de présentation Ultra (partagées par ultra_render.py et ultra_remote.py)."""


def vues(slug):
    if slug == 'alabasta':
        import al_plan as P
        ax, ay = P.ALUBARNA[:2]
        return {   # nom : (cible x, y, z du jeu), (azimut, élévation), distance, focale, profondeur de champ (f/)
            'generale': ((0, 0, 3), (100, 42), 125, 45, 0),
            'alubarna': ((P.ALUBARNA[0], P.ALUBARNA[1], 8), (110, 32), 30, 45, 8),
            'escaliers': ((P.ALUBARNA[0] - 7, P.ALUBARNA[1], 6), (175, 26), 26, 45, 8),
            'rainbase': ((P.RAINBASE[0], P.RAINBASE[1], 3), (80, 32), 24, 45, 6),
            'nanohana': ((P.NANOHANA[0], P.NANOHANA[1], 2), (60, 32), 26, 45, 6),
            'fleuve': ((-1.5, 4, 2), (90, 24), 30, 45, 6),
            'yuba': ((P.YUBA[0], P.YUBA[1], 2), (120, 34), 20, 45, 5),
            # plans « cinéma » (Ultra seulement)
            'cine_alubarna': ((ax - 2, ay + 1, 7.5), (150, 9), 34, 50, 4),
            'cine_sandora': ((-2.2, 10, 1.4), (105, 7), 17, 35, 2.8),
            'cine_cote': ((P.NANOHANA[0] + 3, P.NANOHANA[1] + 3, 1.2), (40, 12), 30, 40, 4),
        }
    raise KeyError(slug)
