"""nf27: el mito de Gillette. Cantidades exactas y a escala, de R. Picker, "The Razors-and-Blades Myth(s)", U. Chicago Law Review 78 (2011):
51 rasuradoras en 1903; $5 contra $1; un tercio del sueldo semanal; 2,090,616 juegos en 1920 y 4,248,069 en 1921. Objetos sin marca."""
from scenes import *  # noqa: F403
from parts import *  # noqa: F403
import world as W

ORO = "#e3b04b"


def hid(o, h):
    o.hide_render = h
    for c in o.children_recursive:
        c.hide_render = h


def disco(r, z, h=0.10, parent=None, c="#20242d"):
    return cyl(r, h, (0, 0, z - h / 2), mat(c, 0.35, 0.3), parent, "z", 80, 0.015)


def e0(S, T, P, w):   # sale de una caja de regalo... y le cae el sello de MITO
    stage(S, "vino", 1.6); S.floor_ob.location.z = -0.95; g, tp = gift(None, (0, 0, -0.95), 0.92, "#2f7de1", "amarillo"); r = razor(None, (0, 0, -0.9), 1.05); t0 = w("regalaba") - 0.35; t1 = w("mito") - 0.10
    s = empty("sello", None, (0, 0.85, -0.10), (0, -0.16, 0)); box((1.25, 0.05, 0.46), (0, 0, 0), mat("rojo", 0.4), s, bevel=0.04); box((1.16, 0.06, 0.37), (0, 0.002, 0), mat("crema", 0.6), s, bevel=0.02); text3d("MITO", 0.33, mat("rojo", 0.5), s, (0, 0.036, -0.005), 0.012)

    @S.on
    def f(t):
        k = smooth((t - t0) / 0.9); tp.location = (0.98 * k, -0.62 * k, 0.62 + 0.75 * math.sin(math.pi * min(1, k)) * 0.75 + 0.18 * k); tp.rotation_euler = (0, 1.0 * k, 0.2 * k); q = smooth((t - t0 - 0.25) / 1.0); r.location.z = lerp(-0.90, -0.18, q) + 0.02 * math.sin(2 * t) * q; grow(r, lerp(0.42, 1.05, smooth(q / 0.8))); r.rotation_euler = (0, 0, 0.5 * math.sin(0.9 * (t - t0)) * q); hid(r, t < t0)
        u = cl((t - t1) / 0.13); s.location.y = lerp(3.2, 0.85, u); hid(s, u <= 0)
    S.camera((0, 0, -0.02), 6.0, (14, -8), (12, 10), lens=50); S.tag("¿GRATIS?", lambda t: (0, 0.5, -0.62), w("regalaba"), t1=t1, side=0, big=True, color="amarillo", dy=0.17)


def e1(S, T, P, w):   # 51 rasuradoras exactas en tres gradas de 17
    stage(S, "petroleo", 1.7); S.floor_ob.location.z = -0.95; base = razor(None, (0, 0, 0), 0.42); t0 = w("vendio") - 0.3; t1 = w("51"); K = []
    for j in range(3):
        box((2.12, 0.34, 0.24 * (j + 1)), (0, 0.34 - 0.34 * j, -0.95 + 0.12 * (j + 1)), mat(("#e9dfc8", "#dccfb2", "#cfc09f")[j], 0.6), None, bevel=0.012)
        for i in range(17):
            o = clone(base); o.location = (0.96 - 0.12 * i, 0.34 - 0.34 * j, -0.95 + 0.24 * (j + 1)); o.rotation_euler = (0, 0, 1.25); K.append(o)
    hid(base, True); [box((0.035, 0.035, 1.35), (x, -0.62, -0.20), steel("hierro"), None, bevel=0.006) for x in (-0.22, 0.22)]; dr = drums(None, 2, 0.15, 0.21, 0.235, (0, -0.55, 0.62)); n = len(K); assert n == 51

    @S.on
    def f(t):
        k = cl((t - t0) / (t1 - t0)) * n; dr(min(51, math.floor(k) if k < n else 51))
        for i, o in enumerate(K):
            ta = t0 + (t1 - t0) * i / n; q = pop(t, ta, 0.3); o.scale = (max(0.001, 0.42 * q),) * 3
    S.camera((0, 0, -0.12), 6.1, (14, -8), (14, 12), lens=50); S.tag("AÑO 1903", lambda t: (0, 0.52, -0.80), w("1903"), t1=t0 + 0.2, side=0, big=True, color="blanco", dy=0.15); S.tag("SOLO 51", lambda t: (0, 0.52, -0.80), w("51"), side=0, big=True, dy=0.15)


