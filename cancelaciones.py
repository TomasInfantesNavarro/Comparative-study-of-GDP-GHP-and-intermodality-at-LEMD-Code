import matplotlib.pyplot as plt
from codigo.gdp_clasico.kpis import *
import pandas as pd
import seaborn as sns
import io
from contextlib import *
from codigo.gdp_clasico.crear_slots import *
from codigo.gdp_clasico.clasificar import *
from codigo.funciones_generales import *
from configuracion import *


# NOTA IMPORTANTE QUE NOS INFORMÓ LA IA SOBRE LOS SLOTS
# En asignar_slots un slot libre es [hora, 0, ''] y los ids de vuelo EMPIEZAN EN 0
# (id_vuelo = 0 en dataframe_a_lista). Por eso "slot[1] == 0" NO sirve para saber si
# un slot esta libre: el vuelo con id 0 parecia un hueco. Un slot esta libre si no
# tiene aerolinea (slot[2] == ''), y esa es la comprobacion que se usa aqui.
def slot_libre(slot):
    return slot[2] == ''

#FUNCIÓN 1
# Cancela los vuelos en tierra de la aerolinea mas retrasada que superan el umbral.
def cancelar_vuelos_aerolinea(slots, cta, min_retraso):

    # Retraso acumulado por aerolinea (se mantiene igual que antes)
    retraso_por_aerolinea = {}
    for vuelo in cta:
        aerolinea = vuelo['aerolinea']
        if aerolinea not in retraso_por_aerolinea:
            retraso_por_aerolinea[aerolinea] = 0
        retraso_por_aerolinea[aerolinea] += vuelo['retraso']

    if not retraso_por_aerolinea:
        print("No hay vuelos con retraso.")
        return slots, [], None

    #A definir key y las variables nos ayudo la IA,
    #key: Obtiene el retraso total asociado a cada aerolinea
    aerolinea_max_retraso = max(retraso_por_aerolinea,key=lambda aerolinea: retraso_por_aerolinea[aerolinea],)

    print('Aerolinea con mas retraso:', aerolinea_max_retraso)

    print('Retraso total de esa aerolinea:', retraso_por_aerolinea[aerolinea_max_retraso], 'min')

    #Solo se pueden cancelar los vuelos con ground delay, no los que ya estan volando
    vuelos_aerolinea = []
    for vuelo in cta:
        if (vuelo['aerolinea'] == aerolinea_max_retraso
                and vuelo['tipo'] == 'tierra'
                and vuelo['retraso'] >= min_retraso):
            vuelos_aerolinea.append(vuelo)

    if not vuelos_aerolinea:
        print(f"Esa aerolinea no tiene vuelos en tierra con {min_retraso} min de retraso o mas; no se cancela ningun vuelo.")

        return slots, [], aerolinea_max_retraso

    ids_cancelados = []
    for vuelo in vuelos_aerolinea:
        ids_cancelados.append(vuelo['id'])

    print('Vuelos cancelados de', aerolinea_max_retraso, ':', len(ids_cancelados))

    # Copia de los slots para no perder los originales
    slots_modificados = []
    for slot in slots:
        slots_modificados.append(slot.copy())

    # CAMBIO: solo se liberan slots OCUPADOS cuyo vuelo esta cancelado, ayuda de IA
    cancelados = set(ids_cancelados)
    for slot in slots_modificados:
        if not slot_libre(slot) and slot[1] in cancelados:
            slot[1] = 0
            slot[2] = ''

    return slots_modificados, ids_cancelados, aerolinea_max_retraso



#FUNCION 2: compresion
#Se recorren los slots libres en orden de hora. Para cada hueco:
#1) tiene prioridad un vuelo de la aerolinea que cancelo (dueña del hueco)
#2) si no hay ninguno que pueda usarlo (ETA <= hora del hueco), cualquier otra aerolinea
#El vuelo se mueve al hueco y su slot antiguo queda libre (se vuelve a considerar mas adelante)

