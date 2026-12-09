# Prácticas PostgreSQL de CFGI

La capa PostgreSQL de CFGI separa el dataset de entrada, los eventos normalizados, las reglas versionadas, las señales, los casos, la evidencia y la auditoría. Las migraciones no convierten el prototipo en un servicio de producción; establecen controles verificables para una base de prueba o un despliegue revisado.

## Orden de aplicación

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/001_security_baseline.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/002_detection_schema.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/003_postgresql_hardening.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/verify_security_baseline.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/verify_postgresql_hardening.sql
```

La migración `003` no borra tablas ni datos. Refuerza permisos del esquema, habilita `FORCE ROW LEVEL SECURITY`, crea las políticas explícitas de lectura para `cfgi_auditor`, fija un `search_path` seguro para el trigger de auditoría y añade límites de integridad para importes, checksums y metadatos.

## Controles implementados

`cfgi_app` no puede crear objetos en `public`, ni actualizar o eliminar `audit_events`. La auditoría conserva el trigger append-only de `001_security_baseline.sql`. Las tablas principales quedan bajo `FORCE ROW LEVEL SECURITY`, por lo que el propietario de la tabla también pasa por RLS. Los superusuarios y administradores de infraestructura siguen siendo una frontera separada.

El rol `cfgi_auditor` recibe permisos de lectura y políticas `FOR SELECT` en todas las tablas analíticas. Esto evita confundir un `GRANT SELECT` con una autorización efectiva cuando RLS está activa.

La aplicación sigue usando `app.role` para distinguir `ingestion`, `analysis` y `service`. Ese contexto debe establecerse con `SET LOCAL` desde una capa de conexión confiable. La migración no presenta un GUC de sesión como aislamiento multi-tenant. Para tenants reales hace falta añadir `tenant_id`, claims de identidad y políticas por tenant en una migración posterior.

## Roles empresariales y RLS

La migración `003` crea roles de grupo `NOLOGIN`. Las cuentas humanas, de servicio o de CI se provisionan aparte y reciben solo el rol que necesitan.

| Rol | Permisos RLS principales |
|---|---|
| `cfgi_ingestion` | Inserta datasets en `PENDING_REVIEW` y eventos sintéticos. No modifica señales, casos ni auditoría. |
| `cfgi_analysis` | Lee datasets aprobados y eventos. Crea o actualiza señales, casos y evidencia con sus constraints. |
| `cfgi_reviewer` | Lee el expediente completo y solo actualiza estados de señales y casos dentro de las transiciones permitidas. |
| `cfgi_auditor` | Solo lectura explícita sobre datasets, eventos, reglas, señales, casos, evidencia y `audit_logs`. |
| `cfgi_migrator` | Rol operativo separado para migraciones aprobadas. Sus privilegios de tabla se usan fuera del runtime. |

El rol heredado `cfgi_app` se conserva para compatibilidad con el prototipo y sus políticas basadas en `app.role`. Los roles nuevos son el camino recomendado para una integración empresarial porque la autorización principal se expresa en el rol PostgreSQL y en la política RLS.

## Buenas prácticas operativas

- Aplicar las migraciones con un rol migrador separado del rol de runtime.
- Usar `-v ON_ERROR_STOP=1` y una base efímera para cada validación.
- No entregar credenciales en scripts ni conceder `CREATE` al rol de la aplicación.
- Mantener `audit_events` como historial de correcciones: una corrección se registra como un evento nuevo.
- Tratar `FORCE ROW LEVEL SECURITY` y el trigger append-only como controles de base de datos, no como sustitutos de la segregación de administradores, cifrado en tránsito, backups verificados y monitoreo.
- Ejecutar primero `sql/verify_security_baseline.sql` y después `sql/verify_postgresql_hardening.sql`.

## Rollback

`sql/rollback_003_postgresql_hardening.sql` retira las políticas nuevas, las constraints de `003`, el modo `FORCE` y el bloqueo de `CREATE` en `public`. No elimina datos ni revoca las políticas y permisos originales de `001` y `002`; restaurar exactamente un estado anterior requiere volver a aplicar un script de privilegios revisado.

## Diagramas

![Arquitectura de CFGI](assets/cfgi-architecture.png)

![Controles PostgreSQL de CFGI](assets/postgresql-controls.png)

Los diagramas se generan desde [`docs/assets/cfgi-architecture.mmd`](assets/cfgi-architecture.mmd) y [`docs/assets/postgresql-controls.mmd`](assets/postgresql-controls.mmd).

El modelo de trabajo empresarial está en [`docs/ENTERPRISE_OPERATING_MODEL.md`](ENTERPRISE_OPERATING_MODEL.md) y su diagrama fuente en [`docs/assets/enterprise-operating-model.mmd`](assets/enterprise-operating-model.mmd). Distingue controles implementados, controles preparados y capacidades que todavía requieren infraestructura u operación.
