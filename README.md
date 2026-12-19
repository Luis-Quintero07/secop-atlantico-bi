# Contratación Pública SECOP II — Atlántico (2025–2026)

Pipeline ETL en **Python (`pandas`, `requests`, `sqlite3`)**, consultas analíticas **SQL** y tablero interactivo de 3 páginas en **Power BI** para analizar una muestra reciente de contratación pública en el departamento del Atlántico a partir de datos abiertos de **SECOP II (`datos.gov.co`)**.

El proyecto cubre extracción desde API REST, limpieza, persistencia en CSV y SQLite, modelado dimensional en estrella, medidas DAX, reconciliación numérica contra los datos procesados y auditoría de calidad de datos.

---

## Fuente y alcance de los datos

* **Fuente:** SECOP II — Contratos Electrónicos (*Colombia Compra Eficiente*, Datos Abiertos Colombia).
* **ID del dataset:** `jbjy-vk9h` | **Endpoint API:** `https://www.datos.gov.co/resource/jbjy-vk9h.json`
* **Filtro de extracción:** `departamento = 'Atlántico'` y año de `fecha_de_firma` en `(2025, 2026)`, ordenado por `fecha_de_firma DESC` con techo `$limit=50000` (sin paginación).
* **Fecha de extracción del corte:** `2026-12-13` (01:23, hora local Colombia).
* **Rango efectivo cubierto por la muestra:** `2025-08-15` a `2026-12-03` (`50.000` registros crudos → `49.877` contratos limpios; corresponde a la ventana más reciente devuelta por el límite de la consulta y no al universo histórico completo del departamento).
* **Reglas de limpieza aplicadas (`src/etl_secop.py`):** deduplicación por `id_contrato`; exclusión de estados `Borrador`, `Cancelado`, `Rechazado`, `En aprobación` y `enviado Proveedor`; filtro de montos `0 < valor_del_contrato < $2 bill.` (`2e12`); y eliminación de registros sin `fecha_de_firma`.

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

## Indicadores principales (corte auditado `2026-12-13`)

* **Registros crudos extraídos:** `50.000` | **Descartados:** `123` | **Contratos limpios:** `49.877` *(conteos verificados en `data/processed/audit_report.json`)*
* **Entidades activas:** `84` | **Proveedores únicos:** `25.333`
* **Monto total contratado:** `$7.937.650.185.666,24` COP (~`$7,94 bill.`)
* **Monto total pagado:** `$498.295.888.874,49` COP (~`$498,30 mil M`)
* **Ejecución financiera agregada:** `6,28 %`
* **Ticket promedio:** `$159.144.499,18` COP (~`$159,14 mill.`)
* **Duración contractual (`duracion_dias`):** media `138,11` días | mediana (`p50`) `121` | `p75` `180` | `p90` `295` | `p95` `334` | `p99` `425` | máximo `10.813` días
* **Contratos sin pago registrado (`valor_pagado = 0`):** `35.899` (`71,98 %`)
* **Contratos en estado `Modificado`:** `11.338` (`22,73 %`)

---

## Hallazgos clave de negocio

### 1. Concentración por entidad (el Top 5 reúne el 77,04 % del monto*)
| Entidad | Contratos | Monto contratado (COP) | % del total | Pagado (COP) | % ejecución |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `DISTRITO ESPECIAL INDUSTRIAL Y PORTUARIO DE BARRANQUILLA` | 17.545 | $3.821.239.824.773,21 | 48,14 % | $119.244.493.303,21 | 3,12 % |
| `DEPARTAMENTO DEL ATLANTICO` | 5.341 | $1.034.208.888.223,50 | 13,03 % | $92.822.471.824,04 | 8,98 % |
| `MUNICIPIO DE SOLEDAD` | 3.004 | $626.504.245.798,70 | 7,89 % | $1.162.848.235,00 | 0,19 % |
| `ICBF REGIONAL ATLANTICO` | 1.073 | $337.677.195.437,66 | 4,25 % | $3.962.773.386,40 | 1,17 % |
| `ALCALDIA DE SANTO TOMAS; ATLANTICO` | 506 | $295.623.735.644,20 | 3,72 % | $6.180.427.251,00 | 2,09 % |

