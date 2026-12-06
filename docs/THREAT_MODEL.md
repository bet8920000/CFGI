# Threat Model

## Activos

- datasets y metadatos de autorización;
- tokens pseudonimizados;
- reglas, umbrales y versiones;
- señales, casos y decisiones;
- audit log;
- credenciales de infraestructura.

## Amenazas y controles

| Amenaza | Control |
|---|---|
| Dataset no autorizado | ingestion gate + clasificación obligatoria |
| Exfiltración | RLS, mínimo privilegio, cifrado, export restrictions |
| Secreto en Git | gitleaks, `.gitignore`, secret manager |
| Manipulación de evidencia | audit log append-only, hash/checksum |
| Repetición de evento | idempotency key y unique constraint |
| Falso positivo masivo | métricas, drift monitoring y revisión humana |
| Abuso del score | lenguaje no concluyente, no acciones irreversibles |
| Dependencia comprometida | dependency review, lockfiles, SBOM |
| SQL inseguro | consultas parametrizadas, lint y deny-list CI |

## No objetivos

- investigar personas;
- acceder a fuentes restringidas;
- reemplazar a un investigador, abogado o autoridad;
- emitir una decisión automática irreversible.
