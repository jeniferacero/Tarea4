from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import ttest_ind
import seaborn as sns
import streamlit as st

st.set_page_config(
    page_title="Dashboard EDA - Rotación Laboral (Tarea 4)",
    layout="wide",
)

st.title("Dashboard Interactivo de Análisis Exploratorio de Datos (EDA)")
st.caption(
    "Especialización en Analítica y Ciencia de Datos — Programación para el"
    " Análisis de Datos (Tarea 4)"
)


@st.cache_data
def cargar_datos():
  base_dir = Path(__file__).resolve().parent
  ruta_exacta = base_dir / "Dataset D.csv"
  if ruta_exacta.exists():
    return pd.read_csv(ruta_exacta)

  archivos_csv = sorted(base_dir.glob("*.csv"))
  if archivos_csv:
    return pd.read_csv(archivos_csv[0])

  raise FileNotFoundError(
      f"No se encontró 'Dataset D.csv' ni ningún .csv en {base_dir}"
  )


try:
  df = cargar_datos()
except Exception as e:
  st.error(f"No se pudo cargar 'Dataset D.csv': {e}")
  st.stop()

# --- BARRA LATERAL DE FILTROS ---
st.sidebar.header("Filtros interactivos")

deptos = sorted(df["Department"].dropna().unique().tolist())
sel_deptos = st.sidebar.multiselect(
    "Departamento (Department)", deptos, default=deptos
)

attr_opts = sorted(df["Attrition"].dropna().unique().tolist())
sel_attr = st.sidebar.multiselect(
    "Rotación / Abandono (Attrition)", attr_opts, default=attr_opts
)

overtime_opts = ["Todos"] + sorted(df["OverTime"].dropna().unique().tolist())
sel_overtime = st.sidebar.selectbox("Horas extra (OverTime)", overtime_opts)

edad_min, edad_max = int(df["Age"].min()), int(df["Age"].max())
rango_edad = st.sidebar.slider(
    "Rango de edad (Age)", edad_min, edad_max, (edad_min, edad_max)
)

df_filtrado = df[
    (df["Department"].isin(sel_deptos))
    & (df["Attrition"].isin(sel_attr))
    & (df["Age"].between(rango_edad[0], rango_edad[1]))
]
if sel_overtime != "Todos":
  df_filtrado = df_filtrado[df_filtrado["OverTime"] == sel_overtime]

if df_filtrado.empty:
  st.warning(
      "No hay registros que cumplan con los filtros seleccionados. Amplía los"
      " criterios."
  )
  st.stop()

# --- SECCIÓN: EXPLORACIÓN DE DATOS ---
st.subheader("Exploración de datos: Indicadores clave del subconjunto filtrado")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Registros filtrados", f"{len(df_filtrado):,}")
c2.metric(
    "Ingreso mensual promedio", f"${df_filtrado['MonthlyIncome'].mean():,.2f}"
)
std_ingreso = df_filtrado["MonthlyIncome"].std()
c3.metric(
    "Desv. estándar ingreso",
    f"${std_ingreso:,.2f}" if pd.notna(std_ingreso) else "N/A",
)
c4.metric("Edad promedio", f"{df_filtrado['Age'].mean():.1f} años")
tasa_attr = (df_filtrado["Attrition"] == "Yes").mean() * 100
c5.metric("Tasa de rotación (Yes)", f"{tasa_attr:.1f}%")

with st.expander("Ver tabla de datos filtrados", expanded=False):
  st.dataframe(df_filtrado, use_container_width=True)

# --- SECCIÓN: VISUALIZACIONES ---
st.subheader("Visualizaciones exploratorias")
col_g1, col_g2 = st.columns(2)

with col_g1:
  st.markdown("**1. Cantidad de empleados que permanecen vs. abandonan**")
  conteo_attr = df_filtrado["Attrition"].value_counts()
  fig1, ax1 = plt.subplots(figsize=(6, 4))
  barras = ax1.bar(conteo_attr.index.astype(str), conteo_attr.values)
  ax1.bar_label(barras, fmt="%.0f", padding=4)
  ax1.set_title("Cantidad de empleados según permanencia o retiro")
  ax1.set_xlabel("¿Abandonó la empresa? (No = Permanece, Yes = Se retiró)")
  ax1.set_ylabel("Cantidad de empleados")
  ax1.set_ylim(0, conteo_attr.max() * 1.15 if len(conteo_attr) > 0 else 1)
  st.pyplot(fig1)
  plt.close(fig1)

