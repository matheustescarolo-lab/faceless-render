"""Moto naked modelada por codigo, a escala real (metros), con transmision por cadena que de verdad engrana.
Frente hacia -X; lado de la cadena hacia +Y (izquierda de la moto, como en una real)."""
import math

from forge import *  # noqa: F403

RW, RF = 0.315, 0.300      # radio de ruedas
AX_R, AX_F = (0.69, RW), (-0.72, RF)
PIN = (0.135, 0.395)       # eje del pinon


def wheel(parent, at, R, width, rim, spokes=5, tire=None):
    g = empty("rueda", parent, at); w = width / 2; ri = R - width * 0.62
    a = math.pi
    prof = [(ri, -w * 0.72)] + [(ri + (R - ri) * math.sin(a * k / 14) ** 0.62, -w * math.cos(a * k / 14)) for k in range(1, 14)] + [(ri, w * 0.72)]
    lathe(prof, mat("goma", 0.85), g, 64)
    for k in range(22):      # surcos: se nota que gira y siguen la curva de la llanta
        for s_ in (-1, 1):
            pts = []
            for j in range(7):
                u = 0.5 + s_ * (0.05 + 0.34 * j / 6); b = TAU * (k + (0.5 if s_ > 0 else 0)) / 22 + 0.16 * j / 6
                q = ri + (R - ri) * math.sin(a * u) ** 0.62 + 0.0004
                pts.append((q * math.cos(b), -w * math.cos(a * u), q * math.sin(b)))
            tube(pts, 0.0022, mat("#050506", 0.95), g, n=1)
    lathe([(ri + 0.004, -w * 0.78), (ri + 0.004, w * 0.78), (ri - 0.012, w * 0.74), (ri - 0.022, w * 0.3), (ri - 0.022, -w * 0.3), (ri - 0.012, -w * 0.74)], rim, g, 64)
    cyl(0.034, width * 0.95, (0, 0, 0), rim, g, "y", 28, 0.004)
    for k in range(spokes):
        b = TAU * k / spokes
        for s in (-1, 1):
            c0, c1 = b + s * 0.42, b + s * 0.13
            p0, p1 = Vector((0.028 * math.cos(c0), 0, 0.028 * math.sin(c0))), Vector(((ri - 0.012) * math.cos(c1), 0, (ri - 0.012) * math.sin(c1)))
            d = p1 - p0
            box((d.length, 0.024, 0.016), (p0 + p1) / 2, rim, g, rot=(0, -math.atan2(d.z, d.x), 0), bevel=0.004)
    return g


def disc(parent, r, y, holes=16):
    lp = [circle(r, 60), circle(r * 0.70, 48)] + [circle(r * 0.028, 10, r * q * math.cos(TAU * (k + o) / holes), r * q * math.sin(TAU * (k + o) / holes)) for k in range(holes) for q, o in ((0.78, 0), (0.86, 0.33), (0.94, 0.66))]
    plate(lp, 0.005, steel("#c9ced6"), parent, 0.0005, at=(0, y, 0))
    for k in range(6):
        b = TAU * k / 6
        box((r * 0.5, 0.004, 0.014), (r * 0.5 * math.cos(b), y, r * 0.5 * math.sin(b)), mat("negro", 0.4, 0.5), parent, rot=(0, -b, 0), bevel=0.001)


