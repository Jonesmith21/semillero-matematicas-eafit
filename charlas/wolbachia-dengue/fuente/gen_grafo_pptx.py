"""Genera dos PPTX del grafo humano–mosquito (con y sin Wolbachia) con formas nativas de PowerPoint.

1. Grafo_Wolbachia_optimizado.pptx: posiciones elegidas por recocido simulado con una métrica
   (cruces, paso cerca de nodos, largo, alineación, cruce de grupos) y flechas ortogonales
   enrutadas con A* (castiga quiebres, superposiciones y cruces).
2. Grafo_Wolbachia_posicion_original.pptx: los nodos donde estaban en la presentación de Wolbachia
   (image18.png, 921×425), con el mismo enrutador.
Las dos usan las 32 conexiones del grafo corregido y el estilo del grafo original (círculos con
borde negro, humanos en celeste, íconos ♀/♂ en cuadros de color, caja humana rosada, flechas de color).

Uso:  python -I fuente/gen_grafo_pptx.py [carpeta_destino]     (por defecto ~/Downloads)
"""
import os, sys, math, random, heapq, json
from collections import defaultdict

PX = 9525                      # EMU por píxel (96 ppp)
SW, SH = 1280, 720             # diapositiva 13.333 × 7.5 in
G = 8                          # celda de la cuadrícula de enrutamiento
R = 32                         # radio de los nodos
X0, Y0, X1, Y1 = 24, 24, 1256, 696
NI, NJ = (X1 - X0) // G + 1, (Y1 - Y0) // G + 1
PAD = 48                       # margen de las cajas de grupo alrededor de los centros

COL = dict(azul='1A73E8', celeste='66A9F2', naranja='F7931E', rojo='E8141B', morado='B03AE8', verde='4CBB47')

# nodo: (letra, superíndice, subíndice, ícono 'f'/'m', tachado, humano)
NODOS = {
    'HS': ('H', '', 'S', None, False, True),
    'HIl': ('H', 'l', 'I', None, False, True),
    'HId': ('H', 'd', 'I', None, False, True),
    'HIg': ('H', 'g', 'I', None, False, True),
    'HR': ('H', '', 'R', None, False, True),
    'HD': ('H', '', 'D', None, False, True),
    'MIa': ('M', 'I', '', 'f', False, False),
    'MSa': ('M', 'S', '', 'f', False, False),
    'MIb': ('M', 'I', '', 'f', True, False),
    'MSb': ('M', 'S', '', 'f', True, False),
    'A': ('A', '', '', None, False, False),
    'E': ('E', '', '', None, False, False),
    'Mm': ('M', '', '', 'm', False, False),
    'MWm': ('M', 'W', '', 'm', False, False),
    'MWf': ('M', 'W', '', 'f', False, False),
    'MWfx': ('M', 'W', '', 'f', True, False),
    'AW': ('A', '', 'W', None, False, False),
    'EW': ('E', '', 'W', None, False, False),
}
GRUPOS = {'GH': ['HIl', 'HId', 'HIg'], 'Ga': ['MIa', 'MSa'], 'Gb': ['MIb', 'MSb']}

# (id, origen, destino, color, trazo)   destino 'eN' = la flecha apunta a la arista N
ARISTAS = [
    (1, 'HR', 'HS', 'azul', ''), (2, 'HS', 'HIl', 'naranja', ''), (3, 'HIl', 'HId', 'azul', ''),
    (4, 'HIl', 'HIg', 'azul', ''), (5, 'HId', 'HIg', 'azul', ''), (6, 'GH', 'HR', 'azul', ''),
    (7, 'HIg', 'HD', 'azul', ''),
    (8, 'MIa', 'e2', 'rojo', 'dash'), (9, 'HIl', 'e12', 'rojo', 'dash'),
    (10, 'HIl', 'e13', 'rojo', 'dash'), (11, 'MIb', 'e2', 'rojo', 'dash'),
    (12, 'MSa', 'MIa', 'naranja', ''), (13, 'MSb', 'MIb', 'naranja', ''),
    (14, 'A', 'MSa', 'azul', ''), (15, 'A', 'MSb', 'azul', ''), (16, 'A', 'Mm', 'azul', ''),
    (17, 'E', 'A', 'azul', ''),
    (18, 'Ga', 'E', 'celeste', ''), (19, 'MWf', 'E', 'celeste', ''), (20, 'MWfx', 'E', 'celeste', ''),
    (21, 'MWf', 'EW', 'celeste', ''), (22, 'MWfx', 'EW', 'celeste', ''),
    (23, 'EW', 'AW', 'azul', ''), (24, 'AW', 'MWm', 'azul', ''), (25, 'AW', 'MWf', 'azul', ''),
    (26, 'AW', 'MWfx', 'azul', ''),
    (27, 'EW', 'E', 'morado', ''), (28, 'MWm', 'Mm', 'morado', ''), (29, 'MWf', 'MSa', 'morado', ''),
    (30, 'MWfx', 'MSb', 'morado', ''),
    (31, 'MWm', 'e15', 'verde', 'dot'), (32, 'MWm', 'e25', 'verde', 'dot'),
]
AR = {a[0]: a for a in ARISTAS}


