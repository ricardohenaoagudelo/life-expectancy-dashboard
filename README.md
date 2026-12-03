# Dashboard interactivo – Life Expectancy (WHO)

## Descripción del proyecto

Este proyecto presenta un dashboard interactivo desarrollado con Python y Streamlit para comunicar los resultados de un análisis exploratorio de datos sobre la esperanza de vida y su relación con diferentes factores sociales, económicos y sanitarios.

El conjunto de datos Life Expectancy (WHO), disponible en Kaggle, contiene 2.938 registros correspondientes a 193 países durante el periodo comprendido entre 2000 y 2015.

La aplicación permite explorar la información mediante filtros interactivos, consultar indicadores, visualizar tendencias, comparar países y descargar los registros seleccionados. Está orientada a usuarios que no necesariamente cuentan con conocimientos avanzados de estadística o programación.

## Vista del dashboard

![Dashboard interactivo](dashboard.png)

## Aplicación publicada

El dashboard se encuentra disponible públicamente en Streamlit Community Cloud.

[Acceder al dashboard interactivo](https://life-expectancy-unad.streamlit.app/)

No requiere instalación de software y puede consultarse
directamente desde un navegador web.

## Principales hallazgos

- Los países desarrollados presentan una esperanza de vida promedio de 79,2 años, frente a 67,1 años en los países en desarrollo.
- Los países con mayores niveles de escolaridad tienden a presentar una mayor esperanza de vida.
- La mortalidad adulta y el VIH/SIDA presentan asociaciones negativas con la esperanza de vida.
- Se observa una tendencia creciente de la esperanza de vida entre 2000 y 2015.
- Se identificaron registros con valores excepcionalmente bajos, inferiores a 44,2 años.

Las asociaciones identificadas no implican necesariamente relaciones de causalidad.

## Funcionalidades

- Filtros interactivos por país, año y nivel de desarrollo.
- Indicadores estadísticos actualizados dinámicamente.
- Tabla de datos con encabezados en español y búsqueda de registros.
- Visualizaciones estadísticas.
- Presentación de los resultados originales de la prueba t de Welch.
- Descarga de datos filtrados en formato CSV.
- Narrativa de resultados para usuarios no técnicos.

## Tecnologías utilizadas

- Python 3.11
- Streamlit
- Pandas
- Matplotlib
- Seaborn
- SciPy

## Instalación y ejecución local

1. Clonar o descargar este repositorio desde GitHub.

2. Abrir una terminal y ubicarse en la carpeta del proyecto.

3. Instalar las dependencias:

`pip install -r requirements.txt`

4. Ejecutar la aplicación:

`streamlit run app.py`

5. Abrir en el navegador:

http://localhost:8501

## Fuente de datos

[Life Expectancy (WHO) – Kaggle](https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who)

## Autor

**Ricardo Andrés Henao Agudelo**

Programa: Ingeniería de Sistemas

Universidad Nacional Abierta y a Distancia – UNAD

Escuela de Ciencias Básicas, Tecnología e Ingeniería – ECBTI

Curso: Programación para el análisis de datos

Código: 203008069

Grupo: 24

Diciembre de 2026
