"""Genera img/grafo.svg: grafo de compartimentos humano–mosquito, con y sin Wolbachia.

Redibujo vectorial del grafo corregido del coloquio (img/modelo_grafo.png, 669×358 px): mismas
posiciones, mismas flechas y mismos colores, en el sistema de coordenadas de esa imagen.
Uso:  python -I fuente/gen_grafo.py   (desde charlas/wolbachia-dengue)
"""
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
DST = os.path.join(os.path.dirname(AQUI), 'img', 'grafo.svg')

R = 22  # radio de los nodos
COL = {
    'nodo': '#1f3a5f', 'teal': '#22668d', 'azul': '#2f6db5', 'naranja': '#ee7a30',
    'rojo': '#d03027', 'celeste': '#35a9de', 'morado': '#a5359f', 'vino': '#85296e', 'verde': '#56a83a',
}

# nodo: (x, y, letra, superíndice, subíndice, tachado)
NODOS = {
    'HS': (151, 71, 'H', '', 'S', False),
    'HIl': (149, 183, 'H', 'l', 'I', False),
    'HId': (106, 229, 'H', 'd', 'I', False),
    'HIg': (192, 228, 'H', 'g', 'I', False),
    'HR': (116, 313, 'H', '', 'R', False),
    'HD': (176, 313, 'H', '', 'D', False),
    'MIa': (284, 103, 'M', 'I', '♀', False),
    'MSa': (333, 104, 'M', 'S', '♀', False),
    'MIb': (309, 308, 'M', 'I', '♀', True),
    'MSb': (358, 311, 'M', 'S', '♀', True),
    'A': (418, 61, 'A', '', '', False),
    'E': (428, 111, 'E', '', '', False),
    'Mm': (512, 58, 'M', '', '♂', False),
    'MWm': (597, 119, 'M', 'W', '♂', False),
    'AW': (599, 187, 'A', '', 'W', False),
    'MWf': (466, 210, 'M', 'W', '♀', False),
    'EW': (573, 248, 'E', '', 'W', False),
    'MWfx': (473, 297, 'M', 'W', '♀', True),
}
# grupos (elipses): cx, cy, rx, ry
GRUPOS = [(147.5, 212.5, 84.5, 56.5), (307.5, 103.5, 55, 32.5), (332.5, 309.5, 55, 32.5)]

# aristas: (color, trazo, d)   trazo: '' sólido, 'dash' discontinuo, 'dot' punteado
ARISTAS = [
    # humanos
    ('azul', '', 'M94,313 C62,300 44,215 52,150 C60,95 98,70 128,71'),
    ('naranja', '', 'M173,71 C196,74 206,92 204,112 C202,130 190,133 184,136 C172,141 165,152 163,163'),
    ('teal', '', 'M149,205 C142,208 132,209 124,212'),
    ('teal', '', 'M149,205 C156,208 166,209 174,212'),
    ('teal', '', 'M120,248 C135,262 160,262 177,247'),
    ('teal', '', 'M148,269 C148,284 146,296 140,303'),
    ('teal', '', 'M190,250 C192,266 214,268 216,284 C218,302 208,312 199,313'),
    # transmisión (rojo discontinuo)
    ('rojo', 'dash', 'M252,102 C236,102 228,110 205,112'),
    ('rojo', 'dash', 'M171,183 C200,182 226,176 232,166 C240,150 268,148 307,147'),
    ('rojo', 'dash', 'M171,183 C214,190 246,200 250,224 C254,254 292,266 329,266'),
    ('rojo', 'dash', 'M293,292 C293,232 282,192 252,180 C222,168 207,150 204,115'),
    # infección del mosquito (naranja)
    ('naranja', '', 'M333,126 C333,152 286,152 284,127'),
    ('naranja', '', 'M358,289 C358,262 310,262 309,285'),
    # ciclo de vida sin Wolbachia
    ('teal', '', 'M396,60 C372,58 342,64 337,81'),
    ('teal', '', 'M396,62 C392,150 389,230 386,304'),
    ('teal', '', 'M397,55 C382,40 386,28 420,27 C452,27 462,34 464,42 C466,52 478,57 489,58'),
    ('teal', '', 'M449,115 C466,100 466,74 441,63'),
    ('celeste', '', 'M363,103 C380,103 380,124 388,133 C395,140 405,137 412,127'),
    ('celeste', '', 'M445,210 C432,200 428,160 428,134'),
    ('celeste', '', 'M452,295 C440,280 430,200 428,134'),
    ('celeste', '', 'M488,210 C515,210 519,238 521,252 C524,280 558,282 572,271'),
    ('celeste', '', 'M495,297 C530,295 558,289 572,271'),
    # ciclo de vida con Wolbachia
    ('teal', '', 'M595,250 C617,247 637,230 633,205 C631,192 626,186 622,186'),
    ('teal', '', 'M577,186 C565,172 567,152 575,150 C583,148 584,146 585,140'),
    ('teal', '', 'M577,187 C542,186 504,190 488,196'),
    ('teal', '', 'M577,188 C530,196 476,222 474,274'),
    ('vino', '', 'M557,227 C553,203 524,180 484,178 C462,177 448,152 444,132'),
    # cruces
    ('morado', '', 'M597,97 C595,74 566,60 535,58'),
    ('morado', '', 'M452,227 C450,240 424,245 402,243 C362,240 346,200 341,126'),
    ('morado', '', 'M458,318 C455,336 402,346 360,333'),
    # incompatibilidad citoplasmática (verde punteado)
    ('verde', 'dot', 'M575,118 C520,119 486,129 482,145 C478,165 420,172 391,174'),
    ('verde', 'dot', 'M577,126 C570,146 541,145 527,152 C519,160 519,180 519,193'),
]


