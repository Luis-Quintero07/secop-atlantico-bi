# Contratación Pública SECOP II — Atlántico (2025–2026)

Pipeline ETL en **Python (`pandas`, `requests`, `sqlite3`)**, consultas **SQL** y tablero interactivo de 3 páginas en **Power BI** para auditar la contratación pública en el departamento del Atlántico a partir de datos abiertos de **SECOP II (`datos.gov.co`)**.

El proyecto abarca extracción, limpieza, persistencia en CSV y SQLite, modelado en estrella, medidas DAX, reconciliación numérica contra la fuente procesada y documentación de anomalías reales de calidad de datos.

---

## Capturas del dashboard

También disponible en versión PDF: [`docs/dashboard_secop.pdf`](docs/dashboard_secop.pdf).

### Página 1 — Resumen Ejecutivo
![Resumen Ejecutivo](docs/pagina_1_resumen_ejecutivo.png)

### Página 2 — Entidades y Proveedores
![Entidades y Proveedores](docs/pagina_2_entidades_proveedores.png)

### Página 3 — Explorador y Auditoría
![Explorador y Auditoría](docs/pagina_3_explorador_auditoria.png)

---

## Indicadores principales (corte auditado)

* **Periodo cubierto:** `2025-08-15` a `2026-12-03`
* **Registros crudos extraídos:** `50.000` (techo de consulta API `$limit=50000`)
* **Contratos limpios analizados:** `49.877` (`123` registros descartados en limpieza)
* **Entidades activas:** `84` | **Proveedores únicos:** `25.333`
* **Monto total contratado:** `$7.937.650.185.666,24` COP (~`$7,94 bill.`)
* **Monto total pagado:** `$498.295.888.874,49` COP (~`$498,30 mil M`)
* **Ejecución financiera agregada:** `6,28 %`
* **Ticket promedio:** `$159.144.499,18` COP (~`$159,14 mill.`)
* **Duración promedio:** `138,11 días`
* **Contratos sin pago registrado (`valor_pagado = 0`):** `35.899` (`71,98 %`)
* **Contratos en estado `Modificado`:** `11.338` (`22,73 %`)

---

## Hallazgos clave de negocio

### 1. Concentración por entidad (el Top 5 reúne el 77,04 % del monto)
| Entidad | Contratos | Monto contratado (COP) | % del total | Pagado (COP) | % ejecución |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `DISTRITO ESPECIAL INDUSTRIAL Y PORTUARIO DE BARRANQUILLA` | 17.545 | $3.821.239.824.773,21 | 48,14 % | $119.244.493.303,21 | 3,12 % |
| `DEPARTAMENTO DEL ATLANTICO**` | 5.341 | $1.034.208.888.223,50 | 13,03 % | $92.822.471.824,04 | 8,98 % |
| `MUNICIPIO DE SOLEDAD` | 3.004 | $626.504.245.798,70 | 7,89 % | $1.162.848.235,00 | 0,19 % |
| `ICBF REGIONAL ATLANTICO` | 1.073 | $337.677.195.437,66 | 4,25 % | $3.962.773.386,40 | 1,17 % |
| `ALCALDIA DE SANTO TOMAS; ATLANTICO` | 506 | $295.623.735.644,20 | 3,72 % | $6.180.427.251,00 | 2,09 % |

### 2. Predominio de contratación directa (Top 5 modalidades: 91,04 % del monto)
| Modalidad | Monto contratado (COP) | % del total |
| :--- | ---: | ---: |
| `CONTRATACIÓN DIRECTA` | $4.053.205.727.941,21 | 51,06 % |
| `LICITACIÓN PÚBLICA OBRA PUBLICA` | $1.358.514.565.690,00 | 17,11 % |
| `LICITACIÓN PÚBLICA` | $701.539.080.027,28 | 8,84 % |
| `CONTRATACIÓN RÉGIMEN ESPECIAL (CON OFERTAS)` | $652.307.498.218,01 | 8,22 % |
| `CONTRATACIÓN RÉGIMEN ESPECIAL` | $460.517.903.948,55 | 5,80 % |

### 3. Patrones destacados y origen de recursos
* **Estacionalidad de apertura:** enero de 2026 concentra el mayor pico de monto y volumen de contratación del periodo analizado.
* **Estado contractual:** `En ejecución` (`33.757` | `67,68 %`), `Modificado` (`11.338` | `22,73 %`), `Cerrado` (`2.474` | `4,96 %`), `Aprobado` (`1.363` | `2,73 %`), `Terminado` (`678` | `1,36 %`), `Cedido` (`234` | `0,47 %`) y `Suspendido` (`33` | `0,07 %`).
* **Origen de los recursos:** `DISTRIBUIDO` agrupa `42.563` contratos (`$7,35 bill.`, `92,55 %`) frente a `RECURSOS PROPIOS` con `7.314` contratos (`$0,59 bill.`, `7,45 %`).
* **Caso focal en Santo Tomás:** la `ALCALDIA DE SANTO TOMAS; ATLANTICO` concentra el `99,47 %` de su presupuesto en contratación directa, mientras que la `ASOCIACION DE JUNTAS DE ACCION COMUNAL DEL MUNICIPIO DE SANTO TOMAS` figura en el Top 8 departamental de proveedores con `6` contratos por `$282.868.769.011` (`0,09 %` de ejecución pagada).
* **Entidades públicas como proveedores:** `DISTRITO ESPECIAL INDUSTRIAL Y PORTUARIO DE BARRANQUILLA` aparece también dentro del Top 8 de proveedores (`$0,11 bill.`), reflejando convenios interadministrativos.

