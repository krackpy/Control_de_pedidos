import streamlit as st
import pandas as pd
import os
from PIL import Image
from logic import (
    limpiar_csv,
    preparar_dataframe,
    detectar_duplicados_mismo_dia,
    detectar_duplicados_entre_dias,
    detectar_bloqueados,
    clientes_unicos

)
# Cargar la imagen
imagen = Image.open("assets/Cervepar.png")
# Mostrar la imagen centrada y más grande
st.image(imagen, width=170)

st.title("Detección de pedidos duplicados")

# ⬆️ SUBIR ARCHIVO
archivo = st.file_uploader("Subí el archivo CSV", type=["csv"])

# ⛔ CLIENTES BLOQUEADOS (como antes)
clientes_input = st.text_area(
    "Clientes bloqueados (uno por línea)",
    placeholder=""  
)

clientes_bloqueados = [
    c.strip() for c in clientes_input.splitlines() if c.strip()
]

if archivo:
    try:
        df = limpiar_csv(archivo)
        df = preparar_dataframe(df)


        dup_dia = detectar_duplicados_mismo_dia(df)
        dup_dia_Clientes = clientes_unicos(dup_dia)
        dup_dias = detectar_duplicados_entre_dias(df)
        dup_dias_Clientes = clientes_unicos(dup_dias)
        bloqueados = detectar_bloqueados(df, clientes_bloqueados)

        st.subheader("🔁 Duplicados mismo día")
        st.dataframe(dup_dia_Clientes)

        st.subheader("📆 Duplicados entre días")
        st.dataframe(dup_dias_Clientes)

        st.subheader("⛔ Clientes bloqueados")
        st.dataframe(bloqueados)

    except Exception as e:
        st.error("Error al procesar el archivo")
        st.exception(e)