def dibujo(p, k=1.0, at=(0, 0, 0), c="#2c4a7a"):
    """plano de la rasuradora en linea fina, de pie en XZ."""
    g = empty("plano", p, at); g.scale = (k,) * 3; m = mat(c, 0.7); L = lambda q, r=0.006, cl_=False: tube([(x, 0, z) for x, z in q], r, m, g, closed=cl_, smooth_path=False, n=2)
    L([(-0.05, 0), (-0.05, 0.50), (-0.025, 0.56), (-0.025, 0.72), (0.025, 0.72), (0.025, 0.56), (0.05, 0.50), (0.05, 0)], cl_=True); L([(-0.22, 0.72), (0.22, 0.72), (0.22, 0.75), (0.15, 0.80), (-0.15, 0.80), (-0.22, 0.75)], cl_=True); L([(-0.24, 0.745), (0.24, 0.745)], 0.005)
    for z in (0.08, 0.16, 0.24, 0.32, 0.40):
        L([(-0.05, z), (0.05, z + 0.05)], 0.004)
    return g


def e2(S, T, P, w):   # la patente recibe su sello
    stage(S, "azul", 1.6); S.floor_ob.location.z = -0.935; h = empty("hoja", None, (0, 0, -0.03), (-0.10, 0, 0)); box((1.36, 0.04, 1.80), (0, -0.03, 0), mat("madera", 0.5, coat=0.3), h, bevel=0.03); box((1.20, 0.012, 1.64), (0, 0, 0), mat("#fbf4e0", 0.85), h, bevel=0.004); ink = mat("#20304d", 0.7); text3d("PATENTE", 0.19, ink, h, (0, 0.010, 0.62), 0.006); box((0.98, 0.006, 0.010), (0, 0.008, 0.49), ink, h, bevel=0)
    d = dibujo(h, 0.92, (0.24, 0.012, -0.36)); bl = blade(h, (-0.27, 0.014, 0.23), 0.44, "#8fa3bf"); [box((a, 0.006, 0.014), (-0.27 - (0.46 - a) / 2 * 0 + (0.46 - a) / 2, 0.008, 0.0 - 0.07 * k), mat("#8a93a5", 0.8), h, bevel=0) for k, a in enumerate((0.46, 0.46, 0.40, 0.46, 0.28))]
    t0 = w("patente") + 0.05; ce = empty("cera", h, (-0.27, 0.012, -0.56)); lathe([(0.0, 0.0), (0.15, 0.0), (0.165, 0.012), (0.15, 0.030), (0.12, 0.032), (0.115, 0.022), (0.0, 0.022)], mat("rojo", 0.35, coat=0.6), ce, 48, closed=False); [mesh("cinta", [(x, 0.002, -0.10), (x + 0.075, 0.002, -0.10), (x + 0.075 + sx, 0.002, -0.33), (x + 0.0375 + sx, 0.002, -0.28), (x + sx, 0.002, -0.33)], [(0, 1, 2, 3, 4)], mat("#b3202a", 0.6), ce) for x, sx in ((-0.10, -0.04), (0.025, 0.04))]; s5 = [(0.075 * (1 if k % 2 == 0 else 0.42) * math.sin(math.pi * k / 5), 0.075 * (1 if k % 2 == 0 else 0.42) * math.cos(math.pi * k / 5)) for k in range(10)]; plate([s5], 0.012, mat("#ff8088", 0.4), ce, 0, at=(0, 0.026, 0))
    st = empty("timbre", h); lathe([(0.0, 0.0), (0.12, 0.0), (0.125, 0.05), (0.05, 0.09), (0.045, 0.20), (0.075, 0.30), (0.085, 0.38), (0.05, 0.45), (0.0, 0.46)], mat("madera", 0.35, coat=0.6), st, 40, closed=False)

    @S.on
    def f(t):
        k = smooth((t - t0 + 0.55) / 0.5); b = smooth((t - t0 - 0.12) / 0.6); st.location = (-0.27 - 0.75 * b, 0.045 + 1.1 * (1 - k) + 0.75 * b, -0.56 + 0.45 * (1 - k) - 0.35 * b); hid(st, k <= 0 or b >= 1); hid(ce, t < t0 - 0.05)
    S.camera((0, 0, -0.02), 5.9, (15, -9), (5, 6), lens=50); S.tag("NOVIEMBRE DE 1904", lambda t: (0, 0.1, 0.95), w("noviembre"), side=0, big=True, dy=0.03)


