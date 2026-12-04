"""Grafos humano–mosquito en PowerPoint con herramientas nativas (editables a mano después).

- Nodos: óvalos de PowerPoint con RELLENO DE IMAGEN; la imagen es la etiqueta hecha en LaTeX
  (Computer Modern, ♀/♂ de wasysym), cuadrada y con el color de fondo del nodo.
- Grafo 1 (Grafo_Wolbachia_replica_conectores.pptx): réplica del grafo de la presentación de
  Wolbachia (image18.png, 921×425): mismas posiciones, mismas flechas, mismos colores. Cada flecha
  es un CONECTOR de PowerPoint (recto o angular) pegado a sus nodos: al mover un nodo, la flecha lo sigue.
- Grafo 2 (Grafo_Wolbachia_corregido_curvas.pptx): el grafo corregido del coloquio
  (modelo_grafo.png) con sus mismas posiciones y curvas; las flechas son curvas de PowerPoint
  (Bézier, se editan con clic derecho → Modificar puntos) con puntas un poco más grandes.

Uso:  python -I fuente/gen_grafos_nativos.py [carpeta_destino]     (por defecto ~/Downloads)
"""
import os, sys, math, copy

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
PX = 9525
SW, SH = 1280, 720

TEX = {'HS': r'H_{s}', 'HIl': r'H^{l}_{I}', 'HId': r'H^{d}_{I}', 'HIg': r'H^{g}_{I}', 'HR': r'H_{R}', 'HD': r'H_{D}',
       'MIa': r'M^{I}_{\female}', 'MSa': r'M^{S}_{\female}', 'MIb': r'M^{I}_{\female}', 'MSb': r'M^{S}_{\female}',
       'A': r'A', 'E': r'E', 'Mm': r'M_{\male}', 'MWm': r'M^{W}_{\male}', 'MWf': r'M^{W}_{\female}',
       'MWfx': r'M^{W}_{\female}', 'AW': r'A_{W}', 'EW': r'E_{W}'}
HUMANOS = {'HS', 'HIl', 'HId', 'HIg', 'HR', 'HD'}
TACHADOS = {'MIb', 'MSb', 'MWfx'}
F_HUM, F_MOS = 'EAF2FB', 'FFFFFF'


# ------------------------------------------------------------------ etiquetas LaTeX (cuadradas)
def etiquetas(carpeta, pt=31, lado_px=480):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'text.usetex': True, 'text.latex.preamble': r'\usepackage{amsmath}\usepackage{wasysym}'})
    os.makedirs(carpeta, exist_ok=True)
    out = {}
    for k, tex in TEX.items():
        f = os.path.join(carpeta, f'nodo_{k}.png')
        fig = plt.figure(figsize=(1, 1), dpi=lado_px)
        fig.patch.set_facecolor('#' + (F_HUM if k in HUMANOS else F_MOS))
        fig.text(0.5, 0.5, '$' + tex + '$', ha='center', va='center', fontsize=pt, color='#111111')
        if k in TACHADOS:  # tachado diagonal, como en el original
            fig.add_artist(plt.Line2D([0.27, 0.77], [0.88, 0.12], color='#111111', lw=2.4, solid_capstyle='round'))
        fig.savefig(f, dpi=lado_px, facecolor=fig.get_facecolor()); plt.close(fig)
        out[k] = f
    return out


# ------------------------------------------------------------------ grafo 1: réplica (coordenadas de image18.png)
R1 = 25
N1 = {'HS': (170, 101), 'HIl': (170, 202), 'HId': (120, 253), 'HIg': (221, 253), 'HR': (120, 355), 'HD': (221, 355),
      'MIa': (400, 215), 'MSa': (476, 215), 'MIb': (400, 317), 'MSb': (476, 317), 'A': (438, 51), 'Mm': (501, 141),
      'MWm': (615, 114), 'MWf': (615, 215), 'MWfx': (615, 291), 'AW': (755, 165), 'EW': (755, 292), 'E': (856, 292)}
G1 = {'GH': (82, 152, 260, 291), 'Ga': (362, 177, 514, 253), 'Gb': (362, 279, 514, 355)}
# estilos: color, ancho (pt), trazo, punta
EST1 = {'azul': ('1A73E8', 2.0, None, 'lg'), 'celeste': ('66A9F2', 2.0, None, 'lg'), 'naranja': ('F7931E', 2.0, None, 'med'),
        'rojo': ('E8141B', 3.0, 'lgDash', 'lg'), 'rojo_fino': ('EE3A45', 1.75, 'dash', 'lg'),
        'morado': ('B03AE8', 2.0, None, 'lg'), 'verde': ('4CBB47', 2.0, 'sysDash', 'med')}
