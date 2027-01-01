"""Dibuja perfil.svg con las contribuciones reales de GitHub. Solo usa la librería estándar."""
import json
import math
import os
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

USUARIO = "PaulCopet"
WEB = "mi-portafolio-delta-sage.vercel.app"
AQUI = Path(__file__).parent
D = json.loads((AQUI / "datos.json").read_text(encoding="utf8"))

BLANCO, ROJO, TARJETA = "#fff", "#ff3b3b", "#1a1a1a"
MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()
DIAS = "LMMJVSD"

# Letras y números de puntos, en cuadrícula de 5 x 7
PUNTOS = {
    "0": ".###. #...# #...# #...# #...# #...# .###.",
    "1": "..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.",
    "2": ".###. #...# ....# ..##. .#... #.... #####",
    "3": ".###. #...# ....# ..##. ....# #...# .###.",
    "4": "...#. ..##. .#.#. #..#. ##### ...#. ...#.",
    "5": "##### #.... ####. ....# ....# #...# .###.",
    "6": ".###. #.... #.... ####. #...# #...# .###.",
    "7": "##### ....# ...#. ..#.. ..#.. ..#.. ..#..",
    "8": ".###. #...# #...# .###. #...# #...# .###.",
    "9": ".###. #...# #...# .#### ....# ....# .###.",
    "A": ".###. #...# #...# ##### #...# #...# #...#",
    "B": "####. #...# #...# ####. #...# #...# ####.",
    "C": ".###. #...# #.... #.... #.... #...# .###.",
    "D": "####. #...# #...# #...# #...# #...# ####.",
    "E": "##### #.... #.... ####. #.... #.... #####",
    "F": "##### #.... #.... ####. #.... #.... #....",
    "G": ".###. #...# #.... #.### #...# #...# .###.",
    "I": ".###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.",
    "J": "..### ...#. ...#. ...#. ...#. #..#. .##..",
    "L": "#.... #.... #.... #.... #.... #.... #####",
    "M": "#...# ##.## #.#.# #.#.# #...# #...# #...#",
    "N": "#...# ##..# #.#.# #..## #...# #...# #...#",
    "O": ".###. #...# #...# #...# #...# #...# .###.",
    "P": "####. #...# #...# ####. #.... #.... #....",
    "R": "####. #...# #...# ####. #.#.. #..#. #...#",
    "S": ".#### #.... #.... .###. ....# ....# ####.",
    "T": "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    "U": "#...# #...# #...# #...# #...# #...# .###.",
    "V": "#...# #...# #...# #...# #...# .#.#. ..#..",
    "Y": "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..",
}


def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def texto(s, x, arriba, tam, alto=None, peso=500, color=BLANCO, ancla="inicio"):
    """Texto convertido en trazos: se ve igual en cualquier equipo."""
    g = D["glifos"][str(peso)]
    alto = alto or tam * 1.302
    base = arriba + (alto - 1.302 * tam) / 2 + 0.992 * tam
    e = tam / 1000
    ancho = sum(g[c][0] for c in s) * e
    x -= {"inicio": 0, "centro": ancho / 2}[ancla]
    trazos, pos = [], 0
    for c in s:
        if g[c][1]:
            trazos.append(f'<path transform="translate({pos})" d="{g[c][1]}"/>')
        pos += g[c][0]
    return (f'<g transform="translate({n(x)} {n(base)}) scale({n4(e)} -{n4(e)})" '
            f'fill="{color}">{"".join(trazos)}</g>')


def n4(v):
    return f"{v:.4f}"


def en_puntos(s, paso, x0=0.0, y0=0.0):
    p = []
    for i, c in enumerate(s):
        for f, fila in enumerate(PUNTOS[c].split()):
            p += [f"M{n(x0 + (i * 6 + k) * paso)} {n(y0 + f * paso)}h0"
                  for k, v in enumerate(fila) if v == "#"]
    return "".join(p)


def linea(d, grosor, color=BLANCO, extra=""):
    return f'<path d="{d}" stroke="{color}" stroke-width="{grosor}" stroke-linecap="round" fill="none"{extra}/>'


def tarjeta(x, y, w, h, r=36):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{TARJETA}"/>'


def grupo(x, y, dentro):
    return f'<g transform="translate({n(x)} {n(y)})">{dentro}</g>'


def privado(x, y):
    candado = ('<path d="M3.5 7V4.5a3.5 3.5 0 0 1 7 0V7" fill="none" stroke="#ff8a80" stroke-width="2"/>'
               '<rect x="1" y="7" width="12" height="8.5" rx="2" fill="#ff8a80"/>')
    return grupo(x, y + 2, candado) + texto("Privado", x + 21, y, 16, 20, 700, "#ff8a80")