def e3(S, T, P, w):   # escudo: las copias rebotan durante 17 años
    stage(S, "morado", 1.6); S.floor_ob.location.z = -0.98; disco(0.62, -0.62, 0.12); cyl(0.40, 0.30, (0, 0, -0.83), mat("#20242d", 0.35, 0.3), None, "z", 60, 0.02); razor(None, (0, 0, -0.62), 1.08); sh = ball(0.88, (0, 0, -0.08), mat("#8fd0ff", 0.05, alpha=0.20, coat=1.0, emit=0.15)); sh.scale = (0.82, 0.82, 0.88); t0 = w("bloquear") - 0.15; B = []
    for i, c in enumerate(("#e5383b", "#3fb56b", "#ff7a1a", "#ffc233", "#e5383b", "#3fb56b")):
        sg = 1 if i % 2 else -1; B.append((blade(None, (0, 0, 0), 0.34, c), sg, (0.42, -0.25, 0.10, -0.48, 0.30, -0.10)[i], t0 + 0.33 * i))
    dr = drums(None, 2, 0.13, 0.19, 0.21, (0, 0.72, -0.82))

    @S.on
    def f(t):
        dr(min(17, 17 * cl((t - 0.3) / (w("bloquear") + 0.6))))
        R = 0.0
        for o, sg, z, ta in B:
            u = (t - ta) / 0.45; x0, xh = 1.9, 0.74 + 0.10; hid(o, u <= 0)
            if u < 1:
                o.location = (sg * lerp(x0, xh, cl(u)), 0.25, z + 0.10 * (1 - cl(u))); o.rotation_euler = (0, 3 * u, 0.4 * sg)
            else:
                v = (u - 1) * 0.45; o.location = (sg * (xh + 1.5 * v), 0.25 + 0.4 * v, z + 1.0 * v - 2.6 * v * v); o.rotation_euler = (2 * v, 3 + 9 * v, 0.4 * sg); R = max(R, math.exp(-7 * v))
        sh.scale = (0.82 + 0.02 * R, 0.82 + 0.02 * R, 0.88 + 0.02 * R)
    S.camera((0, 0, -0.10), 5.9, (12, -8), (8, 8), lens=50); S.tag("17 AÑOS SIN COPIAS", lambda t: (0, 0, 0.72), w("17") + 0.2, side=0, big=True)