# (nombre, estilo, puntos, (origen, sitio), (destino, sitio))   sitios del óvalo: 0 arriba, 2 izq, 4 abajo, 6 der;
#                                                                del rectángulo: 0 arriba, 1 izq, 2 abajo, 3 der
A1 = [
    ('HR → HS', 'azul', [(95, 355), (25, 355), (25, 101), (145, 101)], ('HR', 2), ('HS', 2)),
    ('→ HId (celeste)', 'celeste', [(44, 101), (44, 253), (95, 253)], None, ('HId', 2)),
    ('HS → HIl', 'naranja', [(170, 126), (170, 177)], ('HS', 4), ('HIl', 0)),
    ('HIl → HId', 'azul', [(145, 202), (120, 202), (120, 228)], ('HIl', 2), ('HId', 0)),
    ('HIl → HIg', 'azul', [(195, 202), (221, 202), (221, 228)], ('HIl', 6), ('HIg', 0)),
    ('HId → HIg', 'azul', [(145, 253), (196, 253)], ('HId', 6), ('HIg', 2)),
    ('caja humana → HR', 'azul', [(171, 291), (171, 355), (145, 355)], ('GH', 2), ('HR', 6)),
    ('HIg → HD', 'azul', [(221, 278), (221, 330)], ('HIg', 4), ('HD', 0)),
    ('HIl → grupo arriba', 'rojo', [(195, 202), (222, 202), (222, 127), (372, 127), (372, 177)], ('HIl', 6), ('Ga', 0)),
    ('HIl → grupo abajo', 'rojo', [(195, 202), (278, 202), (278, 306), (362, 306)], ('HIl', 6), ('Gb', 1)),
    ('MI (arriba) → flecha HS→HIl', 'rojo_fino', [(375, 215), (298, 215), (298, 141), (172, 141)], ('MIa', 2), None),
    ('MI (abajo) → flecha HS→HIl', 'rojo_fino', [(400, 292), (400, 265), (298, 265), (298, 141), (172, 141)], ('MIb', 0), None),
    ('MI → MS (arriba)', 'naranja', [(425, 215), (451, 215)], ('MIa', 6), ('MSa', 2)),
    ('MI → MS (abajo)', 'naranja', [(425, 317), (451, 317)], ('MIb', 6), ('MSb', 2)),
    ('A → MS (arriba)', 'azul', [(413, 51), (386, 51), (386, 163), (476, 163), (476, 190)], ('A', 2), ('MSa', 0)),
    ('A → MS (abajo)', 'azul', [(438, 76), (438, 265), (476, 265), (476, 292)], ('A', 4), ('MSb', 0)),
    ('A → M♂', 'azul', [(438, 76), (438, 95), (501, 95), (501, 116)], ('A', 4), ('Mm', 0)),
    ('E → A', 'azul', [(881, 292), (894, 292), (894, 51), (463, 51)], ('E', 6), ('A', 6)),
    ('MW♂ → M♂', 'morado', [(590, 114), (558, 114), (558, 139), (526, 139)], ('MWm', 2), ('Mm', 6)),
    ('MW♂ → flecha A→MS', 'verde', [(590, 114), (578, 114), (578, 246), (441, 246)], ('MWm', 2), None),
    ('MW♂ → flecha AW→MW♀', 'verde', [(640, 114), (662, 114), (662, 289)], ('MWm', 6), None),
    ('MW♀ → MS', 'morado', [(590, 215), (501, 215)], ('MWf', 2), ('MSa', 6)),
    ('MW♀ tachado → MS tachado', 'morado', [(590, 291), (565, 291), (565, 368), (476, 368), (476, 342)], ('MWfx', 2), ('MSb', 4)),
    ('EW → E', 'morado', [(780, 292), (831, 292)], ('EW', 6), ('E', 2)),
    ('grupo arriba → E', 'celeste', [(362, 215), (323, 215), (323, 399), (856, 399), (856, 317)], ('Ga', 1), ('E', 4)),
    ('MW♀ → EW', 'celeste', [(615, 190), (615, 188), (710, 188), (710, 343), (755, 343), (755, 317)], ('MWf', 0), ('EW', 4)),
    ('MW♀ → E', 'celeste', [(615, 240), (615, 253), (855, 253), (855, 267)], ('MWf', 4), ('E', 0)),
    ('MW♀ tachado → E', 'celeste', [(615, 316), (615, 368), (856, 368), (856, 317)], ('MWfx', 4), ('E', 4)),
    ('AW → MW♂', 'azul', [(730, 165), (685, 165), (685, 114), (640, 114)], ('AW', 2), ('MWm', 6)),
    ('AW → MW♀', 'azul', [(730, 165), (685, 165), (685, 215), (640, 215)], ('AW', 2), ('MWf', 6)),
    ('AW → MW♀ tachado', 'azul', [(730, 165), (685, 165), (685, 291), (640, 291)], ('AW', 2), ('MWfx', 6)),
    ('EW → AW', 'azul', [(755, 267), (755, 190)], ('EW', 0), ('AW', 4)),
]


