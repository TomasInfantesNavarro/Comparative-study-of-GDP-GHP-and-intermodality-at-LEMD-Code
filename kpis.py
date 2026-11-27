#KPIS

from codigo.emisiones_comun_gdp_ghp.computation import *
from configuracion import *



#ESTADISTICAS DE LOS RETRASOS,
#ayuda de la inteligencia artificial para las formulas y decir que kpis era imprescindible añadir
def calcular_estadisticas(retrasos):

#Caso de delay = 0
    if len(retrasos) == 0:
        return {
            'n_vuelos': 0,
            'n_con_retraso': 0,
            'total_min': 0,
            'max_min': 0,
            'media_min': 0,
            'rsd': 0
        }

    # Retraso total (suma toda la lista)
    total = 0
    for retraso in retrasos:
        total = total + retraso


    # Retraso medio (calcula la media)
    media = total / len(retrasos)


    # Retraso maximo (compara y guarda el mas grande)
    maximo = retrasos[0]
    for retraso in retrasos:
        if retraso > maximo:
            maximo = retraso


    # Numero de vuelos con retraso (cuenta la lista)
    n_con_retraso = 0
    for retraso in retrasos:
        if retraso > 0:
            n_con_retraso = n_con_retraso + 1


    # Desviacion estandar (formula actual - media al cuadrado)
    suma = 0
    for retraso in retrasos:
        suma = suma + (retraso - media) ** 2

    #Entre los totales
    desviacion = (suma / len(retrasos)) ** 0.5


    # RSD (dispersion relativa de retrasos)
    if media > 0:
        rsd = desviacion / media
    else:
        rsd = 0

    #Devuelve los valores calculados
    return {
        'n_vuelos': len(retrasos),
        'n_con_retraso': n_con_retraso,
        'total_min': total,
        'max_min': maximo,
        'media_min': media,
        'rsd': rsd
    }






#RETRASO IRRECUPERABLE
def calcular_retraso_irrecuperable(vuelos_tierra,Hstart):

    total = 0
    Hstart_min = Hstart * 60

    #Ground delay
    for vuelo in vuelos_tierra:
        etd = vuelo.get('etd')
        if etd is None:
            continue


        #Nueva hora de salida
        nueva_salida = (etd+ vuelo['retraso'] )


        # Parte del retraso que llega, ayuda de la IA
        retraso = (min(nueva_salida,Hstart_min)- etd)
        if retraso > 0:
            total = total + retraso
    return total


#RETRASOS POR AEROLINEA
def calcular_kpis_aerolinea(vuelos_afectados):

    aerolineas = {}

    for vuelo in vuelos_afectados:
        aerolinea = vuelo['aerolinea']

        if aerolinea not in aerolineas:
            aerolineas[aerolinea] = {'vuelos': 0, 'retraso_total_min': 0, 'retraso_max_min': 0}

        # Numero de vuelos
        aerolineas[aerolinea]['vuelos'] = (aerolineas[aerolinea]['vuelos']+ 1)
        # Retraso total aerolinea
        aerolineas[aerolinea]['retraso_total_min'] = (aerolineas[aerolinea]['retraso_total_min']+ vuelo['retraso'])
        # Retraso maximo
        if (vuelo['retraso'] > aerolineas[aerolinea]['retraso_max_min']):
            aerolineas[aerolinea]['retraso_max_min'] = vuelo['retraso']


    # Crear lista final
    resultado = []

    for aerolinea in aerolineas:

        datos = aerolineas[aerolinea]


        # Retraso medio
        if datos['vuelos'] > 0:
            datos['retraso_medio_min']= (datos['retraso_total_min']/ datos['vuelos'])

        else:
            datos['retraso_medio_min'] = 0

        resultado.append((aerolinea,datos))
    return resultado