def retrato():
    filas = []
    for i, (retraso, tramos) in enumerate(D["retrato"]):
        if tramos:
            t = "".join(
                f'<tspan x="{n(42 + c * 4.8)}" textLength="{n(len(s) * 4.8)}" fill="{color}">'
                f'{s.replace("&", "&amp;").replace("<", "&lt;")}</tspan>'
                for c, color, s in tramos)
            filas.append(f'<text y="{n(50 + i * 8.4 + 6.7)}" class="r" style="animation-delay:{retraso}s">{t}</text>')
    return "".join(filas)


def dial(hoy):
    total = (date(hoy.year, 12, 31) - date(hoy.year, 1, 1)).days + 1
    actual = min(59, int(hoy.timetuple().tm_yday / total * 60))
    s = []
    for i in range(60):
        a = math.radians(i * 6)
        cx, cy = n(135 + 106 * math.sin(a)), n(125 - 106 * math.cos(a))
        if i == actual:
            s.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="{ROJO}" class="p"/>')
        else:
            s.append(f'<circle cx="{cx}" cy="{cy}" r="3.6" fill="{BLANCO if i < actual else "#444"}"/>')
    s.append(f'<g class="g"><circle cx="135" cy="35" r="4" fill="{ROJO}"/></g>')
    s.append(linea(en_puntos(f"{hoy.day:02d}", 9.5, 87.5, 72.75), 7.8))
    s.append(linea(en_puntos(MESES[hoy.month - 1].upper(), 5, 95, 152.5), 4.1, ROJO))
    return f'<g transform="translate(438 455) scale(.8)">{"".join(s)}</g>'


def semana(dias):
    s = []
    for i, (f, c) in enumerate(dias):
        x, lleno = 6.5 + 26 * i, min(c, 9)
        apagado = "".join(f"M{x} {110.5 - 13 * k}h0" for k in range(lleno, 9))
        prendido = "".join(f"M{x} {110.5 - 13 * k}h0" for k in range(lleno))
        if apagado:
            s.append(linea(apagado, 10, "#3a3a3a"))
        if prendido:
            s.append(linea(prendido, 10, BLANCO, f' class="v" style="animation-duration:{n(1.4 + .2 * i)}s"'))
        s.append(texto(DIAS[f.weekday()], x, 122, 16, None, 500, "#c9c9c9", "centro"))
    return grupo(671, 470, "".join(s))


def anual(semanas):
    """Una columna por semana. La altura usa raíz cuadrada para que se vean también las semanas suaves."""
    tope = max([t for _, t in semanas] + [1])
    mejor = max(i for i, (_, t) in enumerate(semanas) if t == max(v for _, v in semanas))
    s, ultimo_x = [], -99
    for i, (inicio, t) in enumerate(semanas):
        x = 7 + 14 * i
        alto = math.ceil(12 * math.sqrt(t / tope))
        apagado = "".join(f"M{x} {161 - 14 * k}h0" for k in range(alto, 12))
        prendido = "".join(f"M{x} {161 - 14 * k}h0" for k in range(alto))
        if apagado:
            s.append(linea(apagado, 10.5, "#333"))
        if prendido:
            s.append(linea(prendido, 10.5, ROJO if i == mejor else BLANCO,
                           f' class="b" style="animation-delay:{n((i - 53) * .17)}s"'))
        primero = next((d for d in (inicio + timedelta(k) for k in range(7)) if d.day == 1), None)
        if primero and x - ultimo_x > 40 and x < 720:
            s.append(texto(MESES[primero.month - 1], x - 6, 182, 16, None, 500, "#c9c9c9"))
            ultimo_x = x
    return grupo(69, 1516, "".join(s))


def dj_studio():
    lineas = ["App de escritorio en Rust para 9th Avenue, bar de rock en Cali: dos platos,",
              "motor de audio propio, mezcla automática y pedidos desde el celular"]
    return (tarjeta(24, 808, 832, 200)
            + f'<g transform="translate(60 848) scale(.1823) translate(-171 -182)">{linea(D["logo_dj"], 42)}</g>'
            + grupo(216, 838, linea(*D["fijos"]["dj"])) + privado(216, 891)
            + "".join(texto(l, 216, 923 + 26 * i, 17, 26) for i, l in enumerate(lineas)))


PROYECTOS = [
    (24, 1020, "Madera 3D", ["Muebles a la medida en 3D, con", "servidor MCP"]),
    (446, 1020, "Tecnicontrol", ["Gestión para una empresa de", "control de plagas"]),
    (24, 1222, "PROWCard", ["Páginas de enlaces para cada", "marca"]),
    (446, 1222, "PROWcar", ["SOAT, revisión y pico y placa en", "un enlace"]),
]