# ------------------------------------------------------------------ XML de PowerPoint
NS_A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
NS_P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
NS_R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def emu(v):
    return int(round(v * PX))


def ln_xml(color, w_pt, dash, punta):
    s = f'<a:ln xmlns:a="{NS_A}" w="{int(w_pt * 12700)}" cap="rnd"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
    if dash:
        s += f'<a:prstDash val="{dash}"/>'
    s += '<a:round/>'
    if punta:
        s += f'<a:tailEnd type="triangle" w="{punta}" len="{punta}"/>'
    return s + '</a:ln>'


def simplificar(pts):
    out = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, out[-1]) < 1e-6:
            continue
        if len(out) >= 2:
            a, b = out[-2], out[-1]
            if (a[0] == b[0] == p[0]) or (a[1] == b[1] == p[1]):
                out[-1] = p; continue
        out.append(p)
    return out


def resolver_conector(pts, familia='bent'):
    """Busca la forma de conector (recto / angular 2–5 tramos) y la transformación (giro, volteos, ajustes)
    que reproduce exactamente la poligonal ortogonal pts."""
    pts = simplificar(pts)
    k = len(pts) - 1
    p0, pn = pts[0], pts[-1]
    cx, cy = (p0[0] + pn[0]) / 2, (p0[1] + pn[1]) / 2
    if k == 1:
        return dict(prst='straightConnector1', rot=0, fh=pn[0] < p0[0], fv=pn[1] < p0[1],
                    off=(min(p0[0], pn[0]), min(p0[1], pn[1])), ext=(abs(pn[0] - p0[0]), abs(pn[1] - p0[1])), adj=[])
    if k > 5:
        return None
    tol = 0.6
    for rot in (0, 90, 180, 270):
        if rot in (0, 180):
            W, H = abs(pn[0] - p0[0]), abs(pn[1] - p0[1])
        else:
            W, H = abs(pn[1] - p0[1]), abs(pn[0] - p0[0])
        if W < 0.5 or H < 0.5:
            continue
        c, s = round(math.cos(math.radians(rot))), round(math.sin(math.radians(rot)))
        for fh in (False, True):
            for fv in (False, True):
                loc = []
                for x, y in pts:
                    vx, vy = x - cx, y - cy
                    lx, ly = vx * c + vy * s, -vx * s + vy * c   # deshacer giro horario
                    lx += W / 2; ly += H / 2
                    if fh: lx = W - lx
                    if fv: ly = H - ly
                    loc.append((lx, ly))
                if math.dist(loc[0], (0, 0)) > tol or math.dist(loc[-1], (W, H)) > tol:
                    continue
                ok = abs(loc[1][1]) < tol  # primer tramo horizontal
                adj = []
                if k == 2:
                    ok = ok and abs(loc[1][0] - W) < tol
                elif k == 3:
                    ok = ok and abs(loc[1][0] - loc[2][0]) < tol and abs(loc[2][1] - H) < tol
                    adj = [loc[1][0] / W]
                elif k == 4:
                    ok = ok and abs(loc[1][0] - loc[2][0]) < tol and abs(loc[2][1] - loc[3][1]) < tol and abs(loc[3][0] - W) < tol
                    adj = [loc[1][0] / W, loc[2][1] / H]
                elif k == 5:
                    ok = ok and abs(loc[1][0] - loc[2][0]) < tol and abs(loc[2][1] - loc[3][1]) < tol \
                        and abs(loc[3][0] - loc[4][0]) < tol and abs(loc[4][1] - H) < tol
                    adj = [loc[1][0] / W, loc[2][1] / H, loc[3][0] / W]
                if ok:
                    return dict(prst=f'{familia}Connector{k}', rot=rot, fh=fh, fv=fv, off=(cx - W / 2, cy - H / 2), ext=(W, H), adj=adj)
    return None