def e4(S, T, P, w):   # $5 contra $1
    stage(S, "verde", 1.6); S.floor_ob.location.z = -0.95; t0, t1 = w("5") - 0.55, w("costaba") - 0.05
    for x, h, c in ((0.52, 0.34, "#f1ead9"), (-0.52, 0.34, "#f1ead9")):
        box((0.92, 0.80, h), (x, 0, -0.95 + h / 2), mat(c, 0.55), None, bevel=0.03)
    z = -0.61; r1 = razor(None, (0.74, -0.05, z), 1.05); r2 = razor(None, (-0.30, -0.05, z), 0.86, "#aab2bd", "#3a6ea5", rival=True); L = pile(5, None, (0.28, 0.12, z), 0.155, 0.075); M_ = pile(1, None, (-0.72, 0.12, z), 0.155, 0.075); q = w("rival") - 0.35

    @S.on
    def f(t):
        for A, ta in ((L, t0), (M_, t1)):
            for k, (o, p, _) in enumerate(A):
                u = cl((t - ta - 0.10 * k) / 0.30); o.location = (p.x, p.y, p.z + 1.8 * (1 - u * u)); hid(o, u <= 0)
        g = pop(t, q, 0.4); r2.scale = (max(0.001, 0.86 * g),) * 3; r1.rotation_euler = (0, 0, 0.35 + 0.15 * math.sin(t)); r2.rotation_euler = (0, 0, -0.30)
    S.camera((0, 0, -0.18), 5.9, (12, -8), (9, 9), lens=50); S.tag("$5", lambda t: (0.52, 0.42, -0.80), t0 + 0.5, side=0, big=True, dy=0.14); S.tag("RIVAL: $1", lambda t: (-0.52, 0.42, -0.80), t1 + 0.1, side=0, big=True, color="azul", dy=0.14)


def e5(S, T, P, w):   # tres partes iguales del sueldo semanal; una se va
    stage(S, "tierra", 1.5); S.floor_ob.location.z = -0.70; box((1.95, 0.85, 0.08), (0, 0, -0.66), mat("#20242d", 0.35, 0.3), None, bevel=0.03); C = []; t0 = w("tercio") - 0.25
    for i, x in enumerate((0.58, 0.02, -0.54)):
        g = empty("pila", None, (x, 0, -0.62)); pile(5, g, (0, 0, 0), 0.24, 0.105); C.append(g)
    e = empty("sobre", None, (0, -0.32, -0.62)); box((1.70, 0.06, 0.98), (0, 0, 0.49), mat("#d9b98a", 0.8), e, bevel=0.01); mesh("solapa", [(-0.85, 0.033, 0.98), (0.85, 0.033, 0.98), (0, 0.033, 0.62)], [(0, 1, 2)], mat("#c7a372", 0.8), e); text3d("SUELDO DE LA SEMANA", 0.115, mat("#5a3a1c", 0.7), e, (0, 0.040, 0.86), 0.004) if False else None
    a = empty("aro", C[2], (0, 0, 0.0)); [lathe([(0.255, -0.012), (0.285, -0.012), (0.285, 0.012), (0.255, 0.012)], mat("naranja", 0.3, emit=2.0), a, 56, at=(0, 0, z), rot=(math.pi / 2, 0, 0)) for z in (0.01, 0.525)]

    @S.on
    def f(t):
        k = smooth((t - t0) / 0.55); C[2].location = (-0.54, 0.42 * k, -0.62 + 0.30 * k); grow(a, pop(t, t0 + 0.1, 0.35))
    S.camera((0, 0, -0.18), 5.5, (12, -4), (14, 12), lens=50); S.tag("1/3 DEL SUELDO SEMANAL", lambda t: (-0.1, 0.45, -0.66), w("tercio"), side=0, big=True, dy=0.14)


