#EJECUCIÓN 9


from codigo.gdp_clasico.crear_slots import crear_slots
from codigo.gdp_clasico.kpis import calcular_kpis_gdp, imprimir_kpis_gdp
from codigo.ghp_optimizacion.ghp_task1 import ghp
from codigo.ghp_optimizacion.ghp_task2 import ghp_emisiones
from codigo.ghp_optimizacion.ghp_task3a import ghp_costes_pasajeros
from codigo.intermodality.train_substitution import *
from ejecutar.ghp_ejec import (
    asignar_slots,
    calcular_cta,
    calcular_resultados_gdp,
    clasificar_vuelos,
)
from configuracion import *
from codigo.intermodality.tratamiento_datos import *


def ejecutar_comparativa():
    print('==========================')
    print('  PARTE 1: ANTES DEL TREN ')
    print('==========================')

    resultados = calcular_resultados_gdp()
    vuelos = resultados['vuelos_lista']
    vuelos_completos = resultados['vuelos']
    hnoreg = resultados['hnoreg']
    exentos = resultados['clasificacion'][4]
    controlados = resultados['clasificacion'][5]
    slots = resultados['slots']

    print('\n--- GDP ANTES DEL TREN ---')
    imprimir_kpis_gdp(resultados['kpis'])

    print('\n--- GHP ANTES DEL TREN ---')
    retraso_antes, _, asig_ret_antes = ghp(slots, vuelos, exentos, controlados, RETRASO_MAXIMO_AIRE)
    emisiones_antes, _, asig_emi_antes = ghp_emisiones(slots, vuelos, exentos, controlados, RETRASO_MAXIMO_AIRE)
    pasajeros_antes, _, asig_costes_antes = ghp_costes_pasajeros(slots, vuelos, exentos, controlados,RETRASO_MAXIMO_AIRE, FACTOR_OCUPACION)

    retraso_total_antes = 0
    for retraso in asig_ret_antes:
        retraso_total_antes += retraso['retraso']

    emisiones_total_antes = 0
    for emision in asig_emi_antes:
        emisiones_total_antes += emision.get('emisiones_co2')

    pasajeros_total_antes = 0
    for pasajero in asig_costes_antes:
        pasajeros_total_antes += pasajero['retraso']

    print('Retraso total GHP (Antes de Tren):', retraso_total_antes, 'min')
    print('Coste GHP en emisiones (Antes de Tren):', emisiones_total_antes ,' €')
    print('Coste GHP pasajeros (Antes de Tren):', pasajeros_total_antes, ' €')

    print('==========================')
    print('  PARTE 2: LUEGO DEL TREN ')
    print('==========================')

    # La función del tren necesita ADEP y ARCID, que están en la tabla completa.
    filas_completas = vuelos_completos.to_dict('records')
    filas_sin_tren, origenes_sustituibles, ids_sustituidos = eliminar_vuelos_tren(filas_completas, 360, asig_ret_antes)
    arcid_sin_tren = []
    for fila in filas_sin_tren:
        arcid_sin_tren.append(fila['ARCID'])

    vuelos_sin_tren = []
    for vuelo in vuelos:
        if vuelo['arcid'] in arcid_sin_tren:
            vuelos_sin_tren.append(vuelo)

    print('Vuelos totales antes de tren:', len(vuelos))
    print('Vuelos totales luego de tren:', len(vuelos_sin_tren))

    clasificacion = clasificar_vuelos(
        vuelos_sin_tren, HORA_ARCHIVO, HORA_INICIO, hnoreg, RADIO_KM
    )
    exentos_sin_tren = clasificacion[4]
    controlados_sin_tren = clasificacion[5]

    slots_sin_tren = crear_slots(
        HORA_INICIO, HORA_FIN, hnoreg, CAPACIDAD_NORMAL, CAPACIDAD_REDUCIDA
    )
    _, retrasos_tierra, retrasos_aire = asignar_slots(
        slots_sin_tren, vuelos_sin_tren, exentos_sin_tren, controlados_sin_tren
    )
    cta = calcular_cta(vuelos_sin_tren, retrasos_tierra, retrasos_aire)
    kpis = calcular_kpis_gdp(cta, HORA_INICIO, hnoreg)

    print('\n--- GDP LUEGO DEL TREN ---')
    imprimir_kpis_gdp(kpis)

    print('\n--- GHP LUEGO DEL TREN ---')
    retraso_despues, _, asig_ret_desp = ghp(
        slots_sin_tren, vuelos_sin_tren, exentos_sin_tren,
        controlados_sin_tren, RETRASO_MAXIMO_AIRE
    )
    emisiones_despues, _, asig_emi_desp = ghp_emisiones(
        slots_sin_tren, vuelos_sin_tren, exentos_sin_tren,
        controlados_sin_tren, RETRASO_MAXIMO_AIRE
    )
    pasajeros_despues, _, asig_costes_desp = ghp_costes_pasajeros(
        slots_sin_tren, vuelos_sin_tren, exentos_sin_tren,
        controlados_sin_tren, RETRASO_MAXIMO_AIRE, FACTOR_OCUPACION
    )
    retraso_total_desp = 0
    for retraso in asig_ret_desp:
        retraso_total_desp += retraso['retraso']

    emisiones_total_desp = 0
    for emision in asig_emi_desp:
        emisiones_total_desp += emision.get('emisiones_co2')

    pasajeros_total_desp = 0
    for pasajero in asig_costes_desp:
        pasajeros_total_desp += pasajero['retraso']

    print('Retraso total GHP (Luego de Tren):', retraso_total_desp, 'min')
    print('Coste GHP en emisiones (Luego de Tren):', emisiones_total_desp, ' €')
    print('Coste GHP pasajeros (Luego de Tren):', pasajeros_total_desp, ' €')

    ahorro = emisiones_total_antes - emisiones_total_desp
    if emisiones_total_antes != 0:
        porcentaje = ahorro / emisiones_total_antes * 100
    else:
        porcentaje = 0

    print('Ahorro total de emisiones:', ahorro, 'gCO2 (', porcentaje, '%)')

    emisiones_tren, emisiones_avion, diferencia = comparar_emisiones_tren_avion(EMISIONES_TREN_AVION, filas_completas)
    suma_emisiones = emisiones_tren + emisiones_total_desp
    print(f"La suma de las emisiones después de la cancelación de trenes es: {suma_emisiones} kg")

    parejas_tren = leer_tiempos_tren(TIME_TRAVEL_TRAIN)

    resutados_tiempos = comparar_tiempo_tren_avion(parejas_tren, filas_completas, asig_ret_antes,360)

    print('===============================')
    print('GENERANDO TABLAS Y GRÁFICOS')
    print('================================')

    df_kpis = generar_tabla_kpis_comparativa(retraso_total_antes, retraso_total_desp, emisiones_total_antes, emisiones_total_desp,
                                             pasajeros_total_antes, pasajeros_total_desp, len(vuelos), len(vuelos_sin_tren))
    print("\nTABLA RESUMEN DE IMPACTO GLOBAL")
    print(df_kpis.to_string(index=False))

    df_origenes = analizar_impacto_por_origen(asig_ret_antes, parejas_tren)
    print(df_origenes.columns)

    print('\nDESGLOSE POR AEROPUERTO DE ORIGEN')
    print(df_origenes.to_string(index=False))

    crear_grafico_comparativo_kpis(retraso_total_antes, retraso_total_desp, pasajeros_total_antes, pasajeros_total_desp)
    crear_grafico_tiempos_origen(df_origenes)





if __name__ == '__main__':
    ejecutar_comparativa()
import pandas as pd

