# CFGI

CFGI es un sistema técnico de análisis de indicadores de fraude sobre datos autorizados. Genera señales explicables y casos para revisión humana; no determina culpabilidad.

## Principios de seguridad

- `DATA_MODE=SYNTHETIC` por defecto.
- Sin integraciones bancarias, tributarias o gubernamentales en vivo.
- Sin credenciales, filtraciones, bypass de autenticación o reidentificación.
- Datasets clasificados y aprobados antes de ingresar al pipeline.
- Demos y pruebas con registros `SIMULATED`.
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
