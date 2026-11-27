import pandas as pd
import matplotlib.pyplot as plt
from configuracion import *



#Lee un archivo usando el separador indicado
def abrir_archivo(nombre, separacion):
    #pandas lee el archivo y usa el separador que se le pasa
    vuelos = pd.read_csv(nombre,sep=separacion)
    return vuelos



#Cuenta las salidas desde Madrid en cada hora del dia
def contar_vuelos_hora_salida(archivo):

    #Conserva solo los vuelos que salen desde LEMD
    salidas = archivo[archivo['ADEP'] == 'LEMD'].copy()

    #Convierte la hora de salida a un numero de hora entre 0 y 23
    salidas['hora'] = pd.to_datetime(salidas['ETD'],format='%H:%M:%S').dt.hour

    #Cuenta cuantas salidas hay en cada hora
    conteo = salidas['hora'].value_counts()

    lista = []

    #Crea 24 resultados, incluyendo con cero las horas sin vuelos
    for hora in range(24):

        if hora in conteo:
            lista.append(conteo[hora])
        else:
            lista.append(0)

    return lista



#Cuenta las llegadas a Madrid en cada hora del dia
def contar_vuelos_hora_llegada(archivo):

    #Conserva solo los vuelos que llegan a LEMD
    llegadas = archivo[archivo['ADES'] == 'LEMD'].copy()

    #Extrae la hora de llegada y cuenta los vuelos por hora
    llegadas['hora'] = pd.to_datetime(llegadas['ETA'],format='%H:%M:%S').dt.hour

    conteo = llegadas['hora'].value_counts()

    lista = []

    #Devuelve una posicion por hora del dia para poder graficarlas
    for hora in range(24):

        if hora in conteo:
            lista.append(conteo[hora])
        else:
            lista.append(0)

    return lista