with col_g2:
  st.markdown("**2. Distribución de ingresos mensuales y sueldos más altos**")
  fig2, ax2 = plt.subplots(figsize=(6, 4))
  sns.boxplot(x=df_filtrado["MonthlyIncome"], color="lightblue", ax=ax2)
  q1_f = df_filtrado["MonthlyIncome"].quantile(0.25)
  med_f = df_filtrado["MonthlyIncome"].median()
  q3_f = df_filtrado["MonthlyIncome"].quantile(0.75)
  ax2.axvline(q1_f, color="red", linestyle="--", linewidth=1)
  ax2.axvline(med_f, color="red", linestyle="--", linewidth=1)
  ax2.axvline(q3_f, color="red", linestyle="--", linewidth=1)
  ax2.set_title("Distribución de ingresos mensuales en la empresa")
  ax2.set_xlabel("Ingresos mensuales ($)")
  st.pyplot(fig2)
  plt.close(fig2)

col_g3, col_g4 = st.columns(2)

with col_g3:
  st.markdown("**3. Relación entre nivel del cargo e ingresos mensuales**")
  corr_jl = df_filtrado["JobLevel"].corr(df_filtrado["MonthlyIncome"])
  fig3, ax3 = plt.subplots(figsize=(6, 4))
  ax3.scatter(df_filtrado["JobLevel"], df_filtrado["MonthlyIncome"], alpha=0.6)
  ax3.set_title("Ingresos mensuales según el nivel del cargo")
  ax3.set_xlabel("Nivel del cargo (1 = inicial, 5 = directivo)")
  ax3.set_ylabel("Ingresos mensuales ($)")
  ax3.text(
      0.05,
      0.92,
      f"Asociación: {corr_jl:.2f}",
      transform=ax3.transAxes,
      bbox=dict(boxstyle="round", facecolor="white", alpha=0.8),
  )
  st.pyplot(fig3)
  plt.close(fig3)

with col_g4:
  st.markdown("**4. Edad, ingresos mensuales, antigüedad y retiro**")
  fig4, ax4 = plt.subplots(figsize=(6, 4))
  sns.scatterplot(
      data=df_filtrado,
      x="Age",
      y="MonthlyIncome",
      hue="Attrition",
      size="YearsAtCompany",
      sizes=(20, 140),
      alpha=0.7,
      ax=ax4,
  )
  ax4.set_title("Edad, ingresos y antigüedad según permanencia")
  ax4.set_xlabel("Edad (años)")
  ax4.set_ylabel("Ingresos mensuales ($)")
  st.pyplot(fig4)
  plt.close(fig4)

# --- SECCIÓN: VALIDACIÓN ESTADÍSTICA ---
st.subheader("Validación estadística: Ingreso mensual según rotación")
st.markdown("""
    - **Pregunta evaluada:** ¿El ingreso mensual promedio de quienes dejan la empresa es distinto al de quienes permanecen?
    - **Criterio de decisión:** Se compara la diferencia salarial entre ambos grupos con un nivel de confianza del 95 %.
    """)

g_si = df_filtrado[df_filtrado["Attrition"] == "Yes"]["MonthlyIncome"].dropna()
g_no = df_filtrado[df_filtrado["Attrition"] == "No"]["MonthlyIncome"].dropna()

if len(g_si) > 1 and len(g_no) > 1:
  t_stat, p_val = ttest_ind(g_si, g_no, equal_var=False)
  m1, m2, m3 = st.columns(3)
  m1.metric(
      "Ingreso promedio: Se retiraron vs. Permanecen",
      f"${g_si.mean():,.0f} vs ${g_no.mean():,.0f}",
  )
  m2.metric("Estadístico t", f"{t_stat:.4f}")
  m3.metric("Valor p", f"{p_val:.4e}")
  if p_val < 0.05:
    st.success(
        "Resultado claro: Sí existe una diferencia real y marcada entre los"
        " ingresos de ambos grupos; quienes abandonan la empresa ganan, en"
        " promedio, menos que quienes se quedan."
    )
  else:
    st.info(
        "Para los filtros seleccionados actualmente no se observa una diferencia"
        " marcada en el ingreso mensual entre ambos grupos."
    )
