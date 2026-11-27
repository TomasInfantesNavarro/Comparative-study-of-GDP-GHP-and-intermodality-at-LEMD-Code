#EJECUCIÓN 4

from ejecutar.gdp_ejec import *
from configuracion import *


#Genera los mapas de calor y compara los indicadores seleccionados
def ejecutar_analisis_heatmaps():

    vuelos = calcular_resultados_gdp()['vuelos']

    co2, Hfile_co2, _, radios = crear_heat_map(vuelos, HORA_INICIO, HORA_FIN, CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA, 'co2_total'
                                               )
    retraso_aire, Hfile_aire, _, _ = crear_heat_map(vuelos, HORA_INICIO, HORA_FIN, CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA, 'air_delay'
                                                    )
    retraso_irrecuperable, Hfile_irrecuperable, _, _ = crear_heat_map(vuelos, HORA_INICIO, HORA_FIN, CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA,'retraso_irrecuperable',
                                                                      )
    crear_heat_map(vuelos, HORA_INICIO, HORA_FIN, CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA, 'co2_ground')

    grafica_vs(co2, retraso_aire, retraso_irrecuperable, Hfile_co2, radios)

    grafica_vs(co2, retraso_aire, retraso_irrecuperable, Hfile_aire, radios)

    grafica_vs(co2, retraso_aire, retraso_irrecuperable, Hfile_irrecuperable, radios)


if __name__ == '__main__':
    ejecutar_analisis_heatmaps()