---

## Auditoría técnica y calidad de datos

### 1. Bug de localización decimal en Power Query (`"es"` vs `"en-US"`)
Al importar `fact_contratos.csv` (punto decimal `.`) usando la configuración regional `"es"`, Power Query interpretaba los puntos como separadores de miles y convertía las cifras a enteros inflándolas de forma desigual según la cantidad de decimales:
* `CO1.PCCNTR.9542672`: `97049306811.19` pasó a `9704930681119` (**×100**).
* `CO1.PCCNTR.10105723`: `379774826220.0` pasó a `3797748262200` (**×10**).
* `CO1.PCCNTR.9991604` (`pct_ejecucion_pago`): `0.0003` pasó a `3` (**×10.000**).

Esto infló `Monto Contratado` en **16,01×** (`$127,10 bill.` vs. `$7,94 bill.`), `Monto Pagado` en **21,62×** (`$10,77 bill.` vs. `$498,30 mil M`) y distorsionó los rankings y el peso de contratación directa (`35,65 %` vs. **`51,06 %`** real). Se corrigió en el código M de Power Query tipando explícitamente `valor_del_contrato`, `valor_pagado` y `pct_ejecucion_pago` con `type number` bajo `"en-US"`.

### 2. Revisión de la bandera `supera_valor_inicial`
En `src/etl_secop.py` (línea 80), la columna evalúa `valor_pagado > valor_del_contrato` sin tolerancia. Solo `3` de los `49.877` contratos la activan:
* `CO1.PCCNTR.8347641` (`+$0,10` COP): diferencia de redondeo al peso.
* `CO1.PCCNTR.8367374` (`+$20.317,00` COP): ajuste menor en liquidación (`+0,09 %`).
* `CO1.PCCNTR.8311729` (`+$40.000,00` COP): ajuste menor en cesión (`+0,24 %`).

Por precisión analítica, la Página 3 utiliza **`Contratos Modificados`** / **`% Modificados`** basados en `estado_contrato = "Modificado"`.

### 3. Duraciones extremas y texto crudo en origen
* `CO1.PCCNTR.9525574` (`2026-10-19`): `10.813` días (~`29,6` años) por `$0,01` COP (`En ejecución`), típico registro anómalo en origen.
* `CO1.PCCNTR.8789653` (`2026-01-15`): `3.864` días (~`10,6` años) por `$35.700.000` (`En ejecución`).
* `CO1.PCCNTR.9283110` (`2026-01-30`): `3.712` días (~`10,2` años) por `$11.000.000` (`Modificado`).
* `CO1.PCCNTR.8721214` (`2025-12-24`, Consorcio Metro Estadio): `3.651` días (~`10` años) por `$279.346.013.479` (`Modificado`).
* El nombre `DEPARTAMENTO DEL ATLANTICO**` conserva asteriscos provenientes de la fuente oficial en `datos.gov.co`.

### 4. Alcance del corte de datos
La extracción tiene un techo de `50.000` registros crudos (`$limit=50000`). Los resultados reflejan estrictamente esa muestra y el bajo `% Ejecución Financiera` (`6,28 %`) responde en parte a la alta proporción de contratos aún `En ejecución` (`67,68 %`) sin registro de pago actualizado en SECOP II.

---

## Arquitectura del modelo y estructura del repositorio

Modelo en estrella con relaciones `1:*` (detección automática desactivada) y tabla dedicada `_Medidas` para los cálculos DAX:
* **Tabla de hechos:** `fact_contratos.csv` (`49.877` filas)
* **Dimensiones:** `dim_entidades.csv` (`84`), `dim_proveedores.csv` (`25.333`) y `dim_calendario` (generada en DAX)
* **Medidas principales (`_Medidas`):** `Monto Contratado`, `Monto Pagado`, `% Ejecución Financiera`, `Total Contratos`, `Duración Promedio`, `% Contratación Directa`, `Entidades Activas`, `Proveedores Únicos`, `Ticket Promedio`, `Contratos Sin Pago`, `% Sin Pago`, `Contratos Modificados` y `% Modificados`.

```text
secop-atlantico-bi/
├── data/
│   └── processed/
│       ├── audit_report.json
│       ├── dim_entidades.csv
│       ├── dim_proveedores.csv
│       ├── fact_contratos.csv
│       └── secop_atlantico.db
├── docs/
│   ├── dashboard_secop.pdf
│   ├── pagina_1_resumen_ejecutivo.png
│   ├── pagina_2_entidades_proveedores.png
│   └── pagina_3_explorador_auditoria.png
├── sql/
│   └── kpi_queries.sql
├── src/
│   └── etl_secop.py
├── .gitignore
├── README.md
├── requirements.txt
└── secop.pbix
```

*(La carpeta `data/raw/` se excluye del control de versiones mediante `.gitignore`).*

---

## Cómo reproducir el proyecto

1. Instalar dependencias y ejecutar el pipeline ETL desde la raíz del proyecto:
   ```powershell
   pip install -r requirements.txt
   python -u src/etl_secop.py
   ```
2. Verificar los archivos generados en `data/processed/` (CSVs, `secop_atlantico.db` y `audit_report.json`).
3. Abrir `secop.pbix` en Power BI Desktop, actualizar la ruta local de origen de los CSV si difiere y pulsar **Actualizar**.

---

## Autor

**Luis Mario Quintero** — Estudiante de Ingeniería de Sistemas, Universidad Libre (Barranquilla, Colombia).