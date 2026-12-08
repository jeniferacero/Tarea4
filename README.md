Markdown
# Dashboard Interactivo de Análisis Exploratorio de Datos — Rotación Laboral

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://tarea4-nn97366gwrxu5r2esdqx3y.streamlit.app/)

**Link directo al dashboard en Streamlit Community Cloud:** [https://tarea4-nn97366gwrxu5r2esdqx3y.streamlit.app/](https://tarea4-nn97366gwrxu5r2esdqx3y.streamlit.app/)

## Descripción del proyecto
Este proyecto presenta un dashboard interactivo desarrollado en Python con Streamlit para comunicar los hallazgos del Análisis Exploratorio de Datos (EDA) trabajado en la Tarea 3 sobre rotación de personal (*Attrition*), a partir del conjunto de datos `Dataset D.csv` (1.470 registros laborales).

Se eligió `Dataset D.csv` porque reúne variables clave de Recursos Humanos —como ingreso mensual, nivel del cargo, edad, antigüedad en la empresa, horas extra y departamento— que permiten examinar cómo se distribuyen los colaboradores y qué factores acompañan la salida o permanencia del personal.

El propósito de esta aplicación es traducir el análisis técnico en una experiencia visual, interactiva y comprensible para audiencias no técnicas y tomadores de decisiones, con filtros dinámicos, indicadores clave (incluyendo media y desviación estándar), gráficos exploratorios, validación estadística y una narrativa orientada a la toma de decisiones.

## Captura de pantalla del dashboard funcionando
<img width="1366" height="729" alt="image" src="https://github.com/user-attachments/assets/ad3607c8-aac8-42cb-b140-48b9e84f3823" />

## Hallazgos principales del EDA
* La rotación general en los 1.470 registros analizados es del 16,1 % (237 empleados retirados frente a 1.233 que permanecen en la organización).
* Quienes dejan la empresa registran un ingreso mensual promedio menor que quienes continúan en ella, diferencia respaldada por la comparación estadística entre grupos.
* El ingreso mensual crece de forma sostenida a medida que sube el nivel del cargo (`JobLevel`), concentrándose las remuneraciones más altas en los niveles superiores.
* Los valores atípicos superiores en el ingreso mensual corresponden principalmente a cargos de mayor jerarquía.
* La rotación se concentra con mayor frecuencia en colaboradores más jóvenes, con menor antigüedad y en niveles iniciales.

## Instalación y ejecución local
Sigue estos pasos para reproducir el proyecto en tu equipo:

1. Clona el repositorio y, de forma opcional, crea y activa un entorno virtual:
```bash
git clone https://github.com/jeniferacero/Tarea4.git
cd Tarea4
python -m venv .venv
# En Windows:
.venv\Scripts\activate
# En Linux/macOS:
source .venv/bin/activate
```

2. Instala las dependencias necesarias:
```bash
pip install -r requirements.txt
```

3. Ejecuta la aplicación:
```bash
streamlit run app.py
```

## Información académica
* **Estudiante:** Jenifer Rincon Acero
* **Curso:** Programación para el Análisis de Datos (203008069)
* **Universidad:** Universidad Nacional Abierta y a Distancia — UNAD
* **Fecha:** Diciembre de 2026