else:
  st.info(
      "Selecciona ambos estados de rotación ('Yes' y 'No') con suficientes"
      " registros para comparar los ingresos entre grupos."
  )

# --- SECCIÓN: HALLAZGOS Y NARRATIVA ANALÍTICA (COMPONENTE 2) ---
st.subheader("Hallazgos y narrativa analítica para la toma de decisiones")

st.markdown("""
**¿Qué analicé?**  
Se examinó la información laboral de 1.470 colaboradores de la organización (proveniente del conjunto de datos de Recursos Humanos analizado en la Tarea 3), considerando características como el departamento al que pertenecen, su edad, el nivel de su cargo, la antigüedad en la compañía, si realizan horas extra, su ingreso mensual y si permanecieron o se retiraron de la empresa. El propósito fue comprender qué factores acompañan la rotación de personal para facilitar decisiones de gestión del talento.

**¿Qué encontré?**  
Del total de empleados analizados, 237 dejaron la compañía (16,1 %) y 1.233 permanecieron en ella (83,9 %). Al comparar los ingresos mensuales, se observa que quienes se retiraron percibían en promedio **$4.787**, mientras que quienes continuaron en la organización tenían un promedio de **$6.833** Y los ingresos aumentan de manera muy consistente a medida que sube el nivel del cargo, concentrándose los sueldos más altos (por encima de $16.500) en posiciones directivas y de liderazgo senior, la rotación tiende a presentarse con mayor frecuencia en perfiles más jóvenes, con menor antigüedad y en niveles operativos o iniciales.

**¿Qué significa?**  
Estos resultados muestran que la salida de personal no ocurre de manera uniforme en toda la empresa, sino que se concentra en colaboradores con menor nivel jerárquico, menor trayectoria y remuneraciones más bajas, aunque el salario no es necesariamente el único motivo por el cual una persona decide irse, la brecha salarial entre niveles y la menor estabilidad en etapas tempranas representan un punto de atención para retener talento operativo y evitar costos recurrentes de selección y capacitación.

**¿Qué se recomendaría?**  
1. **Revisar la estructura salarial de los niveles iniciales e intermedios:** comparar la compensación de los cargos con mayor rotación frente al mercado para reducir brechas tempranas.  
2. **Fortalecer planes de crecimiento y carrera interna:** ofrecer rutas claras de ascenso y desarrollo hacia niveles superiores, donde la permanencia es considerablemente mayor.  
3. **Implementar seguimiento temprano y control de carga laboral:** acompañar a los colaboradores durante sus primeros años en la empresa y monitorear el impacto de las horas extra en los departamentos con mayor retiro.
""")

st.markdown("**Gráficos de apoyo para la lectura directiva**")
n_col1, n_col2 = st.columns(2)

with n_col1:
  conteo_n = df_filtrado["Attrition"].value_counts()
  fig_n1, ax_n1 = plt.subplots(figsize=(6, 3.8))
  barras_n1 = ax_n1.bar(conteo_n.index.astype(str), conteo_n.values)
  ax_n1.bar_label(barras_n1, fmt="%.0f", padding=3)
  ax_n1.set_title("Retiro vs. permanencia de colaboradores")
  ax_n1.set_xlabel("Estado laboral (No = Continúa, Yes = Se retiró)")
  ax_n1.set_ylabel("Número de personas")
  ax_n1.set_ylim(0, conteo_n.max() * 1.15 if len(conteo_n) > 0 else 1)
  st.pyplot(fig_n1)
  plt.close(fig_n1)

with n_col2:
  fig_n2, ax_n2 = plt.subplots(figsize=(6, 3.8))
  ax_n2.scatter(
      df_filtrado["JobLevel"], df_filtrado["MonthlyIncome"], alpha=0.6
  )
  ax_n2.set_title("Compensación mensual según nivel del cargo")
  ax_n2.set_xlabel("Nivel del cargo (1 = Base, 5 = Alta dirección)")
  ax_n2.set_ylabel("Ingreso mensual ($)")
  st.pyplot(fig_n2)
  plt.close(fig_n2)