def snap(v, g=G):
    return int(round(v / g)) * g


def es_arista(t):
    return t.startswith('e') and t[1:].isdigit()


def rects(pos):
    out = {}
    for g, mem in GRUPOS.items():
        xs = [pos[m][0] for m in mem]; ys = [pos[m][1] for m in mem]
        out[g] = (min(xs) - PAD, min(ys) - PAD, max(xs) + PAD, max(ys) + PAD)
    return out


def extremos(eid):
    """Nodos que tocan la arista (para no castigar su cercanía), incluidos miembros de grupo."""
    _, s, t, _, _ = AR[eid]
    ns = {s}
    if es_arista(t):
        _, a, b, _, _ = AR[int(t[1:])]
        ns |= {a, b}
    else:
        ns.add(t)
    for g, mem in GRUPOS.items():
        if g in ns:
            ns |= set(mem)
    return ns


def grupos_permitidos(eid):
    ns = extremos(eid)
    return {g for g, mem in GRUPOS.items() if g in ns or ns & set(mem)}


# ------------------------------------------------------------------ posiciones del grafo original
ORIG = {'HS': (170, 101), 'HIl': (171, 202), 'HId': (120, 252), 'HIg': (221, 252), 'HR': (120, 355),
        'HD': (221, 356), 'MIa': (400, 216), 'MSa': (476, 216), 'MIb': (400, 317), 'MSb': (476, 317),
        'A': (438, 51), 'Mm': (501, 141), 'MWm': (615, 114), 'MWf': (615, 216), 'MWfx': (615, 292),
        'AW': (755, 165), 'EW': (755, 292), 'E': (856, 292)}


def pos_original(S=1.4, ox=-14.5, oy=66):
    def agrupa(vals):  # coordenadas que difieren ≤ 4 px en el original quedan alineadas
        items = sorted(vals.items(), key=lambda t: t[1]); out = {}; grp = []
        def vacia():
            m = sum(v for _, v in grp) / len(grp)
            for k, _ in grp:
                out[k] = m
        for k, v in items:
            if grp and v - grp[-1][1] > 4:
                vacia(); grp = []
            grp.append((k, v))
        vacia()
        return out
    xs = agrupa({k: v[0] for k, v in ORIG.items()}); ys = agrupa({k: v[1] for k, v in ORIG.items()})
    return {k: (snap(xs[k] * S + ox), snap(ys[k] * S + oy)) for k in ORIG}


# ------------------------------------------------------------------ métrica proxy (rectas) y recocido
def _cruza(p1, p2, p3, p4):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2, d3, d4 = o(p3, p4, p1), o(p3, p4, p2), o(p1, p2, p3), o(p1, p2, p4)
    return d1 * d2 < 0 and d3 * d4 < 0


def _dist_seg(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]; L2 = vx * vx + vy * vy
    t = 0 if L2 == 0 else max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
    return math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy)


def _seg_rect(a, b, r):
    x0, y0, x1, y1 = r
    for i in range(9):
        t = i / 8; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
        if x0 < x < x1 and y0 < y < y1:
            return True
    return False


EXT = {e: extremos(e) for e in AR}
PERM = {e: grupos_permitidos(e) for e in AR}


