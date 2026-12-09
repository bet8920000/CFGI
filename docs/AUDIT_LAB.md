# CFGI Enterprise Audit Lab

CFGI incluye un laboratorio con datos sintéticos para practicar auditoría de ciberseguridad, fraude, IT Risk y GRC. La empresa y sus hallazgos pertenecen al ejercicio. La semilla `2027` permite repetir los resultados; no corresponde al año de medición ni a una predicción. Las fechas del escenario están fijadas en enero de 2027.

## Ejecutar el laboratorio

Generar datasets, evidencias, reportes e imágenes técnicas:

```bash
PYTHONPATH=src python scripts/generate_audit_lab.py
```

Abrir el dashboard corporativo:

```bash
streamlit run dashboard/audit_lab.py
```

Validar el laboratorio:

```bash
PYTHONPATH=src python -m pytest -W error
```

## Dominios auditados

El dashboard incluye Identity & Access, Fraud Investigation, Network Security, Infrastructure & Systems, AI Governance, IT GRC, Third-Party Risk e Incident Investigation.

Cada dominio tiene un dataset CSV, controles o reglas analíticas, hallazgos, riesgos, evidencias y una propuesta de remediación. Los resultados se escriben en `data/audit_lab/`, `reports/audit_lab_summary.json`, `reports/audit_lab_executive.md`, `reports/audit_lab_technical.md` y `reports/audit_lab/assets/`.

## Imágenes técnicas generadas

![Riesgo inherente por dominio](../reports/audit_lab/assets/risk_by_domain.png)

![Snapshot de KPI sintéticos](../reports/audit_lab/assets/kpi_snapshot.png)

![Línea temporal de incidentes correlacionados](../reports/audit_lab/assets/incident_timeline.png)

## Herramientas representadas

Python y SQL se ejecutan sobre los fixtures sintéticos. Microsoft Sentinel, Splunk, Wireshark, Nmap, Nessus, Power BI y ServiceNow GRC se representan mediante consultas, comandos, estados de evidencia o tickets sintéticos. El dashboard muestra `EXECUTED` o `SIMULATED` para separar una prueba reproducible de una integración que requeriría un entorno autorizado.

## Límites del ejercicio

El laboratorio no inicia conexiones a redes, Active Directory, VPN, ERP, SIEM, ServiceNow, Power BI ni bases de datos externas. No usa credenciales reales. Ningún hallazgo es una acusación ni una decisión automática. Los riesgos requieren revisión humana, validación de evidencia y autorización del propietario del sistema antes de una remediación.