def e6(S, T, P, w):   # catalogo antiguo bajo la lupa
    stage(S, "grafito", 1.5); S.floor_ob.location.z = -0.75; box((3.4, 2.2, 0.12), (0, 0, -0.69), mat("madera", 0.45, coat=0.3), None, bevel=0.03); b = empty("libro", None, (0, 0.05, -0.16), (-0.72, 0, 0)); [box((0.05, 0.30, 0.62), (x, -0.28, -0.42), mat("madera", 0.5, coat=0.3), None, bevel=0.01) for x in (-0.5, 0.5)]; box((1.7, 0.12, 0.06), (0, 0.60, -0.62), mat("madera", 0.5, coat=0.3), None, bevel=0.012); pg = mat("#f7ecd2", 0.85); ink = mat("#3a3226", 0.8); box((1.90, 1.32, 0.05), (0, 0, -0.02), mat("#7d2f2f", 0.6), b, bevel=0.015)
    for q in (-1, 1):
        V = []; n = 14
        for k in range(n + 1):
            u = k / n; x = q * (0.012 + 0.90 * u); z = 0.02 + 0.10 * math.sin(math.pi * min(1, u * 1.0) ** 0.6) * (1 - 0.35 * u); V += [(x, -0.62, z), (x, 0.62, z)]
        mesh("pagina", V + [(x, y, 0.0) for x, y, _ in V], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)] + [(2 * n + 2 + 2 * k, 2 * n + 2 + 2 * k + 1, 2 * k + 1, 2 * k) for k in range(n + 1)][:0] + [(2 * k + 1, 2 * n + 2 + 2 * k + 1, 2 * n + 2 + 2 * k + 3, 2 * k + 3) for k in range(n)], pg, b, sm=True)
    zt = 0.128
    for q in (-1, 1):          # texto e ilustraciones acostados en la pagina
        e = empty("pag", b, (q * 0.47, 0.0, zt - 0.012), (0, 0.02 * q, 0)); text3d("CATÁLOGO" if q > 0 else "ANUNCIOS", 0.095, ink, e, (0, -0.50, 0.0), 0.004, flat=True)
        for i in range(2):
            y = -0.17 + 0.46 * i; box((0.70, 0.36, 0.004), (0, y, -0.002), mat("#eadbb6", 0.85), e, bevel=0); d = razor(e, (0.24, y + 0.15, 0.02), 0.30) if (q + i) % 2 else razor(e, (0.24, y + 0.15, 0.02), 0.30, "#aab2bd", "#3a6ea5", rival=True); d.rotation_euler = (math.pi / 2, 0, 0); [box((0.32 - 0.05 * (k % 2), 0.018, 0.004), (-0.12, y - 0.11 + 0.05 * k, 0.002), mat("#8d7f63", 0.9), e, bevel=0) for k in range(3)]; text3d("$5.00" if (q + i) % 2 else "$1.00", 0.095, mat("rojo", 0.6), e, (-0.13, y + 0.10, 0.002), 0.004, flat=True)
    l = magnifier(None, 0.24); l.rotation_euler = (0.85 - 0.0, 0, 0)

    @S.on
    def f(t):
        k = smooth((t - 0.2) / (T - 0.6)); u = -0.10 + 0.36 * math.sin(math.pi * k); l.location = Vector((lerp(0.62, -0.30, k), 0.05, -0.16)) + Vector((0, 0.75 * u + 0.66 * 0.30, -0.66 * u + 0.75 * 0.30))
    S.camera((0, 0.05, -0.20), 5.9, (12, -8), (16, 17), lens=50); S.tag("RANDAL PICKER", lambda t: (0, -0.35, 0.36), w("randal"), side=0, big=True, dy=0.0); S.tag("UNIV. DE CHICAGO", lambda t: (0, 1.05, -0.65), w("chicago"), side=0, color="blanco", dy=0.13)