def xfrm_xml(off, ext, rot=0, fh=False, fv=False):
    at = (f' rot="{rot * 60000}"' if rot else '') + (' flipH="1"' if fh else '') + (' flipV="1"' if fv else '')
    return (f'<a:xfrm{at}><a:off x="{emu(off[0])}" y="{emu(off[1])}"/>'
            f'<a:ext cx="{max(emu(ext[0]), 0)}" cy="{max(emu(ext[1]), 0)}"/></a:xfrm>')


def conector_xml(sid, nombre, sol, ln, st=None, en=None):
    av = ''.join(f'<a:gd name="adj{i + 1}" fmla="val {int(round(a * 100000))}"/>' for i, a in enumerate(sol['adj']))
    cx = ''
    if st:
        cx += f'<a:stCxn id="{st[0]}" idx="{st[1]}"/>'
    if en:
        cx += f'<a:endCxn id="{en[0]}" idx="{en[1]}"/>'
    return (f'<p:cxnSp xmlns:p="{NS_P}" xmlns:a="{NS_A}"><p:nvCxnSpPr><p:cNvPr id="{sid}" name="{nombre}"/>'
            f'<p:cNvCxnSpPr>{cx}</p:cNvCxnSpPr><p:nvPr/></p:nvCxnSpPr><p:spPr>'
            + xfrm_xml(sol['off'], sol['ext'], sol['rot'], sol['fh'], sol['fv'])
            + f'<a:prstGeom prst="{sol["prst"]}"><a:avLst>{av}</a:avLst></a:prstGeom>{ln}</p:spPr></p:cxnSp>')


def curva_xml(sid, nombre, cmds, ln):
    """Forma libre (custGeom). cmds: [('M',(x,y)), ('L',(x,y)), ('C',(p1,p2,p3))]."""
    pts = []
    for c, a in cmds:
        pts += list(a) if c == 'C' else [a]
    x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
    x1, y1 = max(p[0] for p in pts), max(p[1] for p in pts)
    W, H = max(x1 - x0, 0.01), max(y1 - y0, 0.01)

    def pt(p):
        return f'<a:pt x="{emu(p[0] - x0)}" y="{emu(p[1] - y0)}"/>'
    path = ''
    for c, a in cmds:
        if c == 'M':
            path += f'<a:moveTo>{pt(a)}</a:moveTo>'
        elif c == 'L':
            path += f'<a:lnTo>{pt(a)}</a:lnTo>'
        else:
            path += f'<a:cubicBezTo>{pt(a[0])}{pt(a[1])}{pt(a[2])}</a:cubicBezTo>'
    return (f'<p:sp xmlns:p="{NS_P}" xmlns:a="{NS_A}"><p:nvSpPr><p:cNvPr id="{sid}" name="{nombre}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr>{xfrm_xml((x0, y0), (W, H))}<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>'
            f'<a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{emu(W)}" h="{emu(H)}" fill="none">{path}</a:path>'
            f'</a:pathLst></a:custGeom><a:noFill/>{ln}</p:spPr></p:sp>')


