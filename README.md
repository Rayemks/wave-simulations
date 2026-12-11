# Wave simulations · Simulaciones de ondas

Three cases of the wave equation, computed with GNU Octave and animated with Python: a plane wave, D'Alembert's solution, and a wave that reaches the boundary between two media.

*La versión en español está más abajo.*

![Four frames of the video](vista-previa.png)

## Run it

You need [GNU Octave](https://octave.org), [ffmpeg](https://ffmpeg.org) and [uv](https://docs.astral.sh/uv/).

```sh
git clone https://github.com/Rayemks/wave-simulations.git
cd wave-simulations
uv run animar.py
```

That is the only command. `animar.py` runs the Octave scripts when their data are missing, draws every frame and writes `ondas.mp4` (1920x1080, 30 frames per second, 39 seconds). uv reads the header of the script and installs matplotlib and numpy by itself.

The full video takes a few minutes to render. Faster options:

```sh
uv run animar.py --previa       # 960x540, one frame out of three
uv run animar.py --escena 4     # only one scene (1 to 4)
uv run animar.py --muestra      # one PNG per scene instead of the video
uv run animar.py --recalcular   # run Octave again even if the data exist
```

Without uv: `pip install matplotlib numpy`, then `python animar.py` (Python 3.10 or newer).

## What is inside

File names and comments are in Spanish.

| File | What it does |
|---|---|
| `onda_plana.m` | Plane wave `u(x, t) = g(x + vt)`, for a sine and for a wave packet |
| `dalembert.m` | Two wave packets traveling in opposite directions, and their sum |
| `interfaz.m` | Wave train at normal incidence on the boundary between two media |
| `guardar_csv.m` | Helper that saves `u(x, t)` as a CSV file |
| `animar.py` | Reads the CSV files and renders the video with matplotlib |

Each `.m` script writes its results to the folder `datos`: the first row holds the positions `x`, the first column the instants `t`, and the rest is `u(t, x)`.

## The physics

- **Plane wave.** Any profile that moves without changing shape is a solution of the wave equation: `u(x, t) = g(x + vt)`.
- **D'Alembert's solution.** In one dimension, every solution is the sum of two such waves traveling in opposite directions: `u(x, t) = g(x + vt) + h(x - vt)`.
- **Boundary between two media.** With refractive indices `n1 = 1` and `n2 = 2` at normal incidence, the Fresnel coefficients are `r = (n1 - n2)/(n1 + n2) = -1/3` for the reflected wave and `tau = 2 n1/(n1 + n2) = 2/3` for the transmitted wave. In the first medium, the incident and reflected waves add up to a partially standing wave whose amplitude varies between 2/3 and 4/3 of the incident one.

## MATLAB

The `.m` files use only the syntax that GNU Octave and MATLAB share. They were tested in Octave 11.3 and have not been tested in MATLAB. To use MATLAB, run `onda_plana.m`, `dalembert.m` and `interfaz.m` from this folder and then `uv run animar.py`, which skips Octave when the data already exist.

---

# Español

Tres casos de la ecuación de onda, calculados con GNU Octave y animados con Python: una onda plana, la solución de D'Alembert y una onda que llega a la frontera entre dos medios.

## Cómo ejecutarlo

Hace falta tener [GNU Octave](https://octave.org), [ffmpeg](https://ffmpeg.org) y [uv](https://docs.astral.sh/uv/).

```sh
git clone https://github.com/Rayemks/wave-simulations.git
cd wave-simulations
uv run animar.py
```

Ese es el único comando. `animar.py` corre los scripts de Octave cuando faltan sus datos, dibuja cada cuadro y escribe `ondas.mp4` (1920x1080, 30 cuadros por segundo, 39 segundos). uv lee el encabezado del script e instala matplotlib y numpy por su cuenta.

El video completo tarda unos minutos en generarse. Opciones más rápidas:

```sh
uv run animar.py --previa       # 960x540 y un cuadro de cada tres
uv run animar.py --escena 4     # solo una escena (1 a 4)
uv run animar.py --muestra      # un PNG por escena en vez del video
uv run animar.py --recalcular   # vuelve a correr Octave aunque ya haya datos
```

Sin uv: `pip install matplotlib numpy` y después `python animar.py` (Python 3.10 o más nuevo).

## Qué hay dentro

| Archivo | Qué hace |
|---|---|
| `onda_plana.m` | Onda plana `u(x, t) = g(x + vt)`, para un seno y para un paquete de onda |
| `dalembert.m` | Dos paquetes de onda que viajan en sentidos opuestos, y su suma |
| `interfaz.m` | Tren de ondas en incidencia normal sobre la frontera entre dos medios |
| `guardar_csv.m` | Función auxiliar que guarda `u(x, t)` en un archivo CSV |
| `animar.py` | Lee los CSV y genera el video con matplotlib |

Cada script `.m` escribe sus resultados en la carpeta `datos`: la primera fila tiene las posiciones `x`, la primera columna los instantes `t` y el resto es `u(t, x)`.

## La física

- **Onda plana.** Cualquier perfil que avanza sin deformarse es solución de la ecuación de onda: `u(x, t) = g(x + vt)`.
- **Solución de D'Alembert.** En una dimensión, toda solución es la suma de dos ondas de ese tipo que viajan en sentidos opuestos: `u(x, t) = g(x + vt) + h(x - vt)`.
- **Frontera entre dos medios.** Con índices de refracción `n1 = 1` y `n2 = 2` en incidencia normal, los coeficientes de Fresnel son `r = (n1 - n2)/(n1 + n2) = -1/3` para la onda reflejada y `tau = 2 n1/(n1 + n2) = 2/3` para la transmitida. En el primer medio, la onda incidente y la reflejada se suman en una onda parcialmente estacionaria cuya amplitud varía entre 2/3 y 4/3 de la incidente.

## MATLAB

Los archivos `.m` usan solo la sintaxis que comparten GNU Octave y MATLAB. Se probaron en Octave 11.3 y no se han probado en MATLAB. Para usar MATLAB, corre `onda_plana.m`, `dalembert.m` e `interfaz.m` desde esta carpeta y después `uv run animar.py`, que se salta Octave cuando los datos ya existen.
