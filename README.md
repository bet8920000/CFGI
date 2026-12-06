# CFGI

CFGI es un sistema técnico de análisis de indicadores de fraude sobre datos autorizados. Genera señales explicables y casos para revisión humana; no determina culpabilidad.

## Principios de seguridad

- `DATA_MODE=SYNTHETIC` por defecto.
- Sin integraciones bancarias, tributarias o gubernamentales en vivo.
- Sin credenciales, filtraciones, bypass de autenticación o reidentificación.
- Datasets clasificados y aprobados antes de ingresar al pipeline.
- Demos y pruebas con registros `SIMULATED`.
- Identificadores anónimos sintéticos; nunca nombres, cédulas, teléfonos, correos, cuentas o datos fiscales.
- Auditoría inmutable, control de acceso y exportaciones restringidas.

## Arquitectura

```text
Ingestion API -> Validation Gate -> PostgreSQL
                              -> Feature/Rule Engine
                              -> Evidence Store -> Case Review
                              -> Audit Log -> Controlled Automation
```

## Stack técnico

- Python 3 para APIs, procesamiento, validaciones y automatización.
- PostgreSQL para persistencia, reglas SQL y auditoría.
- SQL versionado para features y detección explicable.
- GitHub Actions para seguridad y CI.

## Componentes

- `sql/`: esquema, constraints, RLS, funciones y reglas.
- `docs/`: threat model, controles y guía operativa.
- `.github/workflows/`: CI con lint, secretos y dependencias.

## Configuración segura

Copiar `.env.example` a `.env` y cambiar valores en un gestor de secretos. Nunca subir `.env`.

```bash
cp .env.example .env
```

## Ejecución reproducible

Instalar el stack de demostración:

```bash
python3 -m pip install -e '.[runtime,test]'
```

Generar 10.000 eventos ficticios, validar, detectar y producir métricas JSON:

```bash
PYTHONPATH=src python3 scripts/run_demo.py
```

El pipeline escribe `data/synthetic/cfgi_events.csv` y `reports/metrics.json`. Los registros incluyen escenarios `VELOCITY`, `AMOUNT_SPIKE`, `REPEATED`, `DEVICE_CHANGE`, `BEHAVIOR_SHIFT` y `LEGITIMATE_NORMAL`; todos son simulados.

Para abrir el dashboard:

```bash
streamlit run dashboard/app.py
```

Para ejecutar pruebas:

```bash
PYTHONPATH=src pytest -W error
```

## Estado de implementación

Implementado: generación reproducible de 10.000 eventos, ingesta CSV, validación de columnas/tipos/nulos/duplicados, normalización de timestamps, reglas determinísticas con evidencia, evaluación por regla y motor completo, salida JSON, dashboard Streamlit/Plotly, pruebas unitarias y validación estructural SQL.

Requiere entorno externo de prueba: verificación de catálogo PostgreSQL real mediante `psql` y una base efímera. El repositorio incluye migración, rollback y `sql/verify_security_baseline.sql`, pero no declara esa integración como pasada cuando no existe un servidor PostgreSQL disponible.

## Reglas de desarrollo

1. Cada cambio debe incluir tests, migración reversible y explicación de impacto.
2. No usar datos reales en fixtures, capturas o notebooks.
3. Toda regla debe tener `rule_id`, versión, evidencia, umbral y casos negativos.
4. Toda automatización debe ser reversible y mantener `human_review_required=true`.
5. Revisar `SECURITY.md` antes de reportar o corregir vulnerabilidades.

## Verificación reproducible

```bash
python3 -m pip install -e '.[test]'
pytest
```

La guía [`docs/VERIFICATION.md`](docs/VERIFICATION.md) incluye las pruebas del motor, la validación de falsos positivos y las consultas que verifican en el catálogo real de PostgreSQL las restricciones, RLS, triggers, funciones y permisos.

## Licencia y uso

Apache-2.0. La licencia no sustituye una evaluación legal, de seguridad o de privacidad. Ver `docs/RESPONSIBLE_USE.md`.

## Documentación profesional

- [Arquitectura y modelo ER](docs/ARCHITECTURE.md)
- [Diccionario de datos](docs/DATA_DICTIONARY.md)
- [Laboratorio de escenarios sintéticos](docs/SCENARIOS.md)
- [Estrategia de pruebas](docs/TESTING.md)
- [Matriz de privacidad y GRC](docs/PRIVACY.md)
- [Auditoría inicial](docs/REPOSITORY_AUDIT.md)
- [Evaluación de portafolio](docs/PORTFOLIO_EVALUATION.md)
- [Historial de cambios](CHANGELOG.md)
