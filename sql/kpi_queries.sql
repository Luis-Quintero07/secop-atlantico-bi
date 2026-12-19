-- Consultas analíticas sobre data/processed/secop_atlantico.db (SQLite)
-- Corte extraído: 2026-12-13 | Muestra reciente: 49.877 contratos (2025-08-15 a 2026-12-03)

-- 1. Top 10 entidades del Atlántico por monto contratado, ejecución financiera y % modificados
SELECT
    e.nombre_entidad,
    COUNT(f.id_contrato) AS total_contratos,
    ROUND(SUM(f.valor_del_contrato) / 1000000000.0, 2) AS monto_contratado_mil_m,
    ROUND(SUM(f.valor_pagado) / 1000000000.0, 2) AS monto_pagado_mil_m,
    ROUND(SUM(f.valor_pagado) * 100.0 / NULLIF(SUM(f.valor_del_contrato), 0), 2) AS pct_ejecucion_financiera,
    ROUND(AVG(CASE WHEN f.estado_contrato = 'Modificado' THEN 1.0 ELSE 0.0 END) * 100, 2) AS pct_modificados
FROM fact_contratos f
JOIN dim_entidades e ON f.entidad_id = e.entidad_id
GROUP BY e.nombre_entidad
ORDER BY SUM(f.valor_del_contrato) DESC
LIMIT 10;

-- 2. Distribución por modalidad de contratación (monto, participación y ejecución)
WITH resumen_modalidad AS (
    SELECT
        modalidad_de_contratacion,
        COUNT(*) AS cantidad,
        SUM(valor_del_contrato) AS valor_total,
        SUM(valor_pagado) AS valor_pagado_total
    FROM fact_contratos
    GROUP BY modalidad_de_contratacion
)
SELECT
    modalidad_de_contratacion,
    cantidad,
    ROUND(valor_total / 1000000000.0, 2) AS valor_mil_m,
    ROUND(valor_total * 100.0 / NULLIF(SUM(valor_total) OVER (), 0), 2) AS participacion_pct,
    ROUND(valor_pagado_total * 100.0 / NULLIF(valor_total, 0), 2) AS pct_ejecucion
FROM resumen_modalidad
ORDER BY valor_total DESC;

-- 3. Participación de PyMEs en la contratación pública
WITH resumen_pyme AS (
    SELECT
        p.es_pyme,
        COUNT(f.id_contrato) AS contratos_adjudicados,
        SUM(f.valor_del_contrato) AS monto_contratado,
        SUM(f.valor_pagado) AS monto_pagado
    FROM fact_contratos f
    JOIN dim_proveedores p ON f.proveedor_id = p.proveedor_id
    GROUP BY p.es_pyme
)
SELECT
    es_pyme,
    contratos_adjudicados,
    ROUND(monto_contratado / 1000000000.0, 2) AS monto_mil_m,
    ROUND(monto_contratado * 100.0 / NULLIF(SUM(monto_contratado) OVER (), 0), 2) AS participacion_pct,
    ROUND(monto_pagado * 100.0 / NULLIF(monto_contratado, 0), 2) AS pct_ejecucion
FROM resumen_pyme
ORDER BY monto_contratado DESC;

-- 4. Indicadores globales de auditoría y calidad de datos
SELECT
    COUNT(*) AS total_contratos,
    SUM(CASE WHEN valor_pagado = 0 THEN 1 ELSE 0 END) AS contratos_sin_pago,
    ROUND(AVG(CASE WHEN valor_pagado = 0 THEN 1.0 ELSE 0.0 END) * 100, 2) AS pct_sin_pago,
    SUM(CASE WHEN estado_contrato = 'Modificado' THEN 1 ELSE 0 END) AS contratos_modificados,
    ROUND(AVG(CASE WHEN estado_contrato = 'Modificado' THEN 1.0 ELSE 0.0 END) * 100, 2) AS pct_modificados,
    SUM(supera_valor_inicial) AS pago_supera_contrato,
    ROUND(AVG(duracion_dias), 2) AS duracion_promedio_dias,
    MAX(duracion_dias) AS duracion_max_dias
FROM fact_contratos;
