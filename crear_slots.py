#ASIGNACION DE SLOTS DEL GDP

#Crea una lista de horas disponibles
def crear_slots(Hstart, Hend, Hnoreg, AAR, PAAR):
    if Hnoreg is None:
        Hnoreg = 24

    slots = []
    t = Hstart * 60.0

    # Periodo de baja capacidad (PAAR)
    while t < Hend * 60.0:
        slots.append(t)
        t = t + 60.0 / PAAR

    # Periodo de recuperación regulado (AAR)
    while t < Hnoreg * 60.0:
        slots.append(t)
        t = t + 60.0 / AAR

    # SOLUCIÓN: Extender slots tras Hnoreg a capacidad AAR hasta final del día (24:00 h = 1440 min)
    while t < 24 * 60.0:
        slots.append(t)
        t = t + 60.0 / AAR

    return slots


#Asignara los slots dependiendo de las condiciones
def asignar_slots(slots, vuelos, exempt, controlled):


   #estructura de slots
    slots_asignados = []
    for s in slots:
        slots_asignados.append([s, 0, ''])

    #Guardara el ground y air delay en forma de [id_vuelo, mins_retraso]
    ground_delay = []
    air_delay = []

    #Primero se asignan los exentos hasta que no queden
    for v in vuelos:
        if v['id'] not in exempt:
            continue
        eta = v['eta']
        i = 0
        #Mientras queden slots libres
        while i < len(slots_asignados):
            slot = slots_asignados[i]
            #Ademas de quedar slot ha de tener la hora posterior o igual a ETA (no se puede asignar antes)
            if slot[2] == '' and slot[0] >= eta:
                slot[1] = v['id']
                slot[2] = v['aerolinea']

                #Calcula el retraso de ese avion (que sera air delay)
                air_delay.append([v['id'], slot[0] - eta])
                break
            i += 1



    #Vuelos controlados, exactamente el mismo proceso pero deben ir despues que los no, estos tendran ground delay
    for v in vuelos:
        if v['id'] not in controlled:
            continue
        eta = v['eta']
        i = 0
        while i < len(slots_asignados):
            slot = slots_asignados[i]
            if slot[2] == '' and slot[0] >= eta:
                slot[1] = v['id']
                slot[2] = v['aerolinea']
                ground_delay.append([v['id'], slot[0] - eta])
                break
            i += 1

    return slots_asignados, ground_delay, air_delay

#De la funcion anterior suma el delay y calcula el CTA
#Con ayuda de la Inteligencia artificial, nos ayuda a calcular la current time of arrival
def calcular_cta(vuelos, ground_delay, air_delay):
    ids_aire = []
    for ad in air_delay:
        ids_aire.append(ad[0])

    retrasos = {}
    for gd in ground_delay:
        retrasos[gd[0]] = gd[1]
    for ad in air_delay:
        retrasos[ad[0]] = ad[1]

    cta = []
    for v in vuelos:
        r = retrasos.get(v['id'], 0.0)
        if r == 0:
            tipo = 'ninguno'
        elif v['id'] in ids_aire:
            tipo = 'aire'
        else:
            tipo = 'tierra'
        cta.append({
            'id': v['id'],
            'arcid': v['arcid'],
            'eta': v['eta'],
            'etd': v['etd'],
            'cta': v['eta'] + r,
            'retraso': r,
            'tipo': tipo,
            'aerolinea': v['aerolinea'],
            'recat': v['recat'],
            'seats': v['seats'],
            'distancia': v['distancia'],
        })
    return cta
