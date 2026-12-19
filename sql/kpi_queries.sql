-- 1. Top 10 entidades del Atlántico por inversión total y tasa de adiciones (sobrecostos)
SELECT
    e.nombre_entidad,
    COUNT(f.id_contrato) AS total_contratos,
    ROUND(SUM(f.valor_del_contrato) / 1e9, 2) AS monto_inicial_mil_millones,
    ROUND(SUM(f.valor_total_de_adiciones) / 1e9, 2) AS adiciones_mil_millones,
    ROUND(AVG(f.tiene_adicion) * 100, 2) AS pct_contratos_con_adicion
FROM fact_contratos f
JOIN dim_entidades e ON f.entidad_id = e.entidad_id
GROUP BY e.nombre_entidad
ORDER BY monto_inicial_mil_millones DESC
LIMIT 10;

-- 2. Distribución por Modalidad de Contratación (Directa vs. Competitiva)
WITH resumen_modalidad AS (
    SELECT
        modalidad_de_contratacion,
        COUNT(*) AS cantidad,
        SUM(valor_contrato_con_adiciones) AS valor_total
    FROM fact_contratos
    GROUP BY modalidad_de_contratacion
)
SELECT
    modalidad_de_contratacion,
    cantidad,
    ROUND(valor_total / 1e9, 2) AS valor_mil_millones,
    ROUND(valor_total * 100.0 / SUM(valor_total) OVER (), 2) AS participacion_pct
FROM resumen_modalidad
ORDER BY valor_total DESC;

-- 3. Participación de PyMEs en la contratación pública
SELECT
    p.es_pyme,
    COUNT(f.id_contrato) AS contratos_adjudicados,
    ROUND(SUM(f.valor_contrato_con_adiciones) / 1e9, 2) AS monto_mil_millones
FROM fact_contratos f
JOIN dim_proveedores p ON f.proveedor_id = p.proveedor_id
GROUP BY p.es_pyme;