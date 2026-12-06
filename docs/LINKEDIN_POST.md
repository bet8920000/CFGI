## Publicación para LinkedIn

Estoy desarrollando **CFGI**, una plataforma técnica para el análisis de indicadores de fraude con privacidad por diseño.

El objetivo no es crear una caja negra ni emitir acusaciones automáticas. CFGI trabaja con señales explicables, evidencia reproducible y revisión humana.

### Enfoque técnico

- Python 3 para APIs, procesamiento, validaciones y automatización.
- PostgreSQL para eventos, señales, casos y auditoría.
- Reglas SQL versionadas con umbrales y evidencia.
- Cálculo de Precision, Recall, FPR y FNR.
- Monitoreo de drift y cambios de tendencia.
- Pipeline de ingesta con clasificación y autorización obligatorias.
- Audit log inmutable y trazabilidad por `correlation_id`.
- Idempotencia para evitar reprocesamiento de eventos.
- RBAC, RLS, cifrado, minimización y exportaciones restringidas.
- CI con secret scanning, dependency review, CodeQL y validaciones SQL.
- Modo sintético por defecto; integraciones externas deshabilitadas.

### Principios

- No acceso no autorizado a bases privadas.
- No uso de credenciales filtradas.
- No reidentificación de personas.
- No decisiones irreversibles automatizadas.
- No datos personales, financieros o fiscales en el repositorio.

El proyecto se publica con licencia **Apache-2.0** y una política de uso responsable. Cualquier despliegue con datos reales requiere autorización documentada, evaluación de seguridad, revisión de privacidad y validación legal aplicable.

La meta es construir una base técnica verificable: menos promesas, más controles, evidencia, pruebas y trazabilidad.

#DataEngineering #SQL #PostgreSQL #FraudDetection #CyberSecurity #PrivacyByDesign #DataGovernance #OpenSource
