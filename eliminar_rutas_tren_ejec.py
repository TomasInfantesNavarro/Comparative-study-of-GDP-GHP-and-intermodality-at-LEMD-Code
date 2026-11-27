#EJECUCIÓN 8

from codigo.intermodality.train_substitution import eliminar_vuelos_tren
from ejecutar.gdp_ejec import calcular_resultados_gdp


resultados = calcular_resultados_gdp()
vuelos = resultados['vuelos'].to_dict('records')
vuelos_filtrados = eliminar_vuelos_tren(vuelos, 360)  # 360 min son 6 h

print('Vuelos antes de eliminar rutas sustituibles por tren:', len(vuelos))
print('Vuelos después de eliminar rutas sustituibles por tren:', len(vuelos_filtrados))
print('Vuelos eliminados:', len(vuelos) - len(vuelos_filtrados))
