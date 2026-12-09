
<div align="center">

# 🛡️ CFGI
### **Sistema Técnico de Análisis de Indicadores de Fraude y Auditoría**

*Detección explicable sobre datos autorizados • Trazabilidad inmutable • Privacidad por diseño*

<br>

![License](https://img.shields.io/github/license/bet8920000/CFGI)
![Pull Requests](https://img.shields.io/github/issues-pr/bet8920000/CFGI)
![Issues](https://img.shields.io/github/issues/bet8920000/CFGI)
![Stars](https://img.shields.io/github/stars/bet8920000/CFGI?style=social)
![Watchers](https://img.shields.io/github/watchers/bet8920000/CFGI?style=social)
![Forks](https://img.shields.io/github/forks/bet8920000/CFGI?style=social)

<br>

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Data Mode](https://img.shields.io/badge/DATA__MODE-SYNTHETIC-00C853?style=for-the-badge)
![Security](https://img.shields.io/badge/Audit-Immutable-1E293B?style=for-the-badge)

</div>

---

**CFGI** es un sistema técnico de análisis de indicadores de fraude sobre datos autorizados. Genera señales explicables y casos estructurados para revisión humana; **no determina culpabilidad** ni ejecuta bloqueos automáticos sin supervisión.

> [!IMPORTANT]
> **Gobernanza y Ética en Datos:** CFGI está diseñado bajo el principio de *Human-in-the-Loop* (supervisión humana obligatoria). Las señales emitidas son indicadores estadísticos y de reglas, nunca veredictos automatizados.

> [!CAUTION]
> **Restricción de Uso:** No ejecutar este repositorio con datos personales reales (PII) ni conectarlo a bases de datos productivas sin previa validación de cumplimiento normativo.

---

## 🔒 Principios de Seguridad y Gobernanza

* **`DATA_MODE=SYNTHETIC` por defecto:** Ejecución aislada sobre entornos controlados.
* **Sin integraciones en vivo:** Cero conexiones bancarias, tributarias o gubernamentales.
* **Cero exposición de secretos:** Sin credenciales, filtraciones, bypass de autenticación o reidentificación.
* **Control previo de ingesta:** Datasets clasificados y aprobados antes de ingresar al pipeline.
* **Entorno de pruebas seguro:** Demos y validaciones ejecutadas únicamente con registros `SIMULATED`.
* **Anonimización estricta:** Identificadores anónimos sintéticos; nunca nombres, cédulas, teléfonos, correos, cuentas o datos fiscales.
* **Trazabilidad:** Auditoría inmutable, control de acceso basado en roles y exportaciones restringidas.

---
```mermaid
flowchart TD
    A[Datasets Aprobados - DATA_MODE=SYNTHETIC] --> B{Validacion y Anonimizacion}
    B -->|No conforme| C[Descarte y Log de Rechazo]
    B -->|Valido| D[Motor de Indicadores - Python]
    D --> E[(PostgreSQL - Auditoria Inmutable)]
    D --> F[Generacion de Caso Explicable]
    F --> G[Revision Humana]
```

### Arquitectura visual

![Arquitectura visual de CFGI](docs/assets/cfgi-architecture.png)

### Controles PostgreSQL

![Controles PostgreSQL de CFGI](docs/assets/postgresql-controls.png)

### Trabajo empresarial: de cambio a operación

![Modelo operativo empresarial de CFGI](docs/assets/enterprise-operating-model.png)

El detalle de prácticas, estados y responsabilidades está en [`docs/ENTERPRISE_OPERATING_MODEL.md`](docs/ENTERPRISE_OPERATING_MODEL.md).

**CFGI** es un sistema técnico de análisis de indicadores de fraude sobre datos autorizados. Genera señales explicables y casos estructurados para revisión humana; **no determina culpabilidad** ni ejecuta bloqueos automáticos sin supervisión.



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

La guía [`docs/POSTGRESQL_PRACTICES.md`](docs/POSTGRESQL_PRACTICES.md) describe las migraciones `001`, `002` y `003`, sus verificadores y el rollback. Incluye diagramas de la arquitectura y de los controles RLS.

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

Para abrir el laboratorio empresarial interactivo de auditoría técnica:

```bash
PYTHONPATH=src python scripts/generate_audit_lab.py
streamlit run dashboard/audit_lab.py
```

El laboratorio cubre Identity & Access, Fraud Investigation, Network Security, Infrastructure & Systems, AI Governance, IT GRC, Third-Party Risk e Incident Investigation con datos sintéticos, evidencias, matrices de riesgo, KPI/KRI, terminal simulada, reportes e imágenes técnicas. La guía completa está en [`docs/AUDIT_LAB.md`](docs/AUDIT_LAB.md).

![Riesgo sintético por dominio](reports/audit_lab/assets/risk_by_domain.png)

![KPIs sintéticos del laboratorio](reports/audit_lab/assets/kpi_snapshot.png)

![Cronología sintética de incidentes](reports/audit_lab/assets/incident_timeline.png)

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