#Teniamos clara la idea de lo que debíamos hacer, pero nos ayudamos de la IA ya que programando no conseguiamos dar con una solución realista
def reasignar_y_comprimir_slots(slots, vuelos_lista, aerolinea_cancelada):

    #Ayuda de IA
    eta_vuelo = {vuelo['id']: vuelo['eta'] for vuelo in vuelos_lista}
    slots_modificados = [slot.copy() for slot in slots]
    total = len(slots_modificados)



    for i in range(total):
        if not slot_libre(slots_modificados[i]):
            continue

        hora_slot = slots_modificados[i][0]
        mejor_j = None

        for j in range(i + 1, total):
            if slot_libre(slots_modificados[j]):
                continue

            id_vuelo = slots_modificados[j][1]

            # el vuelo solo puede ocupar el hueco si no llega antes de su ETA
            if hora_slot < eta_vuelo[id_vuelo]:
                continue

            if slots_modificados[j][2] == aerolinea_cancelada:
                mejor_j = j          # prioridad maxima: vuelo de la aerolinea dueña
                break
            if mejor_j is None:
                mejor_j = j          # candidato de otra aerolinea (el mas temprano)

        if mejor_j is not None:
            slots_modificados[i][1] = slots_modificados[mejor_j][1]
            slots_modificados[i][2] = slots_modificados[mejor_j][2]
            slots_modificados[mejor_j][1] = 0
            slots_modificados[mejor_j][2] = ''

    return slots_modificados



# FUNCION 3: nuevo cta tras cancelar y comprimir
def recalcular_cta_tras_cancelacion(cta, slots_finales, ids_cancelados, vuelos_lista):

    #Ayuda de la IA
    eta_vuelo = {v['id']: v['eta'] for v in vuelos_lista}

    # CAMBIO: hora del slot que ocupa cada vuelo (slot ocupado = tiene aerolinea)
    hora_slot = {}
    for slot in slots_finales:
        if not slot_libre(slot):
            hora_slot[slot[1]] = slot[0]

    cancelados = set(ids_cancelados)
    cta_nuevo = []

    for vuelo in cta:
        if vuelo['id'] in cancelados:
            continue

        nuevo = dict(vuelo)

        if vuelo['id'] in hora_slot:
            nuevo['retraso'] = max(0, hora_slot[vuelo['id']] - eta_vuelo[vuelo['id']])
            nuevo['cta'] = hora_slot[vuelo['id']]

        cta_nuevo.append(nuevo)

    return cta_nuevo



# FUNCION 4: encadena las 3 anteriores, agrupa y llama a las 3 anteriores ya que es un proceso que se debe hacer seguido siempre
def cancelar_y_recalcular(slots_asignados, cta, vuelos_lista, min_retraso):

    slots_cancelados, ids, aerolinea = cancelar_vuelos_aerolinea(slots_asignados, cta, min_retraso)
    slots_finales = reasignar_y_comprimir_slots(slots_cancelados, vuelos_lista, aerolinea)
    cta_nuevo = recalcular_cta_tras_cancelacion(cta, slots_finales, ids, vuelos_lista)

    return cta_nuevo, ids, aerolinea


# Compara KPIs antes y despues, funcion extra con ayuda de IA, muy util para ver si hay cambios reales

#En esta función habia mucha parte de print, plots y comparacion que nos ayudo la IA, asi la salida queda mas limpia
def imprimir_antes_despues(cta, cta_nuevo, ids, Hstart, Hnoreg):

    k1 = calcular_kpis_gdp(cta, Hstart, Hnoreg, UMBRAL_OTP_MINUTOS)
    k2 = calcular_kpis_gdp(cta_nuevo, Hstart, Hnoreg, UMBRAL_OTP_MINUTOS)

    filas = [
        ('Vuelos afectados', k1['Capacity']['vuelos_afectados'], k2['Capacity']['vuelos_afectados']),
        ('Retraso total (min)', k1['Capacity']['retraso_total_min'], k2['Capacity']['retraso_total_min']),
        ('Retraso medio (min)', k1['Capacity']['retraso_medio_min'], k2['Capacity']['retraso_medio_min']),
        ('Retraso maximo (min)', k1['Capacity']['retraso_max_min'], k2['Capacity']['retraso_max_min']),
        ('Retraso en aire (min)', k1['Operational efficiency']['air']['total_min'], k2['Operational efficiency']['air']['total_min']),
        ('Retraso en tierra (min)', k1['Operational efficiency']['ground']['total_min'], k2['Operational efficiency']['ground']['total_min']),
        (f'OTP <={UMBRAL_OTP_MINUTOS} min (%)', k1['Predictability']['OTP_<=15min_%'], k2['Predictability']['OTP_<=15min_%']),
        ('CO2 total (kg)', k1['Environment']['co2_total_kg'], k2['Environment']['co2_total_kg']),
    ]

    print('\nCAMBIO DESPUES DE CANCELAR Y REASIGNAR SLOTS')
    print('Vuelos cancelados:', len(ids))
    print('Indicador | Antes | Despues')
    for nombre, antes, despues in filas:
        print(nombre, '|', antes, '|', despues)



