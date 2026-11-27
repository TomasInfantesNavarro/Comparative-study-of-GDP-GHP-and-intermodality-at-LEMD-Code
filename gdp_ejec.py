#EJECUCIÓN 2

from codigo.gdp_clasico.emisiones import *
from codigo.gdp_clasico.heatmaps import *
from codigo.gdp_clasico.kpis import *
from configuracion import *


#Calcula regulacion, asignacion de slots, retrasos, KPIs y emisiones GDP
def calcular_resultados_gdp(crear_graficas=False, guardar_listas=False):
    vuelos = abrir_archivo(ARCHIVO_LLEGADAS_COMPLETAS, ';')

    demanda_5min = calcular_demanda_5min(vuelos)

    demanda = calcular_demanda_acumulada(demanda_5min)

    capacidad = calcular_capacidad_acumulada(demanda, HORA_INICIO, HORA_FIN, CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA)
    Hnoreg = calcular_hnoreg(demanda, capacidad, HORA_FIN)

    retraso_teorico = calcular_retraso_teorico(demanda, capacidad)

    if crear_graficas:

        llegadas_por_hora = contar_vuelos_hora_llegada(vuelos)

        crear_diagrama(llegadas_por_hora, HORA_ARCHIVO, HORA_INICIO, HORA_FIN,CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA,)

        crear_grafica_agregada(vuelos, HORA_INICIO, HORA_FIN, CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA)



    vuelos_lista = dataframe_a_lista(vuelos)

    clasificacion = clasificar_vuelos(vuelos_lista, HORA_ARCHIVO, HORA_INICIO, Hnoreg, RADIO_KM)

    no_afectados, exentos_radio, exentos_internacional, exentos_volando, exentos, controlados = clasificacion

    slots = crear_slots(HORA_INICIO, HORA_FIN, Hnoreg, CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA)

    slots_asignados, retrasos_tierra, retrasos_aire = asignar_slots(slots, vuelos_lista, exentos, controlados)

    cta = calcular_cta(vuelos_lista, retrasos_tierra, retrasos_aire)

    kpis = calcular_kpis_gdp(cta, HORA_INICIO, Hnoreg, umbral_otp=UMBRAL_OTP_MINUTOS)

    emisiones = calcular_todas_emisiones_cta(cta)

    if guardar_listas:

        crear_ficheros_desde_109(ARCHIVO_LLEGADAS_COMPLETAS, HORA_ARCHIVO, HORA_INICIO, Hnoreg, RADIO_KM)

    if crear_graficas:

        histograma_regulado(cta, HORA_INICIO, HORA_FIN, CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA)


#Ayuda de IA

    resultados = {
        'vuelos': vuelos,
        'vuelos_lista': vuelos_lista,
        'clasificacion': clasificacion,
        'slots': slots,
        'slots_asignados': slots_asignados,
        'cta': cta,
        'hnoreg': Hnoreg,
        'kpis': kpis,
        'emisiones': emisiones,
        'demanda': demanda,
        'capacidad': capacidad,
        'retraso_teorico': retraso_teorico,
    }

    return resultados


#Ejecuta el flujo GDP completo y presenta los resultados por pantalla (ayuda de IA para prints limpios)
def ejecutar_gdp():

    resultados = calcular_resultados_gdp(crear_graficas=True, guardar_listas=True)

    no_afectados, _, _, _, exentos, controlados = resultados['clasificacion']

    retraso_real = resultados['kpis']['Capacity']['retraso_total_min']
    print('\n--- Resumen de la regulacion GDP ---')

    print('Vuelos analizados:', len(resultados['vuelos_lista']))

    if resultados['hnoreg'] is None:

        print('La demanda no se recupera antes de medianoche.')

    else:

        print('La demanda se recupera a las', resultados['hnoreg'], 'h.')



    print('Fuera del periodo:', len(no_afectados))

    print('Exentos:', len(exentos))


    print('Controlados:', len(controlados))

    print('Retraso minimo teorico:', resultados['retraso_teorico'], 'min.')

    print('Retraso despues de asignar slots:', retraso_real, 'min.')


    imprimir_kpis_gdp(resultados['kpis'])


if __name__ == '__main__':
    ejecutar_gdp()
