#HEATMAPS, en este documento nos hemos ayudado bastante de la inteligencia artificial para los plots,
#de esta forma tenemos plots limpios, ordenados, ademas hemos conseguido que se nos guarden en outputs

from codigo.gdp_clasico.crear_slots import *
from codigo.gdp_clasico.clasificar import *
from codigo.funciones_generales import *
from codigo.gdp_clasico.kpis import *
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from configuracion import *



# Compara distintos Hfile y radios para buscar el mejor valor del indicador.
def crear_heat_map(vuelos,Hstart,Hend,AAR,PAAR,kpi_objetivo):

#Lista de diferentes iteraciones (puestas a mano)
    lista_Hfile = list(range(HFILE_HEATMAP_INICIO, HFILE_HEATMAP_FIN, HFILE_HEATMAP_PASO))
    lista_radios = list(range(RADIO_HEATMAP_INICIO_KM, RADIO_HEATMAP_FIN_KM, RADIO_HEATMAP_PASO_KM))


#Se calcula por primera vez la hnoreg, sera el valor de comparacion, Hnoreg solo depende de Hstart, Hend, AAR y PAAR (no de Hfile ni radio)
    lista_5min = calcular_demanda_5min(vuelos)
    demanda_acumulada = calcular_demanda_acumulada(lista_5min)
    capacidad_acumulada = calcular_capacidad_acumulada(demanda_acumulada,Hstart,Hend,AAR,PAAR)
    Hnoreg = calcular_hnoreg(demanda_acumulada, capacidad_acumulada, Hend)

#Los slots dependen de lo mismo que Hnoreg, se calculan 1 vez tambien solo
    slots = crear_slots(Hstart, Hend, Hnoreg, AAR, PAAR)

#Convierte a dataframe, para poder usar la lista tal cual
    if hasattr(vuelos,'to_dict'):
        vuelos_lista = dataframe_a_lista(vuelos)
    else:
        vuelos_lista = vuelos

#Doble bucle que recorre los valores de Hfile y los valores del radio
    matriz_kpi = []
    for Hfile in lista_Hfile:
        fila_kpi = []
        for radio in lista_radios:

        #Como las condiciones son diferentes, se vuelve a filtrar los vuelos que aplican para la regulacion y los que no.
            no_afectados, exentos_redio, exentos_internacional, exentos_volando, exentos, controlados = clasificar_vuelos(
                vuelos_lista, Hfile, Hstart, Hnoreg, radio)


            #Los slots se vuelven a reasignar
            slots_asignados, ground_delay, air_delay = asignar_slots(slots,vuelos_lista,exentos,controlados)
            cta = calcular_cta(vuelos_lista,ground_delay,air_delay)
            kpis = calcular_kpis_gdp(cta, Hstart, Hnoreg, umbral_otp=UMBRAL_OTP_MINUTOS)


#Segun el kpi, filtra los valores para graficar
            valores_kpi = {
                'co2_total': kpis['Environment']['co2_total_kg'],
                'air_delay': kpis['Operational efficiency']['air']['total_min'],
                'retraso_irrecuperable': kpis['Operational efficiency']['retraso_irrecuperable_min'],
                'co2_ground': kpis['Environment']['co2_ground_kg'],
            }
            valor = valores_kpi.get(
                kpi_objetivo, kpis['Capacity']['retraso_total_min']
            )

#Se añaden a la matriz creada
            fila_kpi.append(valor)
        matriz_kpi.append(fila_kpi)

#Se convierte la matriz en un data frame y se hace el plot con colores
    df_heatmap = pd.DataFrame(matriz_kpi, index = lista_Hfile, columns = lista_radios)

    sns.heatmap(df_heatmap,annot=False,fmt=".0f",cmap="YlOrRd")
    plt.title(f"Heatmap of {kpi_objetivo} según Hfile y Radio R")
    plt.xlabel("Radio R (km)")
    plt.ylabel("Hfile (h)")
    crear_carpetas_salida()
    plt.savefig(CARPETA_FIGURAS / f'heatmap_{kpi_objetivo}.png')
    plt.show()

    min_valor = float('inf')
    Hfile_opt = None
    radio_opt = None

    for Hfile in df_heatmap.index:
        for radio in df_heatmap.columns:
            valor_actual = df_heatmap.loc[Hfile,radio]

            if valor_actual < min_valor:
                min_valor = valor_actual
                Hfile_opt = Hfile
                radio_opt = radio

    nombres_kpi = {
        'co2_total': 'CO2 total',
        'air_delay': 'retraso en aire',
        'retraso_irrecuperable': 'retraso no recuperable',
        'co2_ground': 'CO2 en tierra',
    }
    nombre_kpi = nombres_kpi.get(kpi_objetivo, 'retraso total')
    print('Mejor resultado para', nombre_kpi, ':', min_valor)
    print('Hfile:', Hfile_opt, 'h; radio:', radio_opt, 'km')

    return df_heatmap,Hfile_opt,matriz_kpi,lista_radios






# Dibuja juntos los indicadores obtenidos para comparar sus resultados. Grafica de 3
def grafica_vs(co2_total,air_delay,unrecoverable_delay, Hfile_opt,lista_radios):

    #Parametros de df_heatmap ( una por cada kpi)
    lista_air_delay = air_delay.loc[Hfile_opt]
    lista_co2_total = co2_total.loc[Hfile_opt]
    lista_unrecoverable = unrecoverable_delay.loc[Hfile_opt]

#Crea una figura con 3 subgraficas apiladas de forma vertical
#Asi podemos ver los mismos ejes pero con diferentes referencias
    fig, (ax1, ax2, ax3) = plt.subplots(3,1, sharex=True)

    ax1.plot(lista_radios,lista_air_delay, color = 'red')
    ax2.plot(lista_radios,lista_co2_total, color = 'blue')
    ax3.plot(lista_radios,lista_unrecoverable, color = 'green')

    ax1.set_ylabel('Air delay (min)')
    ax2.set_ylabel('CO2 total (kg)')
    ax3.set_ylabel('Unrecoverable delay (min)')

    plt.title(f'Comparation graph with Hfile {Hfile_opt} h')
    plt.tight_layout()
    crear_carpetas_salida()
    plt.savefig(CARPETA_FIGURAS / f'comparacion_hfile_{Hfile_opt}.png')

    plt.show()





# Dibuja los vuelos y la capacidad durante el periodo regulado.
def histograma_regulado(cta, Hstart, Hend, AAR, PAAR):
    """Dibuja y guarda las llegadas asignadas por hora."""
    vuelos_por_hora = [0] * 24
    for vuelo in cta:
        hora = int(vuelo['cta'] // 60)
        if 0 <= hora < 24:
            vuelos_por_hora[hora] += 1

    plt.figure()
    plt.bar(range(24), vuelos_por_hora)
    plt.axhline(AAR, linestyle='--', label='AAR')
    plt.axhline(PAAR, linestyle='--', label='PAAR')
    plt.axvline(Hstart, linestyle='--', label='Hstart')
    plt.axvline(Hend, linestyle='--', label='Hend')
    plt.xlabel('Hora')
    plt.ylabel('Vuelos')
    plt.title('Llegadas despues de asignar slots')
    plt.xticks(range(24))
    plt.legend()
    crear_carpetas_salida()
    plt.savefig(CARPETA_FIGURAS / 'checkpoint3_histograma_regulacion.png')
    plt.show()



