# CFGI — Repository Audit

Fecha: 2026-12-06

## Estado inicial

El repositorio ya contenía una base de seguridad pública: licencia Apache-2.0, `SECURITY.md`, threat model, política de uso responsable, migración PostgreSQL con RLS y auditoría append-only, reglas Python básicas y CI con pytest, CodeQL, Gitleaks, Dependency Review y validación SQL.

## Componentes existentes verificados

| Área | Estado inicial | Evidencia |
|---|---|---|
| Reglas explicables | Parcial | `src/cfgi_detection/rules.py` |
| Pruebas positivas/negativas | Parcial | `tests/test_detection.py` |
| Esquema PostgreSQL | Parcial | `sql/001_security_baseline.sql` |
| RLS y permisos | Definido; verificación de catálogo preparada | `sql/verify_security_baseline.sql` |
| Auditoría append-only | Implementada en migración | trigger `audit_events_append_only` |
| Dataset sintético 10.000+ | Faltante | Implementado en esta ampliación |
| Ingesta y validación CSV | Faltante | Implementado en esta ampliación |
| Métricas reproducibles | Faltante | Implementado en esta ampliación |
| Dashboard | Faltante | Implementado en esta ampliación |
| Integración PostgreSQL ejecutable | Parcial | SQL disponible; requiere instancia de test |

## Deuda y riesgos iniciales

1. Las reglas operaban sobre objetos Python pequeños y no sobre un pipeline de DataFrame reproducible.
2. No existía una fuente sintética grande para medir detección y calidad.
3. No había una salida machine-readable de métricas.
4. La suite no cubría todavía CSV, duplicados, nulos y timestamps.
5. La verificación PostgreSQL dependía de ejecutar `psql` en una base de prueba.
6. No había dashboard para inspeccionar resultados reales del pipeline.
7. El motor no debía confundirse con un clasificador de personas; esa limitación se conserva.

## Prioridades implementadas

- P0: datos sintéticos reproducibles y sin información real.
- P0: ingestión, validación, normalización y rechazo de entradas inválidas.
- P0: reglas determinísticas con evidencia y versión.
- P0: evaluación desde `risk_label` generado, sin resultados inventados.
- P1: dashboard Streamlit/Plotly.
- P1: CI ampliado con lint, Bandit y ejecución de demo/tests.
- P1: documentación de reproducción externa.

## Pendiente explícito

La ejecución contra PostgreSQL requiere una instancia efímera o de CI con PostgreSQL disponible. El repositorio incluye migración, rollback y verificador de catálogo; no se declara una prueba de integración PostgreSQL como pasada hasta ejecutarla en ese entorno.
