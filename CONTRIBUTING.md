# Contributing

## Antes de abrir un PR

- No incluir secretos ni datos reales.
- Añadir tests positivos y negativos.
- Documentar migraciones y rollback.
- Versionar reglas, umbrales y evidencia.
- Ejecutar los checks locales.
- Actualizar documentación y threat model si cambia el flujo de datos.

## Criterios de aprobación

- CI verde.
- Revisión de seguridad para cambios de ingestión, SQL, autenticación o exportación.
- Sin acceso externo habilitado por defecto.
- Human review obligatorio para casos.
- No se presentan indicadores como hechos probados.
