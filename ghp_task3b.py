#GHP optimizando coste de las salidas, turn delay



from codigo.ghp_optimizacion.ghp_task3a import *
from codigo.funciones_generales import *
from configuracion import *

#Lee el 109 y devuelve las matriculas
def leer_matriculas(ruta_109):

    # Enlaza el código ARCID del vuelo con la matrícula del avión.

    # Cada fila de salida relaciona el codigo del vuelo con la matricula.
    lista = []
    f = open(ruta_109, 'r')
    primera = True
    for linea in f:

        #La primera linea contiene los nombres de las columnas
        if primera:
            primera = False
            continue

        #Separa las columnas del fichero y omite filas incompletas
        campos = linea.strip().split(';')

        if len(campos) < 5:
            continue

        # Guarda el codigo del vuelo y la matricula del avion.
        lista.append([campos[0], campos[4]])
    f.close()
    return lista


# Lee el LEMD y guarda las salidas (igual que antes pero con salidas
def leer_salidas(ruta_lemd):

    # Extrae las horas de salida desde LEMD para reconstruir la rotación del avión.

    # Guarda la matricula del avion y la hora de cada salida desde LEMD.
    lista = []
    f = open(ruta_lemd, 'r')
    primera = True

    for linea in f:

        if primera:

            primera = False
            continue

        campos = linea.strip().split(';')

        if len(campos) < 9:
            continue

        #En el archivo, ADEP indica el aeropuerto desde el que sale el vuelo

        if campos[2] == 'LEMD':          # ADEP = LEMD -> es una salida
            lista.append([campos[4], minutos(campos[6])])
    f.close()
    return lista


# Calcula el coste de los retrasos que pasan al siguiente vuelo del avion.
def coste_turnaround(asignaciones,vuelos_lista,LF,ruta_109=ARCHIVO_LLEGADAS_COMPLETAS,ruta_lemd=ARCHIVO_VUELOS,min_turn=MINUTOS_ESCALAJE_TURNO):

    # Estima el coste adicional cuando el retraso de llegada afecta al siguiente vuelo del avión.

    # Carga la relacion de aviones y sus salidas para buscar la siguiente rotacion.
    matriculas = leer_matriculas(ruta_109)
    salidas = leer_salidas(ruta_lemd)

    coste_total = 0.0
    n_propagados = 0

    #Revisa cada vuelo asignado por GHP
    for asignacion in asignaciones:
        #Busca el avion asignado para obtener su matricula y sus asientos

        arcid = None
        asientos = None


        for v in vuelos_lista:
            if v['id'] == asignacion['id']:
                if 'arcid' in v:
                    arcid = v['arcid']

                elif 'ARCID' in v:
                    arcid = v['ARCID']

                else:
                    arcid = v['id']



                if 'seats' in v:
                    asientos = float(v['seats'])

                elif 'size_seats_avg' in v:
                    asientos = float(v['size_seats_avg'])


                break


        #Caso de no encontrar matricula o asientos (error)
        if arcid is None:
            #Sin codigo de avion no se puede encontrar su matricula
            continue
        if asientos is None or asientos <= 0:
            raise ValueError('Falta el numero de asientos reales del avion ' + str(arcid))




        #Busca la matricula correspondiente a ese avion
        rm = None
        for m in matriculas:
            if m[0] == arcid:
                rm = m[1]
                break


        if rm is None:
            #Sin matricula no se puede localizar la siguiente salida del avion
            continue


        #Busca la primera salida posterior a la llegada del avion
        #Ayuda de IA
        salidas_siguientes = []
        for s in salidas:

            if s[0] == rm and s[1] > asignacion['eta']:
                salidas_siguientes.append(s[1])

        if not salidas_siguientes:
            continue  #No hay otro vuelo que pueda recibir retraso


        #La salida mas temprana posterior es el vuelo que podria verse afectado
        etd_siguiente = min(salidas_siguientes)

        #Calcula si el retraso de llegada supera el tiempo minimo de escala



        # Compara llegada asignada + escala mínima con la salida programada siguiente.
        retraso_propagado = asignacion['cta'] + min_turn - etd_siguiente
        if retraso_propagado <= 0:
            continue  #El tiempo disponible absorbe el retraso



        #El retraso del siguiente vuelo es un retraso en tierra
        #Parte igual que task 3a pero con el avion que está afectado por el turn.
        vuelo_siguiente = {'seats': asientos}

        coste = calcular_coste_retraso_tierra(vuelo_siguiente, retraso_propagado, LF)

        coste_total = coste_total + coste

        n_propagados = n_propagados + 1


    #Informa cuantos retrasos llegaron a afectar al siguiente vuelo
    print('Vuelos cuya demora se propago al siguiente vuelo:', n_propagados)
    print('Coste adicional por esos retrasos:', coste_total, 'EUR')
    return coste_total