def proyecto(i, x, y, nombre, lineas):
    s = tarjeta(x, y, 410, 190) + grupo(x + 24, y + 26, linea(D["iconos"][i], 4.32))
    s += texto(nombre, x + 130.4, y + 26, 22, 27, 700) + privado(x + 130.4, y + 59)
    return s + "".join(texto(l, x + 130.4, y + 89 + 24 * k, 17, 24, 500, "#c9c9c9") for k, l in enumerate(lineas))


ESTILO = """
@font-face{font-family:M;src:url(data:font/woff2;base64,%s)}
.r{font:700 8px M,'JetBrains Mono',Consolas,monospace;white-space:pre;animation:escribe 18s linear infinite}
.p{animation:parpadea 1.6s steps(1) infinite}
.g{transform-origin:135px 125px;animation:gira 60s steps(60) infinite}
.v{animation:vibra 1.4s ease-in-out infinite alternate}
.b{animation:barre 9s linear infinite}
.c{animation:cinta 26s linear infinite}
@keyframes vibra{from{opacity:.62}to{opacity:1}}
@keyframes cinta{to{transform:translateX(-3136px)}}
@keyframes barre{0%%{opacity:.3}5%%,100%%{opacity:1}}
@keyframes gira{to{transform:rotate(360deg)}}
@keyframes parpadea{50%%{opacity:.15}}
@keyframes escribe{0%%,1%%{opacity:0}2%%,97%%{opacity:1}100%%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def dibujar(dias, hoy):
    """dias: lista de (fecha, contribuciones) en orden."""
    dias = [(f, c) for f, c in dias if f <= hoy]
    total, activos = sum(c for _, c in dias), sum(c > 0 for _, c in dias)
    siete = dias[-7:]
    por_semana = {}
    for f, c in dias:
        inicio = f - timedelta((f.weekday() + 1) % 7)  # las semanas de GitHub empiezan el domingo
        por_semana[inicio] = por_semana.get(inicio, 0) + c
    semanas = sorted(por_semana.items())[-53:]
    F = D["fijos"]
    ultimos = sum(c for _, c in siete)
    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="1860" viewBox="0 0 880 1860" role="img" '
        f'aria-label="Perfil de Jhan Paul Copete, desarrollador full stack en Cali, Colombia">',
        f"<style>{ESTILO % D['mono']}</style>",
        '<defs><clipPath id="k"><rect x="24" y="676" width="832" height="120" rx="60"/></clipPath></defs>',
        '<rect width="880" height="1860" rx="48"/>',
        tarjeta(24, 24, 410, 640), retrato(),
        tarjeta(446, 24, 410, 262),
        grupo(476, 58, linea(*F["nombre"])), grupo(476, 122.2, linea(*F["apellido"])),
        texto("Desarrollador full stack.", 476, 214, 21, 28), texto("Cali, Colombia", 476, 242, 21, 28),
        tarjeta(446, 298, 199, 136), linea(en_puntos(str(total), 7, 475.5, 327.5), 5.74),
        texto("aportes en un año", 472, 388, 17),
        tarjeta(657, 298, 199, 136), linea(en_puntos(str(activos), 7, 686.5, 327.5), 5.74),
        texto("días activos", 683, 388, 17),
        tarjeta(446, 446, 199, 218, 99.5), dial(hoy),
        tarjeta(657, 446, 199, 218), semana(siete),
        texto(f"{ultimos} aportes en 7 días", 756.5, 622, 16, None, 500, BLANCO, "centro"),
        tarjeta(24, 676, 832, 120, 60),
        f'<g clip-path="url(#k)"><g transform="translate(24 708)"><g class="c">{linea(*F["cinta"], ROJO)}</g></g></g>',
        dj_studio(),
        *(proyecto(i, *p) for i, p in enumerate(PROYECTOS)),
        tarjeta(24, 1424, 832, 352), texto("Aportes por semana", 69, 1458, 26, 32, 700), anual(semanas),
        texto(WEB, 440, 1804, 19, None, 700, BLANCO, "centro"),
        "</svg>",
    ]
    return "\n".join(s)


def consultar():
    consulta = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar"
                "{weeks{contributionDays{date contributionCount}}}}}}")
    r = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": consulta, "variables": {"u": USUARIO}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "perfil-svg"})
    with urllib.request.urlopen(r, timeout=30) as resp:
        datos = json.load(resp)
    if datos.get("errors"):
        raise SystemExit(f"GitHub respondió con error: {datos['errors']}")
    semanas = datos["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(date.fromisoformat(d["date"]), d["contributionCount"]) for w in semanas for d in w["contributionDays"]]


if __name__ == "__main__":
    hoy = datetime.now(timezone(timedelta(hours=-5))).date()  # hora de Colombia
    (AQUI / "perfil.svg").write_text(dibujar(consultar(), hoy), encoding="utf8", newline="\n")
