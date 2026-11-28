# Chorégraphie du film « flux de bits » : pour chaque image, la position, le caractère,
# la couleur et l'intensité de chaque glyphe, les traits, les panneaux, la caméra et les repères.
# Pur numpy : film/scene.py s'en sert dans Blender pour mettre à jour les maillages.
#
# Repère : sol en z = 0, la caméra regarde vers +Y. Les cinq flux sont au fond (y = 4),
# la chaîne du BTP avance vers la droite (+X), le tableau de bord est en hauteur (y = 3).

import json
import math
import os

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_ATLAS = json.load(open(os.path.join(ICI, "atlas.json"), encoding="utf-8"))
CHARS = _ATLAS["chars"]
CIDX = {c: i for i, c in enumerate(CHARS)}
BLANK = _ATLAS["cols"] * _ATLAS["rows"] - 1  # case vide de la planche
EMR = _ATLAS["em"]  # taille du caractère dans sa case
ADV = 0.5  # avance d'un caractère, en em (Share Tech Mono)
N_IMAGES = 360
B0, B1 = CIDX["0"], CIDX["1"]
DIGITS = np.array([CIDX[str(d)] for d in range(10)])


def ci(s):
    return np.array([BLANK if c == " " else CIDX.get(c, BLANK) for c in s], dtype=np.int32)


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


BG, SAGE, SAGEB, TEAL = lin("0b1412"), lin("7aa595"), lin("9ccab8"), lin("6fafac")
BLUE, AMBER, INK, BODY, MUTED = lin("6f9caf"), lin("f2a516"), lin("f2f4f1"), lin("b3bdb7"), lin("7d8a84")
PANEL = lin("13221e")

X, Y, Z = np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])


def clamp01(x):
    return np.clip(x, 0.0, 1.0)


def ramp(f, a, b):
    return clamp01((f - a) / np.maximum(b - a, 1e-6))