def e7(S, T, P, w):   # se abre el candado y aparecen fabricas de cuchillas
    stage(S, "petroleo", 1.7); S.floor_ob.location.z = -0.95; g, ab = padlock(None, (0, -0.35, 0.28), 0.95); t0, t1 = w("vencio") - 0.05, w("cualquiera") - 0.2; F, hum, B = [], [], []
    text3d("1904", 0.15, mat("#5a3d10", 0.5), g, (0.24, 0.185, 0.0), 0.01) if False else None
    for i, (x, c) in enumerate(((0.72, "#b5543f"), (0.0, "#3a6ea5"), (-0.72, "#4b8f5c"))):
        q, bo = factory(None, (x, 0.35, -0.95), 0.40, c); F.append((q, t1 + 0.25 * i)); hum.append(Smoke((x + bo[0][0] * 0.40, 0.35 + bo[0][1] * 0.40, -0.95 + bo[0][2] * 0.40), None, 5, 0.030))
        for k in range(3):
            B.append((blade(None, (0, 0, 0), 0.22, ("#ff7a5c", "#7db4ff", "#86d99a")[i]), x, t1 + 0.25 * i + 0.35 + 0.42 * k, k, i))

    @S.on
    def f(t):
        ab(cl((t - t0) / 0.7)); g.location.z = 0.28 + 0.02 * math.sin(2 * t); g.rotation_euler = (0, 0.05 * math.sin(26 * (t - t0)) * math.exp(-5 * max(0, t - t0)) * (t > t0), 0)
        for q, ta in F:
            grow(q, 0.40 * pop(t, ta, 0.45))
        for (q, ta), h in zip(F, hum):
            h(t, 0.5, 0.45); [hid(o, t < ta + 0.4) for o in h.o]
        for o, x, ta, k, i in B:
            u = max(0.0, t - ta); hid(o, u <= 0); z = -0.62 + 1.55 * u - 1.5 * u * u; zf = -0.935 + 0.012 * k; a = cl(u / 1.15); o.location = (x + (0.16 - 0.16 * k) * a, 0.55 + 0.30 * a + 0.02 * k, max(zf, z)) ; o.rotation_euler = (-math.pi / 2 * smooth(u / 0.95), 0, 0.5 * math.sin(k + i) * a)
    S.camera((0, 0, -0.08), 6.3, (13, -8), (10, 10), lens=50); S.tag("1921: SIN PATENTE", lambda t: (0, 1.0, -0.95), w("vencio"), side=0, big=True, dy=0.15)


def e8(S, T, P, w):   # la etiqueta cambia de $5 a $1
    stage(S, "vino", 1.5); S.floor_ob.location.z = -0.98; disco(0.60, -0.86, 0.12); r = razor(None, (0.30, 0, -0.86), 1.55, ORO, ORO); r.rotation_euler = (0, 0, 0.5); h = empty("cuelga", None, (-0.02, 0.32, 0.12)); q = empty("gira", h, (-0.42, 0, -0.22)); a, _ = tag(q, "", "crema", (0, 0, 0), 1.15); a.rotation_euler = (0, 0.28, 0); A = text3d("$5", 0.34, mat("#20242d", 0.5), a, (-0.08, 0.020, 0), 0.010); D = empty("dorso", a, (0, 0, 0), (0, 0, 0)); B = text3d("$1", 0.34, mat("rojo", 0.5), D, (-0.08, 0.020, 0), 0.010); tube([(0.02, -0.12, 0.26), (0.0, 0.0, 0.10), (0.04, 0.02, -0.10)], 0.007, mat("madera", 0.7), h) if False else None; t0 = w("1") - 0.45
    tube([(0.30, 0.06, 0.15), (0.22, 0.22, 0.05), (0.05, 0.30, -0.02), (0.035, 0.32, -0.075)], 0.008, mat("#e8d3a8", 0.7))

    @S.on
    def f(t):
        k = smooth((t - t0) / 0.45); g = math.cos(math.pi * k); a.scale = (1.15, 1.15, max(0.03, abs(g)) * 1.15); hid(A, k > 0.5); hid(D, k <= 0.5); q.rotation_euler = (0, 0.05 * math.sin(3 * t), 0)
    S.camera((-0.10, 0, -0.10), 6.1, (12, -4), (6, 6), lens=50); S.tag("MODELO ANTIGUO", lambda t: (0.30, 0.35, -0.80), w("modelo"), side=0, big=True, color="amarillo", dy=0.13)