#Heatmap que calcula las cancelaciones segun el retraso minimo indicado
#Funcion reciclada con IA de la que creaba los heatmaps, es una copia con cambios pequeños (ahora tenemos vuelos cancelados).
def crear_heat_map_cancelacion(vuelos,Hstart,Hend,AAR,PAAR,kpi_objetivo,min_retraso):

    lista_Hfile = list(range(HFILE_HEATMAP_INICIO, HFILE_HEATMAP_FIN, HFILE_HEATMAP_PASO))
    lista_radios = list(range(RADIO_HEATMAP_INICIO_KM, RADIO_HEATMAP_FIN_KM, RADIO_HEATMAP_PASO_KM))

    lista_5min = calcular_demanda_5min(vuelos)

    #Mantiene el calculo que usa el heatmap de cancelacion de la referencia
    capacidad_acumulada = calcular_capacidad_acumulada(lista_5min,Hstart,Hend,AAR,PAAR)
    Hnoreg = calcular_hnoreg(lista_5min, capacidad_acumulada, Hend)

    slots = crear_slots(Hstart, Hend, Hnoreg, AAR, PAAR)

    if hasattr(vuelos,'to_dict'):
        vuelos_lista = dataframe_a_lista(vuelos)
    else:
        vuelos_lista = vuelos

    matriz_kpi = []
    for Hfile in lista_Hfile:
        fila_kpi = []
        for radio in lista_radios:

            no_afectados, exentos_radio, exentos_internacional, exentos_volando, exentos, controlados = clasificar_vuelos(
                vuelos_lista, Hfile, Hstart, Hnoreg, radio)
            slots_asignados, ground_delay, air_delay = asignar_slots(slots,vuelos_lista,exentos,controlados)
            cta = calcular_cta(vuelos_lista,ground_delay,air_delay)

            with redirect_stdout(io.StringIO()):
                cta_nuevo, ids, aerolinea = cancelar_y_recalcular(slots_asignados, cta, vuelos_lista, min_retraso)

            kpis = calcular_kpis_gdp(cta_nuevo, Hstart, Hnoreg, umbral_otp=UMBRAL_OTP_MINUTOS)

            valores_kpi = {
                'co2_total': kpis['Environment']['co2_total_kg'],
                'air_delay': kpis['Operational efficiency']['air']['total_min'],
                'retraso_irrecuperable': kpis['Operational efficiency']['retraso_irrecuperable_min'],
                'cancelados': len(ids),
            }
            valor = valores_kpi.get(kpi_objetivo, kpis['Capacity']['retraso_total_min']
            )

            fila_kpi.append(valor)


        matriz_kpi.append(fila_kpi)


#plots con IA

    df_heatmap = pd.DataFrame(matriz_kpi, index = lista_Hfile, columns = lista_radios)

    sns.heatmap(df_heatmap,annot=False,fmt=".0f",cmap="YlOrRd")
    plt.title(f"Heatmap of {kpi_objetivo} after cancellation, según Hfile y Radio R")
    plt.xlabel("Radio R (km)")
    plt.ylabel("Hfile (h)")
    crear_carpetas_salida()
    plt.savefig(CARPETA_FIGURAS / f'heatmap_cancelacion_{kpi_objetivo}.png')
    plt.show()

    Hfile_opt, radio_opt = df_heatmap.stack().idxmin()
    min_valor = df_heatmap.loc[Hfile_opt, radio_opt]

    nombres_kpi = {
        'co2_total': 'CO2 total',
        'air_delay': 'retraso en aire',
        'retraso_irrecuperable': 'retraso no recuperable',
        'cancelados': 'vuelos cancelados',
    }
    nombre_kpi = nombres_kpi.get(kpi_objetivo, 'retraso total')
    print('Mejor resultado para', nombre_kpi, ':', min_valor)
    print('Hfile:', Hfile_opt, 'h; radio:', radio_opt, 'km')

    return df_heatmap,Hfile_opt,matriz_kpi,lista_radios
