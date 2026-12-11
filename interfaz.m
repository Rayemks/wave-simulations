% INTERFAZ  Onda plana que llega a la frontera entre dos medios (incidencia normal).
%
%   En x < 0 está el medio 1 y en x >= 0 el medio 2. La onda incidente
%   entra por la izquierda como un tren de ondas con frente. Al llegar a
%   la frontera, una parte se refleja y otra se transmite. Las amplitudes
%   salen de los coeficientes de Fresnel:
%
%       r = (n1 - n2) / (n1 + n2)        tau = 2*n1 / (n1 + n2)
%
%   Como los dos medios no son dispersivos, cada onda conserva su forma:
%
%       incidente   = E0     * tren(t - x/v1)       (x < 0)
%       reflejada   = r*E0   * tren(t + x/v1)       (x < 0)
%       transmitida = tau*E0 * tren(t - x/v2)       (x >= 0)
%
%   Se guardan las tres ondas y el campo total en la carpeta "datos",
%   con x en longitudes de onda (x/lambda0) y t en periodos (t/T). El
%   frente toca la frontera en t = 0. El video se genera después con
%   animar.py.
%
%   Usa solo la sintaxis común de GNU Octave y MATLAB; probado en Octave 11.3.

% --- Parámetros -------------------------------------------------------
epsilon_r1 = 1.0;                 % permitividad relativa del medio 1 (vacío)
epsilon_r2 = 4.0;                 % permitividad relativa del medio 2
f  = 1e9;                         % frecuencia: 1 GHz
E0 = 1;                           % amplitud de la onda incidente
c  = 3e8;                         % velocidad de la luz en el vacío

% --- Cantidades derivadas ---------------------------------------------
n1 = sqrt(epsilon_r1);            % índices de refracción
n2 = sqrt(epsilon_r2);
v1 = c/n1;                        % velocidad de la onda en cada medio
v2 = c/n2;
omega   = 2*pi*f;                 % frecuencia angular
lambda0 = c/f;                    % longitud de onda en el vacío: 0.3 m
periodo = 1/f;

r   = (n1 - n2) / (n1 + n2);      % coeficiente de reflexión
tau = 2*n1 / (n1 + n2);           % coeficiente de transmisión

fprintf('n1 = %.2f, n2 = %.2f, r = %.4f, tau = %.4f\n', n1, n2, r, tau);

% --- Tren de ondas con frente -----------------------------------------
% Vale cero antes de s = 0 y arranca suavemente durante medio periodo.
arranque = @(s) min(max(s/(periodo/2), 0), 1);
suave    = @(p) p.^2 .* (3 - 2*p);
tren     = @(s) suave(arranque(s)) .* sin(omega*s);

% --- Espacio y tiempo -------------------------------------------------
cuadros_por_periodo = 40;
x = linspace(-2*lambda0, 2*lambda0, 801);
t = linspace(-2.25, 8, 10.25*cuadros_por_periodo + 1) * periodo;

[X, T] = meshgrid(x, t);          % una fila por instante
medio1 = (X < 0);
medio2 = ~medio1;

% --- Campos -----------------------------------------------------------
incidente   = E0     * tren(T - X/v1) .* medio1;
reflejada   = r*E0   * tren(T + X/v1) .* medio1;
transmitida = tau*E0 * tren(T - X/v2) .* medio2;
total       = incidente + reflejada + transmitida;

if ~exist('datos', 'dir')
    mkdir('datos');
end

guardar_csv('datos/interfaz_incidente.csv',   x/lambda0, t/periodo, incidente);
guardar_csv('datos/interfaz_reflejada.csv',   x/lambda0, t/periodo, reflejada);
guardar_csv('datos/interfaz_transmitida.csv', x/lambda0, t/periodo, transmitida);
guardar_csv('datos/interfaz_total.csv',       x/lambda0, t/periodo, total);