def e9(S, T, P, w):   # 21 cajas contra 42: 1 caja = 100 mil rasuradoras
    stage(S, "azul", 1.7); S.floor_ob.location.z = -0.98; K = []; s = 0.165; t0 = 0.05
    for n, x, tt in ((21, 0.52, t0), (42, -0.52, w("doble") - 0.45)):
        box((0.72, 0.62, 0.06), (x, 0, -0.95), mat("#20242d", 0.35, 0.3), None, bevel=0.015)
        for i in range(n):
            q = i // 6; c = i % 6 if True else 0; o = carton(None, (x + 0.17 * (1 - c % 3), 0.085 - 0.17 * (c // 3), -0.92 + s * 1.01 * q), s, "#d9a35e" if x > 0 else "#f08a3a", 0.05 * math.sin(i * 7)); K.append((o, o.location.z, tt + 0.028 * i))

    @S.on
    def f(t):
        for o, z, ta in K:
            u = cl((t - ta) / 0.25); o.location.z = z + 1.6 * (1 - u * u); hid(o, u <= 0)
    S.camera((0, 0, -0.20), 5.9, (14, -4), (10, 10), lens=50); S.tag("1920: 2.1 M", lambda t: (0.52, 0.35, -0.95), 0.35, side=0, color="blanco", dy=0.13); S.tag("1921: 4.2 M", lambda t: (-0.52, 0.35, -0.95), w("rasuradoras") - 0.1, side=0, color="naranja", dy=0.13); S.tag("EL DOBLE", lambda t: (-0.52, 0, 0.36), w("rasuradoras") + 0.2, side=0, big=True)


def e10(S, T, P, w):   # ajedrez: el rey se mueve cuando lo rodean
    stage(S, "tierra", 1.7); S.floor_ob.location.z = -0.80; c = 0.33; n = 6; box((n * c + 0.18, n * c + 0.18, 0.12), (0, 0, -0.70), mat("#4a2e1c", 0.4, coat=0.5), None, bevel=0.02); X = lambda i, j: ((i - 2.5) * c, (j - 2.5) * c)
    for i in range(n):
        for j in range(n):
            x, y = X(i, j); box((c, c, 0.02), (x, y, -0.63), mat("#f0e2c4" if (i + j) % 2 else "#8a5a34", 0.35, coat=0.5), None, bevel=0.002)
    k = pawn(None, (0, 0, 0), 1.05, "#d9dee6", king=True); t0, t1 = w("movio") - 0.15, w("llego") - 0.1; R = []
    for m, (a, b, col) in enumerate((((1, 5), (1, 4), "rojo"), ((3, 5), (3, 4), "verde"), ((2, 5), (2, 4), "azul"), ((0, 2), (1, 2), "naranja"), ((5, 5), (4, 5), "morado"))):
        R.append((pawn(None, (0, 0, 0), 0.95, col), a, b, 0.35 + 0.33 * m))
    z = -0.62; a0, a1 = X(2, 3), X(3, 2)

    @S.on
    def f(t):
        u = smooth((t - t0) / 0.6); k.location = (lerp(a0[0], a1[0], u), lerp(a0[1], a1[1], u), z + 0.14 * math.sin(math.pi * u))
        for o, a, b, ta in R:
            v = smooth((t - ta) / 0.4); p, q = X(*a), X(*b); o.location = (lerp(p[0], q[0], v), lerp(p[1], q[1], v), z + 0.07 * math.sin(math.pi * v))
    S.camera((0, 0, -0.40), 7.0, (16, -8), (30, 28), lens=50); S.tag("SE MOVIÓ", lambda t: Vector(k.location) + Vector((0, 0, 0.95)), w("movio"), side=0, big=True); S.tag("COMPETENCIA", lambda t: (0, 0.9, -0.62), w("competencia") - 0.1, side=0, color="rojo", dy=0.13)


