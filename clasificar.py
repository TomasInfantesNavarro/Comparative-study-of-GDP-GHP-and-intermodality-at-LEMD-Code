# Clasifica los vuelos segun el periodo del GDP y sus condiciones.

from configuracion import *


# Separa los vuelos afectados, exentos y controlados por el GDP
def clasificar_vuelos(vuelos, Hfile, Hstart, Hnoreg, radio):
    # Crea una lista para cada posible resultado de la clasificacion
    no_afectados = []
    exentos_radio = []
    exentos_internacional = []
    exentos_volando = []
    controlados = []

    # Si la demanda no se recupera durante el dia, se analiza hasta medianoche
    if Hnoreg is None:
        Hnoreg = 24

    # Pasa las horas a minutos, que es la unidad usada por ETA y ETD
    Hstart_min = Hstart * 60
    Hfile_min = Hfile * 60
    Hnoreg_min = Hnoreg * 60

    # Revisa los datos de cada vuelo y aplica las condiciones en orden
    for vuelo in vuelos:
        id_vuelo = vuelo['id']
        eta = vuelo['eta']
        etd = vuelo['etd']
        distancia = vuelo['distancia']
        internacional = vuelo['internacional']

        # Si llega antes del inicio o despues de la recuperacion, no le afecta
        if eta < Hstart_min or eta > Hnoreg_min:
            no_afectados.append(id_vuelo)

        # Si ya habia despegado al publicarse el GDP, recibe retraso en el aire, CON EL MARGEN DADO
        elif etd <= Hfile_min + MARGEN_PUBLICACION_GDP_MINUTOS:
            exentos_volando.append(id_vuelo)

        # Si supera el radio de aplicacion, queda exento
        elif distancia > radio:
            exentos_radio.append(id_vuelo)

        # Si el vuelo esta fuera de ECAC, tambien queda exento
        elif internacional:
            exentos_internacional.append(id_vuelo)

        # Si no cumple ninguna condicion anterior, queda controlado por el GDP
        else:
            controlados.append(id_vuelo)

    # Combina los tres grupos exentos para que el resto del programa los use
    exentos = (exentos_volando + exentos_radio + exentos_internacional)

    # Devuelve los grupos por separado y la lista conjunta de vuelos exentos.
    return (no_afectados, exentos_radio, exentos_internacional, exentos_volando, exentos, controlados,)
