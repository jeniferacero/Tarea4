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
  st.markdown("**1. Frecuencia de abandono de empleados (Attrition)**")
  conteo_attr = df_filtrado["Attrition"].value_counts()
  fig1, ax1 = plt.subplots(figsize=(6, 4))
  barras = ax1.bar(conteo_attr.index.astype(str), conteo_attr.values)
  ax1.bar_label(barras, fmt="%.0f", padding=4)
  ax1.set_title("Frecuencia de abandono de empleados")
  ax1.set_xlabel("Estado del empleado (Attrition)")
  ax1.set_ylabel("Cantidad de empleados")
  ax1.set_ylim(0, conteo_attr.max() * 1.15 if len(conteo_attr) > 0 else 1)
  st.pyplot(fig1)
  plt.close(fig1)

with col_g2:
  st.markdown("**2. Distribución de ingresos mensuales y valores atípicos**")
  fig2, ax2 = plt.subplots(figsize=(6, 4))
  sns.boxplot(x=df_filtrado["MonthlyIncome"], color="lightblue", ax=ax2)
  q1_f = df_filtrado["MonthlyIncome"].quantile(0.25)
  med_f = df_filtrado["MonthlyIncome"].median()
  q3_f = df_filtrado["MonthlyIncome"].quantile(0.75)
  ax2.axvline(q1_f, color="red", linestyle="--", linewidth=1)
  ax2.axvline(med_f, color="red", linestyle="--", linewidth=1)
  ax2.axvline(q3_f, color="red", linestyle="--", linewidth=1)
  ax2.set_title("Distribución de ingresos mensuales y valores atípicos")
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
  ax3.set_xlabel("Nivel del cargo (JobLevel)")
  ax3.set_ylabel("Ingresos mensuales ($)")
  ax3.text(
      0.05,
      0.92,
      f"Correlación: {corr_jl:.2f}",
      transform=ax3.transAxes,
      bbox=dict(boxstyle="round", facecolor="white", alpha=0.8),
  )
  st.pyplot(fig3)
  plt.close(fig3)

with col_g4:
  st.markdown("**4. Edad, ingresos mensuales, antigüedad y rotación**")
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
  ax4.set_title("Edad, ingresos y permanencia según rotación")
  ax4.set_xlabel("Edad (años)")
  ax4.set_ylabel("Ingresos mensuales ($)")
  st.pyplot(fig4)
  plt.close(fig4)

# --- SECCIÓN: VALIDACIÓN ESTADÍSTICA ---
st.subheader("Validación estadística: Ingreso mensual según rotación (Attrition)")
st.markdown("""
    - **Hipótesis nula ($H_0$):** No existe diferencia significativa entre el ingreso mensual (`MonthlyIncome`) de los empleados que abandonaron la empresa (`Yes`) y los que permanecieron (`No`).
    - **Hipótesis alternativa ($H_1$):** Existe una diferencia significativa entre ambos grupos ($\\alpha = 0.05$).
    """)

g_si = df_filtrado[df_filtrado["Attrition"] == "Yes"]["MonthlyIncome"].dropna()
g_no = df_filtrado[df_filtrado["Attrition"] == "No"]["MonthlyIncome"].dropna()

if len(g_si) > 1 and len(g_no) > 1:
  t_stat, p_val = ttest_ind(g_si, g_no, equal_var=False)
  m1, m2, m3 = st.columns(3)
  m1.metric("Media 'Yes' vs 'No'", f"${g_si.mean():,.0f} vs ${g_no.mean():,.0f}")
  m2.metric("Estadístico t", f"{t_stat:.4f}")
  m3.metric("p-value", f"{p_val:.4e}")
  if p_val < 0.05:
    st.success(
        f"Con $\\alpha = 0.05$ se rechaza $H_0$ ($p < 0.05$): existe diferencia"
        " estadísticamente significativa en el ingreso mensual entre ambos"
        " grupos. Quienes dejan la empresa tienen, en promedio, un ingreso"
        " mensual menor."
    )
  else:
    st.info(
        f"Con $\\alpha = 0.05$ no se rechaza $H_0$ ($p \\ge 0.05$): no se"
        " evidencia diferencia significativa en el ingreso mensual entre"
        " ambos grupos para el filtro actual."
    )
else:
  st.info(
      "Selecciona ambos grupos ('Yes' y 'No') con suficientes registros para"
      " calcular la prueba t."
  )

# --- SECCIÓN: HALLAZGOS Y NARRATIVA ANALÍTICA (COMPONENTE 2) ---
st.subheader("Hallazgos y narrativa analítica para la toma de decisiones")

st.markdown("""
**¿Qué analicé?**  
El recorrido parte de los 1.470 registros laborales del conjunto trabajado en la Tarea 3, observando cómo se entrelazan el área de desempeño, la edad, el nivel del cargo, los años en la empresa, las horas extra, el salario mensual y la salida o continuidad de cada persona. Reunir estos factores permite leer el movimiento del equipo desde una perspectiva gerencial cotidiana, centrada en entender qué ocurre dentro de la operación.

**¿Qué encontré?**  
La permanencia alcanza a 1.233 personas frente a 237 salidas, dejando una rotación del 16,1 % en la que quienes se marcharon ganaban en promedio $4.787 al mes, por debajo de los $6.833 que recibían quienes siguieron en la organización. A medida que el cargo sube de nivel, el ingreso mensual acompaña ese ascenso de forma sostenida hasta concentrar las remuneraciones más altas —superiores a $16.500— en posiciones de mayor jerarquía, mientras los retiros se concentran en edades más jóvenes, trayectorias más cortas y puestos iniciales.

**¿Qué significa?**  
Los retiros recaen con mayor peso sobre quienes ocupan escalones iniciales y llevan menos tiempo construyendo trayectoria, donde los salarios son más ajustados. Esa combinación vuelve más sensible la continuidad del equipo en etapas tempranas, exponiendo a la organización a repetir procesos de selección y adaptación en puestos clave del día a día.

**¿Qué se recomendaría?**  
Revisar la competitividad salarial de los cargos base e intermedios frente a las exigencias del rol abre una vía directa para aliviar presiones tempranas de salida, complementada con rutas visibles de ascenso hacia niveles con mayor estabilidad. Acompañar de cerca los primeros meses en el cargo y vigilar el peso de las horas extra en las áreas con más retiros ayuda a sostener equipos más estables sin perder ritmo operativo.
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
