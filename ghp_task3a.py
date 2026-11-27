#GHP optimizando coste de las llegadas




import numpy as np
from scipy.optimize import *
from configuracion import *

SEATS_REF = ASIENTOS_REFERENCIA
Huge = COSTE_ASIGNACION_IMPOSIBLE

# Convierte la hora de llegada a minutos desde medianoche + verificacion de texto o numeros IA
def convertir_eta_a_minutos(eta_val):


    # Si recibe una hora numerica entre 0 y 24, la interpreta como horas
    if isinstance(eta_val, (int, float, np.number)):
        if 0 <= eta_val <= 24:
            return float(eta_val * 60.0)
        # Los valores mayores ya estan expresados en minutos
        return float(eta_val)



    # Si recibe texto, separa la hora, los minutos y, si existen, los segundos
    if isinstance(eta_val, str):
        partes = eta_val.strip().split(':')
        if len(partes) >= 2:

            horas = int(partes[0])

            minutos = int(partes[1])

            segundos = int(partes[2]) if len(partes) > 2 else 0

            # Convierte todas las partes a minutos desde medianoche
            return float(horas * 60 + minutos + segundos / 60.0)


    raise ValueError('La hora de llegada no es valida: ' + str(eta_val))


# Devuelve el numero de asientos de la fila o avisa si falta el dato
def obtener_asientos_reales(vuelo):

    # Primero usa los asientos medios del tipo de avion si estan disponibles
    if 'size_seats_avg' in vuelo:
        asientos = vuelo['size_seats_avg']

    # Si no existe esa columna, usa el campo seats
    elif 'seats' in vuelo:
        asientos = vuelo['seats']

    else:
        raise ValueError('Falta el numero de asientos reales del avion.')

    # Comprueba que el valor se pueda usar como numero
    try:
        asientos = float(asientos)

    except (ValueError, TypeError):
        raise ValueError('El numero de asientos del avion no es valido.')

    # Un avion debe tener al menos un asiento
    if asientos <= 0:

        raise ValueError('El numero de asientos debe ser mayor que cero.')
    return asientos

# Calcula el coste de un retraso en tierra.
def calcular_coste_retraso_tierra(vuelo, retraso_min, LF):
    # Si no hay retraso, el coste es cero
    if retraso_min <= 0:
        return 0.0

    #Calcula el tamaño del avion comparado con el avion de referencia
    #Compara los asientos del avion con los del avion de referencia
    #LF estima que solo una parte de esos asientos lleva pasajeros
    asientos = obtener_asientos_reales(vuelo)
    factor_tamano = (asientos / SEATS_REF) * LF

    # El coste por minuto cambia si el retraso supera los 30 minutos

    if retraso_min <= 30:
        r_f = 45.0 * factor_tamano
    else:
        r_f = 166.0 * factor_tamano

    # Multiplica el coste por minuto por todos los minutos de retraso.
    return r_f * retraso_min


# Calcula el coste de un retraso en aire, función identica a tierra pero con dos costes diferentes
def calcular_coste_retraso_aire(vuelo, retraso_min, LF):
    # Si no hay retraso, el coste es cero
    if retraso_min <= 0:
        return 0.0

    # Usa los asientos reales del avion y el factor de ocupacion
    asientos = obtener_asientos_reales(vuelo)
    factor_tamano = (asientos / SEATS_REF) * LF

    # Hasta 30 minutos incluidos usa 84 euros; por encima usa 206 euros
    if retraso_min <= 30:
        coste_por_minuto = 84.0
    else:
        coste_por_minuto = 206.0

    # Multiplica el coste por minuto por todos los minutos de retraso
    return coste_por_minuto * factor_tamano * retraso_min


# Asigna slots intentando reducir el coste de los retrasos de pasajeros
def ghp_costes_pasajeros(slots, vuelos_lista, exentos, controlados, AirDelayMax, LF, mostrar_detalle=False):



    #Busca los vuelos exentos por su id y los guarda en una lista
    vuelos_exentos = []
    for elem in exentos:
        # Si ya recibimos los datos completos del vuelo, los guardamos tal cual
        if isinstance(elem, dict):
            vuelos_exentos.append(elem)

        else:
            # Si recibimos solo un id, buscamos el vuelo correspondiente
            for vuelo in vuelos_lista:
                if 'ARCID' in vuelo:

                    id_vuelo = vuelo['ARCID']

                elif 'id' in vuelo:

                    id_vuelo = vuelo['id']

                else:

                    continue

                if id_vuelo is not None and id_vuelo == elem:

                    vuelos_exentos.append(vuelo)

                    break


    #Hace la misma busqueda para los vuelos controlados
    vuelos_controlados = []
    for elem in controlados:

        if isinstance(elem, dict):
            vuelos_controlados.append(elem)

        else:
            for vuelo in vuelos_lista:

                if 'ARCID' in vuelo:

                    id_vuelo = vuelo['ARCID']

                elif 'id' in vuelo:

                    id_vuelo = vuelo['id']

                else:

                    continue

                if id_vuelo is not None and id_vuelo == elem:
                    vuelos_controlados.append(vuelo)
                    break

    vuelos = vuelos_exentos + vuelos_controlados
    num_vuelos = len(vuelos)
    
    #Convierte los slots a minutos para compararlos con las horas ETA.
    slots_min = [convertir_eta_a_minutos(s) for s in slots]
    num_slots = len(slots_min)

    # Si no hay vuelos, no hay nada que optimizar.
    if num_vuelos == 0:
        print("GHP pasajeros: no se encontraron vuelos para asignar.")
        return None, [], []








