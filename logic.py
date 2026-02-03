# ---------------------------------------------
# Limpieza del CSV
# ---------------------------------------------
import pandas as pd
import re

COLUMNAS_TOTAL = 37

def limpiar_csv(archivo):
    # archivo viene de st.file_uploader (UploadedFile)
    contenido = archivo.read().decode("latin1").splitlines()

    # Eliminar filas basura
    contenido = contenido[5:]

    filas = []
    for linea in contenido:
        linea = linea.strip()
        partes = re.split(r"[;\t,]", linea)

        if len(partes) < COLUMNAS_TOTAL:
            partes += [""] * (COLUMNAS_TOTAL - len(partes))
        elif len(partes) > COLUMNAS_TOTAL:
            partes = partes[:COLUMNAS_TOTAL]

        filas.append(partes)

    columnas = [f"col_{i+1}" for i in range(COLUMNAS_TOTAL)]
    df = pd.DataFrame(filas, columns=columnas)

    return df

# ---------------------------------------------
# Preparar dataframe
# ---------------------------------------------
def preparar_dataframe(df):
    df = df.rename(columns={
        "col_2": "Cliente",
        "col_3": "RazonSocial",
        "col_27": "CodProducto",
        "col_30": "Cantidad",
        "col_17": "Sts",
        "col_22": "FechaEntrega"
    })

    df["Cantidad"] = pd.to_numeric(df["Cantidad"], errors="coerce").fillna(0)
    df["FechaEntrega"] = pd.to_datetime(df["FechaEntrega"], errors="coerce", dayfirst=True)

    return df


# ---------------------------------------------
# Duplicados mismo día
# ------------------------------------------
def detectar_duplicados_mismo_dia(df):
    df = df[df["Sts"].isin(["RET"])]

    g = (
        df.groupby(
            ["Cliente", "RazonSocial", "CodProducto", "FechaEntrega"]
        )
        .size()
        .reset_index(name="CantidadRegistros")
    )

    # duplicado = más de 1 registro
    duplicados = g[g["CantidadRegistros"] > 1]

    return duplicados

# ---------------------------------------------
# Duplicados entre días
# ---------------------------------------------
def detectar_duplicados_entre_dias(df):
    df = df[df["Sts"].isin(["RET", "PRC"])]

    g = (
        df.groupby(["Cliente", "RazonSocial", "CodProducto", "Cantidad"])
        .agg(
            dias=("FechaEntrega", lambda x: sorted(set(x))),
            cantidades=("Cantidad", lambda x: sorted(set(x)))
        )
        .reset_index()
    )

    return g[g["dias"].apply(len) > 1]

# ---------------------------------------------
# Clientes bloqueados (MANUAL)
# ---------------------------------------------
def detectar_bloqueados(df, clientes_bloqueados):
    clientes_bloqueados = [str(c).strip() for c in clientes_bloqueados]

    bloqueados = (
        df[df["Cliente"].isin(clientes_bloqueados)]
        [["Cliente", "RazonSocial"]]
        .drop_duplicates(subset=["Cliente"])
        .reset_index(drop=True)
    )

    return bloqueados
#Clientes unicos

def clientes_unicos(df):
    """
    Devuelve una fila por cliente (para alertas)
    """
    return (
        df[["Cliente", "RazonSocial", "CodProducto",]]
        .drop_duplicates(subset=["Cliente"])
        .reset_index(drop=True)
    )