*\*Calculado sobre valores sin redondear (`77,0411 %`); la suma de los porcentajes redondeados individuales es `77,03 %`.*

### 2. Predominio de contratación directa (Top 5 modalidades: 91,04 % del monto*)
| Modalidad | Contratos | Monto contratado (COP) | % del total | % ejecución |
| :--- | ---: | ---: | ---: | ---: |
| `CONTRATACIÓN DIRECTA` | 43.174 | $4.053.205.727.941,21 | 51,06 % | 8,44 % |
| `LICITACIÓN PÚBLICA OBRA PUBLICA` | 40 | $1.358.514.565.690,00 | 17,11 % | 0,44 % |
| `LICITACIÓN PÚBLICA` | 69 | $701.539.080.027,28 | 8,84 % | 3,47 % |
| `CONTRATACIÓN RÉGIMEN ESPECIAL (CON OFERTAS)` | 414 | $652.307.498.218,01 | 8,22 % | 8,19 % |
| `CONTRATACIÓN RÉGIMEN ESPECIAL` | 4.383 | $460.517.903.948,55 | 5,80 % | 6,62 % |

*\*Calculado sobre valores sin redondear (`91,0356 %`); la suma de los porcentajes redondeados individuales es `91,03 %`.*

### 3. Patrones destacados y lectura prudente
* **Estacionalidad de apertura:** enero de 2026 concentra el mayor pico de monto y volumen de contratación del periodo analizado.
* **Estado contractual:** `En ejecución` (`33.757` | `67,68 %`), `Modificado` (`11.338` | `22,73 %`), `Cerrado` (`2.474` | `4,96 %`), `Aprobado` (`1.363` | `2,73 %`), `Terminado` (`678` | `1,36 %`), `Cedido` (`234` | `0,47 %`) y `Suspendido` (`33` | `0,07 %`). Destaca `ICBF REGIONAL ATLANTICO` con `59,83 %` de sus contratos en estado `Modificado` (consulta SQL 1).
* **Origen de los recursos:** `DISTRIBUIDO` agrupa `42.563` contratos (`$7,35 bill.`, `92,55 %`) frente a `RECURSOS PROPIOS` con `7.314` contratos (`$0,59 bill.`, `7,45 %`).
* **Participación de PyMEs (consulta SQL 3):** los proveedores marcados como `Si` adjudican `4.711` contratos por `$1.425,13 mil M` (`17,95 %` del monto) con una ejecución financiera de `8,78 %`, frente a `45.166` contratos, `$6.512,52 mil M` (`82,05 %`) y `5,73 %` de ejecución en `No`.
* **Concentración y ejecución:** la concentración presupuestal en la capital y en las 5 entidades principales es descriptiva y no implica por sí sola irregularidad. De igual forma, el bajo `% Ejecución Financiera` (`6,28 %`) y el `71,98 %` sin pago registrado pueden reflejar contratos aún `En ejecución` (`67,68 %`), etapas previas al primer desembolso o rezagos de actualización en SECOP II.
* **Caso focal en Santo Tomás:** la `ALCALDIA DE SANTO TOMAS; ATLANTICO` concentra el `99,47 %` de su presupuesto en contratación directa, y la `ASOCIACION DE JUNTAS DE ACCION COMUNAL DEL MUNICIPIO DE SANTO TOMAS` figura en el Top 8 departamental de proveedores (`6` contratos por `$282.868.769.011`, `0,09 %` de ejecución pagada).
* **Entidades públicas como proveedores:** `DISTRITO ESPECIAL INDUSTRIAL Y PORTUARIO DE BARRANQUILLA` aparece también en el Top 8 de proveedores (`$0,11 bill.`), consistente con convenios interadministrativos.

---

## Auditoría técnica y calidad de datos

### 1. Bug de localización decimal en Power Query (`"es"` vs `"en-US"`)
Al importar `fact_contratos.csv` (punto decimal `.`) con configuración regional `"es"`, Power Query interpretaba los puntos como separadores de miles y multiplicaba los valores según la cantidad de decimales:
* `CO1.PCCNTR.9542672`: `97049306811.19` pasó a `9704930681119` (**×100**).
* `CO1.PCCNTR.10105723`: `379774826220.0` pasó a `3797748262200` (**×10**).
* `CO1.PCCNTR.9991604` (`pct_ejecucion_pago`): `0.0003` pasó a `3` (**×10.000**).

