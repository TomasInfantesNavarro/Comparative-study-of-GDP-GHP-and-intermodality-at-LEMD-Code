#EJECUCIÓN 5

from ejecutar.gdp_ejec import *
from codigo.gdp_clasico.cancelaciones import *
from configuracion import *


#Calcula la cancelacion y compara sus resultados con GDP original
def ejecutar_cancelaciones():

    resultados = calcular_resultados_gdp()

    cta_nuevo, ids, aerolinea = cancelar_y_recalcular(
        resultados['slots_asignados'],
        resultados['cta'],
        resultados['vuelos_lista'],
        RETRASO_MINIMO_CANCELAR,
    )

    imprimir_antes_despues(resultados['cta'], cta_nuevo, ids, HORA_INICIO, resultados['hnoreg'])


    if aerolinea is None:
        print('No se cancelaron vuelos: ninguno cumplia las condiciones indicadas.')

    #Los limites coinciden con las llamadas de la carpeta de referencia


    crear_heat_map_cancelacion(
        resultados['vuelos'], HORA_INICIO, HORA_FIN,
        CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA, 'co2_total',
        RETRASO_MINIMO_HEATMAP_CANCELAR,
    )

    crear_heat_map_cancelacion(
        resultados['vuelos'], HORA_INICIO, HORA_FIN,
        CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA, 'air_delay',
        RETRASO_MINIMO_HEATMAP_CANCELAR,
    )


    crear_heat_map_cancelacion(
        resultados['vuelos'], HORA_INICIO, HORA_FIN,
        CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA, 'retraso_irrecuperable',
        RETRASO_MINIMO_HEATMAP_CANCELAR,
    )


if __name__ == '__main__':
    ejecutar_cancelaciones()
