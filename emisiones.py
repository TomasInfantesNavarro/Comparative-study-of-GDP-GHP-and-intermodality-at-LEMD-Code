#Llamada a las funciones del github de adeline, ayudandonos a entender las funciones por IA


from codigo.emisiones_comun_gdp_ghp.computation import *
from codigo.github_adeline.emissions_fuel_model import *
from configuracion import *


# Suma combustible y emisiones, separando vuelo, tierra y categoria RECAT.
def calcular_todas_emisiones_cta(cta):

    gases = ['CO2', 'SOx', 'H2O', 'NOx', 'CO']
    emisiones = {
        'aire': {'combustible_kg': 0.0},
        'tierra': {'combustible_kg': 0.0},
        'total': {'combustible_kg': 0.0},
    }


    for gas in gases:
        emisiones['aire'][gas] = 0.0
        emisiones['tierra'][gas] = 0.0
        emisiones['total'][gas] = 0.0

    por_categoria = {}

    for vuelo in cta:

        retraso = vuelo['retraso']

        if retraso <= 0:
            continue

        categoria = vuelo['recat']
        tipo = vuelo['tipo']
        distancia = float(vuelo['distancia'])
        asientos = int(vuelo['seats'])

        if categoria not in por_categoria:
            por_categoria[categoria] = {
                'aire': {'combustible_kg': 0.0, 'CO2': 0.0},
                'tierra': {'combustible_kg': 0.0, 'CO2': 0.0},
            }


        if tipo == 'aire':
            combustible = combustible_por_minuto_aire(vuelo) * retraso
            emisiones_tipo = emisiones['aire']
            valores_categoria = por_categoria[categoria]['aire']


            # force=True permite calcularlos con la ecuacion elegida por el modelo. Hecho por la IA, nos daba error sin el force = True
            factor_ask = (asientos * VELOCIDAD_CRUCERO_KMH[categoria] / 60 * retraso / 1000)

            emisiones_tipo['SOx'] += compute_sox_ask(distancia, asientos, force=True) * factor_ask

            emisiones_tipo['H2O'] += compute_water_vapour_ask(distancia, asientos, force=True) * factor_ask

            emisiones_tipo['NOx'] += compute_nox_ask(distancia, asientos, force=True) * factor_ask

            emisiones_tipo['CO'] += compute_co_ask(distancia, asientos, force=True) * factor_ask


        elif tipo == 'tierra':
            combustible = combustible_por_minuto_tierra(vuelo) * retraso
            emisiones_tipo = emisiones['tierra']
            valores_categoria = por_categoria[categoria]['tierra']

            emisiones_tipo['SOx'] += combustible * KG_SOX_POR_KG_FUEL

            emisiones_tipo['H2O'] += combustible * KG_H2O_POR_KG_FUEL

            # force=True cubre los aviones que no entran en los rangos publicados.
            fuel_ask = compute_fuel_ask(distancia, asientos, force=True)

            nox_ask = compute_nox_ask(distancia, asientos, force=True)

            co_ask = compute_co_ask(distancia, asientos, force=True)

            if fuel_ask > 0:
                emisiones_tipo['NOx'] += combustible * nox_ask / fuel_ask

                emisiones_tipo['CO'] += combustible * co_ask / fuel_ask




        else:
            raise ValueError('Tipo de retraso no reconocido: ' + str(tipo))




        if tipo == 'aire':
            co2 = co2_por_minuto_aire(vuelo) * retraso

        else:
            co2 = combustible * KG_CO2_POR_KG_FUEL
        emisiones_tipo['combustible_kg'] += combustible
        emisiones_tipo['CO2'] += co2
        valores_categoria['combustible_kg'] += combustible
        valores_categoria['CO2'] += co2


    for nombre in emisiones['total']:
        emisiones['total'][nombre] = (emisiones['aire'][nombre] + emisiones['tierra'][nombre])

    emisiones['por_categoria'] = por_categoria

    return emisiones