def segmentos(pos):
    rc = rects(pos)
    P = dict(pos)
    for g, (a, b, c, d) in rc.items():
        P[g] = ((a + c) / 2, (b + d) / 2)
    segs = {}
    for eid, s, t, _, _ in ARISTAS:
        if not es_arista(t):
            segs[eid] = (P[s], P[t])
    for eid, s, t, _, _ in ARISTAS:
        if es_arista(t):
            p, q = segs[int(t[1:])]
            segs[eid] = (P[s], ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
    return segs, rc


def proxy(pos):
    segs, rc = segmentos(pos)
    ids = list(segs); c = 0.0
    for i, a in enumerate(ids):
        pa, qa = segs[a]
        for b in ids[i + 1:]:
            if EXT[a] & EXT[b] or AR[a][2] == f'e{b}' or AR[b][2] == f'e{a}':
                continue
            if _cruza(pa, qa, *segs[b]):
                c += 10
        dx, dy = abs(qa[0] - pa[0]), abs(qa[1] - pa[1])
        c += math.hypot(dx, dy) / 100
        if dx > 8 and dy > 8:
            c += 2
        for k, p in pos.items():
            if k not in EXT[a] and _dist_seg(p, pa, qa) < R + 16:
                c += 15
        for g, r in rc.items():
            if g not in PERM[a] and _seg_rect(pa, qa, r):
                c += 4
    return c


HUM_OFF = {'HS': (0, -176), 'HIl': (0, -32), 'HId': (-80, 48), 'HIg': (80, 48), 'HR': (-80, 168), 'HD': (80, 168)}
PAR = 144  # distancia I–S dentro de los grupos de mosquitos
RANGOS = {
    'HUM': ((144, 320), (256, 480)),
    'Ga': ((400, 800), (96, 624)), 'Gb': ((400, 800), (96, 624)),
    'A': ((400, 960), (72, 648)), 'E': ((400, 960), (72, 648)), 'Mm': ((400, 960), (72, 648)),
    'MWm': ((720, 1208), (72, 648)), 'MWf': ((720, 1208), (72, 648)), 'MWfx': ((720, 1208), (72, 648)),
    'AW': ((720, 1208), (72, 648)), 'EW': ((720, 1208), (72, 648)),
}
UNIDADES = list(RANGOS)
UNIDAD_DE = {k: 'HUM' for k in HUM_OFF}
UNIDAD_DE.update({'MIa': 'Ga', 'MSa': 'Ga', 'MIb': 'Gb', 'MSb': 'Gb'})
for _k in ('A', 'E', 'Mm', 'MWm', 'MWf', 'MWfx', 'AW', 'EW'):
    UNIDAD_DE[_k] = _k


def expandir(st):
    pos = {}
    cx, cy = st['HUM'][:2]
    for k, (dx, dy) in HUM_OFF.items():
        pos[k] = (cx + dx, cy + dy)
    for g, (i, s) in (('Ga', ('MIa', 'MSa')), ('Gb', ('MIb', 'MSb'))):
        cx, cy, flip = st[g]
        sg = 1 if flip else -1
        pos[i] = (cx + sg * PAR // 2, cy); pos[s] = (cx - sg * PAR // 2, cy)
    for k in ('A', 'E', 'Mm', 'MWm', 'MWf', 'MWfx', 'AW', 'EW'):
        pos[k] = st[k][:2]
    return pos


def valido(pos):
    ks = list(pos)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            if UNIDAD_DE[a] != UNIDAD_DE[b] and math.dist(pos[a], pos[b]) < 112:
                return False
    rc = rects(pos)
    for g, (x0, y0, x1, y1) in rc.items():
        for k, (x, y) in pos.items():
            if k in GRUPOS[g] or UNIDAD_DE[k] == UNIDAD_DE[GRUPOS[g][0]]:
                continue
            dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
            if math.hypot(dx, dy) < 56:
                return False
    gs = list(rc)
    for i, a in enumerate(gs):
        for b in gs[i + 1:]:
            A, B = rc[a], rc[b]
            if not (A[2] + 32 <= B[0] or B[2] + 32 <= A[0] or A[3] + 32 <= B[1] or B[3] + 32 <= A[1]):
                return False
    return True


def recocido(seed, iters=7000):
    rnd = random.Random(seed)
    def aleatorio(u):
        (a, b), (c, d) = RANGOS[u]
        x, y = snap(rnd.uniform(a, b), 16), snap(rnd.uniform(c, d), 16)
        return (x, y, rnd.randint(0, 1)) if u in ('Ga', 'Gb') else (x, y)
    while True:
        st = {u: aleatorio(u) for u in UNIDADES}
        if valido(expandir(st)):
            break
    cur = proxy(expandir(st)); best, best_st = cur, dict(st)
    T0, T1 = 25.0, 0.05
    for it in range(iters):
        T = T0 * (T1 / T0) ** (it / iters)
        nuevo = dict(st); r = rnd.random()
        if r < 0.45:
            u = rnd.choice(UNIDADES); (a, b), (c, d) = RANGOS[u]
            x, y = nuevo[u][:2]; paso = rnd.choice((16, 32, 48, 96))
            x = min(max(x + rnd.choice((-paso, 0, paso)), a), b); y = min(max(y + rnd.choice((-paso, 0, paso)), c), d)
            nuevo[u] = (snap(x, 16), snap(y, 16)) + tuple(nuevo[u][2:])
        elif r < 0.7:
            u = rnd.choice(UNIDADES); nuevo[u] = aleatorio(u)
        elif r < 0.9:
            u, v = rnd.sample(['A', 'E', 'Mm', 'MWm', 'MWf', 'MWfx', 'AW', 'EW'], 2)
            nuevo[u], nuevo[v] = nuevo[v], nuevo[u]
            for w in (u, v):
                (a, b), (c, d) = RANGOS[w]
                if not (a <= nuevo[w][0] <= b and c <= nuevo[w][1] <= d):
                    break
            else:
                pass
            if any(not (RANGOS[w][0][0] <= nuevo[w][0] <= RANGOS[w][0][1] and RANGOS[w][1][0] <= nuevo[w][1] <= RANGOS[w][1][1]) for w in (u, v)):
                continue
        else:
            g = rnd.choice(('Ga', 'Gb')); x, y, f = nuevo[g]; nuevo[g] = (x, y, 1 - f)
        pos = expandir(nuevo)
        if not valido(pos):
            continue
        c = proxy(pos)
        if c <= cur or rnd.random() < math.exp((cur - c) / T):
            st, cur = nuevo, c
            if c < best:
                best, best_st = c, dict(nuevo)
    return best, best_st


# ------------------------------------------------------------------ enrutador ortogonal (A*)
DIRS = [(1, 0), (0, 1), (-1, 0), (0, -1)]  # E, S, O, N


def idx(i, j):
    return j * NI + i


class Enrutador:
    def __init__(self, pos):
        self.pos = pos; self.rc = rects(pos)
        self.bloq = bytearray(NI * NJ); self.cerca = bytearray(NI * NJ)
        self.grp = [0] * (NI * NJ); self.gbit = {g: 1 << n for n, g in enumerate(GRUPOS)}
        for (x, y) in pos.values():
            for j in range(max(0, (y - R - 24 - Y0) // G), min(NJ, (y + R + 24 - Y0) // G + 1)):
                for i in range(max(0, (x - R - 24 - X0) // G), min(NI, (x + R + 24 - X0) // G + 1)):
                    d = math.hypot(X0 + i * G - x, Y0 + j * G - y)
                    if d < R + 6:
                        self.bloq[idx(i, j)] = 1
                    elif d < R + 16:
                        self.cerca[idx(i, j)] = 1
        for g, (x0, y0, x1, y1) in self.rc.items():
            for j in range(NJ):
                y = Y0 + j * G
                if y0 < y < y1:
                    for i in range(NI):
                        if x0 < X0 + i * G < x1:
                            self.grp[idx(i, j)] |= self.gbit[g]
        self.occ = defaultdict(list)      # celda -> [(arista, 'h'|'v')]
        self.puertos = defaultdict(list)  # (nodo, lado) -> [(offset, arista)]
        self.rutas = {}                   # arista -> dict(celdas, pts, orient, puertos)

    def compatible(self, a, b):
        A, B = AR[a], AR[b]
        return A[3] == B[3] and (A[1] == B[1] or (A[2] == B[2] and not es_arista(A[2])))

    def _celda(self, x, y):
        return (x - X0) // G, (y - Y0) // G

    def puertos_de(self, k, e, salida):
        """Puertos libres de un nodo o grupo: (celda, dirección de movimiento en la celda, punto del borde, clave)."""
        out = []
        if k in GRUPOS:
            x0, y0, x1, y1 = self.rc[k]
            mx, my = snap((x0 + x1) / 2), snap((y0 + y1) / 2)
            lados = [(0, x1, None), (1, None, y1), (2, x0, None), (3, None, y0)]
            for d, bx, by in lados:
                for off in (-16, -8, 0, 8, 16):
                    if bx is not None:
                        borde = (bx, my + off); cel = (bx + DIRS[d][0] * G, my + off)
                    else:
                        borde = (mx + off, by); cel = (mx + off, by + DIRS[d][1] * G)
                    out.append((cel, d, borde, (k, d, off), abs(off) * 0.25))
        else:
            x, y = self.pos[k]
            for d, (dx, dy) in enumerate(DIRS):
                for off in (-8, 0, 8):
                    px, py = -dy * off, dx * off
                    cel = (x + dx * (R + 8) + px, y + dy * (R + 8) + py)
                    s = math.sqrt(R * R - off * off)
                    borde = (x + dx * s + px, y + dy * s + py)
                    usados = self.puertos[(k, d)]
                    if any(abs(o - off) <= 8 and not (o == off and self.compatible(e, oe)) for o, oe in usados):
                        continue
                    out.append((cel, d, borde, (k, d, off), abs(off) * 0.5))
        res = []
        for (cx, cy), d, borde, clave, c0 in out:
            if not (X0 <= cx <= X1 and Y0 <= cy <= Y1):
                continue
            i, j = self._celda(cx, cy)
            if self.bloq[idx(i, j)]:
                continue
            res.append(((i, j), d if salida else (d + 2) % 4, borde, clave, c0))
        return res

    def enrutar(self, e):
        _, s, t, _, _ = AR[e]
        perm = 0
        for g in PERM[e]:
            perm |= self.gbit[g]
        ajeno = ~perm
        starts = self.puertos_de(s, e, True)
        metas = {}
        objetivo = None
        if es_arista(t):
            objetivo = int(t[1:])
            r = self.rutas[objetivo]
            cel = r['celdas']
            for n in range(1, len(cel) - 1):
                o = r['orient'][n]
                if o in ('h', 'v') and r['orient'][n - 1] == o and r['orient'][n + 1] == o:
                    dirs = (1, 3) if o == 'h' else (0, 2)
                    i, j = cel[n]
                    metas[idx(i, j)] = (dirs, (X0 + i * G, Y0 + j * G), None, abs(n - len(cel) / 2) * 0.3)
        else:
            for (i, j), d, borde, clave, c0 in self.puertos_de(t, e, False):
                metas[idx(i, j)] = ((d,), borde, clave, c0)
        if not starts or not metas:
            raise RuntimeError(f'arista {e}: sin puertos')
        mi = min(k % NI for k in metas); ma = max(k % NI for k in metas)
        mj = min(k // NI for k in metas); mb = max(k // NI for k in metas)

        def h(i, j):
            return (max(mi - i, 0, i - ma) + max(mj - j, 0, j - mb))

        heap, g_best, padre = [], {}, {}
        for (i, j), d, borde, clave, c0 in starts:
            st = (idx(i, j), d)
            if c0 < g_best.get(st, 1e18):
                g_best[st] = c0; padre[st] = ('ini', borde, clave)
                heapq.heappush(heap, (c0 + h(i, j), c0, st))
        fin = None
        while heap:
            f, gc, st = heapq.heappop(heap)
            if gc > g_best.get(st, 1e18):
                continue
            k, d = st
            if k in metas and d in metas[k][0] and padre[st][0] != 'ini' or (k in metas and d in metas[k][0] and padre[st][0] == 'ini' and False):
                fin = st; break
            i, j = k % NI, k // NI
            for nd in (d, (d + 1) % 4, (d + 3) % 4):
                ni, nj = i + DIRS[nd][0], j + DIRS[nd][1]
                if not (0 <= ni < NI and 0 <= nj < NJ):
                    continue
                nk = idx(ni, nj)
                if self.bloq[nk]:
                    continue
                c = 1.0 + (12 if nd != d else 0) + 2 * self.cerca[nk]
                if self.grp[nk] & ajeno:
                    c += 3
                if (self.grp[k] ^ self.grp[nk]) & ajeno:
                    c += 4
                o = 'h' if nd in (0, 2) else 'v'
                for oe, oo in self.occ[nk]:
                    if oe == objetivo and nk in metas:
                        continue
                    if self.compatible(e, oe):
                        c += 0.3 if oo == o else 3
                    elif oo == o:
                        c += 40
                    else:
                        c += 6
                if nk in metas and nd in metas[nk][0]:
                    c += metas[nk][3]
                ns = (nk, nd); ng = gc + c
                if ng < g_best.get(ns, 1e18):
                    g_best[ns] = ng; padre[ns] = st
                    heapq.heappush(heap, (ng + h(ni, nj), ng, ns))
        if fin is None:
            raise RuntimeError(f'arista {e}: sin ruta')
        # reconstruir
        cad = [fin]
        while padre[cad[-1]][0] != 'ini':
            cad.append(padre[cad[-1]])
        cad.reverse()
        _, borde_ini, clave_ini = padre[cad[0]]
        celdas = [(k % NI, k // NI) for k, _ in cad]
        dirs = [d for _, d in cad]
        meta = metas[cad[-1][0]]
        pts = [borde_ini]
        for n in range(len(celdas)):
            i, j = celdas[n]
            if n == 0 or n == len(celdas) - 1 or dirs[n + 1] != dirs[n]:
                pts.append((X0 + i * G, Y0 + j * G))
        pts.append(meta[1])
        # limpiar puntos colineales y repetidos
        lim = [pts[0]]
        for p in pts[1:]:
            if abs(p[0] - lim[-1][0]) < 0.01 and abs(p[1] - lim[-1][1]) < 0.01:
                continue
            if len(lim) >= 2:
                a, b = lim[-2], lim[-1]
                if (abs(a[0] - b[0]) < 0.01 and abs(b[0] - p[0]) < 0.01) or (abs(a[1] - b[1]) < 0.01 and abs(b[1] - p[1]) < 0.01):
                    lim[-1] = p; continue
            lim.append(p)
        orient = []
        for n in range(len(celdas)):
            ds = set()
            if n > 0:
                ds.add('h' if dirs[n] in (0, 2) else 'v')
            if n + 1 < len(celdas):
                ds.add('h' if dirs[n + 1] in (0, 2) else 'v')
            if n == 0:
                ds.add('h' if dirs[0] in (0, 2) else 'v')
            orient.append(ds.pop() if len(ds) == 1 else 'c')
        quiebres = sum(1 for n in range(1, len(dirs)) if dirs[n] != dirs[n - 1])
        largo = sum(math.dist(lim[n], lim[n + 1]) for n in range(len(lim) - 1))
        return dict(celdas=celdas, pts=lim, orient=orient, ini=clave_ini, fin=meta[2],
                    quiebres=quiebres, largo=largo, objetivo=objetivo)

    def poner(self, e, r):
        self.rutas[e] = r
        for (i, j), o in zip(r['celdas'], r['orient']):
            k = idx(i, j)
            for oo in (('h', 'v') if o == 'c' else (o,)):
                self.occ[k].append((e, oo))
        for clave in (r['ini'], r['fin']):
            if clave and clave[0] in NODOS:
                self.puertos[(clave[0], clave[1])].append((clave[2], e))

    def quitar(self, e):
        r = self.rutas.pop(e)
        for (i, j) in r['celdas']:
            k = idx(i, j)
            self.occ[k] = [t for t in self.occ[k] if t[0] != e]
        for clave in (r['ini'], r['fin']):
            if clave and clave[0] in NODOS:
                lst = self.puertos[(clave[0], clave[1])]
                self.puertos[(clave[0], clave[1])] = [t for t in lst if t[1] != e]

    def todo(self, pasadas=3):
        def manh(e):
            _, s, t, _, _ = AR[e]
            P = dict(self.pos)
            for g, (a, b, c, d) in self.rc.items():
                P[g] = ((a + c) / 2, (b + d) / 2)
            return abs(P[s][0] - P[t][0]) + abs(P[s][1] - P[t][1])
        planas = sorted([e for e in AR if not es_arista(AR[e][2])], key=manh)
        dep = [e for e in AR if es_arista(AR[e][2])]
        orden = planas + dep
        for p in range(pasadas):
            for e in orden:
                if e in self.rutas:
                    self.quitar(e)
                self.poner(e, self.enrutar(e))
        return self.metricas()

    def metricas(self):
        cruces = sup = 0
        celdas = defaultdict(list)
        for e, r in self.rutas.items():
            for (i, j), o in zip(r['celdas'], r['orient']):
                celdas[idx(i, j)].append((e, o))
        for k, lst in celdas.items():
            for a in range(len(lst)):
                for b in range(a + 1, len(lst)):
                    (ea, oa), (eb, ob) = lst[a], lst[b]
                    if ea == eb or self.compatible(ea, eb):
                        continue
                    if self.rutas[ea]['objetivo'] == eb or self.rutas[eb]['objetivo'] == ea:
                        continue
                    if {oa, ob} == {'h', 'v'}:
                        cruces += 1
                    else:
                        sup += 1
        quiebres = sum(r['quiebres'] for r in self.rutas.values())
        largo = sum(r['largo'] for r in self.rutas.values())
        costo = cruces * 10 + sup * 20 + quiebres * 2 + largo / 100
        return dict(cruces=cruces, superposiciones=sup, quiebres=quiebres, largo_px=round(largo), costo=round(costo, 1))


# ------------------------------------------------------------------ etiquetas LaTeX
TEX = {'HS': r'H_{s}', 'HIl': r'H^{l}_{I}', 'HId': r'H^{d}_{I}', 'HIg': r'H^{g}_{I}', 'HR': r'H_{R}', 'HD': r'H_{D}',
       'MIa': r'M^{I}_{\female}', 'MSa': r'M^{S}_{\female}', 'MIb': r'M^{I}_{\female}', 'MSb': r'M^{S}_{\female}',
       'A': r'A', 'E': r'E', 'Mm': r'M_{\male}', 'MWm': r'M^{W}_{\male}', 'MWf': r'M^{W}_{\female}',
       'MWfx': r'M^{W}_{\female}', 'AW': r'A_{W}', 'EW': r'E_{W}'}
ETIQ = {}


def etiquetas(carpeta, pt=19, dpi=600):
    """Renderiza cada etiqueta con LaTeX (Computer Modern, ♀/♂ de wasysym) a PNG transparente."""
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from PIL import Image
    plt.rcParams.update({'text.usetex': True, 'text.latex.preamble': r'\usepackage{amsmath}\usepackage{wasysym}'})
    os.makedirs(carpeta, exist_ok=True)
    hechos = {}
    for k, tex in TEX.items():
        if tex not in hechos:
            f = os.path.join(carpeta, f'et_{len(hechos)}.png')
            fig = plt.figure(figsize=(2, 1)); fig.text(0.5, 0.5, '$' + tex + '$', ha='center', va='center', fontsize=pt)
            fig.savefig(f, dpi=dpi, transparent=True, bbox_inches='tight', pad_inches=0.01); plt.close(fig)
            w, h = Image.open(f).size
            esc = min(1.0, 50 / (w / dpi * 96))           # ancho máximo 50 px dentro del círculo
            hechos[tex] = (f, w / dpi * 96 * esc, h / dpi * 96 * esc)
        ETIQ[k] = hechos[tex]


# ------------------------------------------------------------------ PowerPoint
def construir_pptx(pos, enr, destino, titulo, notas):
    from pptx import Presentation
    from pptx.util import Emu, Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
    from pptx.enum.dml import MSO_LINE_DASH_STYLE
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.oxml.ns import qn
    from lxml import etree

    def E(v):
        return Emu(int(round(v * PX)))

    prs = Presentation(); prs.slide_width, prs.slide_height = E(SW), E(SH)
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    grp = sl.shapes.add_group_shape(); grp.name = titulo
    S = grp.shapes

    def sin_estilo(sh):
        st = sh._element.find(qn('p:style'))
        if st is not None:
            sh._element.remove(st)

    def trazo(sh, color, w, dash=None, flecha=None):
        ln = sh.line; ln.color.rgb = RGBColor.from_string(color); ln.width = Pt(w)
        if dash is not None:
            ln.dash_style = dash
        x = ln._get_or_add_ln()
        etree.SubElement(x, qn('a:round'))
        if flecha:
            te = etree.SubElement(x, qn('a:tailEnd')); te.set('type', 'triangle'); te.set('w', flecha); te.set('len', flecha)

    rc = rects(pos)
    for g, (x0, y0, x1, y1) in rc.items():
        sh = S.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, E(x0), E(y0), E(x1 - x0), E(y1 - y0))
        sin_estilo(sh); sh.adjustments[0] = 0.06; sh.name = 'grupo ' + g
        if g == 'GH':
            sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string('FCEEF7')
        else:
            sh.fill.background()
        trazo(sh, '1F1F1F', 1.75)

    for e, r in sorted(enr.rutas.items()):
        _, s, t, col, est = AR[e]
        pts = r['pts']
        dash = {'': None, 'dash': MSO_LINE_DASH_STYLE.DASH, 'dot': MSO_LINE_DASH_STYLE.SQUARE_DOT}[est]
        w = 2.5 if col == 'rojo' else 2.0
        fl = 'lg' if col == 'rojo' else 'med'
        if len(pts) == 2:
            sh = S.add_connector(MSO_CONNECTOR.STRAIGHT, E(pts[0][0]), E(pts[0][1]), E(pts[1][0]), E(pts[1][1]))
        else:
            fb = S.build_freeform(int(round(pts[0][0] * PX)), int(round(pts[0][1] * PX)), scale=1.0)
            fb.add_line_segments([(int(round(x * PX)), int(round(y * PX))) for x, y in pts[1:]], close=False)
            sh = fb.convert_to_shape(); sh.fill.background()
        sin_estilo(sh); sh.name = f'arista {e}: {s} → {t}'
        trazo(sh, COL[col], w, dash, fl)

    def texto(x, y, w, h, runs, align):
        tb = S.add_textbox(E(x), E(y), E(w), E(h)); tf = tb.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.word_wrap = False; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = align
        for txt, tam, base, fuente in runs:
            rr = p.add_run(); rr.text = txt; rr.font.size = Pt(tam); rr.font.name = fuente
            rr.font.color.rgb = RGBColor.from_string('111111')
            if base:
                rr.font._rPr.set('baseline', base)
        return tb

    for k, (L, sup, sub, ico, tach, hum) in NODOS.items():
        x, y = pos[k]
        sh = S.add_shape(MSO_SHAPE.OVAL, E(x - R), E(y - R), E(2 * R), E(2 * R))
        sin_estilo(sh); sh.name = 'nodo ' + k
        sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string('EAF2FB' if hum else 'FFFFFF')
        trazo(sh, '1F1F1F', 1.75)
        png, w_px, h_px = ETIQ[k]
        S.add_picture(png, E(x - w_px / 2), E(y - h_px / 2), E(w_px), E(h_px))
        if tach:
            c = S.add_connector(MSO_CONNECTOR.STRAIGHT, E(x - 16), E(y - 25), E(x + 16), E(y + 25))
            sin_estilo(c); c.name = 'tachado ' + k
            trazo(c, '111111', 2.0)

    grp.left = (E(SW) - grp.width) // 2; grp.top = (E(SH) - grp.height) // 2   # centrar el grafo
    sl.notes_slide.notes_text_frame.text = notas
    prs.save(destino)


def main():
    dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.expanduser('~'), 'Downloads')
    resultados = {}
    etiquetas(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_etiquetas'))

    # 1) posición original
    p1 = pos_original()
    e1 = Enrutador(p1); m1 = e1.todo(); m1['proxy'] = round(proxy(p1), 1)
    resultados['original'] = m1
    print('original', m1, flush=True)

    # 2) optimizado: recocido con varias semillas, se enrutan los mejores y gana el menor costo real
    cands = []
    for seed in range(8):
        b, st = recocido(seed)
        cands.append((b, seed, st)); print('semilla', seed, 'proxy', round(b, 1), flush=True)
    cands.sort(key=lambda t: t[0])
    mejor = None
    for b, seed, st in cands[:5]:
        p = expandir(st)
        try:
            en = Enrutador(p); m = en.todo()
        except RuntimeError as ex:
            print('semilla', seed, 'falló:', ex); continue
        m['proxy'] = round(b, 1); print('semilla', seed, m, flush=True)
        if mejor is None or m['costo'] < mejor[0]['costo']:
            mejor = (m, p, en, seed)
    m2, p2, e2, seed = mejor
    resultados['optimizado'] = dict(m2, semilla=seed)

    def nota(nombre, m):
        return (f'{nombre}. Métrica del enrutado: cruces {m["cruces"]}, superposiciones {m["superposiciones"]}, '
                f'quiebres {m["quiebres"]}, largo total {m["largo_px"]} px; costo = 10·cruces + 20·superposiciones '
                f'+ 2·quiebres + largo/100 = {m["costo"]}. Métrica de posiciones (rectas): {m["proxy"]}.\n'
                'Las 32 conexiones son las del grafo corregido del coloquio. Todo es editable: el grafo es un grupo de '
                'formas de PowerPoint (desagrupa para mover nodos o flechas).')

    construir_pptx(p2, e2, os.path.join(dst, 'Grafo_Wolbachia_optimizado.pptx'), 'Grafo Wolbachia optimizado',
                   nota('Posiciones optimizadas por recocido simulado', m2))
    construir_pptx(p1, e1, os.path.join(dst, 'Grafo_Wolbachia_posicion_original.pptx'), 'Grafo Wolbachia posición original',
                   nota('Posiciones del grafo de la presentación de Wolbachia', m1))
    json.dump({'metricas': resultados, 'pos_optimizado': p2, 'pos_original': p1},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grafo_pptx_metricas.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(json.dumps(resultados, ensure_ascii=False))


if __name__ == '__main__':
    main()