def ss(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def sr(f, a, b):
    return ss(ramp(f, a, b))


def lerp(a, b, t):
    t = np.asarray(t, dtype=float)
    if t.ndim == 1 and np.ndim(a) == 2:
        t = t[:, None]
    return a + (b - a) * t


def hash01(*a):
    # bruit déterministe dans [0, 1)
    v = np.zeros(np.broadcast(*[np.asarray(x) for x in a]).shape)
    for k, x in enumerate(a):
        v = v + np.asarray(x, dtype=float) * (12.9898 + 31.7 * k)
    return np.modf(np.abs(np.sin(v) * 43758.5453))[0]


def bezier(p0, p1, p2, u):
    u = np.asarray(u, dtype=float)
    if u.ndim == 1:
        u = u[:, None]
    return (1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u ** 2 * p2


def bits(n_or_idx, f, rate=5.0, seed=0.0):
    i = np.asarray(n_or_idx, dtype=float)
    return np.where(hash01(i, np.floor(f / rate + hash01(i, seed) * 7), seed) < 0.5, B0, B1)


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


# ---------------------------------------------------------------------------
# Mise en page de texte : une grille de caractères à chasse fixe
# ---------------------------------------------------------------------------
def grid(lines, width, origin, right, down, em, lh):
    rows = len(lines)
    r = np.repeat(np.arange(rows), width)
    c = np.tile(np.arange(width), rows)
    txt = "".join(l.ljust(width)[:width] for l in lines)
    pos = origin[None, :] + right[None, :] * ((c + 0.5) * ADV * em)[:, None] + down[None, :] * ((r + 0.5) * lh * em)[:, None]
    return pos, ci(txt), r, c


def text_at(s, center, right, down, em):
    n = len(s)
    c = np.arange(n)
    pos = center[None, :] + right[None, :] * ((c - (n - 1) / 2) * ADV * em)[:, None]
    return pos, ci(s)


class Frame:
    def __init__(self):
        self.g, self.l, self.p, self.anchors = [], [], [], {}

    def glyphs(self, P, R, U, em, C, K, A):
        n = len(P)
        if n == 0:
            return
        bc = lambda v, s: np.broadcast_to(np.asarray(v, dtype=float), s).copy()
        self.g.append((np.asarray(P, float), bc(R, (n, 3)), bc(U, (n, 3)), bc(np.asarray(em) / EMR, (n,)),
                       np.broadcast_to(np.asarray(C), (n,)).astype(np.int32), bc(K, (n, 3)), bc(A, (n,))))

    def seg(self, p0, p1, nrm, w, K, a):
        p0, p1 = np.atleast_2d(p0), np.atleast_2d(p1)
        m = len(p0)
        self.l.append((p0.astype(float), p1.astype(float), np.broadcast_to(nrm, (m, 3)).astype(float),
                       np.broadcast_to(w, (m,)).astype(float), np.broadcast_to(K, (m, 3)).astype(float),
                       np.broadcast_to(a, (m,)).astype(float)))

    def poly(self, pts, nrm, w, K, a, prog=1.0):
        pts = np.asarray(pts, float)
        if prog <= 0 or a <= 0.002:
            return
        d = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        tot, cum = d.sum(), np.concatenate([[0], np.cumsum(d)])
        lim = tot * min(prog, 1.0)
        keep = cum[:-1] < lim
        p0 = pts[:-1][keep]
        p1 = pts[1:][keep].copy()
        last = len(p0) - 1
        if last >= 0 and cum[last + 1] > lim:
            t = (lim - cum[last]) / max(d[keep][last], 1e-9)
            p1[last] = p0[last] + (pts[last + 1] - p0[last]) * t
        self.seg(p0, p1, nrm, w, K, a)

    def rect(self, c, right, up, w, h, nrm, lw, K, a, prog=1.0):
        hw, hh = right * w / 2, up * h / 2
        pts = [c - hw + hh, c + hw + hh, c + hw - hh, c - hw - hh, c - hw + hh]
        self.poly(pts, nrm, lw, K, a, prog)

    def panel(self, c, right, up, w, h, K, a):
        if a > 0.002:
            self.p.append((np.asarray(c, float), right, up, w, h, np.asarray(K, float), float(a)))

    def arrays(self):
        if self.g:
            g = [np.concatenate([x[i] for x in self.g]) for i in range(7)]
            vis = g[6] > 0.003
            g = [x[vis] for x in g]
        else:
            g = [np.zeros((0, 3))] * 3 + [np.zeros(0), np.zeros(0, np.int32), np.zeros((0, 3)), np.zeros(0)]
        l = [np.concatenate([x[i] for x in self.l]) for i in range(6)] if self.l else None
        return g, l, self.p


# ---------------------------------------------------------------------------
# Décor : les cinq flux
# ---------------------------------------------------------------------------
SECTEURS = ["SANTÉ", "TRANSPORT", "BTP", "IMMOBILIER", "FORMATION"]
STREAM_X = [-6.4, -3.2, 0.0, 3.2, 6.4]
BTP = 2
Y_S, TOP, HFALL = 4.0, 11.2, 11.0
RAIN_EM = 0.2
NC, NL = 16, 2
NCALM_C, NCALM_R = 16, 14
ECRANS = {
    "SANTÉ": ("PATIENTS", ["P-2291  Mme Roux      09:15", "P-2292  M. Lambert    10:00", "P-2293  Mme Chevalier 14:30"]),
    "TRANSPORT": ("TOURNÉES", ["T-118  Lyon Est      12 arrêts", "T-119  Villeurbanne   9 arrêts", "T-120  Vénissieux   14 arrêts"]),
    "BTP": ("CHANTIERS", ["CH-0412  Martin SARL", "CH-0413  Dupont & Fils", "CH-0414  Garnier Immo"]),
    "IMMOBILIER": ("BIENS", ["B-077  T3 Croix-Rousse", "B-078  Maison Écully", "B-079  T2 Part-Dieu"]),
    "FORMATION": ("SESSIONS", ["S-31  Excel avancé   12 inscrits", "S-32  Management     8 inscrits", "S-33  Sécurité      15 inscrits"]),
}

_rng = np.random.default_rng(7)
STREAMS = []
for s, xs in enumerate(STREAM_X):
    nk = 46 if s == BTP else 40
    n = NC * NL * nk
    col = np.repeat(np.arange(NC), NL * nk)
    lay = np.tile(np.repeat(np.arange(NL), nk), NC)
    k = np.tile(np.arange(nk), NC * NL)
    speed_c = _rng.uniform(0.05, 0.12, NC)
    tilt_c = np.where(_rng.random(NC) < 0.3, _rng.uniform(-0.2, 0.2, NC), 0.0)
    trail_c = _rng.integers(9, 20, NC)
    off_c = _rng.integers(0, nk, NC)
    st = dict(
        n=n, nk=nk, col=col, lay=lay, k=k, idx=np.arange(n) + s * 10000,
        x0=xs + (col - (NC - 1) / 2) * 0.15 + lay * 0.07 + _rng.normal(0, 0.015, n),
        y0=Y_S + (lay - 0.5) * 0.5 + _rng.normal(0, 0.06, n),
        speed=speed_c[col] * (1 + 0.15 * lay), tilt=tilt_c[col],
        phase=k * (HFALL / nk) + _rng.random(n) * 0.25,
        trail=np.clip(1 - (((k + off_c[col]) * (1 + lay)) % nk) / trail_c[col], 0, 1) ** 1.25,
        amber=_rng.random(n) < 0.045,
        cluster=np.where(_rng.random(n) < 0.08, _rng.integers(0, 3, n), -1),
        coff=_rng.normal(0, 0.32, (n, 3)) * np.array([1, 0.4, 1.3]),
        cst=_rng.uniform(0, 30, n),
    )
    cc = np.stack([xs + _rng.uniform(-0.7, 0.7, 3), Y_S + _rng.uniform(-0.3, 0.3, 3), _rng.uniform(2.6, 9.0, 3)], 1)
    if s == BTP:
        cc[0] = [0.45, 3.7, 6.6]  # l'amas ambre où pointe le premier trait
        st["amber"] = st["amber"] | ((st["cluster"] == 0) & (_rng.random(n) < 0.7))
    st["cc"] = cc
    STREAMS.append(st)

# temps « ralenti » du flux BTP : la pluie ralentit quand les données tombent au sol
_ff = np.arange(0, N_IMAGES + 2)
_sp = 1 - 0.85 * sr(_ff, 42, 60)
TAU_BTP = np.concatenate([[0], np.cumsum(_sp)])[:-1]


def tau(s, f):
    if s != BTP:
        return f
    return np.interp(f, _ff, TAU_BTP)


def rain_state(s, f, sel=None):
    st = STREAMS[s]
    ix = np.arange(st["n"]) if sel is None else sel
    t = tau(s, f)
    prog = (st["phase"][ix] + st["speed"][ix] * t) % HFALL
    z = TOP - prog
    x = st["x0"][ix] + st["tilt"][ix] * prog + 0.1 * np.sin(0.11 * t + st["col"][ix] * 1.7)
    y = st["y0"][ix]
    P = np.stack([x, np.full_like(x, 0) + y, z], 1)
    cl = st["cluster"][ix]
    inc = cl >= 0
    if inc.any():
        c = st["cc"][np.maximum(cl, 0)]
        c = c + np.stack([0.25 * np.sin(0.05 * t + cl), 0 * cl, 0.3 * np.cos(0.04 * t + cl * 2)], 1)
        jit = 0.05 * np.stack([np.sin(0.3 * t + st["cst"][ix]), 0 * cl, np.cos(0.27 * t + st["cst"][ix])], 1)
        P = np.where(inc[:, None], c + st["coff"][ix] + jit, P)
    fade = sr(z, 0.15, 1.1) * (1 - sr(z, 10.3, TOP))
    fade = np.where(inc, 1.0, fade)
    b = np.where(inc, 0.75, st["trail"][ix])
    amb = st["amber"][ix]
    blink = 0.55 + 0.45 * (hash01(st["idx"][ix], np.floor(f / 3)) > 0.35)
    A = (0.3 + 0.9 * b) * fade * np.where(amb, blink, 1.0)
    A = np.where(b < 0.04, 0.0, A)
    K = np.where(amb[:, None], AMBER, np.where((b > 0.92)[:, None], SAGEB, SAGE))
    A = A * np.where(amb, 1.3, np.where(b > 0.92, 1.6, 0.95))
    C = bits(st["idx"][ix], t, 4.0)
    return P, C, K, A


def calm_slots(s):
    xs = STREAM_X[s]
    g = np.arange(NCALM_C * NCALM_R)
    return np.stack([xs + (g % NCALM_C - (NCALM_C - 1) / 2) * 0.13, np.full(len(g), Y_S - 0.35), 1.95 + (g // NCALM_C) * 0.17], 1)


# indices des glyphes du flux BTP qui deviennent les données du chantier
N_DATA = 64 * 16
_perm = np.random.default_rng(3).permutation(STREAMS[BTP]["n"])
DATA_IX = np.sort(_perm[:N_DATA])
REST_IX = np.sort(_perm[N_DATA:])


def draw_streams(F, f):
    for s in range(5):
        st = STREAMS[s]
        if s == BTP:
            calm = sr(f, 240, 285)
            ix = REST_IX
            P, C, K, A = rain_state(s, f, ix)
            A = A * (1 - sr(f, 50, 72))
        else:
            calm = sr(f, 150 + 10 * s, 250 + 10 * s)
            ix = np.arange(st["n"])
            P, C, K, A = rain_state(s, f, ix)
        if calm > 0:
            slots = calm_slots(s)
            ns = len(slots)
            m = len(ix)
            stag = hash01(np.arange(m), s + 1) * 0.5
            cg = clamp01((calm - stag) / 0.5)
            cg = cg * cg * (3 - 2 * cg)
            inslot = np.arange(m) < ns
            tgt = np.zeros((m, 3))
            tgt[inslot] = slots[: inslot.sum()]
            P = np.where(inslot[:, None], lerp(P, tgt, cg), P)
            wave = 0.55 + 0.3 * np.sin(0.45 * (np.arange(m) // NCALM_C) - 0.12 * f + s)
            calmA = np.where(inslot, 0.55 * wave, 0.0)
            if s == BTP:
                A = np.where(inslot, calmA * cg, 0.0)
            else:
                A = np.where(inslot, lerp(A, calmA, cg), A * (1 - cg))
            K = np.where(inslot[:, None] & (cg > 0.5)[:, None], SAGE, K)
            C = np.where(inslot & (cg > 0.6), bits(np.arange(m) + 777 * s, 0, 1), C)
        F.glyphs(P, X, Z, RAIN_EM, C, K, A)
        # nom du secteur au-dessus du flux
        name = SECTEURS[s]
        zl = 11.85 + (4.75 - 11.85) * calm
        la = 0.95 * (1 - sr(f, 46, 60) * (1 - calm)) if s == BTP else 0.95
        lp, lc = text_at(name, np.array([STREAM_X[s], Y_S - 0.4, zl]), X, -Z, 0.36)
        F.glyphs(lp, X, Z, 0.36, lc, SAGEB, 1.2 * la)
        # petit écran d'application au pied de la colonne
        sa = sr(f, 250 + 6 * s, 282 + 6 * s)
        if sa > 0:
            title, rows = ECRANS[name]
            c = np.array([STREAM_X[s], Y_S - 0.5, 1.05])
            F.panel(c, X, Z, 2.3, 1.25, PANEL, 0.88 * sa)
            F.rect(c + np.array([0, -0.01, 0]), X, Z, 2.3, 1.25, -Y, 0.012, SAGE, 0.5 * sa)
            tp, tc, _, _ = grid([title], 20, c + np.array([-1.05, -0.03, 0.52]), X, -Z, 0.16, 1.3)
            F.glyphs(tp, X, Z, 0.16, tc, INK, sa)
            rp, rc, _, _ = grid(rows, 44, c + np.array([-1.05, -0.03, 0.2]), X, -Z, 0.092, 2.3)
            F.glyphs(rp, X, Z, 0.092, rc, BODY, 0.85 * sa)
    return


# ---------------------------------------------------------------------------
# La table de travail du BTP (au sol), en désordre puis propre
# ---------------------------------------------------------------------------
def row(code, client, inter, date, amount):
    return f"{code:<7}  {client:<17}  {inter:<13}  {date:<10}  {amount:>9}"


HEADER = row("CHANTIER", "CLIENT", "INTERVENTION", "DATE", "MONTANT")
CLEAN = [
    ("CH-0412", "Martin SARL", "Gros œuvre", "12/03/2026", "18 400 €"),
    ("CH-0413", "Dupont & Fils", "Charpente", "14/03/2026", "9 750 €"),
    ("CH-0414", "Garnier Immo", "Menuiseries", "15/03/2026", "7 920 €"),
    ("CH-0415", "Lefèvre Bâtiment", "Électricité", "18/03/2026", "6 830 €"),
    ("CH-0416", "SCI Les Tilleuls", "Plomberie", "19/03/2026", "5 410 €"),
    ("CH-0417", "Mairie Valbourg", "Toiture", "21/03/2026", "22 300 €"),
    ("CH-0418", "Bernard Constr.", "Maçonnerie", "24/03/2026", "11 060 €"),
    ("CH-0419", "Petit Rénovation", "Isolation", "25/03/2026", "8 240 €"),
    ("CH-0420", "Roux & Associés", "Carrelage", "27/03/2026", "4 380 €"),
    ("CH-0421", "Atelier Moreau", "Peinture", "28/03/2026", "3 150 €"),
    ("CH-0422", "Leroy Habitat", "Terrassement", "31/03/2026", "14 700 €"),
    ("CH-0423", "Faure Promotion", "Gros œuvre", "02/04/2026", "26 900 €"),
    ("CH-0424", "Girard SAS", "Menuiseries", "03/04/2026", "6 300 €"),
    ("CH-0425", "Résidence Parc", "Électricité", "07/04/2026", "12 480 €"),
]
MESSY = [
    ("CH-0412", "Martin SARL", "Gros oeuvre", "12/03/26", "18400"),
    ("CH0413", "DUPONT & FILS", "charpente", "2026-03-14", "9 750,00"),
    ("CH-0414", "_______", "Menuiseries", "15 mars", "7.920"),
    ("CH-0415", "Lefèvre Bâtiment", "Électricité", "18/03/2026", "6 830 €"),
    ("ch-0416", "SCI Tilleuls", "Plomberie", "19/3", "5410 EUR"),
    ("CH-0417", "Mairie Valbourg", "TOITURE", "21-03-2026", "22 300"),
    ("CH-0418", "Bernard Const", "Maçonnerie", "24/03/26", "11060"),
    ("CH-0419", "Petit Renov.", "isolation", "25 mars", "8 240,00"),
    ("CH-0420", "Roux et Associés", "Carrelage", "27/03", "4380"),
    ("CH0415", "LEFEVRE BATIMENT", "Electricite", "18/03", "6830"),  # le doublon
    ("CH-0421", "Atelier Moreau", "Peinture", "28/03/2026", "????"),
    ("CH-0422", "Leroy Habitat", "terrassement", "31/03/26", "14700"),
    ("CH-0423", "Faure Promo", "Gros œuvre", "2/4/2026", "26 900"),
    ("CH-0424", "", "Menuiseries", "03/04/2026", "6300 €"),
    ("CH-0425", "Résidence Parc", "Electricité", "07-04-26", "12480"),
]
DUP, DUP_OF = 9, 3
MESSY_TO_CLEAN = [0, 1, 2, 3, 4, 5, 6, 7, 8, DUP_OF, 9, 10, 11, 12, 13]
WIDTH = 64
CELLS = [(0, 7), (9, 26), (28, 41), (43, 53), (55, 64)]
ST_EM, ST_LH = 0.2, 1.5
ST_ORIGIN = np.array([-3.2, -0.75, 0.012])


def staging_layout():
    rng = np.random.default_rng(11)
    lines_m = [HEADER] + [row(*r) for r in MESSY]
    lines_c = [HEADER] + [row(*CLEAN[MESSY_TO_CLEAN[m]]) for m in range(len(MESSY))]
    pm, cm, r, c = grid(lines_m, WIDTH, ST_ORIGIN, X, -Y, ST_EM, ST_LH)
    _, cc, _, _ = grid(lines_c, WIDTH, ST_ORIGIN, X, -Y, ST_EM, ST_LH)
    # position propre : la ligne propre correspondante (le doublon se pose sur sa jumelle)
    crow = np.array([0] + [1 + MESSY_TO_CLEAN[m] for m in range(len(MESSY))])[r]
    pc = ST_ORIGIN[None, :] + X[None, :] * ((c + 0.5) * ADV * ST_EM)[:, None] - Y[None, :] * ((crow + 0.5) * ST_LH * ST_EM)[:, None]
    # désordre : colonnes décalées, lignes de travers
    off = np.zeros_like(pm)
    for rr in range(1, len(lines_m)):
        ang = rng.uniform(-0.05, 0.05)
        sel = r == rr
        x0 = pm[sel][0, 0]
        dx = pm[sel][:, 0] - x0
        off[sel, 1] += dx * ang
        for (a, b) in CELLS:
            cs = sel & (c >= a) & (c < b)
            off[cs, 0] += rng.uniform(-0.22, 0.22)
            off[cs, 1] += rng.uniform(-0.06, 0.06)
    pm = pm + off
    # couleurs
    km = np.tile(BODY * 0.85, (len(pm), 1))
    kc = np.tile(BODY, (len(pm), 1))
    kc[c < 7] = SAGEB
    km[c < 7] = SAGE
    kc[r == 0] = TEAL
    km[r == 0] = TEAL
    amber_m = np.zeros(len(pm), bool)
    amber_m |= (r == 1 + 3) | (r == 1 + DUP)
    amber_m |= (r == 1 + 2) & (c >= 9) & (c < 26)
    amber_m |= (r == 1 + 10) & (c >= 55)
    amber_m |= (r == 1 + 13) & (c >= 9) & (c < 26)
    km[amber_m] = AMBER
    return dict(pm=pm, pc=pc, cm=cm, cc=cc, r=r, c=c, km=km, kc=kc, amber=amber_m)


ST = staging_layout()

# ---------------------------------------------------------------------------
# L'écran d'application (debout, face caméra)
# ---------------------------------------------------------------------------
APP_C = np.array([10.0, -1.0, 3.4])
APP_W, APP_H = 4.4, 5.8
APP_COLS, APP_LINES = 44, 19
APP_EM, APP_LH = 0.18, 0.282 / 0.18
APP_ORIGIN = APP_C + np.array([-APP_W / 2 + 0.24, -0.03, APP_H / 2 - 0.25])


def L(*parts):
    return "".join(parts)


APP_VERSIONS = {
    "chantiers": [
        "CHANTIERS                         + Nouveau", "",
        "Rechercher un chantier, un client...", "",
        "N°       CLIENT              STATUT",
        "CH-0412  Martin SARL         En cours",
        "CH-0413  Dupont & Fils       Planifié",
        "CH-0414  Garnier Immo        En cours",
        "CH-0415  Lefèvre Bâtiment    Devis",
        "CH-0416  SCI Les Tilleuls    Terminé",
        "CH-0417  Mairie Valbourg     Planifié", "",
        "CH-0412 · Martin SARL",
        "Intervention    Gros œuvre",
        "Début           12/03/2026",
        "Montant         18 400 €",
        "Statut          À FAIRE", "",
        "  Planifier             Devis",
    ],
    "patients": [
        "PATIENTS                          + Nouveau", "",
        "Rechercher un patient...", "",
        "N°       PATIENT             PROCHAIN RDV",
        "P-2291   Mme Roux            18/03 09:15",
        "P-2292   M. Lambert          18/03 10:00",
        "P-2293   Mme Chevalier       19/03 14:30",
        "P-2294   M. Perrin           20/03 08:45",
        "P-2295   Mme Blanc           21/03 11:20",
        "P-2296   M. Gauthier         22/03 16:00", "",
        "P-2291 · Mme Roux",
        "Praticien       Dr Morel",
        "Motif           Suivi annuel",
        "Rappel          SMS la veille",
        "Statut          À CONFIRMER", "",
        "  Reporter              Confirmer",
    ],
    "tournees": [
        "TOURNÉES                          + Nouvelle", "",
        "Rechercher une tournée, un client...", "",
        "N°       SECTEUR             ARRÊTS",
        "T-118    Lyon Est            12 arrêts",
        "T-119    Villeurbanne        9 arrêts",
        "T-120    Vénissieux          14 arrêts",
        "T-121    Bron                7 arrêts",
        "T-122    Caluire             11 arrêts",
        "T-123    Écully              8 arrêts", "",
        "T-118 · Lyon Est",
        "Chauffeur       K. Benali",
        "Départ          06:30",
        "Livraisons      12 / 14",
        "Statut          EN COURS", "",
        "  Itinéraire            Clôturer",
    ],
}
# après les automatisations
_auto = list(APP_VERSIONS["chantiers"])
_auto[16] = "Statut          VALIDÉ"
_auto[17] = "Relance         envoyée le 14/03"
APP_VERSIONS["auto"] = _auto


def app_colors(lines):
    n = APP_COLS * APP_LINES
    r = np.repeat(np.arange(APP_LINES), APP_COLS)
    c = np.tile(np.arange(APP_COLS), APP_LINES)
    K = np.tile(BODY, (n, 1))
    K[r == 0] = INK
    K[(r == 0) & (c >= 30)] = SAGEB
    K[r == 2] = MUTED
    K[r == 4] = TEAL
    K[(r >= 5) & (r <= 10) & (c < 8)] = SAGEB
    K[(r >= 5) & (r <= 10) & (c >= 28)] = SAGE
    K[r == 12] = INK
    K[(r >= 13) & (r <= 17) & (c < 16)] = MUTED
    st = lines[16][16:].strip() if len(lines) > 16 else ""
    K[(r == 16) & (c >= 16)] = SAGE if st in ("VALIDÉ", "EN COURS") else AMBER
    K[(r == 17) & (c >= 16)] = SAGEB
    K[r == 18] = SAGEB
    return K


APP = {}
for k, v in APP_VERSIONS.items():
    p, ch, r, c = grid(v, APP_COLS, APP_ORIGIN, X, -Z, APP_EM, APP_LH)
    APP[k] = dict(p=p, c=ch, k=app_colors(v), r=r, col=c)
APP_N = APP_COLS * APP_LINES


def app_line_z(line):
    return APP_ORIGIN[2] - (line + 0.5) * APP_LH * APP_EM


def app_col_x(col):
    return APP_ORIGIN[0] + (col + 0.5) * ADV * APP_EM


# bouton « Devis » de la fiche, d'où sort le devis
DEVIS_BTN = np.array([app_col_x(26), -1.04, app_line_z(18)])

# ---------------------------------------------------------------------------
# Le trajet des paquets, du sol vers l'écran
# ---------------------------------------------------------------------------
LANE = np.array([[3.4, -3.05, 0.3], [5.2, -3.2, 0.3], [6.9, -2.7, 0.3], [8.2, -2.0, 0.3], [9.1, -1.6, 0.3]])


def catmull(pts, u):
    u = np.atleast_1d(np.asarray(u, float))
    n = len(pts) - 1
    s = clamp01(u) * n
    i = np.minimum(s.astype(int), n - 1)
    t = (s - i)[:, None]
    P = np.concatenate([pts[:1], pts, pts[-1:]])
    p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)


LANE_DENSE = catmull(LANE, np.linspace(0, 1, 60))
PACKET_OF_ROW = np.array([0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 7])
T_PACKET = 82 + 3.0 * np.arange(8)
TRAVEL = 15


def draw_data(F, f):
    n = N_DATA
    d = np.arange(n)
    r, c = ST["r"], ST["c"]
    is_header = r == 0
    # 1. dans la pluie (temps ralenti du BTP)
    P, C, K, A = rain_state(BTP, f, DATA_IX)
    R = np.tile(X, (n, 1))
    U = np.tile(Z, (n, 1))
    em = np.full(n, RAIN_EM)
    # 2. chute vers la table, au sol
    t_dep = 41 + r * 0.55 + hash01(d, 5) * 3
    u = ss(ramp(f, t_dep, t_dep + 9))
    landed = u >= 1
    if f >= 41:
        p0 = P.copy()
        tgt = ST["pm"]
        ctrl = (p0 + tgt) / 2 + np.array([0, 0, 1.6])
        flying = u > 0
        Pf = bezier(p0, ctrl, tgt, u)
        P = np.where(flying[:, None], Pf, P)
        U = np.where(flying[:, None], norm(lerp(U, np.tile(Y, (n, 1)), u)), U)
        em = np.where(flying, RAIN_EM + (ST_EM - RAIN_EM) * u, em)
        C = np.where(u > 0.65, ST["cm"], C)
        K = np.where(flying[:, None], lerp(K, ST["km"], u), K)
        A = np.where(flying, lerp(A, np.ones(n), u), A)
        A = np.where(flying & (C == BLANK), 0, A)
    # blink ambre des cases manquantes
    blink = np.where(ST["amber"], 0.6 + 0.4 * (hash01(d, np.floor(f / 3)) > 0.4), 1.0)
    A = np.where(landed, blink, A)
    # 3. nettoyage : le balayage passe, chaque ligne s'aligne et prend son format propre
    t_clean = 60 + r * 0.8
    cu = sr(f, t_clean, t_clean + 4)
    is_dup = r == 1 + DUP
    twin = r == 1 + DUP_OF
    cu = np.where(is_dup | twin, sr(f, 63, 69), cu)
    Pst = lerp(ST["pm"], ST["pc"], cu)
    Cst = np.where(cu > 0.5, ST["cc"], ST["cm"])
    flick = (cu > 0.2) & (cu < 0.5) & (ST["cm"] != ST["cc"])
    Cst = np.where(flick, bits(d, f, 1), Cst)
    Kst = lerp(ST["km"], ST["kc"], cu)
    Ast = np.where(Cst == BLANK, 0.0, np.where(cu > 0.5, 1.0, blink))
    Ast = np.where(is_dup, Ast * (1 - sr(f, 66, 72)), Ast)
    P = np.where(landed[:, None], Pst, P)
    C = np.where(landed, Cst, C)
    K = np.where(landed[:, None], Kst, K)
    A = np.where(landed, Ast, A)
    R = np.where(landed[:, None], X, R)
    U = np.where(landed[:, None], Y, U)
    em = np.where(landed, ST_EM, em)
    # 4. les paquets : les lignes propres partent par lots vers l'écran
    crow = np.array([0] + [MESSY_TO_CLEAN[m] for m in range(len(MESSY))])[r]  # index de ligne propre (data)
    moving = (~is_header) & (~is_dup)
    pk = PACKET_OF_ROW[np.clip(crow, 0, 13)]
    tp = T_PACKET[pk]
    lift = sr(f, 76, 82)
    gather = sr(f, tp - 3, tp + 2)
    ul = ss(ramp(f, tp, tp + TRAVEL))
    rel = np.stack([(c - 31.5) * 0.045, -(crow % 2) * 0.16 - 0.08, np.zeros(n)], 1)
    lane_p = catmull(LANE, ul) + rel
    base = ST["pc"] + np.array([0, 0, 0.22]) * lift
    Pp = lerp(base, lane_p, gather)
    trav = moving & (f >= 76)
    P = np.where(trav[:, None], Pp, P)
    em = np.where(trav, ST_EM - 0.07 * gather, em)
    in_transit = trav & (ul > 0.22) & (ul < 0.9)
    C = np.where(in_transit & (ST["cc"] != BLANK), bits(d, f, 1.5, 3), C)
    K = np.where(trav[:, None], lerp(K, np.tile(TEAL, (n, 1)), 0.6 * gather), K)
    # 5. montée sur l'écran : chaque glyphe prend sa case dans l'application
    slot = crow * 64 + c
    has_slot = moving & (slot < APP_N)
    slot_c = np.minimum(slot, APP_N - 1)
    t_rise = tp + TRAVEL + (c / 64.0) * 3 + hash01(d, 9) * 2
    ur = ss(ramp(f, t_rise, t_rise + 8))
    rising = moving & (ur > 0)
    app = app_state(f)
    tgt = app["p"][slot_c]
    p_from = catmull(LANE, 1.0) + rel
    ctrl = lerp(p_from, tgt, 0.5) + np.array([0, -0.6, 0.4])
    Pr = bezier(p_from, ctrl, tgt, ur)
    P = np.where(rising[:, None], Pr, P)
    U = np.where(rising[:, None], norm(lerp(np.tile(Y, (n, 1)), np.tile(Z, (n, 1)), ur)), U)
    em = np.where(rising, ST_EM - 0.07 + (APP_EM - (ST_EM - 0.07)) * ur, em)
    arrived = rising & (ur >= 1)
    C = np.where(rising & ~arrived, bits(d, f, 1.5, 4), C)
    C = np.where(arrived & has_slot, app["c"][slot_c], C)
    K = np.where(rising[:, None], lerp(K, app["k"][slot_c], ur), K)
    K = np.where(arrived[:, None] & has_slot[:, None], app["k"][slot_c], K)
    A = np.where(rising & ~has_slot, A * (1 - ur), A)
    A = np.where(arrived & has_slot, app["a"][slot_c], A)
    A = np.where(C == BLANK, 0.0, A)
    # l'en-tête reste au sol, en ombre
    A = np.where(is_header, A * (1 - 0.6 * sr(f, 120, 140)), A)
    F.glyphs(P, R, U, em, C, K, A)
    # repères
    if 52 <= f <= 80:
        a = ST["pc"][(r == 1 + DUP_OF)].mean(0)
        b = ST["pm"][(r == 1 + DUP)].mean(0)
        F.anchors["doublon"] = (a + lerp(b, a, sr(f, 63, 69))) / 2
    return


def app_state(f):
    """caractères, couleurs et intensités de l'écran selon l'image"""
    seq = [(0, "chantiers"), (147, "patients"), (156, "tournees"), (164, "chantiers")]
    base = APP["chantiers"]
    C = base["c"].copy()
    K = base["k"].copy()
    rline = base["r"]
    s = np.arange(APP_N)
    for i in range(1, len(seq)):
        t0, name = seq[i]
        prev = APP[seq[i - 1][1]]
        nxt = APP[name]
        tsw = t0 + rline * 0.18 + hash01(s, i) * 1.6
        done = f >= tsw
        C = np.where(done, nxt["c"], C)
        K = np.where(done[:, None], nxt["k"], K)
        flick = (f >= tsw - 1.8) & (f < tsw) & (prev["c"] != nxt["c"])
        C = np.where(flick, bits(s, f, 1, i), C)
    # automatisations : statut validé, relance envoyée
    auto = APP["auto"]
    r16 = (rline == 16) & (base["col"] >= 16)
    t16 = 192 + (base["col"] - 16) * 0.3
    C = np.where(r16 & (f >= t16), auto["c"], C)
    K = np.where((r16 & (f >= t16))[:, None], auto["k"], K)
    r17 = (rline == 17)
    t17 = 183 + base["col"] * 0.33
    C = np.where(r17 & (f >= t17), auto["c"], C)
    K = np.where(r17[:, None], auto["k"], K)
    A = np.ones(APP_N)
    A[rline == 2] = 0.8
    # bouton Devis qui s'allume
    devis = (rline == 18) & (base["col"] >= 24)
    glow = sr(f, 198, 203) * (1 - sr(f, 214, 224))
    K = np.where(devis[:, None], lerp(K, AMBER, glow), K)
    A = np.where(devis, 1 + 0.5 * glow, A)
    return dict(p=base["p"], c=C, k=K, a=A)


def draw_app_frame(F, f):
    a = sr(f, 104, 120)
    if a <= 0:
        return
    F.panel(APP_C + np.array([0, 0.02, 0]), X, Z, APP_W, APP_H, PANEL, 0.9 * a)
    prog = sr(f, 104, 124)
    c = APP_C + np.array([0, -0.035, 0])
    F.rect(c, X, Z, APP_W, APP_H, -Y, 0.014, SAGE, 0.55 * a, prog)
    x0, x1 = APP_C[0] - APP_W / 2 + 0.12, APP_C[0] + APP_W / 2 - 0.12
    for line, k, al in [(1, SAGE, 0.35), (11, SAGE, 0.35)]:
        z = app_line_z(line)
        F.poly([[x0, -1.04, z], [x1, -1.04, z]], -Y, 0.01, k, al * a, sr(f, 112, 126))
    # boutons
    z18 = app_line_z(18)
    for (c0, c1) in [(1, 12), (23, 30)]:
        cx = (app_col_x(c0) + app_col_x(c1)) / 2
        w = app_col_x(c1) - app_col_x(c0) + 0.2
        F.rect(np.array([cx, -1.04, z18]), X, Z, w, 0.26, -Y, 0.01, SAGEB, 0.55 * a, sr(f, 116, 128))


def draw_staging_frame(F, f):
    a = sr(f, 52, 60) * (1 - 0.55 * sr(f, 120, 140))
    if a <= 0:
        return
    c = np.array([0.0, -3.0, 0.006])
    F.rect(c, X, Y, 6.9, 5.1, Z, 0.014, SAGE, 0.35 * a, sr(f, 52, 62))
    zline = np.array([[-3.4, -1.0, 0.008], [3.4, -1.0, 0.008]])
    F.poly(zline, Z, 0.01, TEAL, 0.35 * a, sr(f, 54, 62))
    # balayage
    sa = sr(f, 58, 60) * (1 - sr(f, 73, 76))
    if sa > 0:
        y = -0.6 + (-5.7 + 0.6) * ramp(f, 59, 73)
        F.seg(np.array([-3.55, y, 0.02]), np.array([3.55, y, 0.02]), Z, 0.035, TEAL, 1.6 * sa)
        F.seg(np.array([-3.55, y + 0.09, 0.02]), np.array([3.55, y + 0.09, 0.02]), Z, 0.12, TEAL, 0.25 * sa)


def draw_lane(F, f):
    a = sr(f, 76, 84) * (1 - 0.4 * sr(f, 125, 140))
    if a <= 0:
        return
    pts = LANE_DENSE.copy()
    pts[:, 2] = 0.01
    F.poly(pts, Z, 0.03, TEAL, 0.7 * a, sr(f, 76, 88))
    # compteur au-dessus du flux
    ca = sr(f, 80, 86) * (1 - sr(f, 122, 130))
    if ca > 0:
        prog = ramp(f, 82, 118)
        lots = int(min(8, max(1, np.sum(f >= T_PACKET))))
        nrec = int(round(12480 * ss(prog)))
        txt = f"LOT {lots}/8 · {nrec:>6,} ENREG.".replace(",", " ")
        c = np.array([6.2, -2.75, 1.25])
        p, ch = text_at(txt, c, X, -Z, 0.17)
        F.glyphs(p, X, Z, 0.17, ch, SAGEB, ca)
        F.anchors["compteur"] = c + np.array([0, 0, -0.18]) if 84 <= f <= 124 else None


# ---------------------------------------------------------------------------
# Automatisations : impulsions sur les liens de l'écran
# ---------------------------------------------------------------------------
def link_path(l0, l1, xo):
    z0, z1 = app_line_z(l0), app_line_z(l1)
    xe = APP_C[0] + APP_W / 2 - 0.05
    return np.array([[xe - 0.1, -1.05, z0], [xe + xo, -1.05, z0], [xe + xo, -1.05, z1], [xe - 0.1, -1.05, z1]])


LINKS = [(link_path(5, 12, 0.45), 177, 190), (link_path(16, 18, 0.3), 190, 199), (link_path(6, 14, 0.75), 181, 195)]


def point_on(pts, u):
    d = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(d)])
    s = u * cum[-1]
    i = min(np.searchsorted(cum, s, side="right") - 1, len(d) - 1)
    t = (s - cum[i]) / max(d[i], 1e-9)
    return pts[i] + (pts[i + 1] - pts[i]) * t


def draw_auto(F, f):
    a = sr(f, 168, 176) * (1 - 0.5 * sr(f, 214, 230))
    if a <= 0:
        return
    for i, (pts, t0, t1) in enumerate(LINKS):
        F.poly(pts, -Y, 0.016, TEAL, 0.55 * a, sr(f, 168 + i * 2, 178 + i * 2))
        u = ramp(f, t0, t1)
        if 0 < u < 1:
            p = point_on(pts, u)
            F.seg(p - np.array([0.06, 0, 0]), p + np.array([0.06, 0, 0]), -Y, 0.09, SAGEB, 2.2)
            F.seg(p - np.array([0.14, 0, 0]), p + np.array([0.14, 0, 0]), -Y, 0.26, TEAL, 0.35)
    if 174 <= f <= 206:
        # le repère suit l'impulsion la plus longue, puis reste sur son lien
        pts, t0, t1 = LINKS[2]
        F.anchors["impulsion"] = point_on(pts, ramp(f, t0, t1))


# ---------------------------------------------------------------------------
# Devis, facture, comptabilité
# ---------------------------------------------------------------------------
def money(v):
    s = f"{v:,.2f}".replace(",", " ").replace(".", ",")
    return s


Q_COLS, Q_EM = 34, 0.14
QUOTE_C = np.array([14.6, -1.6, 2.75])
Q_W, Q_H = 2.9, 4.5
Q_LH = 0.267 / Q_EM
Q_ORIGIN = QUOTE_C + np.array([-Q_W / 2 + 0.25, -0.03, Q_H / 2 - 0.25])


def qline(label, qty, amount):
    return f"{label:<17}{qty:>4}{amount:>13}"


QUOTE = [
    "DEVIS D-2026-0412",
    "Martin SARL · CH-0412",
    "Émis le 14/03/2026",
    "",
    f"{'Désignation':<17}{'Qté':>4}{'Montant':>13}",
    qline("Gros œuvre", "1", money(18400)),
    qline("Charpente", "1", money(9750)),
    qline("Menuiseries", "12", money(7920)),
    qline("Électricité", "1", money(6830)),
    qline("Remise 5 %", "", "-" + money(2145)),
    "",
    f"{'TOTAL HT':<17}{money(40755) + ' €':>17}",
    f"{'TVA 20 %':<17}{money(8151):>17}",
    f"{'TOTAL TTC':<17}{money(48906) + ' €':>17}",
    "Signé le 16/03/2026",
]
QP, QC, QR, QCOL = grid(QUOTE, Q_COLS, Q_ORIGIN, X, -Z, Q_EM, Q_LH)
QK = np.tile(BODY, (len(QP), 1))
QK[QR == 0] = INK
QK[QR == 2] = MUTED
QK[QR == 4] = TEAL
QK[QR == 9] = SAGE
QK[QR == 11] = AMBER
QK[QR == 13] = INK
QK[QR == 14] = SAGEB
QA = np.where(QR == 11, 1.35, 1.0)

ERP_C = np.array([19.4, -0.9, 1.65])
ERP_W, ERP_H = 2.6, 2.3
LEDGER = ["F-2026-0184    3 420,00", "F-2026-0185   12 300,00", "F-2026-0186    4 870,00", "F-2026-0187   48 906,00"]
INVOICE = ["FACTURE F-2026-0187", "48 906,00 € TTC", "Format électronique"]
INV_C0 = np.array([14.6, -2.05, 0.78])


def draw_quote(F, f):
    a = sr(f, 203, 212)
    if a <= 0:
        return
    F.panel(QUOTE_C + np.array([0, 0.02, 0]), X, Z, Q_W, Q_H, PANEL, 0.92 * a)
    F.rect(QUOTE_C + np.array([0, -0.035, 0]), X, Z, Q_W, Q_H, -Y, 0.013, SAGE, 0.55 * a, sr(f, 203, 214))
    for line in (3, 10):
        z = Q_ORIGIN[2] - (line + 0.5) * Q_LH * Q_EM
        F.poly([[QUOTE_C[0] - Q_W / 2 + 0.15, -1.635, z], [QUOTE_C[0] + Q_W / 2 - 0.15, -1.635, z]], -Y, 0.009, SAGE, 0.35 * a, sr(f, 210, 218))
    n = len(QP)
    i = np.arange(n)
    t_in = 206 + QR * 1.05 + hash01(i, 21) * 1.2
    u = ss(ramp(f, t_in, t_in + 7))
    ctrl = (DEVIS_BTN + QP) / 2 + np.array([0, -0.8, 0.9])
    P = bezier(np.tile(DEVIS_BTN, (n, 1)), ctrl, QP, u)
    C = np.where(u >= 1, QC, bits(i, f, 1, 8))
    # le total s'écrit chiffre par chiffre, puis la TVA, le TTC et la signature
    reveal = np.zeros(n)
    reveal[QR == 11] = 220 + QCOL[QR == 11] * 0.25
    reveal[QR == 12] = 226 + QCOL[QR == 12] * 0.08
    reveal[QR == 13] = 228 + QCOL[QR == 13] * 0.12
    reveal[QR == 14] = 233 + QCOL[QR == 14] * 0.12
    late = reveal > 0
    C = np.where(late & (f < reveal), BLANK, np.where(late & (f >= reveal), QC, C))
    P = np.where(late[:, None], QP, P)
    A = np.where(u > 0, QA * np.minimum(1, u * 3), 0.0) * a
    A = np.where(late, np.where(f >= reveal, QA, 0) * a, A)
    flash = np.where(QR == 11, 1 + 0.6 * (1 - sr(f, 226, 236)) * (f > 221), 1.0)
    A = np.where(C == BLANK, 0, A * flash)
    F.glyphs(P, X, Z, Q_EM, C, QK, A)
    if 212 <= f <= 246:
        z = Q_ORIGIN[2] - 11.5 * Q_LH * Q_EM
        F.anchors["total"] = np.array([QUOTE_C[0] + 0.55, -1.63, z])


def draw_invoice_erp(F, f):
    ea = sr(f, 222, 232)
    if ea > 0:
        F.panel(ERP_C + np.array([0, 0.02, 0]), X, Z, ERP_W, ERP_H, PANEL, 0.92 * ea)
        F.rect(ERP_C + np.array([0, -0.035, 0]), X, Z, ERP_W, ERP_H, -Y, 0.013, SAGE, 0.55 * ea, sr(f, 222, 234))
        tp, tc = text_at("COMPTA / ERP", ERP_C + np.array([0, -0.04, ERP_H / 2 - 0.3]), X, -Z, 0.17)
        F.glyphs(tp, X, Z, 0.17, tc, INK, ea)
        lp, lc, lr, _ = grid(LEDGER, 24, ERP_C + np.array([-1.08, -0.04, 0.45]), X, -Z, 0.105, 2.4)
        la = np.where(lr < 3, 0.8 * ea, 0.0)
        new = sr(f, 246, 250)
        la = np.where(lr == 3, new * (1.3 - 0.3 * sr(f, 250, 262)), la)
        lk = np.where((lr == 3)[:, None], lerp(AMBER, SAGEB, sr(f, 252, 266)), BODY)
        F.glyphs(lp, X, Z, 0.105, lc, lk, la)
        F.poly([[ERP_C[0] - 1.15, -0.94, ERP_C[2] + 0.62], [ERP_C[0] + 1.15, -0.94, ERP_C[2] + 0.62]], -Y, 0.009, SAGE, 0.35 * ea)
    # la facture se détache du devis et file vers la comptabilité
    ia = sr(f, 233, 237) * (1 - sr(f, 246, 249))
    if ia > 0:
        mv = ss(ramp(f, 238, 247))
        dest = np.array([ERP_C[0], -1.6, 0.85])
        c = lerp(INV_C0, dest, mv) + np.array([0, 0, 0.35 * math.sin(math.pi * mv)])
        F.panel(c + np.array([0, 0.015, 0]), X, Z, 1.75, 0.62, PANEL, 0.95 * ia)
        F.rect(c + np.array([0, -0.01, 0]), X, Z, 1.75, 0.62, -Y, 0.012, AMBER, 0.8 * ia)
        ip, ic, _, _ = grid(INVOICE, 20, c + np.array([-0.78, -0.03, 0.22]), X, -Z, 0.105, 1.7)
        F.glyphs(ip, X, Z, 0.105, ic, np.where(np.arange(len(ip))[:, None] < 20, INK, BODY), ia)
    la = sr(f, 232, 238) * (1 - 0.5 * sr(f, 262, 280))
    if la > 0:
        pts = np.array([[14.6, -2.35, 0.01], [16.4, -2.5, 0.01], [18.2, -2.1, 0.01], [ERP_C[0], -1.7, 0.01]])
        F.poly(catmull(pts, np.linspace(0, 1, 30)), Z, 0.03, AMBER, 0.55 * la, sr(f, 232, 240))


# ---------------------------------------------------------------------------
# Tableau de bord : indicateurs et barres de chiffres
# ---------------------------------------------------------------------------
DASH_Y = 3.0
KPI_C = np.array([2.0, DASH_Y, 9.75])
KPI_W, KPI_H = 7.8, 5.9
BAR_H = np.array([0.42, 0.48, 0.55, 0.51, 0.6, 0.66, 0.58, 0.71, 0.77, 0.74, 0.86, 0.95])
BAR_ROWS = 18
BAR_EM = 0.17


def bar_slots():
    out = []
    for i, h in enumerate(BAR_H):
        nrows = int(round(h * BAR_ROWS))
        for rr in range(nrows):
            for cc in range(3):
                out.append((i, rr, cc, nrows))
    a = np.array(out)
    p = np.stack([-1.45 + a[:, 0] * 0.6 + (a[:, 2] - 1) * ADV * BAR_EM, np.full(len(a), DASH_Y - 0.03), 7.45 + a[:, 1] * 0.19], 1)
    return p, a


BARP, BARA = bar_slots()


def kpi_values(f):
    u = ss(ramp(f, 266, 282))
    ca = 1.24 * u
    mg = 31.4 * u
    dl = 6.0 + (2.1 - 6.0) * u
    return [f"{ca:.2f} M€".replace(".", ","), f"{mg:.1f} %".replace(".", ","), f"{dl:.1f} j".replace(".", ",")]


KPI_LABELS = ["Chiffre d'affaires", "Marge", "Délai de devis"]
KPI_X = [-1.5, 1.15, 3.8]


def draw_dashboard(F, f):
    a = sr(f, 248, 258)
    if a <= 0:
        return
    F.panel(KPI_C + np.array([0, 0.02, 0]), X, Z, KPI_W, KPI_H, PANEL, 0.9 * a)
    F.rect(KPI_C + np.array([0, -0.035, 0]), X, Z, KPI_W, KPI_H, -Y, 0.016, SAGE, 0.5 * a, sr(f, 248, 262))
    ta = sr(f, 256, 266)
    vals = kpi_values(f)
    for j in range(3):
        lp, lc, _, _ = grid([KPI_LABELS[j]], 20, np.array([KPI_X[j], DASH_Y - 0.04, 12.4]), X, -Z, 0.15, 1.2)
        F.glyphs(lp, X, Z, 0.15, lc, SAGE, ta)
        vp, vc, _, _ = grid([vals[j]], 8, np.array([KPI_X[j], DASH_Y - 0.04, 12.05]), X, -Z, 0.46, 1.1)
        F.glyphs(vp, X, Z, 0.46, vc, AMBER, 1.3 * ta)
    F.poly([[-1.6, DASH_Y - 0.04, 11.1], [5.6, DASH_Y - 0.04, 11.1]], -Y, 0.01, SAGE, 0.35 * ta, sr(f, 258, 268))
    F.poly([[-1.6, DASH_Y - 0.04, 7.32], [5.6, DASH_Y - 0.04, 7.32]], -Y, 0.012, SAGE, 0.5 * ta, sr(f, 254, 264))
    # les initiales des mois sous chaque barre
    months = "JFMAMJJASOND"
    mp = np.stack([-1.45 + np.arange(12) * 0.6, np.full(12, DASH_Y - 0.04), np.full(12, 7.08)], 1)
    F.glyphs(mp, X, Z, 0.13, ci(months), MUTED, ta)
    # barres : des montants qui montent de l'écran et de la comptabilité
    n = len(BARP)
    i = np.arange(n)
    src_app = hash01(i, 31) < 0.6
    src = np.where(src_app[:, None],
                   np.stack([8.2 + hash01(i, 32) * 3.6, np.full(n, -1.05), 1.0 + hash01(i, 33) * 5], 1),
                   np.stack([18.3 + hash01(i, 34) * 2.2, np.full(n, -0.95), 0.7 + hash01(i, 35) * 1.8], 1))
    t0 = 249 + BARA[:, 1] * 0.55 + BARA[:, 0] * 0.35 + hash01(i, 36) * 2
    u = ss(ramp(f, t0, t0 + 11))
    ctrl = (src + BARP) / 2 + np.array([0, -1.0, 3.0])
    P = bezier(src, ctrl, BARP, u)
    dig = DIGITS[(hash01(i, 37) * 10).astype(int)]
    C = np.where(u >= 1, dig, DIGITS[(hash01(i, np.floor(f)) * 10).astype(int)])
    top = BARA[:, 1] == BARA[:, 3] - 1
    K = np.where(top[:, None], SAGEB, np.where((BARA[:, 0] == 11)[:, None], TEAL, SAGE))
    A = np.where(u > 0, np.minimum(1, u * 4) * np.where(top, 1.25, 0.85), 0.0)
    U = norm(lerp(np.tile(Z, (n, 1)), np.tile(Z, (n, 1)), u))
    F.glyphs(P, X, U, BAR_EM, C, K, A)
    if 258 <= f <= 292:
        F.anchors["kpi"] = np.array([KPI_X[0] + 3.5 * ADV * 0.46, DASH_Y - 0.04, 11.8])


# ---------------------------------------------------------------------------
# Toutes les formes : courbe, carte, jauge, matrice
# ---------------------------------------------------------------------------
CH_Y = DASH_Y
CH_Z = 9.75
CH_W, CH_H = 3.5, 5.9
CH_X = [8.3, 12.1, 15.9, 19.7]
CH_TITLES = ["Évolution du CA", "Chantiers par région", "Objectif trimestriel", "Marge par équipe"]
CH_T = [290, 297, 304, 311]

# contour simplifié de la France métropolitaine (lon, lat)
FRANCE = np.array([
    [2.55, 51.09], [1.6, 50.87], [1.55, 50.2], [0.2, 49.7], [-1.25, 49.65], [-1.95, 49.7], [-1.55, 48.75], [-3.0, 48.8], [-4.75, 48.45],
    [-4.35, 47.8], [-2.5, 47.3], [-2.1, 46.8], [-1.15, 46.0], [-1.25, 45.6], [-1.05, 44.6], [-1.45, 43.6], [-1.75, 43.35], [-0.6, 42.85],
    [0.7, 42.85], [1.75, 42.5], [3.15, 42.45], [3.05, 43.1], [4.0, 43.55], [5.1, 43.35], [6.2, 43.1], [7.5, 43.8], [7.0, 44.4], [6.9, 45.1],
    [6.8, 45.95], [6.1, 46.25], [6.95, 47.4], [7.6, 47.6], [8.2, 48.95], [6.3, 49.5], [4.9, 49.8], [4.15, 50.0], [2.55, 51.09]])
CITIES = np.array([[2.35, 48.86, 1.0], [4.84, 45.76, 0.8], [5.37, 43.3, 0.6], [-1.55, 47.22, 0.55], [-0.58, 44.84, 0.6], [1.44, 43.6, 0.5], [3.06, 50.63, 0.45]])


def inside(poly, x, y):
    res = np.zeros(len(x), bool)
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        cond = ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi)
        res ^= cond
        j = i
    return res


def map_xy(lon, lat):
    cx = CH_X[1]
    x = cx + (lon - 2.4) * 0.265
    z = CH_Z - 0.35 + (lat - 46.6) * 0.37
    return x, z


_gl = np.arange(-5.0, 8.6, 0.42)
_gb = np.arange(42.3, 51.2, 0.3)
_LON, _LAT = np.meshgrid(_gl, _gb)
_LON, _LAT = _LON.ravel(), _LAT.ravel()
_in = inside(FRANCE, _LON, _LAT)
MAPX, MAPZ = map_xy(_LON[_in], _LAT[_in])
MAP_P = np.stack([MAPX, np.full(len(MAPX), CH_Y - 0.03), MAPZ], 1)

CURVE_V = np.array([0.32, 0.36, 0.34, 0.41, 0.47, 0.45, 0.52, 0.58, 0.56, 0.64, 0.71, 0.8])


def draw_charts(F, f):
    for j in range(4):
        a = sr(f, CH_T[j] - 4, CH_T[j] + 4)
        if a <= 0:
            continue
        c = np.array([CH_X[j], CH_Y, CH_Z])
        F.panel(c + np.array([0, 0.02, 0]), X, Z, CH_W, CH_H, PANEL, 0.9 * a)
        F.rect(c + np.array([0, -0.035, 0]), X, Z, CH_W, CH_H, -Y, 0.016, SAGE, 0.5 * a, sr(f, CH_T[j] - 4, CH_T[j] + 8))
        tp, tc, _, _ = grid([CH_TITLES[j]], 24, np.array([CH_X[j] - 1.55, CH_Y - 0.04, 12.4]), X, -Z, 0.15, 1.2)
        F.glyphs(tp, X, Z, 0.15, tc, SAGE, sr(f, CH_T[j], CH_T[j] + 6))
    src = np.array([3.5, DASH_Y - 0.05, 9.5])
    # courbe
    if f >= CH_T[0]:
        x0, x1, z0, z1 = CH_X[0] - 1.45, CH_X[0] + 1.45, 7.5, 11.4
        xs = np.linspace(x0, x1, 12)
        zs = z0 + CURVE_V * (z1 - z0)
        dense_x = np.linspace(x0, x1, 80)
        dense_z = np.interp(dense_x, xs, zs)
        pts = np.stack([dense_x, np.full(80, CH_Y - 0.05), dense_z], 1)
        F.poly([[x0, CH_Y - 0.04, z0 - 0.15], [x1, CH_Y - 0.04, z0 - 0.15]], -Y, 0.01, SAGE, 0.45, sr(f, 290, 296))
        F.poly(pts, -Y, 0.03, TEAL, 1.0, sr(f, 293, 304))
        i = np.arange(12)
        t0 = 293 + i * 0.9
        u = ss(ramp(f, t0, t0 + 5))
        tgt = np.stack([xs, np.full(12, CH_Y - 0.06), zs], 1)
        P = bezier(np.tile(src, (12, 1)), (src + tgt) / 2 + np.array([0, -0.6, 1.5]), tgt, u)
        K = np.where((i == 11)[:, None], AMBER, SAGEB)
        F.glyphs(P, X, Z, 0.2, np.full(12, CIDX["o"]), K, np.where(u > 0, np.where(i == 11, 1.5, 1.0), 0))
    # carte
    if f >= CH_T[1]:
        n = len(MAP_P)
        i = np.arange(n)
        t0 = CH_T[1] + 1 + hash01(i, 41) * 9
        u = ss(ramp(f, t0, t0 + 7))
        P = bezier(np.tile(src, (n, 1)), (src + MAP_P) / 2 + np.array([0, -0.8, 2.2]), MAP_P, u)
        C = np.where(hash01(i, 42) < 0.5, B0, B1)
        F.glyphs(P, X, Z, 0.11, C, TEAL, np.where(u > 0, 0.55 + 0.25 * hash01(i, 43), 0))
        cx, cz = map_xy(CITIES[:, 0], CITIES[:, 1])
        cu = sr(f, 308, 314)
        cp = np.stack([cx, np.full(len(cx), CH_Y - 0.07), cz], 1)
        F.glyphs(cp, X, Z, 0.16 + 0.22 * CITIES[:, 2], np.full(len(cx), CIDX["o"]), AMBER, 1.4 * cu)
        if 298 <= f <= 332:
            F.anchors["carte"] = np.array([CH_X[1] + 0.25, CH_Y - 0.05, CH_Z - 0.2])
    # jauge
    if f >= CH_T[2]:
        cg = np.array([CH_X[2], CH_Y - 0.05, 8.55])
        nt = 41
        th = np.linspace(math.pi, 0, nt)
        rad = 1.3
        P = cg + np.stack([np.cos(th) * rad, np.zeros(nt), np.sin(th) * rad], 1)
        Rv = np.stack([-np.sin(th), np.zeros(nt), np.cos(th)], 1)  # tangente
        Uv = np.stack([np.cos(th), np.zeros(nt), np.sin(th)], 1)  # vers l'extérieur
        frac = np.linspace(0, 1, nt)
        val = 0.72 * ss(ramp(f, 306, 318))
        on = frac <= val + 1e-6
        u = sr(f, 304, 310)
        K = np.where(on[:, None], SAGEB + (AMBER - SAGEB) * clamp01(frac / 0.72)[:, None], MUTED)
        F.glyphs(P, Rv, Uv, 0.2, np.full(nt, CIDX["|"]), K, np.where(on, 1.2, 0.45) * u)
        ang = math.pi * (1 - val)
        tip = cg + np.array([math.cos(ang) * 1.05, 0, math.sin(ang) * 1.05])
        F.seg(cg, tip, -Y, 0.035, INK, 1.0 * u)
        vp, vc = text_at(f"{int(round(val * 100))} %", cg + np.array([0, 0, -0.55]), X, -Z, 0.4)
        F.glyphs(vp, X, Z, 0.4, vc, AMBER, 1.3 * u)
    # matrice
    if f >= CH_T[3]:
        rng = np.random.default_rng(5)
        cols, rows = 6, 7
        v = np.clip(0.25 + 0.6 * np.outer(np.linspace(0.2, 1, rows), np.linspace(0.6, 1, cols)) + rng.normal(0, 0.12, (rows, cols)), 0, 1)
        for rr in range(rows):
            for cc in range(cols):
                t0 = CH_T[3] + 1 + (rr + cc) * 0.7
                u = sr(f, t0, t0 + 4)
                if u <= 0:
                    continue
                k = lerp(TEAL * 0.6, AMBER, v[rr, cc] ** 2)
                c = np.array([CH_X[3] - 1.25 + cc * 0.5, CH_Y - 0.03, 11.25 - rr * 0.52])
                F.panel(c, X, Z, 0.42 * u, 0.44 * u, k, 0.95)


# ---------------------------------------------------------------------------
# Vue d'ensemble : les quatre zones
# ---------------------------------------------------------------------------
ZONES = [
    ("zone1", lambda F, a, p: F.rect(np.array([0, -3.1, 0.015]), X, Y, 7.3, 5.6, Z, 0.03, TEAL, a, p), np.array([0, -0.3, 0.02])),
    ("zone2", lambda F, a, p: F.rect(APP_C + np.array([0, -0.06, 0]), X, Z, APP_W + 0.35, APP_H + 0.3, -Y, 0.03, SAGEB, a, p), APP_C + np.array([0, -0.06, APP_H / 2 + 0.15])),
    ("zone3", lambda F, a, p: F.rect(np.array([17.0, -1.35, 0.015]), X, Y, 8.3, 2.7, Z, 0.03, AMBER, a, p), np.array([17.0, -0.0, 0.02])),
    ("zone4", lambda F, a, p: F.rect(np.array([9.85, DASH_Y - 0.06, CH_Z]), X, Z, 23.8, 6.3, -Y, 0.035, BLUE, a, p), np.array([9.85, DASH_Y - 0.06, CH_Z + 3.15])),
]


def draw_zones(F, f):
    for j, (name, fn, anchor) in enumerate(ZONES):
        t0 = 334 + j * 4
        a = sr(f, t0, t0 + 4)
        if a > 0:
            fn(F, 0.9 * a, sr(f, t0, t0 + 7))
        if f >= 334:
            F.anchors[name] = anchor


# ---------------------------------------------------------------------------
# L'image complète
# ---------------------------------------------------------------------------
def frame(f):
    F = Frame()
    draw_streams(F, f)
    draw_staging_frame(F, f)
    draw_lane(F, f)
    draw_app_frame(F, f)
    draw_data(F, f)
    draw_auto(F, f)
    draw_quote(F, f)
    draw_invoice_erp(F, f)
    draw_dashboard(F, f)
    draw_charts(F, f)
    draw_zones(F, f)
    if f <= 46:
        F.anchors["desordre"] = STREAMS[BTP]["cc"][0] + np.array([0.25 * math.sin(0.05 * f), -0.4, 0.3 * math.cos(0.04 * f)])
    if 112 <= f <= 170:
        F.anchors["titre"] = np.array([app_col_x(4), -1.04, app_line_z(0)])
    F.anchors = {k: v for k, v in F.anchors.items() if v is not None}
    return F


# ---------------------------------------------------------------------------
# Caméra : (image, position, cible, focale, décalage x, décalage y)
# d = ordinateur 1440 x 810, m = téléphone 640 x 1280
# ---------------------------------------------------------------------------
V = lambda *a: np.array(a, float)
CAM = {
    "d": [
        (0, V(0, -16.5, 5.6), V(0, 4, 5.6), 30, -0.07, 0),
        (26, V(0, -14.0, 5.5), V(0, 4, 5.4), 30, -0.08, 0),
        (41, V(-0.3, -11.0, 7.4), V(0, 1.0, 3.0), 30, -0.1, 0),
        (50, V(-1.2, -10.6, 6.6), V(0.3, -3.2, 0), 31, -0.14, 0),
        (75, V(-0.6, -10.2, 6.3), V(0.4, -3.3, 0), 31, -0.14, 0),
        (88, V(3.8, -9.6, 3.9), V(5.2, -2.6, 0.5), 32, 0.13, 0),
        (114, V(6.9, -9.2, 3.6), V(8.1, -1.9, 0.7), 32, 0.13, 0),
        (128, V(9.0, -13.0, 4.2), V(10.0, -1.0, 3.4), 33, -0.15, 0),
        (166, V(10.8, -13.0, 4.4), V(10.1, -1.0, 3.4), 33, -0.15, 0),
        (178, V(13.0, -6.9, 3.7), V(11.7, -1.0, 3.0), 36, 0.13, 0),
        (202, V(13.3, -6.6, 3.2), V(11.8, -1.0, 2.5), 36, 0.13, 0),
        (214, V(13.3, -10.2, 3.4), V(14.6, -1.6, 2.7), 34, -0.15, 0),
        (234, V(13.6, -10.0, 3.2), V(14.8, -1.6, 2.6), 34, -0.15, 0),
        (246, V(15.9, -10.6, 3.6), V(17.6, -1.2, 1.8), 34, -0.1, 0),
        (264, V(4.6, -8.3, 9.4), V(2.0, DASH_Y, 9.75), 30, 0.14, 0),
        (288, V(4.0, -8.5, 9.6), V(2.0, DASH_Y, 9.75), 30, 0.14, 0),
        (299, V(9.4, -7.4, 9.7), V(10.3, DASH_Y, 9.7), 31, -0.12, 0),
        (327, V(14.2, -7.4, 9.7), V(15.2, DASH_Y, 9.7), 31, -0.12, 0),
        (342, V(7.2, -26.5, 15.0), V(7.2, 0, 5.4), 28, -0.08, 0.03),
        (359, V(7.2, -28.5, 16.0), V(7.2, 0, 5.4), 28, -0.08, 0.03),
    ],
    "m": [
        (0, V(0, -16.5, 5.6), V(0, 4, 5.4), 40, 0, -0.04),
        (26, V(0, -14.0, 5.5), V(0, 4, 5.4), 40, 0, -0.05),
        (41, V(0.0, -12.0, 7.6), V(0, 1.0, 3.0), 36, 0, -0.08),
        (50, V(-0.6, -12.6, 8.0), V(0.2, -3.2, 0), 34, 0, -0.12),
        (75, V(-0.2, -12.2, 7.6), V(0.3, -3.3, 0), 34, 0, -0.12),
        (88, V(1.2, -5.8, 2.8), V(7.0, -2.4, 0.4), 34, 0, -0.1),
        (114, V(4.4, -5.2, 2.7), V(9.4, -1.6, 0.8), 34, 0, -0.1),
        (128, V(9.6, -12.4, 4.0), V(10.0, -1.0, 3.6), 40, 0, -0.1),
        (166, V(10.6, -12.4, 4.2), V(10.0, -1.0, 3.6), 40, 0, -0.1),
        (178, V(12.4, -7.4, 3.8), V(11.6, -1.0, 3.3), 40, 0.1, -0.1),
        (202, V(12.6, -7.2, 3.4), V(11.7, -1.0, 2.8), 40, 0.1, -0.1),
        (214, V(14.2, -10.2, 3.5), V(14.6, -1.6, 3.0), 40, 0, -0.11),
        (234, V(14.4, -10.0, 3.3), V(14.7, -1.6, 2.9), 40, 0, -0.11),
        (246, V(16.8, -10.8, 3.4), V(17.8, -1.2, 2.2), 40, 0, -0.1),
        (264, V(2.2, -9.0, 9.2), V(1.6, DASH_Y, 10.2), 40, 0, -0.1),
        (288, V(2.0, -9.2, 9.4), V(1.6, DASH_Y, 10.2), 40, 0, -0.1),
        (299, V(8.6, -8.4, 9.6), V(8.6, DASH_Y, 9.9), 40, 0, -0.1),
        (327, V(15.4, -8.4, 9.6), V(15.4, DASH_Y, 9.9), 40, 0, -0.1),
        (342, V(40.0, -34.0, 36.0), V(10.0, 0.5, 5.0), 35, 0, -0.13),
        (359, V(41.5, -35.5, 37.5), V(10.0, 0.5, 5.0), 35, 0, -0.13),
    ],
}


def camera(fmt, f):
    keys = CAM[fmt]
    fs = np.array([k[0] for k in keys], float)
    i = int(np.clip(np.searchsorted(fs, f, side="right") - 1, 0, len(keys) - 2))
    f0, f1 = fs[i], fs[i + 1]
    u = float(clamp01((f - f0) / (f1 - f0)))
    ue = 0.5 * u + 0.5 * float(ss(u))
    def cr(ix):
        pts = np.array([keys[max(0, min(len(keys) - 1, j))][ix] for j in (i - 1, i, i + 1, i + 2)])
        return catmull_seg(pts, ue)
    C, T = cr(1), cr(2)
    sm = float(ss(u))
    lens = keys[i][3] + (keys[i + 1][3] - keys[i][3]) * sm
    sx = keys[i][4] + (keys[i + 1][4] - keys[i][4]) * sm
    sy = keys[i][5] + (keys[i + 1][5] - keys[i][5]) * sm
    return C, T, lens, sx, sy


def catmull_seg(p, t):
    p0, p1, p2, p3 = p
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
