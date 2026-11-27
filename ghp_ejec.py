#EJECUCIÓN 6

from codigo.ghp_optimizacion.ghp_task1 import *
from codigo.ghp_optimizacion.ghp_task2 import *
from codigo.ghp_optimizacion.ghp_task3b import *
from ejecutar.gdp_ejec import *


#Calcula las tres asignaciones GHP usando los mismos vuelos y slots
def calcular_resultados_ghp():

    resultados_gdp = calcular_resultados_gdp()

    no_afectados, exentos_radio, exentos_internacional, exentos_volando, exentos, controlados = resultados_gdp['clasificacion']

    slots = resultados_gdp['slots']

    vuelos = resultados_gdp['vuelos_lista']


#Ayuda de IA con los prints

    print('\n--- GHP 1: reducir el retraso total ---')
    resultado_tiempo, vuelos_tiempo, asignaciones_tiempo = ghp(
        slots, vuelos, exentos, controlados, RETRASO_MAXIMO_AIRE
    )

    print('\n--- GHP 2: reducir las emisiones de CO2 ---')
    resultado_emisiones, vuelos_emisiones, asignaciones_emisiones = ghp_emisiones(
        slots, vuelos, exentos, controlados, RETRASO_MAXIMO_AIRE
    )

    print('\n--- GHP 3: reducir el coste de los pasajeros ---')
    resultado_pasajeros, vuelos_pasajeros, asignaciones_pasajeros = ghp_costes_pasajeros(
        slots, vuelos, exentos, controlados, RETRASO_MAXIMO_AIRE,
        FACTOR_OCUPACION,
    )

    coste_rotacion = coste_turnaround(
        asignaciones_pasajeros, vuelos, FACTOR_OCUPACION
    )

    return {
        'gdp': resultados_gdp,
        'tiempo': (resultado_tiempo, vuelos_tiempo, asignaciones_tiempo),
        'emisiones': (resultado_emisiones, vuelos_emisiones, asignaciones_emisiones),
        'pasajeros': (resultado_pasajeros, vuelos_pasajeros, asignaciones_pasajeros),
        'coste_rotacion': coste_rotacion,
    }


#Ejecuta los calculos GHP y muestra sus resumenes
def ejecutar_ghp():
    calcular_resultados_ghp()


if __name__ == '__main__':
    ejecutar_ghp()
