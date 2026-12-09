# Informe técnico — CFGI Enterprise Audit Lab

## Evidencia y ejecución

El escenario de prueba usa fechas de enero de 2027 y se reproduce con `seed=2027`. La semilla no indica el año de medición ni una predicción. Python generó los fixtures y calculó los indicadores. SQL representa los controles PostgreSQL del repositorio. Nmap, Nessus, Wireshark, Sentinel, Splunk, Power BI y ServiceNow GRC aparecen como integraciones simuladas y no como comandos ejecutados contra infraestructura real.

## Hallazgos por dominio

- **Identity & Access:** MFA disabled for active users (HIGH, score 20). Remediación: Enable MFA and block legacy authentication. Evidencia: SYNTHETIC_EVIDENCE.
- **Identity & Access:** Privileged access review overdue (HIGH, score 15). Remediación: Perform quarterly privileged access recertification. Evidencia: SYNTHETIC_EVIDENCE.
- **Fraud Investigation:** Duplicate invoice candidate (HIGH, score 15). Remediación: Place payment hold and perform 3-way match. Evidencia: SYNTHETIC_EVIDENCE.
- **Network Security:** Critical asset not segmented (CRITICAL, score 20). Remediación: Isolate production and restrict RDP. Evidencia: SYNTHETIC_EVIDENCE.
- **Infrastructure & Systems:** Restore evidence absent (HIGH, score 15). Remediación: Run encrypted backup restore test. Evidencia: SYNTHETIC_EVIDENCE.
- **AI Governance:** Shadow AI with restricted data (HIGH, score 16). Remediación: Register use case and enforce DLP. Evidencia: SYNTHETIC_EVIDENCE.
- **IT GRC:** Supplier control evidence missing (HIGH, score 12). Remediación: Obtain assurance report and remediation plan. Evidencia: SYNTHETIC_EVIDENCE.
- **Third-Party Risk:** External vendor access without MFA (CRITICAL, score 20). Remediación: Disable access until MFA is verified. Evidencia: SYNTHETIC_EVIDENCE.
- **Incident Investigation:** EDR telemetry gap during incident (MEDIUM, score 12). Remediación: Create monitoring alert and coverage SLO. Evidencia: SYNTHETIC_EVIDENCE.

## Reglas de evidencia

Cada artefacto se guarda con estado `EXECUTED` o `SIMULATED`. Ninguna fila se presenta como evidencia de una red, identidad, ERP, SIEM o base de datos reales.