class Lamina:
    def __init__(self):
        from pptx import Presentation
        self.prs = Presentation(); self.prs.slide_width, self.prs.slide_height = emu(SW), emu(SH)
        self.sl = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self.tree = self.sl.shapes._spTree
        self.ids = {}
        self.ancla = None   # las flechas van debajo de los nodos

    def _sid(self):
        return max(int(e.get('id')) for e in self.tree.iter('{%s}cNvPr' % NS_P)) + 1

    def _limpiar(self, sh):
        from pptx.oxml.ns import qn
        st = sh._element.find(qn('p:style'))
        if st is not None:
            sh._element.remove(st)

    def grupo(self, clave, forma, x0, y0, x1, y1, relleno, borde, w_pt):
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.dml.color import RGBColor
        from pptx.util import Pt
        tipo = {'rect': MSO_SHAPE.ROUNDED_RECTANGLE, 'elipse': MSO_SHAPE.OVAL}[forma]
        sh = self.sl.shapes.add_shape(tipo, emu(x0), emu(y0), emu(x1 - x0), emu(y1 - y0))
        self._limpiar(sh); sh.name = 'grupo ' + clave
        if forma == 'rect':
            sh.adjustments[0] = 0.05
        if relleno:
            sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string(relleno)
        else:
            sh.fill.background()
        sh.line.color.rgb = RGBColor.from_string(borde); sh.line.width = Pt(w_pt)
        self.ids[clave] = sh.shape_id
        self.ancla = sh._element
        return sh

    def nodo(self, clave, x, y, r, png, borde, w_pt):
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.dml.color import RGBColor
        from pptx.util import Pt
        from lxml import etree
        sh = self.sl.shapes.add_shape(MSO_SHAPE.OVAL, emu(x - r), emu(y - r), emu(2 * r), emu(2 * r))
        self._limpiar(sh); sh.name = 'nodo ' + clave
        sh.line.color.rgb = RGBColor.from_string(borde); sh.line.width = Pt(w_pt)
        _, rid = self.sl.part.get_or_add_image_part(png)
        spPr = sh._element.spPr
        for tag in ('noFill', 'solidFill', 'gradFill', 'blipFill', 'pattFill'):
            for e in spPr.findall('{%s}%s' % (NS_A, tag)):
                spPr.remove(e)
        bf = etree.fromstring(f'<a:blipFill xmlns:a="{NS_A}" xmlns:r="{NS_R}" rotWithShape="1"><a:blip r:embed="{rid}"/>'
                              f'<a:stretch><a:fillRect/></a:stretch></a:blipFill>')
        spPr.find('{%s}prstGeom' % NS_A).addnext(bf)
        self.ids[clave] = sh.shape_id
        return sh

    def insertar(self, xml):
        from lxml import etree
        el = etree.fromstring(xml)
        if self.ancla is not None:
            self.ancla.addnext(el); self.ancla = el
        else:
            self.tree.append(el)

    def guardar(self, f, notas):
        self.sl.notes_slide.notes_text_frame.text = notas
        self.prs.save(f)


def grafo1(pngs, destino):
    S = 1.35; ox, oy = 640 - 460 * S, 360 - 224.5 * S
    T = lambda p: (p[0] * S + ox, p[1] * S + oy)
    L = Lamina()
    for g, (x0, y0, x1, y1) in G1.items():
        a, b = T((x0, y0)); c, d = T((x1, y1))
        L.grupo(g, 'rect', a, b, c, d, 'FCEEF7' if g == 'GH' else None, '1F1F1F', 1.75)
    ancla = L.ancla
    L.ancla = None
    for k, (x, y) in N1.items():
        X, Y = T((x, y)); L.nodo(k, X, Y, R1 * S, pngs[k], '1F1F1F', 1.75)
    # las flechas van entre los grupos y los nodos
    L.ancla = ancla
    n_con = n_libre = 0
    for nombre, est, pts, st, en in A1:
        col, w, dash, punta = EST1[est]
        ln = ln_xml(col, w, dash, punta)
        P = [T(p) for p in pts]
        sol = resolver_conector(P)
        sid = L._sid()
        if sol:
            L.insertar(conector_xml(sid, nombre, sol, ln, (L.ids[st[0]], st[1]) if st else None,
                                    (L.ids[en[0]], en[1]) if en else None)); n_con += 1
        else:
            L.insertar(curva_xml(sid, nombre, [('M', P[0])] + [('L', p) for p in P[1:]], ln)); n_libre += 1
    L.guardar(destino, 'Réplica del grafo de la presentación de Wolbachia con herramientas de PowerPoint. '
              'Nodos: óvalos con relleno de imagen (etiqueta LaTeX). Flechas: conectores pegados a los nodos '
              '(arrastra un nodo y la flecha lo sigue; los puntos amarillos ajustan los codos).')
    return n_con, n_libre


