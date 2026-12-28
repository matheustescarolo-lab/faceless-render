"""nf25c: formato corto de nf25 (efecto latigo). Pregunta y respuesta en la primera toma; bucle es la MISMA toma en tiempo negativo.
Las olas de pedidos son la simulacion de nf25.py (Chen y otros, 2000). 1 caja = 10 piezas en c6 (100 y 200)."""
from nf25 import *  # noqa: F403
import nf25 as L

T0 = 4.2              # duracion aproximada de c0: solo fija la velocidad de la camara


def toma(S, off, T, t1=99.0):   # el anaquel se vacia sin parar; off = segundo global en que empieza la escena
    stage(S, "azul", 1.6); S.floor_ob.location.z = -1.0; g, Z = shelf(None, 1.95, 1.72, 3, (0, 0, -1.0)); K = []; import random
    r = random.Random(5); o = [(i, y) for y in (0.12, -0.12) for i in r.sample(range(12), 12)]                      # primero los de enfrente
    for n, (i, y) in enumerate(o):
        a = empty("p", None, (0.69 - 0.46 * (i % 4), y, -1.0 + Z[i // 4])); pack(a, (0, 0, 0), 0.98, COL[(i + (2 if y < 0 else 0)) % 5], "PAÑALES" if (i + (y < 0)) % 2 else "PAPEL"); K.append((a, a.location.copy(), -2.55 + 0.285 * n))

    @S.on
    def f(t):
        for a, p, t0 in K:
            u = max(0.0, (t + off - t0) / 0.62); s = -1 if p.x < 0 else 1; k = smooth(cl(u / 0.40)); v = max(0.0, u - 0.30); a.location = (p.x + s * 2.6 * v * v, p.y + 0.75 * k, p.z + 0.05 * k); a.rotation_euler = (0, 0.5 * s * min(1, v), 0.4 * s * min(1, v)); h = u > 1.5
            for c in a.children_recursive:
                c.hide_render = h
    az = lambda q: 14 - 22 * q / T0; q = lambda t: (0, 0.35, -0.95)
    S.camera((0, 0, -0.10), 5.7, (az(off), az(off + T)), (7, 7), lens=50); S.tag("¿QUIÉN SE LO LLEVA?", q, -0.35 - off, t1=t1 - 0.05, side=0, big=True, color="blanco", dy=0.13); S.tag("EFECTO LÁTIGO", q, t1, side=0, big=True, dy=0.13)


def c0(S, T, P, w):
    toma(S, 0.0, T, w("efecto") - 0.05)


def c1(S, T, P, w):
    L.e5(S, T, P, con(w, leve=0.15, chasquido=w("truena"))); S.tags[1]["text"] = "LA PUNTA TRUENA"


def c2(S, T, P, w):
    L.e1(S, T, P, con(w, extrano=99, panales=99))


def c3(S, T, P, w):
    L.e2(S, T, P, w)


def c4(S, T, P, w):   # filas: lo que se vende y lo que pide cada eslabon
    L.e3(S, T, P, con(w, distribuidores=w("brincaban") + 0.2, proveedores=w("cada") + 0.1, oscilaban=w("fabrica") + 0.1))
    for g, s in zip(S.tags, ("VENTAS", "PIDE LA TIENDA", "DISTRIBUIDOR", "PIDE LA FÁBRICA")):
        g["text"] = s


def c5(S, T, P, w):   # cada eslabon guarda de mas; las cajas nacen cerca de su lugar para no cruzar los subtitulos
    stage(S, "azul", 1.6); S.floor_ob.location.z = -0.85; H = (3, 4, 6, 8); t0 = w("todos") - 0.35; F = []; X = (0.81, 0.27, -0.27, -0.81); C = ("verde", "azul", "naranja", "rojo")
    for i, x in enumerate(X):
        box((0.48, 0.60, 0.07), (x, 0, -0.815), mat(C[i], 0.45), None, bevel=0.015)
        for k in range(H[i]):
            g = carton(None, (x + 0.012 * math.sin(k * 5 + i), 0.0, -0.78 + 0.185 * k), 0.185, rz=0.10 * math.sin(k * 3 + i), c="#c99a62" if k < 2 else "#d9714a"); g.scale = (1.7, 1.7, 1.0)
            if k >= 2:
                F.append((g, g.location.z, t0 + 0.12 * i + 0.17 * (k - 2)))

    @S.on
    def f(t):
        for g, z, a in F:
            u = cl((t - a) / 0.24); g.location.z = z + 0.30 * (1 - u * u); k = max(0.001, smooth(u * 1.6)); g.scale = (1.7 * k, 1.7 * k, k); hid(g, u <= 0)
    S.camera((0, 0, 0.10), 6.0, (14, -10), (10, 9), lens=50); S.tag("TIENDA", lambda t: (X[0], 0.3, -0.85), 0.2, side=0, color="verde", dy=0.13); S.tag("FÁBRICA", lambda t: (X[3], 0.3, -0.85), 0.4, side=0, color="rojo", dy=0.13); S.tag("+ POR SI ACASO", lambda t: (0.45, 0, -0.78 + 0.185 * 4.5), w("acaso") - 0.35, side=0, big=True, dy=0.0)


def c6(S, T, P, w):   # la orden de compra pasa de 100 a 200, y con ella las cajas (1 caja = 10)
    stage(S, "morado", 1.6); S.floor_ob.location.z = -0.95; h = empty("orden", None, (0, -0.25, 0.20), (-0.08, 0, 0)); box((1.50, 0.05, 1.30), (0, -0.03, 0), mat("madera", 0.5, coat=0.3), h, bevel=0.03); box((1.36, 0.012, 1.16), (0, 0, -0.03), mat("#fbf8ef", 0.9), h, bevel=0.003); box((0.42, 0.09, 0.11), (0, 0.02, 0.62), steel(), h, bevel=0.02); text3d("PEDIDO", 0.20, mat("#20242d", 0.6), h, (0, 0.012, 0.36), 0.006); box((1.10, 0.006, 0.012), (0, 0.010, 0.29), mat("#20242d", 0.6), h, bevel=0)
    dr = drums(h, 3, 0.19, 0.28, 0.31, (0, 0.15, -0.10)); t1 = w("pide") + 0.05; K = []
    for n in range(20):
        a = n >= 10; j = n % 10; r = 0 if j < 4 else 1 if j < 7 else 2 if j < 9 else 3; k = j - (0, 4, 7, 9)[r]; m = 4 - r; x = (-0.50 if a else 0.50) + 0.215 * ((m - 1) / 2 - k); K.append((carton(None, (x, 0.42, -0.95 + 0.202 * r), 0.20, "#e0653f" if a else "#c99a62", 0.05 * math.sin(n * 5)), 0.10 + 0.05 * j if not a else t1 + 0.05 + 0.055 * j))
        K[-1][0].location.z += 0.0

    @S.on
    def f(t):
        dr(100 + 100 * smooth((t - t1) / 0.55))
        for o, ta in K:
            grow(o, pop(t, ta, 0.3))
    S.camera((0, 0, -0.10), 5.8, (14, -9), (9, 8), lens=50); S.tag("QUIERE 100", lambda t: (0.50, 0.55, -0.93), w("quiere"), side=0, color="blanco", big=False, dy=0.14); S.tag("PIDE 200", lambda t: (-0.50, 0.55, -0.93), w("200") - 0.1, side=0, color="rojo", big=True, dy=0.14)


def c7(S, T, P, w):   # el mismo anaquel: vacio... y luego sobra por todos lados
    stage(S, "vino", 1.6); S.floor_ob.location.z = -1.0; g, Z = shelf(None, 1.62, 1.62, 3, (0, -0.25, -1.0)); K = []; t1 = w("luego") - 0.10; import random
    r = random.Random(8); n = 0
    for z in range(3):
        for i in range(4):
            K.append((pack(None, (0.555 - 0.37 * i, -0.18, -1.0 + Z[z]), 0.80, COL[(z + 2 * i) % 5]), t1 + 0.03 * n, 0.80)); n += 1
    for z, (m, y) in enumerate(((5, 0.36), (4, 0.36))):
        for i in range(m):
            K.append((carton(None, (0.33 * ((m - 1) / 2 - i) + r.uniform(-0.01, 0.01), y, -1.0 + 0.305 * z), 0.30, "#c99a62", r.uniform(-0.1, 0.1)), t1 + 0.03 * n, 1.0)); n += 1
    for x, z in ((1.02, 0), (-1.02, 0), (1.02, 1), (-1.02, 1), (1.02, 2), (-1.02, 2)):
        K.append((carton(None, (x * 0.99 , 0.0, -1.0 + 0.305 * z), 0.30, "#d1a56e", r.uniform(-0.1, 0.1)), t1 + 0.03 * n, 1.0)); n += 1
    e = empty("letrero", None, (0, 0.10, -1.0 + Z[1] + 0.20)); box((1.02, 0.03, 0.30), (0, 0, 0), mat("rojo", 0.4), e, bevel=0.03); text3d("AGOTADO", 0.17, mat("blanco", 0.5), e, (0, 0.018, 0), 0.008)

    @S.on
    def f(t):
        for o, ta, s in K:
            o.scale = (max(0.001, s * pop(t, ta, 0.3)),) * 3; hid(o, t < ta)
        grow(e, 1 - smooth((t - t1 + 0.12) / 0.14)); hid(e, t > t1 + 0.02); e.rotation_euler = (0, 0.06 * math.sin(7 * t), 0)
    S.camera((0, 0, -0.10), 5.7, (12, -10), (9, 9), lens=50); S.tag("SOBRA DE TODO", lambda t: (0, 0.55, -0.72), w("sobra"), side=0, big=True, dy=0.13)


def tienda(parent=None, at=(0, 0, 0), s=1.0, c="crema", aw="rojo"):
    """tienda de barrio: vitrina, puerta y toldo a rayas. Frente a +Y, 1.0 de ancho."""
    g = empty("tienda", parent, at); g.scale = (s,) * 3; box((1.0, 0.62, 0.86), (0, 0, 0.43), mat(c, 0.7), g, bevel=0.012); box((1.06, 0.68, 0.07), (0, 0, 0.89), mat("#6b4a33", 0.6), g, bevel=0.012); box((0.54, 0.02, 0.34), (0.16, 0.312, 0.30), mat("#ffe2a0", 0.3, emit=0.9), g, bevel=0.006); [box((0.10, 0.03, 0.10 + 0.04 * (k % 2)), (0.34 - 0.12 * k, 0.325, 0.19 + 0.02 * (k % 2)), mat(COL[k], 0.5), g, bevel=0.01) for k in range(4)]; box((0.58, 0.05, 0.03), (0.16, 0.325, 0.12), mat("#6b4a33", 0.6), g, bevel=0.005); box((0.22, 0.02, 0.46), (-0.32, 0.312, 0.23), mat("#3f6f8f", 0.3, coat=0.6), g, bevel=0.006); ball(0.015, (-0.24, 0.33, 0.23), mat("laton", 0.3, 0.8), g, low=True)
    for k in range(8):
        x = 0.49 - 0.14 * k; mesh("toldo", [(x + 0.07, 0.31, 0.68), (x - 0.07, 0.31, 0.68), (x - 0.07, 0.56, 0.54), (x + 0.07, 0.56, 0.54), (x + 0.07, 0.56, 0.49), (x - 0.07, 0.56, 0.49)], [(0, 3, 2, 1), (3, 4, 5, 2)], mat(aw if k % 2 == 0 else "blanco", 0.6), g)
    box((0.62, 0.03, 0.15), (0, 0.325, 0.79), mat("#20242d", 0.5), g, bevel=0.012); text3d("TIENDA", 0.105, mat("amarillo", 0.4, emit=0.6), g, (0, 0.342, 0.79), 0.006); return g


def c8(S, T, P, w):   # las ventas reales viajan de la caja de la tienda a la fabrica
    stage(S, "verde", 1.7); S.floor_ob.location.z = -0.95; box((2.5, 1.0, 0.10), (0, 0, -0.90), mat("#2b3550", 0.5, coat=0.2), None, bevel=0.03); tienda(None, (0.60, 0, -0.85), 0.92); g, B = factory(None, (-0.60, 0, -0.85), 0.60); hum = [Smoke((-0.60 + b[0] * 0.60, b[1] * 0.60, -0.85 + b[2] * 0.60), None, 6, 0.040) for b in B]; n = 60
    P_ = [Vector((lerp(0.60, -0.60, k / n), 0.30, lerp(0.02, -0.30, k / n) + 0.42 * math.sin(math.pi * k / n))) for k in range(n + 1)]; r = ribbon([tuple(p) for p in P_], 0.012, mat("amarillo", 0.4, emit=1.2)); t0 = w("comparta") - 0.30; D = []
    for k in range(6):
        e = empty("dato"); box((0.17, 0.02, 0.21), (0, 0, 0), mat("#fbf8ef", 0.8, emit=0.25), e, bevel=0.006); [box((0.028, 0.026, h), (0.045 - 0.045 * j, 0.004, -0.075 + h / 2), mat("verde", 0.5), e, bevel=0) for j, h in enumerate((0.10, 0.115, 0.105))]; D.append(e)

    @S.on
    def f(t):
        r(max(0.001, cl((t - t0) / 0.6)))
        for h in hum:
            h(t, 0.4, 0.40); [hid(o, False) for o in h.o]
        for k, e in enumerate(D):
            u = (t - t0 - 0.25 - 0.24 * k) / 1.15; v = u % 1 if u > 0 else 0; i = min(n - 1, int(v * n)); e.location = P_[i].lerp(P_[i + 1], v * n - i) + Vector((0, 0.05, 0)); hid(e, u <= 0); grow(e, min(1, 6 * v, 6 * (1 - v)))
    S.camera((0, 0, -0.15), 6.3, (12, -9), (12, 11), lens=50); S.tag("VENTAS REALES", lambda t: (0, 0.52, -0.92), w("ventas") - 0.1, side=0, big=True, color="verde", dy=0.15)


def bucle(S, T, P, w):
    toma(S, -T, T)
