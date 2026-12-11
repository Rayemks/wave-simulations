% ONDA_PLANA  Onda plana que se propaga: u(x, t) = g(x + v*t).
%
%   Cualquier función g sirve. Aquí se calculan dos casos: una onda
%   senoidal y un paquete de onda gaussiano. Cada caso se guarda en un
%   CSV dentro de la carpeta "datos"; el video se genera después con
%   animar.py.
%
%   Usa solo la sintaxis común de GNU Octave y MATLAB; probado en Octave 11.3.

v = 2;                                   % velocidad de propagación

if ~exist('datos', 'dir')
    mkdir('datos');
end

% --- Caso 1: onda senoidal -------------------------------------------
g = @(u) sin(u);

x = linspace(-2*pi, 2*pi, 400);
t = linspace(0, 2*pi, 151);
t = t(1:end-1);                          % el último cuadro repite al primero

[X, T] = meshgrid(x, t);                 % una fila por instante
U = g(X + v*T);
guardar_csv('datos/onda_plana_seno.csv', x, t, U);

% --- Caso 2: paquete de onda gaussiano -------------------------------
g = @(u) exp(-0.1*u.^2) .* sin(3*u);

x = linspace(-20, 20, 400);
t = linspace(-8, 8, 150);

[X, T] = meshgrid(x, t);
U = g(X + v*T);
guardar_csv('datos/onda_plana_paquete.csv', x, t, U);