#CALCULAR TODOS LOS KPIs
def calcular_kpis_gdp(cta, Hstart=HORA_INICIO, Hnoreg=None, umbral_otp=UMBRAL_OTP_MINUTOS, Hend=HORA_FIN):

    # Separar vuelos
    vuelos_tierra = []
    vuelos_aire = []
    vuelos_afectados = []


    for vuelo in cta:

        if vuelo['tipo'] == 'tierra':

            vuelos_tierra.append(vuelo)

        elif vuelo['tipo'] == 'aire':

            vuelos_aire.append(vuelo)


        if vuelo['tipo'] != 'ninguno':

            vuelos_afectados.append(vuelo)


    # Crear listas de retrasos


    retrasos_tierra = []

    for vuelo in vuelos_tierra:

        retrasos_tierra.append(vuelo['retraso'])



    retrasos_aire = []

    for vuelo in vuelos_aire:

        retrasos_aire.append(vuelo['retraso'])



    retrasos_totales = []

    for vuelo in vuelos_afectados:

        retrasos_totales.append(vuelo['retraso'])


    # Estadisticas
    estadisticas_total = (calcular_estadisticas(retrasos_totales))
    estadisticas_tierra = (calcular_estadisticas(retrasos_tierra))
    estadisticas_aire = (calcular_estadisticas(retrasos_aire))




    #CAPACITY
    capacity = {
        'HNoReg_h': Hnoreg,

        'vuelos_afectados': estadisticas_total['n_vuelos'],

        'vuelos_con_retraso': estadisticas_total['n_con_retraso'],

        'retraso_total_min':estadisticas_total['total_min'],

        'retraso_medio_min':estadisticas_total['media_min'],

        'retraso_max_min':estadisticas_total['max_min']
    }


    #OPERATIONAL EFFICIENCY (mide en porcentaje de retraso en aire y el irrecuperable: aviones que han despegado mas tarde)
    #Ayuda de Inteligencia artificial

    if estadisticas_total['total_min'] > 0:

        porcentaje_aire = (100* estadisticas_aire['total_min']/ estadisticas_total['total_min'])

    else:

        porcentaje_aire = 0


    retraso_irrecuperable = (calcular_retraso_irrecuperable(vuelos_tierra,Hstart))


    operational_efficiency = {'ground':estadisticas_tierra, 'air':estadisticas_aire, '%_retraso_en_aire':porcentaje_aire, 'retraso_irrecuperable_min': retraso_irrecuperable}



    #PREDICTABILITY
    #Ayuda de Inteligencia artificial
    vuelos_otp = 0

    for vuelo in vuelos_afectados:

        if vuelo['retraso'] <= umbral_otp:
            vuelos_otp = (vuelos_otp + 1)


    if len(vuelos_afectados) > 0:
        otp = (100* vuelos_otp/ len(vuelos_afectados))

    else:
        otp = 0


    predictability = {

        'rsd_ground':estadisticas_tierra['rsd'],

        'rsd_air':estadisticas_aire['rsd'],

        'OTP_<=15min_%':otp

    }


    #ENVIRONMENT: debido al retraso cuanto mas co2 se ha gastado en tierra y aire?

    #TIERRA
    co2_tierra = 0

    for vuelo in vuelos_tierra:

        co2_minuto = (co2_por_minuto_tierra(vuelo))

        co2_tierra = (co2_tierra + co2_minuto * vuelo['retraso'])


    #AIRE
    co2_aire = 0

    for vuelo in vuelos_aire:

        co2_minuto = (co2_por_minuto_aire(vuelo))

        co2_aire = (co2_aire + co2_minuto * vuelo['retraso'])



    environment = {
        'co2_ground_kg': co2_tierra,
        'co2_air_kg': co2_aire,
        'co2_total_kg': co2_tierra + co2_aire
    }


    #ACCESS AND EQUITY: analiza el retraso por aerolinea
    access_equity = (calcular_kpis_aerolinea(vuelos_afectados))

    #JUNTAR TODOS LOS KPIs
    kpis = {

        'Capacity': capacity,

        'Operational efficiency': operational_efficiency,

        'Predictability': predictability,

        'Environment': environment,

        'Access and Equity': access_equity
    }

    return kpis


#MOSTRAR LOS KPIs
def imprimir_kpis_gdp(kpis):
    capacidad = kpis['Capacity']
    tierra = kpis['Operational efficiency']['ground']
    aire = kpis['Operational efficiency']['air']
    eficiencia = kpis['Operational efficiency']
    previsibilidad = kpis['Predictability']
    emisiones = kpis['Environment']



#Prints escritos con inteligencia artificial
    print('\nRESULTADOS DEL GDP')
    print('Vuelos afectados:', capacidad['vuelos_afectados'])
    print('Vuelos con retraso:', capacidad['vuelos_con_retraso'])
    print('Retraso total:', capacidad['retraso_total_min'], 'min')
    print('Retraso medio:', capacidad['retraso_medio_min'], 'min')
    print('Retraso maximo:', capacidad['retraso_max_min'], 'min')
    print('Retraso en tierra:', tierra['total_min'], 'min')
    print('Retraso en aire:', aire['total_min'], 'min')
    print('Retraso no recuperado:', eficiencia['retraso_irrecuperable_min'], 'min')
    print(f'Vuelos puntuales ({UMBRAL_OTP_MINUTOS} min o menos):', previsibilidad['OTP_<=15min_%'], '%')
    print('CO2 total por retrasos:', emisiones['co2_total_kg'], 'kg')
    print('CO2 en tierra:', emisiones['co2_ground_kg'], 'kg')
    print('CO2 en aire:', emisiones['co2_air_kg'], 'kg')

    aerolineas = sorted(kpis['Access and Equity'],key=lambda fila: fila[1]['retraso_total_min'],reverse=True,)[:5]

    if aerolineas:
        print('Aerolineas con mas retraso total:')
        for aerolinea, datos in aerolineas:
            print(aerolinea, ':', datos['retraso_total_min'], 'min en', datos['vuelos'], 'vuelos')
