# Dashboard interactivo – Global Power Plant Database

**Estudiante:** Tatiana López Ávila  
**Grupo:** 2  
**Curso:** Programación para el análisis de datos (203008069)  
**Universidad:** Universidad Nacional Abierta y a Distancia – UNAD

## Descripción
Aplicación desarrollada con Streamlit para comunicar los resultados del análisis exploratorio realizado en la Tarea 3 sobre el conjunto Global Power Plant Database. El tablero permite explorar las centrales eléctricas por combustible primario, capacidad instalada, país, año de puesta en operación y generación reportada.

El dashboard conserva los hallazgos y la prueba t de Welch reportados en el notebook de la Tarea 3. No reemplaza ni presenta como nuevos los resultados del análisis original. La aplicación ofrece filtros interactivos, indicadores, tabla descargable y visualizaciones adaptadas a una audiencia no técnica.

## Contenido
- `app.py`: código principal de la aplicación.
- `requirements.txt`: dependencias.
- `README.md`: documentación e instrucciones.

## Fuente de datos
eshaan90. (s. f.). *Global power plant database* [Conjunto de datos]. Kaggle.  
https://www.kaggle.com/datasets/eshaan90/global-power-plant-database

La aplicación intenta descargar el conjunto público mediante KaggleHub. Si la descarga automática falla, descarga el CSV desde Kaggle y cárgalo en el panel lateral de la aplicación.

## Ejecución local
1. Instala Python 3.10 o superior.
2. Descarga o clona este repositorio.
3. Abre una terminal en la carpeta del proyecto.
4. Crea un entorno virtual (recomendado):
   - Windows: `python -m venv .venv`
   - Activación: `.venv\Scripts\activate`
5. Instala dependencias: `pip install -r requirements.txt`
6. Ejecuta: `streamlit run app.py`
7. Abre la dirección local que muestra Streamlit (normalmente `http://localhost:8501`).

## Publicación en Streamlit Community Cloud
1. Sube `app.py`, `requirements.txt` y `README.md` a un repositorio público de GitHub.
2. Ingresa a https://share.streamlit.io e inicia sesión con GitHub.
3. Selecciona **New app**, el repositorio y la rama correspondiente.
4. En **Main file path**, escribe `app.py`.
5. Selecciona **Deploy** y espera a que termine la instalación.
6. Copia la URL pública generada y agrégala al notebook de entrega.

**Importante:** el enlace de Streamlit y el repositorio solo se pueden completar después de publicarlos realmente. No se incluyen enlaces ficticios.

## Hallazgos principales del EDA de Tarea 3
- La base contiene 28.664 centrales y 22 variables; el notebook reporta cero filas duplicadas.
- La capacidad instalada presenta una distribución muy asimétrica: mediana de 18,64 MW y media de 186,10 MW.
- El carbón representa aproximadamente el 7,6 % de las centrales, pero cerca del 34,9 % de la capacidad total.
- La capacidad media de las plantas eólicas (45,79 MW) supera la de las solares (10,63 MW); la prueba t de Welch reportó t = -23,55 y p = 3,72 × 10⁻¹¹⁷.
- Hay limitaciones de cobertura: el 47,84 % de los registros no informa el año de puesta en operación y la generación de 2016 está disponible solo para una parte de las plantas.

## Captura de pantalla
Después de ejecutar la aplicación, toma una captura del dashboard funcionando y agrégala a este README y al notebook de entrega.

## Referencias
Byers, L., Friedrich, J., Hennig, R., Kressig, A., Li, X., McCormick, C., & Malaguzzi Valeri, L. (2019). *A global database of power plants*. World Resources Institute. https://www.wri.org/research/global-database-power-plants

eshaan90. (s. f.). *Global power plant database* [Conjunto de datos]. Kaggle. https://www.kaggle.com/datasets/eshaan90/global-power-plant-database

Streamlit. (s. f.). *Streamlit documentation*. https://docs.streamlit.io