Esto infló `Monto Contratado` en **16,01×** (`$127,10 bill.` vs. `$7,94 bill.`), `Monto Pagado` en **21,62×** (`$10,77 bill.` vs. `$498,30 mil M`) y distorsionó los rankings y la participación de contratación directa (`35,65 %` vs. **`51,06 %`** real). Se corrigió en el código M de Power Query tipando explícitamente `valor_del_contrato`, `valor_pagado` y `pct_ejecucion_pago` como `type number` con cultura `"en-US"`.

### 2. Revisión de la bandera `supera_valor_inicial`
En `src/etl_secop.py` (línea 80), la columna evalúa `valor_pagado > valor_del_contrato` (sin tolerancia). Solo `3` de los `49.877` contratos del corte `2026-12-13` la activan:
* `CO1.PCCNTR.8347641` (`+$0,10` COP): diferencia de redondeo al peso.
* `CO1.PCCNTR.8367374` (`+$20.317,00` COP): ajuste menor en liquidación (`+0,09 %`).
* `CO1.PCCNTR.8311729` (`+$40.000,00` COP): ajuste menor en cesión (`+0,24 %`).

Por rigor analítico, la Página 3 reemplaza ese indicador por **`Contratos Modificados`** / **`% Modificados`** basados en `estado_contrato = "Modificado"`.

### 3. Duraciones extremas y texto crudo en origen (registros por validar)
La distribución de duración está sesgada por valores extremos (media `138,11` días vs. mediana `121` días; `p99 = 425` días):
* `CO1.PCCNTR.9525574` (`2026-10-19`): `10.813` días (~`29,6` años) por `$0,01` COP (`En ejecución`).
* `CO1.PCCNTR.8789653` (`2026-01-15`): `3.864` días (~`10,6` años) por `$35.700.000` (`En ejecución`).
* `CO1.PCCNTR.9283110` (`2026-01-30`): `3.712` días (~`10,2` años) por `$11.000.000` (`Modificado`).
* `CO1.PCCNTR.8721214` (`2025-12-24`, Consorcio Metro Estadio): `3.651` días (~`10` años) por `$279.346.013.479` (`Modificado`).
* En el origen (`datos.gov.co`, CSV y SQLite), `DEPARTAMENTO DEL ATLANTICO**` conserva asteriscos finales; se limpió en Power Query para la capa visual del tablero.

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

1. **Instalar dependencias y ejecutar el pipeline ETL:**
   ```powershell
   pip install -r requirements.txt
   python -u src/etl_secop.py
   ```
   *(Ten en cuenta que la API se actualiza diariamente; al re-ejecutar cambiarán la fecha de corte y los resultados frente al snapshot del `2026-12-13`).*
2. **Ejecutar las consultas SQL sobre la base SQLite (`data/processed/secop_atlantico.db`):**
   Abre `data/processed/secop_atlantico.db` en DB Browser for SQLite / DBeaver y ejecuta `sql/kpi_queries.sql`, o lánzalas con `sqlite3` desde Python.
3. **Abrir el tablero en Power BI Desktop:**
   Abre `secop.pbix`, actualiza la ruta local de origen de los CSV si difiere y pulsa **Actualizar**.

---

## Limitaciones y próximos pasos

* **Paginación en el ETL:** implementar extracción con `$offset` para superar el techo actual de `50.000` registros y cubrir el periodo completo 2025–2026.
* **Auditoría ampliada:** registrar en `audit_report.json` el desglose de descartes por regla de limpieza junto con los totales monetarios para reconciliación automática.
* **Regla de sobrepago y adiciones:** incorporar tolerancia de `$1` COP en `supera_valor_inicial` (filtrando el redondeo de `$0,10`) y evaluar campos oficiales de adiciones presupuestales si se habilitan en la API.
* **Versionado de dependencias:** fijar versiones exactas en `requirements.txt`.

---

## Autor

**Luis Mario Quintero** — Estudiante de Ingeniería de Sistemas, Universidad Libre (Barranquilla, Colombia).