#Cuenta las llegadas en intervalos de cinco minutos
def calcular_demanda_5min(archivo):

    #La demanda solo cuenta vuelos que aterrizan en LEMD
    llegadas = archivo[archivo['ADES'] == 'LEMD'].copy()

    #Convierte ETA a minutos desde medianoche y busca su intervalo de 5 minutos
    llegadas['minutos_eta'] = (pd.to_timedelta(llegadas['ETA']).dt.total_seconds() / 60)

    llegadas['intervalo'] = (llegadas['minutos_eta'] // 5) * 5

    #Cuenta cuantas llegadas pertenecen a cada intervalo
    conteo = (llegadas['intervalo'].value_counts())

    lista = []

    #Recorre el dia completo, tambien para intervalos sin llegadas
    for minuto in range(0, 24 * 60, 5):

        if minuto in conteo:
            lista.append(conteo[minuto])
        else:
            lista.append(0)

    return lista




#Suma cada intervalo al anterior para calcular la demanda acumulada
def calcular_demanda_acumulada(lista_5min):

    #Suma la demanda de cada intervalo a las llegadas anteriores
    acumulada = []
    total = 0

    for valor in lista_5min:
        total = total + valor
        acumulada.append(total)

    return acumulada



#Calcula la capacidad acumulada usando PAAR y AAR segun la hora
def calcular_capacidad_acumulada(demanda,Hstart,Hend,AAR,PAAR):

    #Convierte el inicio y el fin del periodo reducido a posiciones de 5 minutos
    capacidad = []

    idx_start = int(Hstart * 60 / 5)
    idx_end = int(Hend * 60 / 5)

    #Calcula cuantas llegadas pueden atenderse en cada intervalo
    for i in range(len(demanda)):

        if i < idx_start:
            #Antes del GDP, la capacidad sigue las llegadas observadas
            capacidad.append(demanda[i])

        elif i < idx_end:
            #Durante la regulacion, la capacidad aumenta segun PAAR
            if i == 0:
                anterior = 0
            else:
                anterior = capacidad[i - 1]
            capacidad.append(anterior + PAAR / 12)

        else:
            #Despues de Hend, vuelve a crecer segun la capacidad normal AAR
            anterior = capacidad[i - 1]
            capacidad.append(anterior + AAR / 12)

    return capacidad




#Busca cuando la capacidad vuelve a alcanzar la demanda tras la regulacion
def calcular_hnoreg(demanda,capacidad,Hend):

    #Empieza a buscar al terminar el periodo de capacidad reducida.
    idx_end = int(Hend * 60 / 5)

    #La recuperacion ocurre en el primer intervalo donde la capacidad alcanza la demanda
    for i in range(idx_end,len(demanda)):
        if capacidad[i] >= demanda[i]:
            return i * 5 / 60

    #None indica que la demanda no se recupera durante el dia analizado
    return None


#Estima el retraso minimo sumando la diferencia de demanda y capacidad
def calcular_retraso_teorico(demanda, capacidad):
    retraso_total = 0
    #Solo hay vuelos esperando cuando la demanda supera la capacidad
    for i in range(len(demanda)):
        vuelos_en_espera = demanda[i] - capacidad[i]
        if vuelos_en_espera > 0:
            retraso_total += vuelos_en_espera * 5
    return retraso_total


#Convierte las filas del archivo 109 al formato que usan los calculos
def dataframe_a_lista(df):

    #Convierte cada fila del archivo 109 al formato que usan las tareas GHP/GDP
    vuelos = []

    id_vuelo = 0

#Ayuda de la IA
    for _, fila in df.iterrows():

        #Solo llegadas a Madrid
        if fila['ADES'] != 'LEMD':
            continue

        #Omite los vuelos que no tienen distancia o numero de asientos
        try:
            if pd.isna(fila['distancia_km']) or pd.isna(fila['size_seats_avg']):
                continue

            eta = minutos(
                fila['ETA']
            )

            etd = minutos(
                fila['ETD']
            )

        except (KeyError, TypeError, ValueError):

            continue

        #Ajusta la hora de salida si el vuelo cruza medianoche
        if etd > eta:
            etd = etd - 24 * 60

        #Guarda solo los campos que necesitan los calculos posteriores
        vuelo = {

            'id': id_vuelo,
            'arcid': fila['ARCID'],
            'ADEP': fila['ADEP'],
            'eta': eta,
            'etd': etd,
            'distancia': float(fila['distancia_km']),
            'internacional': (fila['fuera_ecac'] == 'SI'),
            'aerolinea': fila['aerolinea'],
            'recat': fila['recat'],
            'seats': int(float(fila['size_seats_avg']))
        }

        vuelos.append(vuelo)

        id_vuelo += 1

    return vuelos



#Convierte una hora HH:MM:SS a minutos
def minutos(hora):

    #Divide el texto HH:MM:SS para convertir cada parte a numero
    partes = str(hora).split(':')

    horas = int(partes[0])
    minuto = int(partes[1])
    segundos = int(partes[2])

    #Devuelve minutos desde medianoche, incluyendo la fraccion de segundos
    return (horas * 60 + minuto + segundos / 60
)






#Dibuja las curvas de demanda y capacidad acumuladas
def crear_grafica_agregada(
        archivo,
        Hstart,
        Hend,
        AAR,
        PAAR):

    #Calcula la demanda observada y la suma a lo largo del dia
    demanda_5min = calcular_demanda_5min(archivo)

    demanda = calcular_demanda_acumulada(demanda_5min)

    #Calcula la capacidad acumulada con los limites horarios y AAR/PAAR
    capacidad = calcular_capacidad_acumulada(demanda,Hstart,Hend,AAR,PAAR)

    #Busca a que hora la capacidad vuelve a alcanzar la demanda
    Hnoreg = calcular_hnoreg(demanda,capacidad,Hend)

    #Crea una hora para cada intervalo de cinco minutos del grafico
    horas = []

    for i in range(len(demanda)):

        horas.append(i * 5 / 60)

    #Dibuja demanda, capacidad y las horas principales de la regulacion, ayuda de la IA
    plt.figure()

    plt.plot(horas,demanda,label='Demanda acumulada')

    plt.plot(horas,capacidad,label='Capacidad acumulada')

    plt.axvline(Hstart,linestyle='--',label='Hstart')

    plt.axvline(Hend,linestyle='--',label='Hend')

    if Hnoreg is not None:

        plt.axvline(Hnoreg,linestyle='--',label='HNoReg')

    plt.xlabel('Hora del día')

    plt.ylabel('Vuelos acumulados')

    plt.title('Demanda acumulada vs capacidad')

    plt.legend()

    #Asegura que exista la carpeta de figuras antes de guardar IA

    crear_carpetas_salida()

    plt.savefig(CARPETA_FIGURAS / 'checkpoint2_demanda_acumulada.png')

    plt.show()

    return Hnoreg






#Dibuja las llegadas por hora y las capacidades del aeropuerto, IA
def crear_diagrama(lista_llegada,Hfile,Hstart,Hend,AAR,PAAR):

    #El eje horizontal representa cada hora del dia
    horas = list(range(24))

    plt.figure()

    # Dibuja el numero de llegadas y marca las horas y capacidades del GDP.
    plt.bar(horas,lista_llegada)

    plt.axvline(Hfile,linestyle='--',label='Hfile')

    plt.axvline(Hstart,linestyle='--',label='Hstart')

    plt.axvline(Hend,linestyle='--',label='Hend')

    plt.axhline(PAAR,linestyle='--',label='PAAR')

    plt.axhline(AAR,linestyle='--',label='AAR')

    plt.xlabel('Hora')

    plt.ylabel('Número de vuelos')

    plt.title('Llegadas a LEMD por hora')

    plt.xticks(range(24))

    plt.legend()

    # Guarda la figura en la carpeta de resultados IA
    crear_carpetas_salida()

    plt.savefig(CARPETA_FIGURAS / 'checkpoint1_histograma.png')

    plt.show()




#Devuelve la tabla local de modelos, categorias y asientos medios, ayuda de IA
def buscar_tabla_flota():

    # Avisa con un error claro si falta el archivo necesario.
    if not ARCHIVO_FLOTA.exists():
        raise FileNotFoundError('Falta el archivo datos/fleet_cat_seat.')
    return ARCHIVO_FLOTA




# Prepara los archivos 101 a 109 y añade datos de flota a las llegadas, ayuda de IA
def preparar_archivos_llegadas():

    # Crea la carpeta de salida y carga todos los vuelos del archivo original.
    crear_carpetas_salida()
    vuelos = pd.read_csv(ARCHIVO_VUELOS, sep=';')



    #El archivo 101 contiene solo los vuelos que llegan a Madrid
    llegadas = vuelos[vuelos['ADES'] == 'LEMD'].copy()
    llegadas.to_csv(CARPETA_TEXTOS / '101_ADES-MADRID.txt', sep=';', index=False)



    #Carga los datos generales de categoria y asientos por tipo de avion
    flota = pd.read_csv(buscar_tabla_flota(), sep=';')[
        ['f', 'recat', 'size_seats_avg']
    ]
    flota_extra = pd.read_csv(ARCHIVO_FLOTA_EXTRA, sep=';')


    #Compara cada tipo de avion con la tabla general de flota




    # Los archivos 102 y 103 separan los encontrados de los que faltan (ayuda de ia)
    con_flota = llegadas.merge(flota, how='left', left_on='ATYP', right_on='f')
    encontradas = con_flota[con_flota['recat'].notna()].copy()
    no_encontradas = con_flota[con_flota['recat'].isna()].copy()
    columnas_vuelo = list(llegadas.columns)
    columnas_flota = ['recat', 'size_seats_avg']

    encontradas[columnas_vuelo + columnas_flota].to_csv(
        CARPETA_TEXTOS / '102_llegadas_con_datos_avion.txt', sep=';', index=False
    )
    no_encontradas[columnas_vuelo].to_csv(
        CARPETA_TEXTOS / '103_llegadas_sin_datos_avion.txt', sep=';', index=False
    )

    # Busca en el archivo extra los tipos que no aparecieron en la tabla general
    buscadas = no_encontradas[columnas_vuelo].merge(
        flota_extra[['f', 'recat', 'size_seats_avg']],
        how='inner', left_on='ATYP', right_on='f',
    )
    buscadas[columnas_vuelo + columnas_flota].to_csv(
        CARPETA_TEXTOS / '105_llegadas_con_datos_avion_buscados.txt',
        sep=';', index=False,
    )
    todas = pd.concat(
        [encontradas[columnas_vuelo + columnas_flota],
         buscadas[columnas_vuelo + columnas_flota]],
        ignore_index=True,
    )

    #Estos prefijos identifican los paises dentro de la zona ECAC usada por la tarea
    prefijos_ecac = {
        'LA', 'UD', 'LO', 'UB', 'EB', 'LQ', 'LB', 'LD', 'LC', 'LK',
        'EK', 'EE', 'EF', 'LF', 'UG', 'ED', 'ET', 'LG', 'LH', 'BI',
        'EI', 'LI', 'EV', 'EY', 'EL', 'LM', 'LY', 'EH', 'LW', 'EN',
        'EP', 'LP', 'LU', 'LR', 'LZ', 'LJ', 'LE', 'GC', 'GE', 'ES',
        'LS', 'LT', 'UK', 'EG',
    }

    #Obtiene las letras iniciales del identificador de vuelo
    def sacar_aerolinea(codigo):
        # La aerolinea ocupa las letras iniciales del identificador del vuelo.
        aerolinea = ''
        for letra in str(codigo):
            if not letra.isalpha():
                break
            aerolinea += letra
        return aerolinea




    #Estima la distancia recorrida por el avion en ese vuelo
    #FUNCION IMPORTANTE
    def calcular_distancia(fila):
        #Calcula duracion de vuelo y corrige el caso en que cruza medianoche

        salida = minutos(fila['ETD'])
        llegada = minutos(fila['ETA'])
        if llegada < salida:
            llegada += 24 * 60


        #Resta el tiempo de taxi y obtiene el tiempo estimado en el aire
        minutos_en_aire = (llegada - salida - float(fila['TT']) - FACTOR_TAXI_ENTRADA_LEMD_MIN)
        categoria = fila['recat']

        if categoria not in VELOCIDAD_CRUCERO_KMH:
            raise ValueError('No hay una velocidad configurada para la categoria ' + str(categoria))

        #Busca la velocidad de crucero para la categoria del avion
        velocidad = VELOCIDAD_CRUCERO_KMH[categoria]

        #Convierte minutos y km/h a una distancia estimada en kilometros
        return round(max(0, minutos_en_aire) * velocidad / 60, 1)

    #Añade distancia, pertenencia a ECAC y aerolinea a cada llegada

    todas['distancia_km'] = todas.apply(calcular_distancia, axis=1)

    todas['fuera_ecac'] = todas['ADEP'].str[:2].apply(lambda prefijo: 'NO' if prefijo in prefijos_ecac else 'SI')

    todas['aerolinea'] = todas['ARCID'].apply(sacar_aerolinea)

    #Guarda archivos intermedios para que las siguientes tareas usen los datos preparados
    todas.to_csv(CARPETA_TEXTOS / '106_fichero_resultado_fleet.txt', sep=';', index=False)
    todas.to_csv(CARPETA_TEXTOS / '107_llegadas_con_distancia.txt', sep=';', index=False)
    todas.to_csv(CARPETA_TEXTOS / '108_llegadas_con_ecac.txt', sep=';', index=False)
    todas.to_csv(CARPETA_TEXTOS / '109_llegadas_completas.txt', sep=';', index=False)

    pendientes = len(no_encontradas) - len(buscadas)
    print('\nPREPARACION DE VUELOS TERMINADA')
    print('Vuelos que llegan a LEMD:', len(llegadas))
    print('Vuelos con categoria y asientos:', len(todas))
    print('Modelos que todavia necesitan datos:', pendientes)
    print('Archivo principal: outputs/texts/109_llegadas_completas.txt')
    return todas




#Separa los vuelos en retraso en tierra, en aire y dentro del radio
def crear_ficheros_desde_109(archivo, Hfile, Hstart, Hnoreg, radio):


    #Carga las llegadas y conserva solo las que tienen destino Madrid.
    vuelos = pd.read_csv(archivo, sep=';')
    vuelos = vuelos[vuelos['ADES'] == 'LEMD'].copy()
    salida_min = pd.to_timedelta(vuelos['ETD']).dt.total_seconds() / 60
    llegada_min = pd.to_timedelta(vuelos['ETA']).dt.total_seconds() / 60


    #Si no hay hora de recuperacion, considera valido el resto del dia
    if Hnoreg is None:
        Hnoreg = 24

    # Selecciona vuelos dentro del periodo GDP, radio y zona ECAC para tierra (AYUDA DE IA)
    tierra = vuelos[
        (llegada_min >= Hstart * 60)
        & (llegada_min <= Hnoreg * 60)
        & (salida_min > Hfile * 60 + MARGEN_PUBLICACION_GDP_MINUTOS)
        & (vuelos['distancia_km'] <= radio)
        & (vuelos['fuera_ecac'] == 'NO')
    ]


    # Los vuelos ya en el aire al publicarse el GDP se guardan aparte.
    aire = vuelos[salida_min <= Hfile * 60 + MARGEN_PUBLICACION_GDP_MINUTOS]


    # Guarda tambien todos los vuelos que entran en el radio establecido.
    dentro_radio = vuelos[vuelos['distancia_km'] <= radio]


    #Escribe cada grupo en su archivo de salida
    tierra.to_csv(CARPETA_TEXTOS / '110_ground_delay.txt', sep=';', index=False)
    aire.to_csv(CARPETA_TEXTOS / '111_air_delay.txt', sep=';', index=False)
    dentro_radio.to_csv(CARPETA_TEXTOS / '112_dentro_radio.txt', sep=';', index=False)




