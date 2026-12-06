# Security Policy

## Alcance

Este repositorio está diseñado para desarrollo, pruebas y demostraciones con datos sintéticos o autorizados. No está autorizado para acceder a sistemas privados, bases bancarias, tributarias o gubernamentales sin un marco legal y contractual documentado.

## Reporte responsable

No publiques vulnerabilidades, credenciales, dumps ni datos personales en issues o pull requests. Reporta de forma privada al propietario del repositorio con:

- versión o commit afectado;
- pasos mínimos de reproducción sin datos reales;
- impacto técnico;
- evidencia sanitizada;
- mitigación sugerida.

## Controles mínimos antes de despliegue

- revisión de threat model;
- SAST, dependency scan y secret scan en CI;
- rotación de credenciales;
- MFA y branch protection en el proveedor Git;
- backups cifrados y prueba de restauración;
- RLS y mínimo privilegio en PostgreSQL;
- logs centralizados e inmutables;
- pruebas de abuso y validación de exportaciones;
- revisión legal y de privacidad para cualquier dato real.

## Respuesta a incidentes

1. Revocar o rotar secretos comprometidos.
2. Preservar logs y `correlation_id`.
3. Contener el componente afectado.
4. Evaluar exposición y retención.
5. Corregir, probar y documentar.
6. Notificar a las partes correspondientes según el marco aplicable.
