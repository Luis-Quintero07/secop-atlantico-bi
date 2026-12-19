import json
import sqlite3
from pathlib import Path
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROC_DIR = BASE_DIR / "data" / "processed"
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROC_DIR.mkdir(parents=True, exist_ok=True)

ENDPOINT = "https://www.datos.gov.co/resource/jbjy-vk9h.json"
COLUMNS = [
    "id_contrato", "nombre_entidad", "departamento", "ciudad", "sector",
    "estado_contrato", "tipo_de_contrato", "modalidad_de_contratacion",
    "origen_de_los_recursos", "fecha_de_firma", "fecha_de_inicio_del_contrato",
    "fecha_de_fin_del_contrato", "valor_del_contrato", "valor_pagado",
    "proveedor_adjudicado", "documento_proveedor", "es_pyme"
]

def extraer_datos(limite: int = 50000) -> pd.DataFrame:
    # Verificación rápida del esquema disponible en la API
    sample = requests.get(ENDPOINT, params={"$limit": 1}, timeout=30).json()
    cols_disponibles = set(sample[0].keys()) if sample else set(COLUMNS)
    cols_validas = [c for c in COLUMNS if c in cols_disponibles]

    params = {
        "$select": ",".join(cols_validas),
        "$where": "departamento = 'Atlántico' AND date_extract_y(fecha_de_firma) in (2025, 2026)",
        "$order": "fecha_de_firma DESC",
        "$limit": limite
    }
    resp = requests.get(ENDPOINT, params=params, timeout=60)
    if not resp.ok:
        raise RuntimeError(f"Error API ({resp.status_code}): {resp.text}")
    df = pd.DataFrame(resp.json())
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = None
    df.to_csv(RAW_DIR / "secop_atlantico_raw.csv", index=False)
    return df

def limpiar_y_modelar(df_raw: pd.DataFrame) -> dict:
    registros_iniciales = len(df_raw)
    df = df_raw.copy()

    df = df.drop_duplicates(subset=["id_contrato"])
    estados_excluir = ["Borrador", "Cancelado", "Rechazado", "En aprobación", "enviado Proveedor"]
    df = df[~df["estado_contrato"].isin(estados_excluir)]

    for col in ["valor_del_contrato", "valor_pagado"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

    df = df[(df["valor_del_contrato"] > 0) & (df["valor_del_contrato"] < 2e12)]

    for col_fecha in ["fecha_de_firma", "fecha_de_inicio_del_contrato", "fecha_de_fin_del_contrato"]:
        df[col_fecha] = pd.to_datetime(df[col_fecha], errors="coerce")

    df = df.dropna(subset=["fecha_de_firma"])
    df["fecha_firma_date"] = df["fecha_de_firma"].dt.date
    df["duracion_dias"] = (
        (df["fecha_de_fin_del_contrato"] - df["fecha_de_inicio_del_contrato"])
        .dt.days.clip(lower=0)
        .fillna(0)
        .astype(int)
    )

    cols_txt = [
        "nombre_entidad", "ciudad", "sector", "proveedor_adjudicado",
        "tipo_de_contrato", "modalidad_de_contratacion", "origen_de_los_recursos"
    ]
    for col_txt in cols_txt:
        df[col_txt] = df[col_txt].fillna("NO REGISTRADO").astype(str).str.strip().str.upper()

    df["documento_proveedor"] = df["documento_proveedor"].fillna("SIN_DOC").astype(str).str.strip()
    df["es_pyme"] = df["es_pyme"].fillna("No").astype(str).str.strip().str.capitalize()

    df["pct_ejecucion_pago"] = (df["valor_pagado"] / df["valor_del_contrato"]).round(4)
    df["supera_valor_inicial"] = (df["valor_pagado"] > df["valor_del_contrato"] + 1).astype(int)

    dim_entidades = (
        df[["nombre_entidad", "departamento", "ciudad", "sector"]]
        .drop_duplicates(subset=["nombre_entidad"])
        .reset_index(drop=True)
    )
    dim_entidades["entidad_id"] = dim_entidades.index + 1

    dim_proveedores = (
        df[["documento_proveedor", "proveedor_adjudicado", "es_pyme"]]
        .drop_duplicates(subset=["documento_proveedor"])
        .reset_index(drop=True)
    )
    dim_proveedores["proveedor_id"] = dim_proveedores.index + 1

    fact_contratos = (
        df.merge(dim_entidades[["nombre_entidad", "entidad_id"]], on="nombre_entidad", how="left")
          .merge(dim_proveedores[["documento_proveedor", "proveedor_id"]], on="documento_proveedor", how="left")
    )

    cols_fact = [
        "id_contrato", "entidad_id", "proveedor_id", "fecha_firma_date",
        "duracion_dias", "estado_contrato", "tipo_de_contrato",
        "modalidad_de_contratacion", "origen_de_los_recursos",
        "valor_del_contrato", "valor_pagado", "pct_ejecucion_pago", "supera_valor_inicial"
    ]
    fact_contratos = fact_contratos[cols_fact]

    tablas = {
        "fact_contratos": fact_contratos,
        "dim_entidades": dim_entidades,
        "dim_proveedores": dim_proveedores
    }
    conn = sqlite3.connect(PROC_DIR / "secop_atlantico.db")
    for nombre, tabla in tablas.items():
        tabla.to_csv(PROC_DIR / f"{nombre}.csv", index=False)
        tabla.to_sql(nombre, conn, if_exists="replace", index=False)
    conn.close()

    auditoria = {
        "registros_crudos": registros_iniciales,
        "registros_limpios": len(fact_contratos),
        "registros_descartados": registros_iniciales - len(fact_contratos),
        "entidades_unicas": len(dim_entidades),
        "proveedores_unicos": len(dim_proveedores)
    }
    with open(PROC_DIR / "audit_report.json", "w", encoding="utf-8") as f:
        json.dump(auditoria, f, indent=2, ensure_ascii=False)

    return auditoria

if __name__ == "__main__":
    print("Extrayendo datos desde SECOP II (datos.gov.co)...")
    raw = extraer_datos()
    resumen = limpiar_y_modelar(raw)
    print("ETL completado:", resumen)