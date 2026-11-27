# LEMD Project

Guide to opening and running the project in PyCharm. Paths below are relative to the project’s top-level folder, which contains `codigo`, `datos`, `ejecutar`, and `outputs`.

## 1\. Open the project and mark folders as roots

Open the project’s top-level folder in PyCharm. In the **Project** panel, right-click each project folder (`codigo`, `datos`, `ejecutar`, and `outputs`) and choose **Mark Directory as → Sources Root**. Also mark every folder inside `codigo` as a **Sources Root**. Mark the top-level folder as a root as well if PyCharm offers that option.

Set **Run → Edit Configurations… → Working directory** to the project’s top-level folder.

## 2\. Prerequisite: configuration

The modules import `configuracion.py` from the project root, but that file is not included in this copy. It must be available in the top-level folder before running the scripts:

```
<project root>/configuracion.py
```

It must define at least the constants used by the workflow, including the paths `ARCHIVO_VUELOS`, `ARCHIVO_FLOTA`, `ARCHIVO_FLOTA_EXTRA`, `ARCHIVO_LLEGADAS_COMPLETAS`, `TIME_TRAVEL_TRAIN`, `EMISIONES_TREN_AVION`, `CARPETA_TEXTOS`, and `CARPETA_FIGURAS`, as well as model parameters (`HORA_INICIO`, `HORA_FIN`, capacities, etc.). Data paths should point to files under `datos/`, and output paths to `outputs/texts/` and `outputs/figures/`. Do not guess these values; retrieve them from the project configuration or its maintainer.

## 3\. Execution order

Run the files from PyCharm using right-click → **Run**. Keep the project root as the working directory.

1. **Prepare the data**: `ejecutar/preparar_datos_ejec.py`. Reads the flight data and fleet tables, then creates the processed files. This is the first step and should be repeated whenever the input data changes.  
2. **Classic GDP**: `ejecutar/gdp_ejec.py`. Calculates the regulation, slot allocation, delays, KPIs, and emissions. To also generate the auxiliary files and plots enabled by the full workflow, this script calls `calcular_resultados_gdp` with those options enabled.  
3. Run whichever analyses you need, after preparing the data:  
   - `ejecutar/emisiones_ejec.py`: emissions summary.  
   - `ejecutar/heatmaps_ejec.py`: heat maps and graphical comparisons.  
   - `ejecutar/cancelaciones_ejec.py`: cancellation analysis and related heat maps.  
   - `ejecutar/ghp_ejec.py`: GHP optimizations.  
   - `ejecutar/comparativa_gdp_ghp_ejec.py`: GDP and GHP comparison.  
   - `ejecutar/eliminar_rutas_tren_ejec.py`: demonstration filter for flights with rail alternatives of up to 360 minutes. It calculates GDP internally first, so the data must already be prepared. It prints the counts to the console and does not save a file.  
   - `ejecutar/comparativa_con_o_sin_tren.py`: full comparison before and after replacing routes with train travel. It also requires the train travel-time data and train/flight emissions data configured in `configuracion.py`.

The numbers in the comments (`EJECUCIÓN 1`, etc.) indicate the workflow, but use the sequence above for reproducibility: prepare the data first, then run the analysis you need. You do not need to run every analysis if you only need one.

## 4\. Where results are saved

Results are saved under `outputs/`, not alongside the scripts:

- **Text files and intermediate tables**: `outputs/texts/`. Preparation creates files such as `101_ADES-MADRID.txt` and files `102` through `112`; the main file read by GDP is `109_llegadas_completas.txt`.  
- **Plots**: `outputs/figures/`. This includes histograms, heat maps, and comparison charts.  
- **Console output**: GDP, GHP, and comparison summaries are printed in PyCharm’s **Run** window. The train-route filtering script also reports to the console only.

Running a workflow again may overwrite files with the same names. Keep a copy if you need to compare runs.

## 5\. Input data

Input data is stored in `datos/`. See `datos/LEEME_DATOS.txt` for descriptions of the main files. Train analyses also use `time_travel_train.txt` and the train/flight emissions table specified by `EMISIONES_TREN_AVION` in `configuracion.py`.

If PyCharm reports `ModuleNotFoundError`, check that you opened the top-level folder as the project, that it is marked as *Sources Root*, and that **Working directory** points to it. If you get `FileNotFoundError`, check the paths in `configuracion.py` and run the data preparation script first.