def grafo2(pngs, destino):
    import re
    import gen_grafo as gg
    S = 1.95; ox, oy = 640 - 342.5 * S, 360 - 185.5 * S
    T = lambda p: (p[0] * S + ox, p[1] * S + oy)
    col = {'teal': '22668D', 'azul': '2F6DB5', 'naranja': 'EE7A30', 'rojo': 'D03027', 'celeste': '35A9DE',
           'morado': 'A5359F', 'vino': '85296E', 'verde': '56A83A'}
    L = Lamina()
    for n, (cx, cy, rx, ry) in enumerate(gg.GRUPOS):
        a, b = T((cx - rx, cy - ry)); c, d = T((cx + rx, cy + ry))
        L.grupo(['GH', 'Ga', 'Gb'][n], 'elipse', a, b, c, d, None, '1F1F1F', 1.5)
    ancla = L.ancla
    L.ancla = None
    for k, v in gg.NODOS.items():
        X, Y = T(v[:2]); L.nodo(k, X, Y, gg.R * S, pngs[k], '1F1F1F', 1.75)
    L.ancla = ancla
    for n, (c, t, d) in enumerate(gg.ARISTAS):
        d = gg.recortar(d, 2.5 if t == '' else 1.5)
        nums = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', d)]
        P = [T((nums[i], nums[i + 1])) for i in range(0, len(nums), 2)]
        cmds = [('M', P[0])] + [('C', tuple(P[i:i + 3])) for i in range(1, len(P), 3)]
        dash = {'': None, 'dash': 'dash', 'dot': 'sysDot'}[t]
        L.insertar(curva_xml(L._sid(), f'arista {n + 1} ({c})', cmds, ln_xml(col[c], 2.0, dash, 'lg')))
    L.guardar(destino, 'Grafo corregido del coloquio con herramientas de PowerPoint. Nodos: óvalos con relleno de imagen '
              '(etiqueta LaTeX). Flechas: curvas de PowerPoint; clic derecho → Modificar puntos para cambiar su forma.')


# ------------------------------------------------------------------ grafo 2 con conectores curvos pegados
C45 = math.cos(math.radians(45))
NORMAL = {0: [(0, -1)], 2: [(-1, 0)], 4: [(0, 1)], 6: [(1, 0)],
          1: [(0, -1), (-1, 0)], 3: [(0, 1), (-1, 0)], 5: [(0, 1), (1, 0)], 7: [(0, -1), (1, 0)]}


def sitios(cx, cy, rx, ry):
    """Puntos de conexión del óvalo de PowerPoint (0 arriba y en sentido antihorario)."""
    a, b = rx * C45, ry * C45
    return {0: (cx, cy - ry), 1: (cx - a, cy - b), 2: (cx - rx, cy), 3: (cx - a, cy + b),
            4: (cx, cy + ry), 5: (cx + a, cy + b), 6: (cx + rx, cy), 7: (cx + a, cy - b)}


def eje(v, opciones=None):
    opciones = opciones or [(1, 0), (-1, 0), (0, 1), (0, -1)]
    return max(opciones, key=lambda o: o[0] * v[0] + o[1] * v[1])


def esqueleto(P0, d0, P1, d1, muestras):
    """Poligonal ortogonal que sale de P0 en dirección d0 y llega a P1 viajando en d1."""
    if d0[1] != 0:   # trabajar siempre con salida horizontal (transponer)
        T = lambda p: (p[1], p[0])
        r = esqueleto(T(P0), T(d0), T(P1), T(d1), [T(m) for m in muestras])
        return [T(p) for p in r]
    (x0, y0), (x1, y1) = P0, P1
    sx = d0[0]; g = 12
    xs = [m[0] for m in muestras]; xmed = muestras[len(muestras) // 2][0]
    if d1[1] == 0:
        tx = d1[0]
        if tx == sx:
            if (x1 - x0) * sx > 2 * g:
                if abs(y1 - y0) < 1:
                    return [P0, P1]
                lo, hi = sorted((x0, x1))
                xm = min(max(xmed, lo + g), hi - g)
                return [P0, (xm, y0), (xm, y1), P1]
            ym = (y0 + y1) / 2 if abs(y1 - y0) > 2 * g else y0 + 3 * g
            xa, xb = x0 + sx * g, x1 - tx * g
            return [P0, (xa, y0), (xa, ym), (xb, ym), (xb, y1), P1]
        xm = max(max(x0, x1) + g, max(xs)) if sx > 0 else min(min(x0, x1) - g, min(xs))
        return [P0, (xm, y0), (xm, y1), P1]
    ty = d1[1]
    if (x1 - x0) * sx > 0 and (y1 - y0) * ty > 0:
        return [P0, (x1, y0), P1]
    if (x1 - x0) * sx > 0:
        xa = (x0 + x1) / 2
    else:
        xa = (max(xs) if sx > 0 else min(xs))
        xa = max(xa, x0 + g) if sx > 0 else min(xa, x0 - g)
    ya = y1 - ty * g
    return [P0, (xa, y0), (xa, ya), (x1, ya), P1]


def bezier_muestras(P, n=24):
    out = []
    for i in range(1, len(P), 3):
        a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n + 1):
            t = k / n; u = 1 - t
            out.append((u ** 3 * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t ** 3 * d[0],
                        u ** 3 * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t ** 3 * d[1]))
    return out


