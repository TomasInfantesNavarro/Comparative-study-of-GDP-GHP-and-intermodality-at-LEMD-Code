#PARAMETROS PARA CONFIGURAR

from pathlib import Path

#Carpetas
CARPETA_PROYECTO = Path(__file__).resolve().parent
CARPETA_DATOS = CARPETA_PROYECTO / "datos"
CARPETA_TEXTOS = CARPETA_PROYECTO / "outputs" / "texts"
CARPETA_FIGURAS = CARPETA_PROYECTO / "outputs" / "figures"

#Archivos
ARCHIVO_VUELOS = CARPETA_DATOS / "LEMD_10AUG2025"
ARCHIVO_FLOTA = CARPETA_DATOS / "fleet_cat_seat"
ARCHIVO_FLOTA_EXTRA = CARPETA_DATOS / "104_fleet_cat_seat_buscado"
ARCHIVO_LLEGADAS_COMPLETAS = CARPETA_TEXTOS / "109_llegadas_completas.txt"
TIME_TRAVEL_TRAIN = CARPETA_DATOS / "time_travel_train.txt"
EMISIONES_TREN_AVION = CARPETA_DATOS / "train_consumption.txt"

#Parámetros generales
HORA_ARCHIVO = 4
HORA_INICIO = 8
HORA_FIN = 14
CAPACIDAD_NORMAL = 49
CAPACIDAD_REDUCIDA = 15
RETRASO_MAXIMO_AIRE = 30
UMBRAL_OTP_MINUTOS = 15
FACTOR_TAXI_ENTRADA_LEMD_MIN = 10.1

#GDP
RADIO_KM = 1000
MARGEN_PUBLICACION_GDP_MINUTOS = 30

#Cancelacion
RETRASO_MINIMO_CANCELAR = 180
RETRASO_MINIMO_HEATMAP_CANCELAR = 180

#Heatmap
HFILE_HEATMAP_INICIO = 1
HFILE_HEATMAP_FIN = 24
HFILE_HEATMAP_PASO = 1
RADIO_HEATMAP_INICIO_KM = 400
RADIO_HEATMAP_FIN_KM = 5000
RADIO_HEATMAP_PASO_KM = 200

#GHP
FACTOR_OCUPACION = 0.82
MINUTOS_ESCALAJE_TURNO = 45   #minutos minimos de turn

# Consumos
VELOCIDAD_CRUCERO_KMH = {'A': 900, 'B': 850, 'C': 830, 'D': 800, 'E': 700, 'F': 600,}
CONSUMO_TIERRA_KG_MIN = {'A': 12.0, 'B': 9.0, 'C': 7.0, 'D': 4.0, 'E': 1.5, 'F': 1.0,}

KG_CO2_POR_KG_FUEL = 3.16
KG_SOX_POR_KG_FUEL = 0.84 / 1000
KG_H2O_POR_KG_FUEL = 1.237


#Coste huge
COSTE_ASIGNACION_IMPOSIBLE = 1_000_000_000_000
# Valor de referencia para comparar costes; cada vuelo conserva sus asientos reales.
ASIENTOS_REFERENCIA = 180.0


# Crea carpetas para guardar resultados, ayuda de la inteligencia artificial:
#Prompt: Estoy trabajando en un proyecto de una asignatura llamada Models i Gestio del transit aeri,
#tenemos que sacar datos en forma de texto y heatmaps por la consola, pero tambien queremos guardarlos,
#que funcion debemos crear para que nos cree las carpetas y se guarde automaticamente?
#Esta es la funcion 1 que nos dio, crear la carpeta si todavia no existe:
def crear_carpetas_salida():
    CARPETA_TEXTOS.mkdir(parents=True, exist_ok=True)
    CARPETA_FIGURAS.mkdir(parents=True, exist_ok=True)
