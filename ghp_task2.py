#GHP optimizando CO2



import numpy as np
from scipy.optimize import *

# Importem funcions i constants del teu model d'emissions (WP2)
from codigo.emisiones_comun_gdp_ghp.computation import *
from configuracion import *

Huge = COSTE_ASIGNACION_IMPOSIBLE


# Calcula CO2 por minuto para un vuelo retrasado en aire o tierra.
def calcular_emisiones_por_minuto(vuelo, tipo_retraso):
    if tipo_retraso == 'aire':
        return co2_por_minuto_aire(vuelo)
    if tipo_retraso == 'tierra' or tipo_retraso == 'terra':
        return co2_por_minuto_tierra(vuelo)
    raise ValueError('Tipo de retraso no reconocido: ' + str(tipo_retraso))


# Asigna slots buscando reducir las emisiones totales de CO2.
def ghp_emisiones(slots, vuelos_lista, exentos, controlados, AirDelayMax, mostrar_detalle=False):

    #PARTE REUTILIZADA DE ghp_task1

    #Busca los datos de cada vuelo exento usando su identificador.
    vuelos_exentos = []
    for id_exento in exentos:
        for vuelo in vuelos_lista:
            if vuelo['id'] == id_exento:
                vuelos_exentos.append(vuelo)
                break

    #Busca los datos de cada vuelo controlado usando su identificador.
    vuelos_controlados = []
    for id_controlado in controlados:
        for vuelo in vuelos_lista:
            if vuelo['id'] == id_controlado:
                vuelos_controlados.append(vuelo)
                break






#PROCESO IGUAL QUE EN TASK1





    # c guarda las emisiones que produciria cada combinacion vuelo-slot.
    c = []
    A = []
    b = []
    Aeq = []
    beq = []

    # CÀLCUL DE LA FUNCIÓ OBJECTIU (Vector de costos 'c')

    # Costos per a vols exempts (Retard a l'aire)
    # Los vuelos exentos reciben retraso en el aire.
    for vuelo in vuelos_exentos:
        emissions_per_minut = calcular_emisiones_por_minuto(vuelo, 'aire')

        for slot in slots:
            eta = vuelo['eta']
            if (eta > slot) or (slot > eta + AirDelayMax):
                c.append(Huge)
            else:
                # Formula Tasca 2: emissions = minuts_retras * emissions_per_minut
                c.append((slot - eta) * emissions_per_minut)

    # Costos per a vols controlats (Retard a terra)
    # Los vuelos controlados reciben retraso en tierra.
    for vuelo in vuelos_controlados:

        emissions_per_minut = calcular_emisiones_por_minuto(vuelo, 'terra')

        eta = vuelo['eta']
        for slot in slots:
            if slot < eta:
                c.append(Huge)
            else:
                # Formula Tasca 2: emissions = minuts_retras * emissions_per_minut
                c.append((slot - eta) * emissions_per_minut)


    # RESTRICCIONS MATEMÀTIQUES (Idèntiques al GHP original)
    # Restricciones: un slot por vuelo y como maximo un vuelo por slot.
    vuelos = vuelos_exentos + vuelos_controlados
    num_vuelos = len(vuelos)
    num_slots = len(slots)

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

    # RESOLUCIÓ
    # Cada combinacion vuelo-slot solo puede usarse o no usarse: 1 o 0.
    lb = np.zeros(len(c))
    ub = np.ones(len(c))
    intcon = np.ones(len(c))

    res = milp(c=c, constraints=[LinearConstraint(A, -np.inf, b), LinearConstraint(Aeq, beq, beq)], integrality=intcon,bounds=Bounds(lb, ub))

    asignaciones = []
    if res.success:
        x_sol = res.x
        asignaciones = []
        idx = 0
        emisiones_totales_ghp = 0
        combustible_total_ghp = 0

        if mostrar_detalle:
            print("Asignacion de slots que minimiza emisiones:")

        for vuelo in vuelos:
            for slot in slots:
                if x_sol[idx] > 0.5:
                    retraso = slot - vuelo['eta']

                    # 1. Mirem si el retard és a l'aire o a terra
                    tipo_retraso = 'aire' if vuelo['id'] in exentos else 'tierra'

                    # 2. Calculem les emissions per aquest retard específic
                    emisiones_por_minuto = calcular_emisiones_por_minuto(vuelo, tipo_retraso)
                    emisiones_vuelo = retraso * emisiones_por_minuto
                    emisiones_totales_ghp += emisiones_vuelo
                    if tipo_retraso == 'aire':
                        combustible_vuelo = retraso * combustible_por_minuto_aire(vuelo)
                    else:
                        combustible_vuelo = retraso * combustible_por_minuto_tierra(vuelo)
                    combustible_total_ghp += combustible_vuelo

                    # 3. Imprimim tota la informació a la consola
                    if mostrar_detalle:
                        print(
                            'Vuelo', vuelo['id'], ': retraso', retraso,
                            'min; combustible:', combustible_vuelo,
                            'kg; CO2:', emisiones_vuelo, 'kg',
                        )

                    asignaciones.append({
                        'id': vuelo['id'],
                        'ADEP': vuelo['ADEP'],
                        'aerolinea': vuelo['aerolinea'],
                        'eta': vuelo['eta'],
                        'cta': slot,
                        'retraso': retraso,
                        'recat': vuelo['recat'],
                        'tipo_retraso': tipo_retraso,
                        'combustible_kg': combustible_vuelo,
                        'emisiones_co2': emisiones_vuelo,
                    })
                idx += 1

        if not mostrar_detalle:
            print('GHP emisiones: vuelos asignados:', len(asignaciones))
            print('Combustible total:', combustible_total_ghp, 'kg')
            print('Emisiones totales:', emisiones_totales_ghp, 'kg de CO2')
            print('Categoria | Fuel vuelo | CO2 vuelo | Fuel tierra | CO2 tierra (kg)')
            for categoria in VELOCIDAD_CRUCERO_KMH:
                fuel_aire = 0
                co2_aire = 0
                fuel_tierra = 0
                co2_tierra = 0
                for asignacion in asignaciones:
                    if asignacion['recat'] == categoria:
                        if asignacion['tipo_retraso'] == 'aire':
                            fuel_aire += asignacion['combustible_kg']
                            co2_aire += asignacion['emisiones_co2']
                        else:
                            fuel_tierra += asignacion['combustible_kg']
                            co2_tierra += asignacion['emisiones_co2']
                if fuel_aire > 0 or fuel_tierra > 0:
                    print(
                        categoria, '|', fuel_aire, '|', co2_aire, '|',
                        fuel_tierra, '|', co2_tierra,
                    )

    else:
        print("GHP emisiones: no se encontro una asignacion posible.")

    return res, vuelos, asignaciones
