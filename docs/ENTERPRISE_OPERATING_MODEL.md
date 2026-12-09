# Modelo operativo empresarial de CFGI

Las empresas grandes no dependen de una sola regla o de una sola herramienta. Separan gobierno, desarrollo, seguridad, operación y recuperación. Este modelo muestra cómo encajan esas prácticas con los componentes que ya existen en CFGI.

![Modelo operativo empresarial de CFGI](assets/enterprise-operating-model.png)

## Cómo leer el diagrama

Verde significa implementado en el repositorio o en sus migraciones. Amarillo significa preparado en documentación o SQL, pero requiere una operación de despliegue. Rojo significa una capacidad que todavía debe construirse y probarse. Azul representa un componente del flujo actual.

## Prácticas que ya encajan con CFGI

El cambio debe pasar por un issue y una revisión de pull request. El workflow actual ejecuta pytest, Ruff, Bandit, CodeQL, Gitleaks y Dependency Review. Las migraciones SQL tienen scripts de aplicación, rollback y verificadores de catálogo. El motor produce señales explicables y mantiene la revisión humana.

La base de datos separa el rol de aplicación del auditor y del migrador. RLS, `FORCE ROW LEVEL SECURITY`, permisos mínimos y auditoría append-only están definidos en las migraciones. Los datasets tienen clasificación, propósito, autorización, retención, versión de esquema y checksum como parte del contrato de gobierno.

## Prácticas que una empresa debe operar además del código

Un equipo de plataforma debe ejecutar backups cifrados, verificar su integridad y practicar restores en una base aislada. Un equipo de seguridad debe revisar accesos periódicamente, rotar secretos y mantener runbooks de incidentes. Un equipo de operaciones debe definir métricas, alertas, SLOs y responsables de respuesta.

La revisión de tenants no se considera resuelta por `app.role`. CFGI aún necesita `tenant_id`, claims de identidad y políticas RLS por tenant antes de afirmar aislamiento multi-tenant. La promoción por ambientes, la observabilidad, los backups y la respuesta a incidentes también requieren integración de infraestructura.

## Flujo recomendado para un cambio

1. Registrar el cambio y su impacto en privacidad, reglas y SQL.
2. Abrir pull request con fixtures positivos y negativos.
3. Ejecutar CI y revisar resultados de seguridad y dependencias.
4. Aplicar migraciones en una base efímera y ejecutar ambos verificadores.
5. Promover a un ambiente de prueba con datos sintéticos.
6. Validar métricas, permisos RLS, auditoría y rollback.
7. Obtener aprobación humana antes de cualquier acción operacional.
8. Registrar la versión desplegada y mantener un plan de reversión.

Este flujo amplía la arquitectura existente sin inventar integraciones bancarias, datos personales reales ni decisiones automáticas de culpabilidad.
