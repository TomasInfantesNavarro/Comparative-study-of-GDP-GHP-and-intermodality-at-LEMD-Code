#CALCULA LOS ASKS DE RETRASO Y LO MULTIPLICA POR LAS FUNCIONES DEL GITHUB DE ADELINE


from codigo.github_adeline.emissions_fuel_model import *
from configuracion import *


# Busca la velocidad de la categoria y calcula los ASK que recorre el avion por minuto
def calcular_ask_por_minuto(vuelo):
    # Lee la categoria RECAT del avion.
    categoria = vuelo['recat']

    # Comprueba que la categoria tenga una velocidad asignada
    if categoria not in VELOCIDAD_CRUCERO_KMH:
        raise ValueError('No hay una velocidad configurada para la categoria ' + str(categoria))

    #Convierte la velocidad de km por hora a km por minuto
    velocidad_por_minuto = VELOCIDAD_CRUCERO_KMH[categoria] / 60

    #Cada asiento disponible representa un ASK por cada kilometro volado
    asientos = vuelo['seats']
    return asientos * velocidad_por_minuto


#Calcula el combustible en kg consumido por minuto de retraso EN EL AIRE
def combustible_por_minuto_aire(vuelo):
    # El modelo de GitHub devuelve gramos de combustible por ASK
    combustible_por_ask = compute_fuel_ask(vuelo['distancia'], vuelo['seats'], force=True)

    # Multiplica gramos por ASK por los ASK recorridos cada minuto
    combustible_gramos_por_minuto = (
        combustible_por_ask * calcular_ask_por_minuto(vuelo)
    )

    # Pasa el resultado de gramos a kilogramos
    return combustible_gramos_por_minuto / 1000


# Busca el consumo de la categoria del avión EN TIERRA
def combustible_por_minuto_tierra(vuelo):
    # Lee la categoria RECAT del avion
    categoria = vuelo['recat']

    # Si no hay consumo configurado, avisa en vez de inventar un valor
    if categoria not in CONSUMO_TIERRA_KG_MIN:
        raise ValueError('No hay un consumo configurado para la categoria ' + str(categoria))

    # Devuelve el consumo por minuto indicado en configuracion.
    return CONSUMO_TIERRA_KG_MIN[categoria]


# Calcula el CO2 en kg producido por minuto de retraso en el aire: USA LA FUNCION DEL GITHUB DE ADELINE
def co2_por_minuto_aire(vuelo):
    # El modelo de GitHub devuelve gramos de CO2 por ASK
    co2_por_ask = compute_co2_ask(vuelo['distancia'], vuelo['seats'], force=True)

    # Multiplica las emisiones por los ASK recorridos cada minuto
    co2_gramos_por_minuto = co2_por_ask * calcular_ask_por_minuto(vuelo)

    # Pasa el resultado de gramos a kilogramos
    return co2_gramos_por_minuto / 1000


# Calcula el CO2 en kg producido por minuto de retraso en tierra
def co2_por_minuto_tierra(vuelo):
    # Primero obtiene el combustible consumido en un minuto.
    combustible = combustible_por_minuto_tierra(vuelo)

    # Cada kg de combustible genera el factor de CO2 configurado
    return combustible * KG_CO2_POR_KG_FUEL