def curva_conector(sol, n=40):
    """Puntos (en la lámina) del conector curvo tal como lo dibuja PowerPoint."""
    W, H = sol['ext']; a = sol['adj']; pr = sol['prst']
    if pr.endswith('1'):
        segs = [((0, 0), (W / 3, H / 3), (2 * W / 3, 2 * H / 3), (W, H))]
    elif pr.endswith('2'):
        segs = [((0, 0), (W / 2, 0), (W, H / 2), (W, H))]
    elif pr.endswith('3'):
        x2 = W * a[0]; x1 = x2 / 2; x3 = (W + x2) / 2
        segs = [((0, 0), (x1, 0), (x2, H / 4), (x2, H / 2)), ((x2, H / 2), (x2, 3 * H / 4), (x3, H), (W, H))]
    elif pr.endswith('4'):
        x2 = W * a[0]; x1 = x2 / 2; x3 = (W + x2) / 2; x4 = (x2 + x3) / 2; x5 = (x3 + W) / 2
        y4 = H * a[1]; y1 = y4 / 2; y2 = y1 / 2; y3 = (y1 + y4) / 2; y5 = (H + y4) / 2
        segs = [((0, 0), (x1, 0), (x2, y2), (x2, y1)), ((x2, y1), (x2, y3), (x4, y4), (x3, y4)), ((x3, y4), (x5, y4), (W, y5), (W, H))]
    else:
        x3 = W * a[0]; x6 = W * a[2]; x1 = (x3 + x6) / 2; x2 = x3 / 2; x4 = (x3 + x1) / 2; x5 = (x6 + x1) / 2; x7 = (x6 + W) / 2
        y4 = H * a[1]; y1 = y4 / 2; y2 = y1 / 2; y3 = (y1 + y4) / 2; y5 = (H + y4) / 2; y6 = (y5 + y4) / 2; y7 = (y5 + H) / 2
        segs = [((0, 0), (x2, 0), (x3, y2), (x3, y1)), ((x3, y1), (x3, y3), (x4, y4), (x1, y4)),
                ((x1, y4), (x5, y4), (x6, y6), (x6, y5)), ((x6, y5), (x6, y7), (x7, H), (W, H))]
    c, s_ = round(math.cos(math.radians(sol['rot']))), round(math.sin(math.radians(sol['rot'])))
    cx, cy = sol['off'][0] + W / 2, sol['off'][1] + H / 2
    out = []
    for sg in segs:
        for (x, y) in bezier_muestras(list(sg), n)[:]:
            if sol['fh']: x = W - x
            if sol['fv']: y = H - y
            vx, vy = x - W / 2, y - H / 2
            out.append((cx + vx * c - vy * s_, cy + vx * s_ + vy * c))
    return out


# flechas que apuntan a otra flecha (índices de gen_grafo.ARISTAS) y sitios forzados
DESTINO_ARISTA = {7: 1, 10: 1, 8: 11, 9: 12, 30: 14, 31: 24}
SITIO_FORZADO = {15: (0, None)}   # A → M♂: sale por arriba y hace el arco, como en el original


