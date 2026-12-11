# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib>=3.8", "numpy>=1.26"]
# ///
"""Genera el video de las simulaciones de ondas.

Los cálculos los hacen onda_plana.m, dalembert.m e interfaz.m con GNU
Octave, que escriben la carpeta "datos". Si esos datos no existen, este
script corre Octave por su cuenta antes de dibujar:

    uv run animar.py                # video final, 1920x1080 a 30 cuadros por segundo
    uv run animar.py --previa       # prueba rápida: 960x540 y un cuadro de cada tres
    uv run animar.py --escena 4     # solo una escena (1 a 4)
    uv run animar.py --muestra      # un PNG por escena, para revisar el aspecto
    uv run animar.py --recalcular   # vuelve a correr Octave aunque ya haya datos

Necesita GNU Octave para calcular y ffmpeg para escribir el video.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Rectangle

AQUI = Path(__file__).resolve().parent
DATOS = AQUI / "datos"

FONDO = "#191919"
MEDIO_2 = "#232527"
REJILLA = "#333333"
TEXTO = "#efefef"
TEXTO_2 = "#b9bcc2"
AZUL = "#338ced"
NARANJA = "#e76624"
VERDE = "#00a888"

# Amplitud positiva en azul, negativa en naranja y cero en gris oscuro.
MAPA = LinearSegmentedColormap.from_list("onda", [NARANJA, "#3a3a3a", AZUL])

plt.rcParams["mathtext.fontset"] = "cm"
plt.rcParams["font.family"] = "DejaVu Sans"


# Qué archivos de datos escribe cada script de Octave.
CALCULOS = {
    "onda_plana.m": ["onda_plana_seno.csv", "onda_plana_paquete.csv"],
    "dalembert.m": [
        "dalembert_izquierda.csv", "dalembert_derecha.csv", "dalembert_suma.csv"],
    "interfaz.m": [
        "interfaz_incidente.csv", "interfaz_reflejada.csv",
        "interfaz_transmitida.csv", "interfaz_total.csv"],
}


def asegurar_datos(recalcular=False):
    """Corre con Octave los scripts cuyos datos faltan (o todos, si se pide)."""
    pendientes = [
        guion for guion, archivos in CALCULOS.items()
        if recalcular or not all((DATOS / a).exists() for a in archivos)
    ]
    if not pendientes:
        return
    octave = shutil.which("octave-cli") or shutil.which("octave")
    if octave is None:
        sys.exit("No encontré GNU Octave (octave-cli). Instálalo, o corre en MATLAB "
                 "onda_plana.m, dalembert.m e interfaz.m, y vuelve a intentar.")
    for guion in pendientes:
        print(f"Calculando con Octave: {guion}", flush=True)
        subprocess.run([octave, "--no-gui", "--quiet", guion], cwd=AQUI, check=True)


def leer(nombre):
    """Devuelve x, t y u(t, x) de un CSV escrito por guardar_csv.m."""
    m = np.loadtxt(DATOS / nombre, delimiter=",")
    return m[0, 1:], m[1:, 0], m[1:, 1:]


def suavizar(p):
    """Rampa suave de 0 a 1."""
    p = np.clip(p, 0.0, 1.0)
    return p * p * (3 - 2 * p)


def rotulo(fig, formula, detalle="", tamano=30):
    fig.text(0.06, 0.885, formula, color=TEXTO, fontsize=tamano, va="center")
    if detalle:
        fig.text(0.06, 0.805, detalle, color=TEXTO_2, fontsize=20, va="center")


def estilo_2d(ax):
    ax.set_facecolor(FONDO)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(REJILLA)
    ax.tick_params(colors=TEXTO_2, labelsize=13, length=0, pad=6)
    ax.grid(color=REJILLA, linewidth=0.8, alpha=0.7)
    ax.set_axisbelow(True)


def leyenda(ax, **opciones):
    ax.legend(
        frameon=False, labelcolor=TEXTO, fontsize=18, handlelength=1.6,
        borderaxespad=0.2, **opciones,
    )


def escena_onda_plana(fig, nombre, detalle, ancho_y):
    """Superficie en 3D de u(x, t) = g(x + v t), igual en toda la dirección y."""
    x, t, u = leer(nombre)

    ax = fig.add_axes([-0.04, -0.14, 1.08, 1.12], projection="3d")
    ax.set_facecolor(FONDO)
    for eje in (ax.xaxis, ax.yaxis, ax.zaxis):
        eje.set_pane_color((0, 0, 0, 0))
        eje.line.set_color(REJILLA)
        eje._axinfo["grid"].update(color=REJILLA, linewidth=0.8)
    ax.tick_params(colors=TEXTO_2, labelsize=12)
    ax.set_xlim(x[0], x[-1])
    ax.set_ylim(-ancho_y, ancho_y)
    ax.set_zlim(-1.6, 1.6)
    ax.set_yticks([])
    ax.set_zticks([-1, 0, 1])
    ax.set_xlabel("x", color=TEXTO_2, fontsize=16, labelpad=12)
    ax.set_zlabel("u", color=TEXTO_2, fontsize=16, labelpad=2)
    ax.set_box_aspect((2.7, 1.25, 0.7), zoom=1.3)

    y = np.array([-ancho_y, ancho_y])
    X, Y = np.meshgrid(x, y)
    frente = np.full_like(x, -ancho_y)
    norma = Normalize(-1, 1)          # escala de color fija: no parpadea
    pendiente_max = np.abs(np.gradient(u, x, axis=1)).max()

    ax.computed_zorder = False        # el borde del frente siempre va encima
    (borde,) = ax.plot(x, frente, u[0], color=TEXTO, linewidth=2, zorder=3)
    estado = {"superficie": None}
    rotulo(fig, r"$u(x,t)=g(x+vt)$", detalle)

    def dibujar(i):
        if estado["superficie"] is not None:
            estado["superficie"].remove()
        Z = np.tile(u[i], (2, 1))
        colores = MAPA(norma(Z))
        # Sombreado simple: las caras que miran hacia +x salen más claras.
        luz = 0.82 - 0.30 * np.gradient(u[i], x) / pendiente_max
        colores[..., :3] = np.clip(colores[..., :3] * luz[None, :, None], 0, 1)
        estado["superficie"] = ax.plot_surface(
            X, Y, Z, facecolors=colores, rstride=1, cstride=1,
            linewidth=0, antialiased=False, shade=False, zorder=1,
        )
        borde.set_data_3d(x, frente, u[i])
        ax.view_init(elev=24, azim=-66 + 10 * i / len(t))

    return len(t), dibujar


def escena_dalembert(fig):
    """Arriba las dos ondas viajeras; abajo su suma."""
    x, t, izquierda = leer("dalembert_izquierda.csv")
    derecha = leer("dalembert_derecha.csv")[2]
    suma = leer("dalembert_suma.csv")[2]

    arriba = fig.add_axes([0.07, 0.45, 0.88, 0.31])
    abajo = fig.add_axes([0.07, 0.10, 0.88, 0.31], sharex=arriba)
    for ax in (arriba, abajo):
        estilo_2d(ax)
        ax.set_xlim(x[0], x[-1])
        ax.set_ylim(-2.1, 2.1)
        ax.set_yticks([-1, 0, 1])
    arriba.tick_params(labelbottom=False)
    abajo.set_xlabel("x", color=TEXTO_2, fontsize=16)

    (l_izq,) = arriba.plot([], [], color=AZUL, linewidth=2, label=r"$g(x+vt)$")
    (l_der,) = arriba.plot([], [], color=NARANJA, linewidth=2, label=r"$h(x-vt)$")
    (l_suma,) = abajo.plot([], [], color=TEXTO, linewidth=2, label=r"$u=g+h$")
    leyenda(arriba, loc="upper right", ncols=2)
    leyenda(abajo, loc="upper right")
    rotulo(fig, r"$u(x,t)=g(x+vt)+h(x-vt)$")

    def dibujar(i):
        l_izq.set_data(x, izquierda[i])
        l_der.set_data(x, derecha[i])
        l_suma.set_data(x, suma[i])

    return len(t), dibujar


# Textos de la escena de la frontera: inglés arriba, español abajo.
TEXTOS = {
    "": ("", ""),
    "llega": (
        "An electromagnetic wave reaches the boundary between two media",
        "Una onda electromagnética llega a la frontera entre dos medios",
    ),
    "divide": (
        "At the boundary it splits into two waves",
        "En la frontera se divide en dos ondas",
    ),
    "transmitida": (
        "Transmitted: 2/3 of the amplitude, at half the speed",
        "Transmitida: 2/3 de la amplitud, a la mitad de la velocidad",
    ),
    "reflejada": (
        "Reflected: 1/3 of the amplitude, inverted to keep the field continuous",
        "Reflejada: 1/3 de la amplitud, invertida para que el campo sea continuo",
    ),
    "suma": (
        "On the left they overlap: the total amplitude varies between 2/3 and 4/3",
        "A la izquierda se superponen: la amplitud total varía entre 2/3 y 4/3",
    ),
}


def escena_interfaz(fig):
    """La onda llega a la frontera entre dos medios, contada por pasos.

    Primero avanza sola la onda incidente; al tocar la frontera nacen la
    transmitida y la reflejada. Dos pausas atenúan la figura y resaltan
    cada una. Al final se muestra abajo el campo total.
    """
    s, tau, incidente = leer("interfaz_incidente.csv")   # x/lambda0 y t/T
    reflejada = leer("interfaz_reflejada.csv")[2]
    transmitida = leer("interfaz_transmitida.csv")[2]
    total = leer("interfaz_total.csv")[2]

    # Cada onda se dibuja solo donde ya llegó su frente.
    S, TAU = np.meshgrid(s, tau)
    incidente = np.where((S < 0) & (S < TAU), incidente, np.nan)
    reflejada = np.where((S < 0) & (S > -TAU), reflejada, np.nan)
    transmitida = np.where((S >= 0) & (S < TAU / 2), transmitida, np.nan)

    def indice(periodos):
        return int(np.abs(tau - periodos).argmin())

    # Guion: (cuadro de datos, onda resaltada, nivel de atenuación, texto, etapa)
    guion = []

    def avanzar(desde, hasta, texto, etapa):
        for i in range(indice(desde), indice(hasta)):
            guion.append((i, None, 0.0, texto, etapa))

    def pausa(en, foco, cuadros, etapa):
        entrada = 12
        for k in range(cuadros):
            nivel = min(1.0, (k + 1) / entrada, (cuadros - k) / entrada)
            guion.append((indice(en), foco, nivel, foco, etapa))

    avanzar(-2.25, 0.0, "llega", 0)
    avanzar(0.0, 1.5, "divide", 1)
    pausa(1.5, "transmitida", 120, 2)
    avanzar(1.5, 3.0, "", 3)
    pausa(3.0, "reflejada", 135, 4)
    avanzar(3.0, 4.0, "", 5)
    avanzar(4.0, 8.0, "suma", 6)

    unico = np.array([0.07, 0.11, 0.88, 0.57])        # un solo panel grande
    doble = np.array([0.07, 0.42, 0.88, 0.26])        # panel de arriba al final
    arriba = fig.add_axes(unico)
    abajo = fig.add_axes([0.07, 0.11, 0.88, 0.26])
    for ax, alto in ((arriba, 1.75), (abajo, 2.0)):
        estilo_2d(ax)
        ax.set_xlim(s[0], s[-1])
        ax.set_ylim(-alto, alto)
        ax.set_yticks([-1, 0, 1])
        ax.axvspan(0, s[-1], color=MEDIO_2, zorder=0)
        ax.axvline(0, color=TEXTO_2, linewidth=1.2, linestyle=(0, (5, 5)))
        ax.set_xlabel(r"$x/\lambda_0$", color=TEXTO_2, fontsize=17)
    abajo.set_visible(False)

    gris = dict(color=TEXTO_2, fontsize=17, va="center")
    arriba.text(-1.94, 1.45, r"$n_1=1$", **gris)
    arriba.text(0.06, 1.45, r"$n_2=2$", **gris)
    abajo.text(-1.94, 1.68, r"$E_i+E_r$", **gris)
    abajo.text(0.06, 1.68, r"$E_t$", **gris)

    claro = dict(color=TEXTO, fontsize=17, va="center", ha="right", alpha=0.0)
    f_tau = arriba.text(
        1.94, 1.40, r"$\tau=\dfrac{2\,n_1}{n_1+n_2}=\dfrac{2}{3}$", **claro)
    f_r = arriba.text(
        -0.06, 1.40, r"$r=\dfrac{n_1-n_2}{n_1+n_2}=-\dfrac{1}{3}$", **claro)
    f_frontera = arriba.text(
        -0.06, -1.45, r"$x=0:\ \ E_i+E_r=E_t$", **claro)

    lineas = {
        "incidente": arriba.plot([], [], color=AZUL, linewidth=2, label=r"$E_i$")[0],
        "reflejada": arriba.plot([], [], color=NARANJA, linewidth=2, label=r"$E_r$")[0],
        "transmitida": arriba.plot([], [], color=VERDE, linewidth=2, label=r"$E_t$")[0],
    }
    datos = {"incidente": incidente, "reflejada": reflejada, "transmitida": transmitida}
    (l_total,) = abajo.plot([], [], color=TEXTO, linewidth=2)
    leyenda(arriba, loc="lower right", bbox_to_anchor=(1.0, 1.0), ncols=3)

    # Velo que atenúa el panel durante las pausas; la onda resaltada va encima.
    velo = Rectangle((0, 0), 1, 1, transform=arriba.transAxes,
                     facecolor=FONDO, edgecolor="none", alpha=0.0, zorder=5)
    arriba.add_patch(velo)
    # Tapa que descubre poco a poco el panel de abajo.
    tapa = Rectangle((0, 0), 1, 0.40, transform=fig.transFigure,
                     facecolor=FONDO, edgecolor="none", alpha=0.0, zorder=10)
    fig.add_artist(tapa)

    ingles = fig.text(0.07, 0.915, "", color=TEXTO, fontsize=19, va="center")
    espanol = fig.text(0.07, 0.845, "", color=TEXTO_2, fontsize=19, va="center")

    def dibujar(k):
        i, foco, nivel, texto, etapa = guion[k]
        ahora = tau[i]

        for nombre, linea in lineas.items():
            linea.set_data(s, datos[nombre][i])
            resaltada = nombre == foco
            linea.set_zorder(6 if resaltada else 2)
            linea.set_linewidth(2 + 1.2 * nivel if resaltada else 2)
        velo.set_alpha(0.74 * nivel)

        ingles.set_text(TEXTOS[texto][0])
        espanol.set_text(TEXTOS[texto][1])

        # Después de las pausas el panel se encoge y aparece el de abajo.
        mezcla = float(suavizar((ahora - 3.5) / 0.5)) if etapa >= 5 else 0.0
        arriba.set_position(unico + (doble - unico) * mezcla)
        arriba.tick_params(labelbottom=mezcla == 0.0)
        arriba.xaxis.label.set_visible(mezcla == 0.0)

        visible = 1.0 - mezcla
        f_tau.set_alpha(visible if etapa >= 2 else 0.0)
        f_tau.set_zorder(7 if foco == "transmitida" else 3)
        f_r.set_alpha(visible if etapa >= 4 else 0.0)
        f_r.set_zorder(7 if foco == "reflejada" else 3)
        f_frontera.set_alpha(visible if etapa >= 4 else 0.0)
        f_frontera.set_zorder(7 if foco == "reflejada" else 3)

        abajo.set_visible(etapa >= 6)
        if etapa >= 6:
            l_total.set_data(s, total[i])
            tapa.set_alpha(1.0 - float(suavizar((ahora - 4.0) / 0.4)))
        else:
            tapa.set_alpha(0.0)

    return len(guion), dibujar


def escenas(fig):
    return [
        lambda: escena_onda_plana(
            fig, "onda_plana_seno.csv", r"$g(s)=\sin s$", ancho_y=3.0),
        lambda: escena_onda_plana(
            fig, "onda_plana_paquete.csv", r"$g(s)=e^{-0.1\,s^2}\,\sin 3s$", ancho_y=9.0),
        lambda: escena_dalembert(fig),
        lambda: escena_interfaz(fig),
    ]


def main():
    opciones = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    opciones.add_argument("--previa", action="store_true",
                          help="video de prueba: 960x540 y un cuadro de cada tres")
    opciones.add_argument("--muestra", action="store_true",
                          help="guarda un PNG por escena en vez del video")
    opciones.add_argument("--escena", type=int, choices=(1, 2, 3, 4),
                          help="genera solo esa escena")
    opciones.add_argument("--recalcular", action="store_true",
                          help="vuelve a correr Octave aunque ya existan los datos")
    args = opciones.parse_args()

    if not args.muestra and shutil.which("ffmpeg") is None:
        sys.exit("No encontré ffmpeg; hace falta para escribir el video.")
    asegurar_datos(args.recalcular)

    fig = plt.figure(figsize=(12.8, 7.2), facecolor=FONDO)
    elegidas = list(enumerate(escenas(fig), start=1))
    if args.escena:
        elegidas = [par for par in elegidas if par[0] == args.escena]

    if args.muestra:
        for numero, crear in elegidas:
            fig.clear()
            total, dibujar = crear()
            dibujar(int(total * 0.4))
            destino = AQUI / f"muestra_{numero}.png"
            fig.savefig(destino, dpi=75)
            print(f"Guardado: {destino.name}")
        return

    paso = 3 if args.previa else 1
    dpi = 75 if args.previa else 150
    nombre = "ondas"
    if args.escena:
        nombre += f"_escena{args.escena}"
    if args.previa:
        nombre += "_previa"
    destino = AQUI / f"{nombre}.mp4"
    escritor = FFMpegWriter(fps=30 // paso, codec="h264", extra_args=["-crf", "18"])

    with escritor.saving(fig, str(destino), dpi=dpi):
        for numero, crear in elegidas:
            fig.clear()
            total, dibujar = crear()
            for k in range(0, total, paso):
                dibujar(k)
                escritor.grab_frame()
            print(f"Escena {numero}: {total} cuadros")
    print(f"Guardado: {destino.name}")


if __name__ == "__main__":
    main()
