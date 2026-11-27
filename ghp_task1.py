#GHP optimizando delay




import numpy as np
from scipy.optimize import *
from configuracion import *

Huge = COSTE_ASIGNACION_IMPOSIBLE

#Asigna un slot a cada vuelo intentando reducir la suma de retrasos,
#Aqui el air delay y el grund delay valen lo mismo
def ghp(slots,vuelos_lista,exentos,controlados,AirDelayMax,mostrar_detalle=False):

    #Busca los datos de cada id exento y los guarda en una lista
    vuelos_exentos = []
    for id_exento in exentos:
        for vuelo in vuelos_lista:
            if vuelo['id'] == id_exento:
                vuelos_exentos.append(vuelo)
                break

    #Busca los datos de cada id controlado y los guarda en la lista
    vuelos_controlados = []
    for id_controlado in controlados:
        for vuelo in vuelos_lista:
            if vuelo['id'] == id_controlado:
                vuelos_controlados.append(vuelo)
                break

    # c guarda el coste de cada combinacion vuelo-slot.
    # Un coste enorme impide las combinaciones que no estan permitidas, llegada antes que el slot
    c = []
    A = []
    max_vuelos_por_slot = []
    Aeq = []
    beq = []

    for vuelo in vuelos_exentos:
        for slot in slots:
            eta = vuelo['eta']
            if (eta > slot) or (slot > eta + AirDelayMax):
                c.append(Huge)
            else:
                c.append(slot-eta)

    for vuelo in vuelos_controlados:
        eta = vuelo['eta']
        for slot in slots:
            if slot < eta:
                c.append(Huge)
            else:
                c.append(slot-eta)


    vuelos = vuelos_exentos + vuelos_controlados
    num_vuelos = len(vuelos)
    num_slots = len(slots)

    # Cada vuelo debe recibir exactamente un slot.
    for i in range(num_vuelos):
        fila = []

        for j in range(num_vuelos):
            if j == i:
                for slot in slots:
                    fila.append(1)
            else:
                for slot in slots:
                    fila.append(0)

        Aeq.append(fila)
        beq.append(1)

    # Cada slot puede recibir cero o un vuelo; no es obligatorio usarlo.

    #Esta constrain usando <= nos daba error, nos apoyamos en la Ia,
    #para llegar a la solución

    for i in range(num_slots):
        fila = []

        for j in range(num_vuelos):
            for t in range(num_slots):
                if t == i:
                    fila.append(1)
                else:
                    fila.append(0)

        A.append(fila)
        max_vuelos_por_slot.append(1)


    # Cada decision indica si se asigna esa combinacion 1 o no 0
    lb = np.zeros(len(c))
    ub = np.ones(len(c))
    intcon = np.ones(len(c))


    #El optimizador encuentra la combinacion permitida de menor retraso,
    #funcion como intlinprog en matlab pero en python, ayuda de IA

    #SOLUCIÓN DE IA para el error de <= anterior:
    # -np.inf es el limite minimo y max_vuelos_por_slot el maximo: suma <= 1
    #de esta forma obtenemos entre 0 y 1 aviones por cada slot sin error.

    restricciones_slots = LinearConstraint(A, -np.inf, max_vuelos_por_slot)
    restricciones_vuelos = LinearConstraint(Aeq, beq, beq)
    res = milp(c=c, constraints=[restricciones_slots, restricciones_vuelos], integrality=intcon, bounds=Bounds(lb, ub),)


#EXTRACCIÓN DE RESULTADOS:
    #toda esta parte fue con IA, nos ayudo a sacar los resultados
    #es la parte mas complicada de linear programing y no nos daban resultados
    #coherentes o simplemente nos daba errpr

    asignaciones = []
    if res.success:
        x_sol = res.x
        asignaciones = []
        idx = 0
        if mostrar_detalle:
            print("\nAsignacion de slots GHP:")

        for vuelo in vuelos:
            for slot in slots:
                if x_sol[idx] > 0.5:
                    retraso = slot - vuelo['eta']

                    if mostrar_detalle:
                        print('Vuelo', vuelo['id'], '(', vuelo['aerolinea'], ') -> slot', slot, ', retraso', retraso, 'min')

                    asignaciones.append({'id': vuelo['id'],'ARCID': vuelo['arcid'], 'ADEP': vuelo['ADEP'], 'aerolinea': vuelo['aerolinea'], 'eta': vuelo['eta'], 'etd': vuelo['etd'], 'cta': slot, 'retraso': retraso})
                idx += 1

#Ayuda de la IA
        if not mostrar_detalle:
            print('GHP: vuelos asignados:', len(asignaciones))
            retraso_real = sum(asignacion['retraso'] for asignacion in asignaciones)
            print('Retraso total real:', retraso_real, 'min')
    else:
        print("GHP: no se encontro una solucion factible.")

    return res,vuelos,asignaciones