def recortar(d, gap=1.5):
    """Lleva el inicio y el final de la arista al borde del nodo que tocan (la punta de flecha queda visible)."""
    import re
    nums = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', d)]
    pts = [(nums[i], nums[i + 1]) for i in range(0, len(nums), 2)]

    def ajusta(p, q):  # p: extremo, q: punto de control vecino
        for x, y, *_ in NODOS.values():
            if (p[0] - x) ** 2 + (p[1] - y) ** 2 < (R + gap + 6) ** 2:
                lo, hi = 0.0, 1.0  # t en el segmento p→q; buscar distancia = R + gap
                for _ in range(40):
                    t = (lo + hi) / 2
                    px, py = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
                    if (px - x) ** 2 + (py - y) ** 2 < (R + gap) ** 2:
                        lo = t
                    else:
                        hi = t
                return (p[0] + (q[0] - p[0]) * hi, p[1] + (q[1] - p[1]) * hi)
        return p
    pts[0] = ajusta(pts[0], pts[1])
    pts[-1] = ajusta(pts[-1], pts[-2])
    out = f'M{pts[0][0]:.1f},{pts[0][1]:.1f}'
    for i in range(1, len(pts), 3):
        out += ' C' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts[i:i + 3])
    return out


def nodo(k):
    x, y, L, sup, sub, tach = NODOS[k]
    s = [f'<circle cx="{x}" cy="{y}" r="{R}" class="n"/>']
    ancho = {'H': 15, 'M': 18, 'A': 13, 'E': 13}[L]
    tiene = bool(sup or sub)
    x0 = x - (ancho / 2 + (4 if tiene else 0))
    s.append(f'<text x="{x0:.1f}" y="{y + 7}" class="l">{L}</text>')
    xs = x0 + ancho + 1
    if sup:
        s.append(f'<text x="{xs:.1f}" y="{y - 3}" class="s">{sup}</text>')
    if sub:
        cls = 'g' if sub in '♀♂' else 's'
        s.append(f'<text x="{xs:.1f}" y="{y + 14}" class="{cls}">{sub}</text>')
    if tach:
        s.append(f'<line x1="{x - 15}" y1="{y - 15}" x2="{x + 15}" y2="{y + 15}" class="x"/>')
    return '\n  '.join(s)


def main():
    defs = []
    for c, v in COL.items():
        if c == 'nodo':
            continue
        defs.append(f'<marker id="f-{c}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5.5" markerHeight="5.5" '
                    f'markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="{v}"/></marker>')
    aristas = []
    for c, t, d in ARISTAS:
        dash = {'': '', 'dash': ' stroke-dasharray="4 2.6"', 'dot': ' stroke-dasharray="1.2 2.2"'}[t]
        d = recortar(d, 2.5 if t == '' else 1.5)
        aristas.append(f'<path class="e" d="{d}" stroke="{COL[c]}"{dash} marker-end="url(#f-{c})"/>')
    grupos = [f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" class="n"/>' for cx, cy, rx, ry in GRUPOS]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" class="gr" viewBox="30 18 625 335" role="img" aria-label="Human–mosquito compartment graph, with and without Wolbachia">
<style>
  .gr .n{{fill:#fff;stroke:{COL['nodo']};stroke-width:1.3}}
  .gr .l{{font:italic 20px KaTeX_Math,'Latin Modern Math','Cambria Math','Times New Roman',serif;fill:#111}}
  .gr .s{{font:italic 12px KaTeX_Math,'Latin Modern Math','Cambria Math','Times New Roman',serif;fill:#111}}
  .gr .g{{font:13px 'Segoe UI Symbol','DejaVu Sans','Apple Symbols',sans-serif;fill:#111}}
  .gr .x{{stroke:#111;stroke-width:1.2}}
  .gr .e{{fill:none;stroke-width:1.4}}
</style>
<defs>
  {chr(10).join('  ' + d for d in defs).strip()}
</defs>
<g>
  {chr(10).join('  ' + g for g in grupos).strip()}
</g>
<g>
  {chr(10).join('  ' + a for a in aristas).strip()}
</g>
<g>
  {chr(10).join('  ' + nodo(k) for k in NODOS).strip()}
</g>
</svg>
'''
    open(DST, 'w', encoding='utf-8').write(svg)
    print('ok', DST)


if __name__ == '__main__':
    main()
