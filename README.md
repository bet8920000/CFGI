<div align="center">

# CFGI
### Análisis explicable de indicadores de fraude y auditoría

Señales basadas en datos autorizados, con trazabilidad y revisión humana.

![License](https://img.shields.io/github/license/bet8920000/CFGI)
![Pull Requests](https://img.shields.io/github/issues-pr/bet8920000/CFGI)
![Issues](https://img.shields.io/github/issues/bet8920000/CFGI)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Data mode](https://img.shields.io/badge/Data%20mode-synthetic-00C853?style=for-the-badge)

</div>

---

CFGI es un proyecto experimental para detectar patrones que merecen revisión en datos autorizados. Produce señales explicables y casos con evidencia para que una persona los evalúe. No determina culpabilidad ni bloquea operaciones por sí solo.

Los ejemplos y resultados se generan con datos sintéticos. No conectan con bancos, organismos públicos ni sistemas productivos. Antes de usar datos reales o integrar CFGI en una operación, hacen falta las revisiones de privacidad, seguridad y cumplimiento correspondientes.

## Cómo funciona

```mermaid
flowchart TD
    A[Datos autorizados] --> B{Validación y clasificación}
    B -->|No cumple| C[Rechazo registrado]
    B -->|Cumple| D[Reglas e indicadores]
    D --> E[(PostgreSQL y registro de auditoría)]
    D --> F[Caso con evidencia]
    F --> G[Revisión humana]
```

![Arquitectura de CFGI](docs/assets/cfgi-architecture.png)

El diseño y los controles de PostgreSQL están explicados en [Arquitectura](docs/ARCHITECTURE.md) y [Prácticas de PostgreSQL](docs/POSTGRESQL_PRACTICES.md). El [modelo operativo](docs/ENTERPRISE_OPERATING_MODEL.md) separa lo que ya implementa el repositorio de lo que requiere infraestructura u operación externa.

## Qué incluye

- Un pipeline reproducible con 10.000 eventos sintéticos y reglas determinísticas.
- Evidencia asociada a cada señal y resultados etiquetados como sintéticos.
- Un dashboard de análisis y un laboratorio educativo de auditoría.
- Esquemas SQL, controles de acceso por rol y pruebas automatizadas.

El laboratorio usa una empresa y resultados generados para el ejercicio; no describe incidentes de una compañía real. La semilla `2027` permite repetir los mismos resultados. No indica el año de medición ni una predicción. Consulta la [guía del laboratorio](docs/AUDIT_LAB.md).

## Fraude y riesgo empresarial hacia 2027

Las fuentes siguientes describen tendencias y encuestas publicadas para 2027. No son resultados de CFGI. PwC informa que su encuesta global de 2027 recogió respuestas de 3.934 líderes entre mayo y julio de 2026; en servicios financieros, los encuestados priorizan la detección de amenazas y el fraude con apoyo de IA, y también señalan carencias para defender sistemas de IA. [PwC: perspectivas de ciberseguridad 2027 para servicios financieros](https://www.pwc.com/us/en/services/consulting/cybersecurity-data-tech-risk/library/global-digital-trust-insights-financial-services.html)

El informe 2027 de Entrust analiza datos de verificación de identidad recopilados entre septiembre de 2025 y septiembre de 2026. La empresa reporta aumentos en deepfakes, ataques de inyección y técnicas de ingeniería social dentro de los servicios cubiertos por su producto. [Entrust: informe de fraude de identidad 2027](https://www.entrust.com/company/newsroom/2027-identity-fraud-report)

Para comparar las señales sintéticas con hechos documentados, consulta los [casos de aplicación de datos FinCEN](https://www.fincen.gov/case-examples) y los [estudios de caso de ACFE](https://www.acfe.com/fraud-resources/case-studies). Son referencias para aprender sobre esquemas y controles; no son casos detectados por CFGI.

## Probarlo

Instala las dependencias de desarrollo y prueba:

```bash
python3 -m pip install -e '.[runtime,test]'
```

Genera el conjunto sintético y ejecuta el pipeline:

```bash
PYTHONPATH=src python3 scripts/run_demo.py
```

Los resultados se guardan en `data/synthetic/cfgi_events.csv` y `reports/metrics.json`. Para abrir el dashboard:

```bash
streamlit run dashboard/app.py
```

Para ejecutar el laboratorio:

```bash
PYTHONPATH=src python scripts/generate_audit_lab.py
streamlit run dashboard/audit_lab.py
```

Ejecuta las pruebas con:

```bash
PYTHONPATH=src pytest -W error
```

La guía de [verificación](docs/VERIFICATION.md) explica qué pruebas se ejecutan localmente y cuáles requieren una instancia autorizada de PostgreSQL.

## Estructura

- `src/`: procesamiento, validación y reglas de análisis.
- `sql/`: esquema, políticas, funciones y verificadores.
- `dashboard/`: interfaces Streamlit.
- `data/`: datos sintéticos.
- `docs/`: arquitectura, privacidad, seguridad y operación.
- `reports/`: métricas y resultados de laboratorio.

## Seguridad y uso responsable

No subas secretos ni datos personales. No conectes el proyecto a sistemas reales sin autorización y revisión independiente. Las señales requieren validación humana y evidencia suficiente antes de cualquier decisión. Consulta [uso responsable](docs/RESPONSIBLE_USE.md) y [seguridad](SECURITY.md) antes de colaborar o desplegar.

## Documentación

- [Arquitectura y modelo de datos](docs/ARCHITECTURE.md)
- [Diccionario de datos](docs/DATA_DICTIONARY.md)
- [Escenarios sintéticos](docs/SCENARIOS.md)
- [Pruebas](docs/TESTING.md)
- [Privacidad](docs/PRIVACY.md)
- [Amenazas y mitigaciones](docs/THREAT_MODEL.md)
- [Informe de auditoría del repositorio](docs/CFGI_AUDIT_REPORT.md)
- [Evaluación técnica del portafolio](docs/PORTFOLIO_EVALUATION.md)
- [Historial de cambios](CHANGELOG.md)

## Licencia

CFGI se distribuye bajo Apache-2.0. La licencia no sustituye una evaluación legal, de seguridad o privacidad. Consulta [LICENSE](LICENSE).
