from configuracion import TIME_TRAVEL_TRAIN
from funciones_generales import minutos
from ghp_task3a import convertir_eta_a_minutos


def leer_tiempos_tren(ruta):
    # Lee las alternativas de tren y las devuelve como una lista de diccionarios.
    # Cada fila contiene origen, destino, tiempo de viaje y numero de transbordos.
    # El tiempo se conserva en minutos para poder compararlo con max_time.
    try:
        archivo = open(ruta, 'r')
    except FileNotFoundError:
        # Sin el archivo no se puede comprobar si existe una alternativa por tren.
        print('Archivo no encontrado')
        return None

    # La primera linea solo contiene los nombres de las columnas.
    archivo.readline()
    parejas = []
    linea = archivo.readline().strip()

    while linea != '':
        # Separa las columnas usando las comas del archivo.
        columnas = linea.split(',')
        parejas.append({
            # Las columnas del archivo son ADEP, ADES, time y conexiones.
            'origen': columnas[0].strip(),
            'tiempo': float(columnas[2].strip()),
            'transbordos': int(columnas[3].strip()),
        })
        # Lee la siguiente fila; una linea vacia indica el final del archivo.
        linea = archivo.readline().strip()

    archivo.close()

    if not parejas:
        # None permite que la funcion de filtrado detecte que faltan datos.
        print('No se pudo extraer ninguna pareja Origen/Destino')
        return None

    # Cada elemento queda, por ejemplo, con origen, tiempo y transbordos.
    return parejas


def eliminar_vuelos_tren(vuelos, max_time, asignaciones):
    # Quita vuelos cuyo aeropuerto de origen tiene un tren que tarda como maximo
    # max_time minutos. Cada vuelo debe tener el campo 'ADEP'.
    parejas = leer_tiempos_tren(TIME_TRAVEL_TRAIN)
    if not parejas:
        # Si no se pudieron leer los tiempos, se mantienen todos los vuelos.
        return vuelos

    origenes_sustituibles = []
    # Guarda los aeropuertos cuyo tiempo de tren cumple el limite establecido.
    for pareja in parejas:
        if pareja['tiempo'] <= max_time:
            origenes_sustituibles.append(pareja['origen'])

    # Crea una lista nueva para no modificar la lista recibida como argumento.
    ids_vuelos_sustituidos = []

    # Conserva los vuelos cuyo origen no tiene una alternativa de tren valida.
    for asig in asignaciones:
        origen = asig['ADEP']
        id = asig['ARCID']
        if origen in origenes_sustituibles:
            ids_vuelos_sustituidos.append(id)

    vuelos_filtrados = []
    for vuelo in vuelos:
        id = vuelo['ARCID']
        if id not in ids_vuelos_sustituidos:
            vuelos_filtrados.append(vuelo)


    print("Los trayectos sustituidos por tren son los que tienen los siguientes orígenes:\n")
    for origen in origenes_sustituibles:
        print(origen)

    print()

    # Devuelve los vuelos que seguirian formando parte del escenario aereo.
    return vuelos_filtrados, origenes_sustituibles, ids_vuelos_sustituidos

def comparar_emisiones_tren_avion(archivo,vuelos):
    try:
        file = open(archivo,'r')
    except FileNotFoundError:
        print('Archivo no encontrado')
        return None
    trenes = []
    file.readline()
    linea = file.readline().strip()
    while linea != '':
        trozos = linea.split(',')
        origen = trozos[0]
        CO2_tren = float(trozos[1])
        CO2_avion = float(trozos[2])
        trenes.append({'origen': origen, 'CO2_tren': CO2_tren, 'CO2_avion': CO2_avion})
        linea = file.readline().strip()

    file.close()

    emisiones_tren = 0
    emisiones_aviones = 0
    for tren in trenes:
        for vuelo in vuelos:
            if tren['origen'] == vuelo['ADEP']:
                emisiones_tren += float(tren['CO2_tren'])
                emisiones_aviones += float(tren['CO2_avion'])

    diferencia = float(emisiones_aviones - emisiones_tren)

    print(f"Las emisiones totales de los trenes es: {emisiones_tren} kg.")
    print(f"Las emisiones totales de los aviones es: {emisiones_aviones} kg.")
    print(f"La diferencia entre emisiones es: {diferencia} kg.")

    return emisiones_tren, emisiones_aviones,diferencia

def comparar_tiempo_tren_avion(parejas, vuelos_completos, asignaciones, max_time=360):
    if not parejas or not vuelos_completos:
        print('Faltan datos de parejas o vuelos para realizar la comparación')
        return None

    # Normalizar códigos evita perder coincidencias por espacios o mayúsculas.
    tiempos_tren = {
        str(p['origen']).strip().upper(): float(p['tiempo'])
        for p in parejas if float(p['tiempo']) <= max_time
    }
    total_tiempo_tren = 0
    total_tiempo_avion_sin_delay = 0
    total_delay_ahorrado = 0
    vuelos_sustituidos = 0

    print('\n===========================================')
    print('Comparación de tiempos tren vs avión')
    print('===========================================')

    for asig in asignaciones:
        origen = str(asig.get('ADEP', '')).strip().upper()
        t_tren_puro = tiempos_tren.get(origen)
        if t_tren_puro is None:
            continue

        vuelos_sustituidos += 1
        t_tren_total = t_tren_puro + 60
        duracion_vuelo = float(asig.get('eta', 0)) - float(asig.get('etd', 0))
        if duracion_vuelo < 0:
            duracion_vuelo += 1440
        t_avion_total = duracion_vuelo + 150
        diferencia_d2d = t_tren_total - t_avion_total
        delay_vuelo = float(asig.get('retraso', 0))
        total_tiempo_tren += t_tren_total
        total_tiempo_avion_sin_delay += t_avion_total
        total_delay_ahorrado += delay_vuelo
        print(f"Vuelo {asig.get('id', 'N/A')}, ADEP: {origen}, Tren (+60 min): {t_tren_total} min, "
              f"Avión sin delay (+60 min): {t_avion_total} min, Diferencia: {diferencia_d2d} min, "
              f"Delay aéreo evitado: {delay_vuelo} min")

    diferencia_total_bruta = total_tiempo_tren - total_tiempo_avion_sin_delay
    impacto_neto_con_delay = diferencia_total_bruta - total_delay_ahorrado
    print('------------------------------')
    print('RESUMEN ACUMULADO GLOBAL:')
    print(f'Vuelos sustituidos analizados: {vuelos_sustituidos}')
    print(f'Tiempo total TREN (+60 min/trayecto): {total_tiempo_tren} min ({total_tiempo_tren/60:.1f} h)')
    print(f'Tiempo total AVIÓN sin delay (+60 min): {total_tiempo_avion_sin_delay} min ({total_tiempo_avion_sin_delay/60:.1f} h)')
    print(f'Diferencia bruta (Tren vs Avión): {diferencia_total_bruta} min')
    print(f'Delay aéreo total evitado por cancelación: {total_delay_ahorrado} min')
    print(f'IMPACTO NETO REAL (Diferencia - Delay): {impacto_neto_con_delay} min')
    print('------------------------------')

    return {'vuelos_sustituidos': vuelos_sustituidos,
            'total_tiempo_tren': total_tiempo_tren,
            'total_tiempo_avion_sin_delay': total_tiempo_avion_sin_delay,
            'diferencia_bruta': diferencia_total_bruta, 'delay_evitado': total_delay_ahorrado,
            'impacto_neto': impacto_neto_con_delay}