#EJECUCIÓN 3

from ejecutar.gdp_ejec import *


# Calcula y muestra las emisiones separadas entre aire y tierra.
def ejecutar_informe_emisiones():

    resultados = calcular_resultados_gdp()
    emisiones = resultados['emisiones']

    print('\n--- Emisiones causadas por los retrasos ---')

    print('Magnitud | Durante el vuelo | En tierra | Total (kg)')

    #ayuda de IA, para tener los prints ordenados
    for gas, total in emisiones['total'].items():

        print(gas, '|', emisiones['aire'][gas], '|', emisiones['tierra'][gas], '|', total)

    print('\nCombustible y CO2 por categoria RECAT')

    print('Categoria | Fuel vuelo | CO2 vuelo | Fuel tierra | CO2 tierra (kg)')

    for categoria in sorted(emisiones['por_categoria']):

        datos = emisiones['por_categoria'][categoria]

        print(categoria, '|',datos['aire']['combustible_kg'], '|', datos['aire']['CO2'], '|',datos['tierra']['combustible_kg'], '|', datos['tierra']['CO2'],)

if __name__ == '__main__':
    ejecutar_informe_emisiones()
