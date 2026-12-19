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
| `DEPARTAMENTO DEL ATLANTICO**` | 5.341 | $1.034.208.888.223,50 | 13,03 % | $92.822.471.824,04 | 8,98 % |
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
* **Participación de PyMEs (consulta SQL 3):** los proveedores marcados como `Si` adjudican `4.711` contratos por `$1.425,13 mil M` (`17,95 %` del monto) con una ejecución financiera de `8,78 %`, frente a `45.