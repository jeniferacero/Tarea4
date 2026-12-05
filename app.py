import matplotlib.pyplot as plt
from scipy.stats import ttest_ind
import seaborn as sns
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Dashboard EDA - Rotación Laboral (Tarea 4)",
    layout="wide"
)

st.title("Dashboard Interactivo de Análisis Exploratorio de Datos (EDA)")
st.caption(
    "Especialización en Analítica y Ciencia de Datos — Programación para el Análisis de Datos (Tarea 4)"
)

@st.cache_data
def cargar_datos():
    return pd.read_csv("Conjunto de datos D.csv")

try:
    df = cargar_datos()
except Exception as e:
    st.error(f"No se pudo cargar 'Conjunto de datos D.csv': {e}")
    st.stop()

# --- BARRA LATERAL DE FILTROS ---
st.sidebar.header("Filtros interactivos")

deptos = sorted(df["Department"].dropna().unique().tolist())
sel_deptos = st.sidebar.multiselect("Departamento (Department)", deptos, default=deptos)

attr_opts = sorted(df["Attrition"].dropna().unique().tolist())
sel_attr = st.sidebar.multiselect("Rotación / Abandono (Attrition)", attr_opts, default=attr_opts)

overtime_opts = ["Todos"] + sorted(df["OverTime"].dropna().unique().tolist())
sel_overtime = st.sidebar.selectbox("Horas extra (OverTime)", overtime_opts)

edad_min, edad_max = int(df["Age"].min()), int(df["Age"].max())
rango_edad = st.sidebar.slider("Rango de edad (Age)", edad_min, edad_max, (edad_min, edad_max))

df_filtrado = df[
    (df["Department"].isin(sel_deptos))
    & (df["Attrition"].isin(sel_attr))
    & (df["Age"].between(rango_edad[0], rango_edad[1]))
]
if sel_overtime != "Todos":
    df_filtrado = df_filtrado[df_filtrado["OverTime"] == sel_overtime]

if df_filtrado.empty:
    st.warning("No hay registros que cumplan con los filtros seleccionados. Amplía los criterios.")
    st.stop()

# --- MÉTRICAS CLAVE (KPIs) ---
st.subheader("Indicadores clave del subconjunto filtrado")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Registros filtrados", f"{len(df_filtrado):,}")
c2.metric("Ingreso mensual promedio", f"${df_filtrado['MonthlyIncome'].mean():,.2f}")
c3.metric("Edad promedio", f"{df_filtrado['Age'].mean():.1f} años")
tasa_attr = (df_filtrado["Attrition"] == "Yes").mean() * 100
c4.metric("Tasa de rotación (Yes)", f"{tasa_attr:.1f}%")

# --- TABLA DE DATOS ---
with st.expander("Ver tabla de datos filtrados", expanded=False):
    st.dataframe(df_filtrado, use_container_width=True)

# --- VISUALIZACIONES EXPLORATORIAS (PARTE 3) ---
st.subheader("Visualizaciones exploratorias (Parte 3)")
col_g1, col_g2 = st.columns(2)

with col_g1:
    st.markdown("**1. Frecuencia de abandono de empleados (`Attrition`)**")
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
    st.markdown("**3. Relación entre nivel del cargo (`JobLevel`) e ingresos mensuales**")
    corr_jl = df_filtrado["JobLevel"].corr(df_filtrado["MonthlyIncome"])
    fig3, ax3 = plt.subplots(figsize=(6, 4))
    ax3.scatter(df_filtrado["JobLevel"], df_filtrado["MonthlyIncome"], alpha=0.6)
    ax3.set_title("Relación entre el nivel del cargo y los ingresos mensuales")
    ax3.set_xlabel("Nivel del cargo (JobLevel)")
    ax3.set_ylabel("Ingresos mensuales ($)")
    ax3.text(
        0.05,
        0.92,
        f"Correlación: {corr_jl:.4f}",
        transform=ax3.transAxes,
        bbox=dict(boxstyle="round", facecolor="white", alpha=0.8),
    )
    st.pyplot(fig3)
    plt.close(fig3)

with col_g4:
    st.markdown("**4. Edad, ingresos mensuales, permanencia y rotación**")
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
    ax4.set_title("Relación entre edad, ingresos y permanencia")
    ax4.set_xlabel("Edad (años)")
    ax4.set_ylabel("Ingresos mensuales ($)")
    st.pyplot(fig4)
    plt.close(fig4)

# --- PRUEBA ESTADÍSTICA (PARTE 1: T-TEST INGRESOS VS ATTRITION) ---
st.subheader("Validación estadística: Ingreso mensual según rotación (`Attrition`)")
st.markdown(
    """
    - **Hipótesis nula (H₀):** No existe diferencia significativa entre el ingreso mensual (`MonthlyIncome`) de los empleados que abandonaron la empresa (`Yes`) y los que permanecieron (`No`).
    - **Hipótesis alternativa (H₁):** Existe una diferencia significativa entre ambos grupos (α = 0.05).
    """
)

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
            "Con α = 0.05 se rechaza H₀ (p < 0.05): existe diferencia estadísticamente significativa en el ingreso mensual entre ambos grupos."
        )
    else:
        st.info("Con α = 0.05 no se rechaza H₀ (p ≥ 0.05) para el filtro actual.")
else:
    st.info("Selecciona ambos grupos de Attrition ('Yes' y 'No') con suficientes datos para calcular la prueba t.")

# --- HALLAZGOS Y OUTLIERS ---
st.subheader("Hallazgos clave y valores atípicos (IQR en `MonthlyIncome`)")
q1 = df["MonthlyIncome"].quantile(0.25)
q3 = df["MonthlyIncome"].quantile(0.75)
iqr = q3 - q1
lim_inf = q1 - 1.5 * iqr
lim_sup = q3 + 1.5 * iqr
n_outliers = df[(df["MonthlyIncome"] < lim_inf) | (df["MonthlyIncome"] > lim_sup)].shape[0]

st.markdown(
    f"""
    - **Rotación y diferencia salarial:** En el dataset completo (1.470 registros), 1.233 empleados permanecen (`No`, 83.9%) y 237 abandonan (`Yes`, 16.1%), con ingreso mensual promedio menor en quienes abandonan (**$4,787.09**) frente a quienes permanecen (**$6,832.74**); la prueba *t* confirma diferencia significativa (t = -7.4826, p = 4.4336e-13).
    - **Correlación con nivel de cargo:** `JobLevel` y `MonthlyIncome` presentan una correlación positiva muy alta (r ≈ 0.9503).
    - **Valores atípicos (IQR):** En `MonthlyIncome` se identifican **{n_outliers} valores atípicos** en el dataset completo, asociados principalmente a cargos de mayor jerarquía (*Manager* y *Research Director*).
    """
)
