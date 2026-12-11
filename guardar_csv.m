function guardar_csv(archivo, x, t, U)
% GUARDAR_CSV  Guarda una onda u(x, t) en un archivo CSV.
%
%   guardar_csv(archivo, x, t, U)
%
%   U tiene una fila por instante y una columna por posición.
%   En el archivo, la primera fila son las posiciones x y la primera
%   columna son los instantes t. La esquina superior izquierda vale 0.
%
%   Usa solo la sintaxis común de GNU Octave y MATLAB; probado en Octave 11.3.

    M = [0, x(:).'; t(:), U];
    dlmwrite(archivo, M, 'delimiter', ',', 'precision', '%.6g');
    fprintf('Guardado: %s (%d instantes, %d posiciones)\n', ...
            archivo, numel(t), numel(x));
end