def grafo2_conectores(pngs, destino):
    import re
    import gen_grafo as gg
    S = 1.95; ox, oy = 640 - 342.5 * S, 360 - 185.5 * S
    T = lambda p: (p[0] * S + ox, p[1] * S + oy)
    col = {'teal': '22668D', 'azul': '2F6DB5', 'naranja': 'EE7A30', 'rojo': 'D03027', 'celeste': '35A9DE',
           'morado': 'A5359F', 'vino': '85296E', 'verde': '56A83A'}
    L = Lamina()
    formas = {}   # clave -> (cx, cy, rx, ry) en coordenadas de la lámina
    for n, (cx, cy, rx, ry) in enumerate(gg.GRUPOS):
        k = ['GH', 'Ga', 'Gb'][n]
        a, b = T((cx - rx, cy - ry)); c, d = T((cx + rx, cy + ry))
        L.grupo(k, 'elipse', a, b, c, d, None, '1F1F1F', 1.5)
        formas[k] = ((a + c) / 2, (b + d) / 2, (c - a) / 2, (d - b) / 2)
    ancla = L.ancla; L.ancla = None
    for k, v in gg.NODOS.items():
        X, Y = T(v[:2]); L.nodo(k, X, Y, gg.R * S, pngs[k], '1F1F1F', 1.75)
        formas[k] = (X, Y, gg.R * S, gg.R * S)
    L.ancla = ancla

    def pegar(p, tangente_salida, forzado=None):
        """Forma y sitio de conexión más cercanos al extremo p (o None si p no toca ninguna forma)."""
        mejor = None
        for k, (cx, cy, rx, ry) in formas.items():
            err = abs(math.hypot((p[0] - cx) / rx, (p[1] - cy) / ry) - 1) * min(rx, ry)
            if err < 14 and (mejor is None or err < mejor[0]):
                mejor = (err, k)
        if mejor is None:
            return None
        k = mejor[1]; st = sitios(*formas[k])
        idx = forzado if forzado is not None else min(st, key=lambda i: math.dist(st[i], p))
        return k, idx, st[idx], eje(tangente_salida, NORMAL[idx])

    n_ok = n_libre = 0
    curvas = {}
    orden = [i for i in range(len(gg.ARISTAS)) if i not in DESTINO_ARISTA] + sorted(DESTINO_ARISTA)
    for n in orden:
        c, t, d = gg.ARISTAS[n]
        d = gg.recortar(d, 2.5 if t == '' else 1.5)
        nums = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', d)]
        P = [T((nums[i], nums[i + 1])) for i in range(0, len(nums), 2)]
        ini_t = (P[1][0] - P[0][0], P[1][1] - P[0][1])
        fin_t = (P[-1][0] - P[-2][0], P[-1][1] - P[-2][1])           # dirección de llegada
        fz = SITIO_FORZADO.get(n, (None, None))
        a = pegar(P[0], ini_t, fz[0])
        b = None if n in DESTINO_ARISTA else pegar(P[-1], (-fin_t[0], -fin_t[1]), fz[1])
        if n in DESTINO_ARISTA:   # la punta va exactamente sobre la curva destino
            P[-1] = min(curvas[DESTINO_ARISTA[n]], key=lambda q: math.dist(q, P[-1]))
        P0, d0 = (a[2], a[3]) if a else (P[0], eje(ini_t))
        if b:
            P1, d1 = b[2], (-b[3][0], -b[3][1])
        else:
            P1, d1 = P[-1], eje(fin_t)
        sk = esqueleto(P0, d0, P1, d1, bezier_muestras(P))
        sol = resolver_conector(sk, 'curved')
        if sol is None:   # caso degenerado: conector recto, igual pegado
            sol = resolver_conector([P0, P1], 'curved'); n_libre += 1
        else:
            n_ok += 1
        curvas[n] = curva_conector(sol)
        dash = {'': None, 'dash': 'dash', 'dot': 'sysDot'}[t]
        L.insertar(conector_xml(L._sid(), f'arista {n + 1} ({c})', sol, ln_xml(col[c], 2.0, dash, 'lg'),
                                (L.ids[a[0]], a[1]) if a else None, (L.ids[b[0]], b[1]) if b else None))
    L.guardar(destino, 'Grafo corregido del coloquio con herramientas de PowerPoint. Nodos: óvalos con relleno de imagen '
              '(etiqueta LaTeX). Flechas: conectores curvos pegados a los nodos (arrastra un nodo y la flecha lo sigue; '
              'los puntos amarillos ajustan la curva).')
    return n_ok, n_libre


def main():
    dst = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else os.path.join(os.path.expanduser('~'), 'Downloads')
    pngs = etiquetas(os.path.join(AQUI, '_etiquetas_nodos'))
    print('etiquetas', len(pngs))
    if '--solo2' not in sys.argv:
        n_con, n_libre = grafo1(pngs, os.path.join(dst, 'Grafo_Wolbachia_replica_conectores.pptx'))
        print('grafo 1: conectores', n_con, 'formas libres', n_libre)
    if '--solo2' not in sys.argv:
        grafo2(pngs, os.path.join(dst, 'Grafo_Wolbachia_corregido_curvas.pptx'))
    print('grafo 2 (conectores):', grafo2_conectores(pngs, os.path.join(dst, 'Grafo_Wolbachia_corregido_conectores.pptx')))


if __name__ == '__main__':
    main()
