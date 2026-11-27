import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from configuracion import CARPETA_FIGURAS

def generar_tabla_kpis_comparativa(ret_antes, ret_desp, emi_antes, emi_desp, pas_antes, pas_desp, vuelos_antes, vuelos_desp):

    datos = [{'Indicador': 'Vuelos en LEMD', 'Antes del Tren': vuelos_antes, 'Luego del Tren': vuelos_desp,
              'Variación': vuelos_desp-vuelos_antes, '% Cambio': ((vuelos_desp-vuelos_antes)/vuelos_antes)*100},
             {'Indicador': 'Retraso Total GHP (min)', 'Antes del Tren': ret_antes, 'Luego del Tren': ret_desp,
              'Variación': ret_desp - ret_antes, '% Cambio': ((ret_desp - ret_antes) / ret_antes) * 100},
             {'Indicador': 'Coste Emisiones (€/gCO2)', 'Antes del Tren': emi_antes, 'Luego del Tren': emi_desp,
              'Variación': emi_desp-emi_antes, '% Cambio': ((emi_desp-emi_antes)/emi_antes)*100},
             {'Indicador': 'Coste Pasajeros y Rotación (€)', 'Antes del Tren': pas_antes, 'Luego del Tren': pas_desp,
              'Variación': pas_desp - pas_antes, '% Cambio': ((pas_desp - pas_antes) / pas_antes) * 100}]
    df_kpis = pd.DataFrame(datos)
    return df_kpis

def analizar_impacto_por_origen(asig_ret_antes, parejas_tren):

    trenes = {}
    for pareja in parejas_tren:
        origen = str(pareja['origen'])
        tiempo = float(pareja['tiempo'])
        if tiempo <= 360:
            trenes[origen] = tiempo

    filas = []
    for asig in asig_ret_antes:
        origen = asig['ADEP']
        if origen in trenes:
            filas.append(({'ADEP': origen, 'retraso': asig['retraso'], 'tiempo_avion_min': (asig['eta']-asig['etd'])}))

    df_asig = pd.DataFrame(filas)

    resumen_origen = df_asig.groupby('ADEP').agg(vuelos_cancelados=('retraso', 'count'), retraso_evitado_min=('retraso','sum'),
                                                 retraso_medio_min=('retraso', 'mean'), tiempo_avion_min=('tiempo_avion_min', 'mean')).reset_index()

    resumen_origen['tiempo_tren_min'] = resumen_origen['ADEP'].map(trenes)
    resumen_origen = resumen_origen.sort_values(by='retraso_evitado_min', ascending=False)

    return resumen_origen

def crear_grafico_comparativo_kpis(ret_antes, ret_desp, pas_antes, pas_desp,ruta_salida=CARPETA_FIGURAS/'comparativa_global.png'):
    labels = ['Total Delay GHP (min)', 'Passenger Costs (€)']
    antes = [ret_antes, pas_antes]
    despues = [ret_desp, pas_desp]

    x = range(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8,5))
    rects1 = ax.bar([i-width/2 for i in x], antes, width, label='Before Train', color='red')
    rects2 = ax.bar([i + width/2 for i in x], despues, width, label='After Train', color='blue')

    ax.set_ylabel('Magnitude')
    ax.set_title('Global Impact of Intermodality')
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(axis='y', linestyle='--', alpha=0.7)

    plt.tight_layout()
    plt.savefig(ruta_salida, dpi=300)
    plt.show()
    print(f'Gráfica guardada en: {ruta_salida}')

def crear_grafico_tiempos_origen(df_resumen_origen, ruta_salida=CARPETA_FIGURAS/'tiempos_por_origen.png'):
    df_plot = df_resumen_origen.sort_values('tiempo_tren_min', ascending = True)

    fig, ax = plt.subplots(figsize=(10,6))

    y = np.arange(len(df_plot))
    height = 0.35 #Ancho de la barra

    tiempo_tren = df_plot['tiempo_tren_min'] + 60
    tiempo_avion = df_plot['tiempo_avion_min'] + 150

    barras_tren = ax.barh(y-height/2, tiempo_tren, height=height, label='Train D2D (+60 min)', color = 'green')
    barras_avion = ax.barh(y+height/2, tiempo_avion, height=height, label='Plane nominal D2D (+150 min)', color = 'blue')

    ax.bar_label(barras_tren, padding=3, fmt='%.0f min', fontsize=9)
    ax.bar_label(barras_avion, padding=3, fmt='%.0f min', fontsize=9)

    ax.set_yticks(y)
    ax.set_yticklabels(df_plot['ADEP'])
    ax.set_xlabel('Total D2D time (min)')
    ax.set_title('Comparison of D2D time by Origin (Train vs Plane)')
    ax.legend(loc='lower right')
    ax.grid(axis='x', linestyle='--', alpha=0.7)

    plt.tight_layout()
    plt.savefig(ruta_salida, dpi=300)
    plt.show()
    print(f'Gráfica guardada en: {ruta_salida}')