#PROCESO IGUAL QUE EN TASK1





    #C guarda el coste de asignar cada vuelo a cada slot.
    c = []
    A = []
    b = []
    Aeq = []
    beq = []

    # Cada fila de c representa el coste de vuelo-slot en el mismo orden.
    # Los vuelos exentos reciben retraso en aire.
    for vuelo in vuelos_exentos:
        eta = convertir_eta_a_minutos(vuelo.get('ETA', vuelo.get('eta')))

        for slot in slots_min:
            # No permite asignar el slot antes de la llegada
            # Tampoco permite superar el maximo de retraso en aire.
            if (eta > slot) or (slot > eta + AirDelayMax):
                c.append(Huge)
            else:
                retraso = slot - eta
                c.append(calcular_coste_retraso_aire(vuelo, retraso, LF))


    # Los vuelos controlados reciben retraso en tierra.
    for vuelo in vuelos_controlados:
        eta = convertir_eta_a_minutos(vuelo.get('ETA', vuelo.get('eta')))

        for slot in slots_min:
            # Un vuelo controlado no puede recibir un slot anterior a su llegada.
            if slot < eta:
                c.append(Huge)
            else:
                retraso = slot - eta
                coste_tierra = calcular_coste_retraso_tierra(vuelo, retraso, LF)
                c.append(coste_tierra)


    # Cada vuelo debe tener exactamente un slot.
    # La fila de cada vuelo suma sus decisiones y exige que una sea 1.
    for i in range(num_vuelos):
        fila = []
        for j in range(num_vuelos):
            if j == i:
                for _ in range(num_slots):
                    fila.append(1)
            else:
                for _ in range(num_slots):
                    fila.append(0)
        Aeq.append(fila)
        beq.append(1)


    # Un slot no se puede asignar a varios vuelos.
    # La suma de vuelos en cada slot puede ser 0 o 1.
    for i in range(num_slots):
        fila = []
        for j in range(num_vuelos):
            for t in range(num_slots):
                if t == i:
                    fila.append(1)
                else:
                    fila.append(0)
        A.append(fila)
        b.append(1)


    # Cada combinacion vuelo-slot solo puede elegirse (1) o descartarse (0).
    lb = np.zeros(len(c))
    ub = np.ones(len(c))
    intcon = np.ones(len(c))

    # Busca la asignacion permitida que tiene el coste mas bajo.
    res = milp(
        c=c, 
        constraints=[LinearConstraint(A, -np.inf, b), LinearConstraint(Aeq, beq, beq)], 
        integrality=intcon, 
        bounds=Bounds(lb, ub)
    )

    if res.success:
        # Guarda la solucion que encontro el optimizador.
        x_sol = res.x
        asignaciones = []
        idx = 0
        coste_total_ghp = 0.0
        vuelos_con_retraso_aire = 0
        vuelos_con_retraso_tierra = 0

        if mostrar_detalle:
            print("Asignacion de slots GHP que minimiza costes de pasajeros:")

        # Recorre las combinaciones en el mismo orden en que se creo el coste c.
        for vuelo in vuelos:
            eta = convertir_eta_a_minutos(vuelo.get('ETA', vuelo.get('eta')))
            v_id = vuelo.get('ARCID', vuelo.get('id', 'Vuelo'))
            aerolinea = vuelo.get('aerolinea', 'N/A')
            es_exento = vuelo in vuelos_exentos

            for slot in slots_min:
                if x_sol[idx] > 0.5:
                    # Esta combinacion fue seleccionada por el optimizador.
                    retraso = slot - eta
                    if es_exento:
                        tipo_retraso = 'aire'
                        vuelos_con_retraso_aire += 1
                        coste_vuelo = calcular_coste_retraso_aire(
                            vuelo, retraso, LF
                        )
                    else:
                        tipo_retraso = 'tierra'
                        vuelos_con_retraso_tierra += 1
                        coste_vuelo = calcular_coste_retraso_tierra(
                            vuelo, retraso, LF
                        )

                    coste_total_ghp += coste_vuelo
                    if mostrar_detalle:
                        print(
                            'Vuelo', v_id, ': retraso', retraso,
                            'min; tipo:', tipo_retraso,
                            '; coste:', coste_vuelo, 'EUR',
                        )

                    asignaciones.append({
                        'id': v_id,
                        'ADEP': vuelo['ADEP'],
                        'aerolinea': aerolinea,
                        'eta': eta,
                        'cta': slot,
                        'retraso': retraso,
                        'tipo_retraso': tipo_retraso,
                        'coste_eur': coste_vuelo
                    })
                idx += 1

        # Muestra el resumen o el detalle, segun lo que pidio quien llama.
        if not mostrar_detalle:
            print('GHP pasajeros: vuelos asignados:', len(asignaciones))
            print('Vuelos con retraso en aire:', vuelos_con_retraso_aire)
            print('Vuelos con retraso en tierra:', vuelos_con_retraso_tierra)
            print('Coste total para pasajeros:', coste_total_ghp, 'EUR')
        return res, vuelos, asignaciones
    else:
        print("GHP pasajeros: no se encontro una asignacion posible.")
        return res, vuelos, []


ghp_costes = ghp_costes_pasajeros
