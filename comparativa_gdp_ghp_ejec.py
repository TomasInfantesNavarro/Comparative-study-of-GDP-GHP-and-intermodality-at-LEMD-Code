#EJECUCÓN 7

from ejecutar.ghp_ejec import *


#Ejecuta los calculos y compara sus retrasos, emisiones y costes, ayuda de IA
def comparar_gdp_y_ghp():
    resultados = calcular_resultados_ghp()
    demora_gdp = resultados['gdp']['kpis']['Capacity']['retraso_total_min']
    retraso_tiempo = sum(f['retraso'] for f in resultados['tiempo'][2])
    retraso_emisiones = sum(f['retraso'] for f in resultados['emisiones'][2])
    retraso_pasajeros = sum(f['retraso'] for f in resultados['pasajeros'][2])
    co2 = sum(f['emisiones_co2'] for f in resultados['emisiones'][2])
    coste = sum(f['coste_eur'] for f in resultados['pasajeros'][2])

    print('\n--- Comparacion de resultados ---')
    print('Metodo | Retraso total (min)')
    print('GDP:', demora_gdp, 'min')
    print('GHP tiempo:', retraso_tiempo, 'min')
    print('GHP emisiones:', retraso_emisiones, 'min')
    print('GHP pasajeros:', retraso_pasajeros, 'min')
    print('Emisiones del GHP:', co2, 'kg de CO2')
    print('Coste para pasajeros:', coste, 'EUR')
    print('Coste de retrasos en vuelos siguientes:', resultados['coste_rotacion'], 'EUR')


if __name__ == '__main__':
    comparar_gdp_y_ghp()