class Moto:
    def __init__(self, parent=None, paint="azul", n1=15, n2=45, focus=False, at=(0, 0, 0)):
        """focus: la moto queda gris oscura y la transmision en naranja, para que se vea de que habla el video."""
        g = self.root = empty("moto", parent, at)
        P = mat("#4b5360" if focus else paint, 0.28, 0.15, coat=0.6); dark = mat("negro", 0.45, 0.2); fr = mat("#2a2f39" if focus else "#d23b2c", 0.4, 0.3)
        met, eng, seat = steel("#8f97a4"), mat("#6b7380", 0.42, 0.55), mat("#101216", 0.8)
        gold = mat("laton", 0.35, 0.7) if not focus else steel("#8f97a4")
        self.rear = wheel(g, (AX_R[0], 0, AX_R[1]), RW, 0.17, dark); self.front = wheel(g, (AX_F[0], 0, AX_F[1]), RF, 0.12, dark)
        for y in (-0.075, 0.075):
            disc(self.front, 0.155, y)
        disc(self.rear, 0.11, -0.085)
        # --- horquilla, tijas, manubrio, faro
        ang = math.radians(25); top = (AX_F[0] + math.tan(ang) * 0.60, AX_F[1] + 0.60)
        for y in (-0.098, 0.098):
            tube([(AX_F[0], y, AX_F[1]), (AX_F[0] + math.tan(ang) * 0.27, y, AX_F[1] + 0.27)], 0.030, dark, g)
            tube([(AX_F[0] + math.tan(ang) * 0.25, y, AX_F[1] + 0.25), (top[0], y, top[1])], 0.0215, gold, g)
            box((0.05, 0.03, 0.085), (AX_F[0] + 0.115, y * 0.92, AX_F[1] + 0.055), dark, g, rot=(0, 0.25, 0), bevel=0.008)       # pinza
        for h in (0.40, 0.585):
            box((0.075, 0.25, 0.028), (AX_F[0] + math.tan(ang) * h, 0, AX_F[1] + h), dark, g, rot=(0, ang, 0), bevel=0.008)
        hx, hz = top[0] + 0.03, top[1] + 0.045
        tube([(hx + 0.13, -0.38, hz + 0.045), (hx + 0.06, -0.25, hz + 0.06), (hx, -0.09, hz), (hx, 0.09, hz), (hx + 0.06, 0.25, hz + 0.06), (hx + 0.13, 0.38, hz + 0.045)], 0.012, dark, g)
        for s in (-1, 1):
            tube([(hx + 0.082, s * 0.285, hz + 0.056), (hx + 0.135, s * 0.395, hz + 0.044)], 0.018, seat, g)
            tube([(hx + 0.04, s * 0.27, hz + 0.05), (hx + 0.0, s * 0.33, hz + 0.05), (hx + 0.07, s * 0.40, hz + 0.045)], 0.0055, met, g)
            tube([(hx + 0.05, s * 0.23, hz + 0.055), (hx + 0.0, s * 0.27, hz + 0.18)], 0.006, dark, g)
            ball(0.05, (hx - 0.005, s * 0.285, hz + 0.21), dark, g, (0.35, 1.25, 0.8))
        fx, fz = top[0] - 0.12, top[1] - 0.075
        loft([(fx - 0.075, fz, 0.062, 0.058, 3), (fx - 0.06, fz, 0.092, 0.085, 3), (fx + 0.02, fz + 0.01, 0.098, 0.090, 3), (fx + 0.09, fz + 0.02, 0.06, 0.06, 3)], P, g, 20)
        ball(0.075, (fx - 0.052, 0, fz), mat("#fff3cf", 0.1, emit=5.0), g, (0.42, 1, 0.92))
        loft([(AX_F[0] - 0.235, AX_F[1] + 0.22, 0.045, 0.006), (AX_F[0] - 0.10, AX_F[1] + 0.318, 0.066, 0.010), (AX_F[0] + 0.06, AX_F[1] + 0.325, 0.066, 0.010), (AX_F[0] + 0.21, AX_F[1] + 0.245, 0.05, 0.007)], P, g, 14)
        # --- chasis
        for s in (-1, 1):
            tube([(top[0] + 0.01, s * 0.03, top[1] - 0.10), (-0.18, s * 0.155, 0.74), (0.10, s * 0.165, 0.66), (0.235, s * 0.13, 0.50), (0.225, s * 0.115, 0.36)], 0.021, fr, g)
            tube([(top[0] + 0.03, s * 0.03, top[1] - 0.18), (-0.20, s * 0.15, 0.60), (0.02, s * 0.165, 0.56)], 0.015, fr, g)
            tube([(-0.05, s * 0.15, 0.70), (-0.02, s * 0.165, 0.565)], 0.012, fr, g)
            tube([(0.10, s * 0.15, 0.67), (0.36, s * 0.10, 0.80), (0.66, s * 0.055, 0.89)], 0.013, dark, g)
            tube([(0.21, s * 0.13, 0.53), (0.42, s * 0.09, 0.79)], 0.011, dark, g)
        # --- motor: carter, cilindro inclinado con aletas, tapa de embrague
        loft([(-0.20, 0.375, 0.10, 0.075, 4), (-0.13, 0.36, 0.135, 0.105, 4), (0.03, 0.37, 0.142, 0.115, 4), (0.07, 0.375, 0.098, 0.112, 4), (0.17, 0.40, 0.092, 0.105, 4), (0.225, 0.42, 0.075, 0.07, 4)], eng, g, 20)
        cg = empty("cil", g, (-0.075, 0, 0.47), (0, -0.30, 0))
        for k in range(7):
            box((0.185 - 0.004 * (k % 2), 0.245, 0.0105), (0, 0, 0.012 + k * 0.0215), eng, cg, bevel=0.003)
        box((0.155, 0.21, 0.17), (0, 0, 0.07), dark, cg, bevel=0.01)
        box((0.20, 0.255, 0.055), (0, 0, 0.180), eng, cg, bevel=0.015); box((0.15, 0.20, 0.03), (0, 0, 0.222), dark, cg, bevel=0.01)
        cyl(0.078, 0.02, (-0.085, 0.150, 0.372), dark, g, "y", 36, 0.006); cyl(0.050, 0.012, (-0.085, 0.163, 0.372), met, g, "y", 32, 0.004)
        for k in range(6):
            cyl(0.0065, 0.01, (-0.085 + 0.066 * math.cos(TAU * k / 6), 0.162, 0.372 + 0.066 * math.sin(TAU * k / 6)), met, g, "y", 6, 0.001)
        # --- radiador, escape
        box((0.03, 0.27, 0.20), (-0.285, 0, 0.60), dark, g, rot=(0, -0.22, 0), bevel=0.006)
        for k in range(9):
            box((0.034, 0.24, 0.004), (-0.285 - 0.0 + 0.0, 0, 0.525 + k * 0.0185), met, g, rot=(0, -0.22, 0), bevel=0)
        for s in (-0.055, 0.055):
            tube([(-0.17, s, 0.585), (-0.265, s, 0.52), (-0.275, s, 0.36), (-0.18, s * 0.9, 0.245), (0.05, -0.02 + s * 0.3, 0.225)], 0.019, steel("#b9a58a"), g)
        tube([(0.03, -0.02, 0.225), (0.20, -0.07, 0.225), (0.34, -0.145, 0.27)], 0.024, steel("#b9a58a"), g)
        tube([(0.33, -0.142, 0.265), (0.66, -0.175, 0.40)], 0.050, met, g, n=10); tube([(0.655, -0.1745, 0.398), (0.675, -0.1765, 0.406)], 0.040, dark, g, n=10)
        # --- tanque, tapas, asiento, colin
        loft([(-0.335, 0.875, 0.045, 0.045), (-0.295, 0.88, 0.115, 0.085, 2.8), (-0.18, 0.895, 0.158, 0.118, 2.8), (-0.05, 0.89, 0.155, 0.112, 2.6), (0.07, 0.862, 0.115, 0.082, 2.5), (0.145, 0.835, 0.075, 0.048), (0.17, 0.825, 0.04, 0.02)], P, g, 24, 2)
        cyl(0.036, 0.012, (-0.16, 0, 1.012), met, g, "z", 28, 0.003)
        for s in (-1, 1):
            loft([(-0.375, 0.745, 0.008, 0.035, 2.4, s * 0.145), (-0.30, 0.765, 0.020, 0.075, 2.4, s * 0.165), (-0.18, 0.79, 0.020, 0.055, 2.4, s * 0.165), (-0.08, 0.80, 0.008, 0.02, 2.4, s * 0.155)], P, g, 14)
            loft([(0.12, 0.725, 0.008, 0.045, 2.6, s * 0.115), (0.22, 0.745, 0.014, 0.060, 2.6, s * 0.122), (0.34, 0.785, 0.008, 0.03, 2.6, s * 0.105)], dark, g, 12)
        loft([(0.09, 0.825, 0.075, 0.018), (0.15, 0.818, 0.115, 0.035, 3), (0.27, 0.815, 0.135, 0.036, 3), (0.37, 0.835, 0.125, 0.034, 3), (0.42, 0.87, 0.105, 0.034, 3), (0.53, 0.90, 0.09, 0.030, 3), (0.64, 0.92, 0.06, 0.018)], seat, g, 18)
        loft([(0.36, 0.80, 0.09, 0.028, 3), (0.50, 0.848, 0.098, 0.034, 3), (0.64, 0.895, 0.075, 0.028, 3), (0.76, 0.935, 0.030, 0.010, 3)], P, g, 18)
        box((0.012, 0.10, 0.022), (0.735, 0, 0.905), mat("rojo", 0.3, emit=4.0), g, rot=(0, -0.3, 0), bevel=0.004)
        tube([(0.62, 0, 0.87), (0.78, 0, 0.73), (0.84, 0, 0.62)], 0.012, dark, g); box((0.012, 0.15, 0.10), (0.85, 0, 0.60), mat("blanco", 0.5), g, rot=(0, -0.2, 0), bevel=0.003)
        # --- basculante, amortiguador, estribos
        pv = (0.255, 0.400)
        for s, y in ((1, 0.108), (-1, -0.118)):
            dx, dz = AX_R[0] - pv[0], AX_R[1] - pv[1]
            box((math.hypot(dx, dz) + 0.06, 0.022, 0.044), (pv[0] + dx / 2, y if s < 0 else 0.146, pv[1] + dz / 2), met, g, rot=(0, -math.atan2(dz, dx), 0), bevel=0.008)
        box((0.10, 0.24, 0.05), (0.27, 0.01, 0.397), met, g, bevel=0.01)
        cyl(0.014, 0.33, (AX_R[0], 0, AX_R[1]), met, g, "y", 20, 0.002); cyl(0.024, 0.012, (AX_R[0], 0.170, AX_R[1]), dark, g, "y", 6, 0.002)
        tube([(0.30, -0.02, 0.42), (0.235, -0.02, 0.66)], 0.018, dark, g)
        cu = [(0.30 - 0.065 * k / 90 + 0.034 * math.cos(k * 0.42), -0.02 + 0.034 * math.sin(k * 0.42), 0.43 + 0.21 * k / 90) for k in range(91)]
        tube(cu, 0.0058, mat("amarillo" if not focus else "acero", 0.4), g, smooth_path=False)
        for s in (-1, 1):
            tube([(0.17, s * 0.10, 0.30), (0.18, s * 0.235, 0.30)], 0.010, met, g); tube([(0.17, s * 0.15, 0.30), (0.03, s * 0.185, 0.315)], 0.006, met, g)
        # --- transmision
        hot = mat("naranja", 0.35, 0.25, emit=0.12 if focus else 0.0); st = steel("#c9ced6")
        self.ch = Chain(n1, n2, PIN, AX_R); self.y = y = 0.118
        self.pin = sprocket(n1, hot if focus else st, g, 0.0085, at=(PIN[0], y, PIN[1]), bore=0.013); cyl(0.013, 0.05, (PIN[0], y - 0.005, PIN[1]), met, g, "y", 20, 0.002)
        cyl(0.021, 0.006, (PIN[0], y + 0.010, PIN[1]), met, g, "y", 6, 0.001)
        self.cor = sprocket(n2, hot if focus else st, self.rear, 0.0068, holes=6, at=(0, y, 0), bore=0.052)
        for k in range(5):
            b = TAU * k / 5; cyl(0.006, 0.012, (0.063 * math.cos(b), y, 0.063 * math.sin(b)), dark, self.rear, "y", 6, 0.001)
        cyl(0.058, 0.045, (0, y - 0.024, 0), dark, self.rear, "y", 32, 0.004)
        cm = mat("naranja", 0.35, 0.3, emit=0.12) if focus else mat("laton", 0.35, 0.7)
        self.ch.build(g, cm, cm if focus else st, st, y)
        self.ax_x = self.ch.c2     # la cadena tensada define el eje; la rueda se corre con el tensor
        self.rear.location = (self.ch.c2[0], 0, self.ch.c2[1])

    def pose(self, s):
        """s = eslabones avanzados. Rueda trasera y corona son UNA pieza; la delantera rueda lo mismo por el piso. La moto va hacia -X."""
        a1, a2 = self.ch.angles(-s)
        self.ch.pose(-s); spin(self.pin, a1); spin(self.rear, a2)
        self.dist = s * TAU / self.ch.n2 * RW
        spin(self.front, self.dist / RF)
        return self.dist
