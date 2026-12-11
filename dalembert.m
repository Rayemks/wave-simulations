% DALEMBERT  Solución de D'Alembert de la ecuación de onda en una dimensión.
%
%   La solución general es la suma de dos ondas que viajan en sentidos
%   opuestos sin deformarse:
%
%       u(x, t) = g(x + v*t) + h(x - v*t)
%
%   Aquí g y h son dos paquetes de onda que se cruzan. Se guardan las
%   dos ondas por separado y su suma, en la carpeta "datos"; el video
%   se genera después con animar.py.
%
%   Usa solo la sintaxis común de GNU Octave y MATLAB; probado en Octave 11.3.

v = 2;                                        % velocidad de propagación

g = @(u) exp(-0.1*u.^2) .* sin(3*u);          % viaja hacia la izquierda
h = @(u) exp(-0.2*(u - 5).^2) .* cos(2*u);    % viaja hacia la derecha

x = linspace(-20, 20, 800);
t = linspace(-5, 5, 210);

[X, T] = meshgrid(x, t);                      % una fila por instante
izquierda = g(X + v*T);
derecha   = h(X - v*T);
suma      = izquierda + derecha;

if ~exist('datos', 'dir')
    mkdir('datos');
end

guardar_csv('datos/dalembert_izquierda.csv', x, t, izquierda);
guardar_csv('datos/dalembert_derecha.csv',   x, t, derecha);
guardar_csv('datos/dalembert_suma.csv',      x, t, suma);