def e11(S, T, P, w):   # del candado roto brota una planta
    stage(S, "verde", 1.5); S.floor_ob.location.z = -0.85; lathe([(0.0, 0.0), (0.80, 0.0), (0.74, 0.10), (0.45, 0.20), (0.0, 0.24)], mat("#6b4a33", 0.95), None, 60, at=(0, 0, -0.85), rot=(math.pi / 2, 0, 0), closed=False); g, ab = padlock(None, (0.0, 0.08, -0.42), 0.62); ab(1.0); g.rotation_euler = (-0.12, 0.10, 0); t0 = w("estrategia") - 0.6; n = 26; m = mat("#4da35a", 0.55, coat=0.3); C = [(-0.02 - 0.10 * math.sin(2.6 * k / n), 0.02, -0.28 + 1.05 * k / n) for k in range(n + 1)]; st = W.ribbon(C, 0.026, m); H = []
    for k, sg in ((9, 1), (13, -1), (17, 1), (21, -1), (25, 1), (26, -1)):
        e = empty("hoja", None, C[k], (0, -0.55 * sg if k < 25 else -0.95 * sg, 0)); q = 0.40 * (1.15 - 0.020 * k); V = []
        for j in range(9):
            u = j / 8; hw = 0.24 * math.sin(math.pi * u ** 0.8) * q; V += [(sg * u * q, -hw, 0.06 * math.sin(math.pi * u) * q), (sg * u * q, 0, 0.16 * math.sin(math.pi * u) * q - 0.03 * q), (sg * u * q, hw, 0.06 * math.sin(math.pi * u) * q)]
        mesh("hoja", V, [(3 * j + a, 3 * j + a + 1, 3 * j + a + 4, 3 * j + a + 3) for j in range(8) for a in (0, 1)], mat("#7fd06a", 0.5, coat=0.3), e, sm=True).rotation_euler = (0.55, 0, 0); H.append((e, k / n))
    co = coin(0.17, 0.045, None, (C[-1][0], 0.02, C[-1][2] + 0.18), "$"); co.rotation_euler = (math.pi / 2, 0, math.pi) if False else (-math.pi / 2, 0, 0)

    @S.on
    def f(t):
        k = smooth((t - t0) / 1.7); st(max(0.001, k))
        for e, a in H:
            grow(e, smooth((k - a * 0.92) / 0.10))
        q = pop(t, t0 + 1.65, 0.4); grow(co, q); co.rotation_euler = (-math.pi / 2, 0, 0.5 * math.sin(1.5 * t))
    S.camera((0, 0, -0.08), 5.6, (14, -10), (8, 8), lens=50); S.tag("NUEVA ESTRATEGIA", lambda t: (0, 0.7, -0.80), w("estrategia"), side=0, big=True, color="verde", dy=0.14)


def fin(S, T, P, w):   # impresora y cartuchos: lo caro es el repuesto
    stage(S, "morado", 1.6); S.floor_ob.location.z = -0.80; q = empty("todo"); cyl(1.02, 0.10, (0, 0, -0.73), mat("#20242d", 0.35, 0.3), q, "z", 90, 0.015); p, h = printer(q, (0.02, -0.36, -0.68), 0.92); [cartridge(q, (x, 0.50, -0.68), 0.80, c) for x, c in ((0.70, "#22b8cf"), (0.50, "#e64980"), (0.30, "#ffd43b"))]; razor(q, (-0.62, 0.22, -0.68), 0.86); b = blade(q, (-0.36, 0.60, -0.655), 0.34); b.rotation_euler = (-math.pi / 2 + 0.0, 0, 0.3)
    S.on(lambda t: (setattr(q, "rotation_euler", (0, 0, math.radians(-16 + 32 * t / T))), setattr(h.location, "y", 0.36 + 0.14 * smooth((t - 0.2) / 1.6)))); S.camera((0, 0, -0.20), 5.5, (0, 0), (15, 15), lens=50)
