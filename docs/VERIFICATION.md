# Verification Evidence

Estas comprobaciones convierten las garantías del proyecto en evidencia reproducible.

## 1. Motor de detección

El motor canónico está en `src/cfgi/detection.py` y lo utilizan tanto `scripts/run_demo.py` como `dashboard/app.py`. `src/cfgi_detection/rules.py` conserva la API tipada `Event`/`Signal` como fachada de compatibilidad y delega en el motor canónico; no contiene reglas independientes. Las reglas visibles son `VELOCITY_005`, `AMOUNT_SPIKE_001`, `REPEATED_003`, `DEVICE_CHANGE_002` y `BEHAVIOR_SHIFT_004`. Cada señal devuelve `rule_id`, `score` y evidencia estructurada. No devuelve una conclusión de culpabilidad.

Ejecutar:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test]'
pytest
```

`tests/test_detection.py` comprueba patrones positivos y negativos, límites de ventana, eventos rechazados y fixtures marcados como sintéticos.

## 2. Evidencia inmutable

`sql/001_security_baseline.sql` crea `audit_events`, un trigger `BEFORE UPDATE OR DELETE` y la función `prevent_audit_mutation()`. Una modificación o eliminación debe fallar con `audit_events is append-only`.

## 3. PostgreSQL real

Aplicar la migración en una base de prueba y ejecutar:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/001_security_baseline.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/002_detection_schema.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/003_postgresql_hardening.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/verify_security_baseline.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/verify_postgresql_hardening.sql
```

La verificación consulta `pg_constraint`, `pg_policies`, `pg_trigger`, `pg_tables`, `has_schema_privilege` y `has_table_privilege`. Por tanto, no depende solo de leer el archivo SQL: comprueba el catálogo real de PostgreSQL. La segunda migración añade `detection_rules`, `risk_signals`, `fraud_cases`, `evidence` y la vista compatible `audit_logs`. La tercera añade `FORCE ROW LEVEL SECURITY`, políticas explícitas de auditoría, límites de integridad y permisos de esquema.

## 4. Pruebas automatizadas

La suite contiene tests de detección positiva, tests de falso positivo esperado, tests de seguridad estructural y validación de configuración. Para una prueba PostgreSQL de integración, usar una base efímera de test y ejecutar las dos consultas anteriores con un usuario administrador de test.

No usar datos reales. Todos los fixtures del repositorio son sintéticos y tienen `is_simulated=true`.
