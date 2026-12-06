# Auditoría técnica completa de CFGI

**Repositorio auditado:** `https://github.com/bet8920000/CFGI`  
**Commit auditado:** `54451c2a430a4cc46f6570ba1c4184f4fdeb6b6d` (`security: enforce anonymous synthetic identifiers`)  
**Fecha de revisión:** 2026-12-06  
**Alcance:** inspección del árbol completo versionado, lectura de código y documentación, revisión estática de SQL y GitHub Actions, comprobación de dependencias, ejecución de pruebas Python y sondas focalizadas. No se modificó intencionalmente ningún archivo versionado del repositorio.

## Conclusión técnica

CFGI es un prototipo/portfolio útil y legible, con datos sintéticos reproducibles, una suite Python pequeña que pasa sus pruebas, controles SQL declarativos y documentación de uso responsable. No es todavía una implementación coherente de extremo a extremo: existen dos motores de reglas divergentes, el validador no impone el modo sintético ni los metadatos de gobierno que la documentación declara obligatorios, varias reglas del pipeline no respetan sus ventanas temporales, y no existe verificación PostgreSQL ejecutada en CI.

La calificación de esta auditoría es **58/100**. La cifra refleja que la base está bien encaminada para alcanzar 80, pero no que sea apta para datos reales o producción. El principal riesgo no es una vulnerabilidad de ejecución remota observada, sino la combinación de controles de privacidad declarados pero no aplicados, decisiones analíticas potencialmente incorrectas y una capa SQL/RLS no integrada ni validada en una instancia real.

## Alcance y evidencia de ejecución

Se inspeccionaron **40 archivos versionados** en `main`, incluyendo aproximadamente 11.827 líneas añadidas en el commit auditado; el CSV sintético contiene 10.000 registros y 11 columnas.

Comprobaciones ejecutadas en un entorno virtual temporal fuera del repositorio:

- `python -m pytest -W error`: **18 passed**.
- `ruff check src tests scripts dashboard`: **All checks passed**.
- `bandit -r src scripts dashboard -q`: sin hallazgos reportados.
- `python -m compileall`: correcto.
- Sondas focalizadas sobre ingesta y reglas: confirmaron los defectos descritos abajo.
- `psql`: no disponible; no se ejecutó PostgreSQL real, migración ni `sql/verify_security_baseline.sql`.

Por tanto, las pruebas Python y los análisis estáticos sí fueron ejecutados en esta auditoría. No se afirma que PostgreSQL, el dashboard en navegador ni GitHub Actions hayan sido ejecutados.

# A. Inventario del repositorio

## Estructura

- `.github/workflows/security.yml`: workflow único de CI, seguridad, CodeQL, secret scan y comprobación textual de SQL.
- `src/cfgi/`: pipeline principal basado en pandas: generación/ingesta, detección y evaluación.
- `src/cfgi_detection/`: segundo motor basado en objetos `Event`, con tres reglas.
- `tests/`: 18 tests repartidos entre motor legado, pipeline y comprobaciones estructurales de SQL.
- `sql/`: dos migraciones, dos rollbacks y un verificador de catálogo.
- `dashboard/app.py`: dashboard Streamlit/Plotly.
- `data/synthetic/cfgi_events.csv`: fixture público sintético de 10.000 registros.
- `reports/metrics.json`: métricas registradas del pipeline.
- `docs/`: arquitectura, diccionario, escenarios, testing, privacidad, threat model, verificación y auditoría previa.
- `README.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `.env.example`, `.gitignore`, `LICENSE`, `requirements.txt`, `pyproject.toml`.

## Componentes y clasificación

| Componente | Clasificación | Evidencia y observación |
|---|---|---|
| Generador sintético | **Funcional y probado** | `src/cfgi/synthetic.py`, `tests/test_pipeline.py`; reproducibilidad y 10.000 registros comprobados. No garantiza por sí solo que entradas externas sean sintéticas. |
| Ingesta/normalización CSV | **Parcial** | `src/cfgi/ingestion.py`; valida columnas/tipos/nulos/duplicados básicos, pero no exige `merchant_id`, `scenario`, `is_simulated`, autorización, clasificación ni formato de token. |
| Motor pandas principal | **Defectuoso** | `src/cfgi/detection.py`; genera señales, pero reglas de repetición y dispositivos ignoran ventanas y no filtra estados rechazados. |
| Motor `cfgi_detection` | **Funcional y probado** como unidad aislada | `src/cfgi_detection/rules.py`, `tests/test_detection.py`; solo tiene velocidad, importe y multi-dispositivo y no es el motor usado por `scripts/run_demo.py`. |
| Evaluación y métricas | **Funcional y probado** para el fixture | `src/cfgi/evaluation.py`, `reports/metrics.json`; mide sobre etiquetas sintéticas, no rendimiento de producción ni calibración. |
| Dashboard | **Parcial** | `dashboard/app.py`; visualiza el CSV feliz, pero no aborta si la validación es inválida y depende del pipeline pandas defectuoso. |
| Esquema PostgreSQL | **Parcial** | `sql/001_security_baseline.sql`, `sql/002_detection_schema.sql`; define entidades, RLS y trigger, pero no tiene integración ejecutable ni políticas auditoras completas. |
| Rollbacks | **Parcial** | `sql/rollback_*.sql`; son conservadores, pero el rollback 001 no restaura RLS/permisos y el 002 elimina tablas con dependencias potenciales. |
| CI/CD | **Funcional sin pruebas de PostgreSQL** | `.github/workflows/security.yml`; ejecuta controles Python y escaneos, pero no levanta PostgreSQL, no fija acciones por SHA y no genera SBOM/auditoría de dependencias completa. |
| Tests | **Funcional y probado**, con cobertura insuficiente | 18 tests pasan, pero gran parte de la seguridad SQL es búsqueda textual y faltan pruebas de integración, autorización, privacidad completa y regresión temporal. |
| Documentación | **Parcial** | Hay cobertura amplia, pero `docs/TESTING.md` afirma 17 tests, mientras la suite contiene 18; `docs/VERIFICATION.md` describe el motor legado de tres reglas, no el pipeline de cinco. |

# B. Auditoría de código Python

## Hallazgos positivos

`src/cfgi/synthetic.py` fija semilla, marca `is_simulated=True`, usa identificadores sintéticos y crea escenarios reproducibles. `src/cfgi/evaluation.py` calcula precision, recall, FPR, FNR y F1 sin presentar el score como probabilidad. `tests/test_detection.py` cubre positivos, actividad normal, límites de ventana y eventos rechazados para el motor legado.

La ejecución realizada produjo 18 tests pasados, Ruff limpio y Bandit sin hallazgos. Esto valida la consistencia del happy path cubierto, no las garantías de privacidad o de PostgreSQL que no están representadas en esos tests.

## Defectos de ingesta y validación

1. `src/cfgi/synthetic.py:8-11` define `REQUIRED_COLUMNS` solo con ocho columnas. El dataset generado incluye también `merchant_id`, `scenario` e `is_simulated`, pero `src/cfgi/ingestion.py:26-43` no las exige ni las valida.
2. `src/cfgi/ingestion.py:37-42` permite una fila con `user_id="Real Name"`, `device_id="real-device"` y sin `is_simulated`, siempre que las ocho columnas básicas existan. La sonda ejecutada devolvió `accepted=1`, `valid=True`.
3. La prueba anti-PII en `tests/test_pipeline.py:37-48` solo inspecciona `user_id` y `device_id`; no inspecciona todos los valores del CSV, incluido `merchant_id`, ni exige formato sintético a todas las entidades.
4. No hay validación de `transaction_status` contra una lista permitida, ni de `is_simulated == True`, ni de `scenario` permitido, ni de identificadores vacíos/blancos, ni de consistencia entre `risk_label` y escenario.
5. La documentación declara metadatos de gobierno obligatorios (`docs/DATA_DICTIONARY.md:27`), pero no existe una capa Python que reciba o compruebe `classification`, `authorization_ref`, `purpose`, `legal_basis_review_ref`, `retention_until`, `schema_version` y `checksum`.

## Defectos del motor pandas

1. `src/cfgi/detection.py:46-48` cuenta repeticiones por clave sobre todo el DataFrame. La definición declara una ventana de `10m`, pero dos eventos separados por un día producen `REPEATED_003`; la sonda ejecutada lo confirmó.
2. `src/cfgi/detection.py:50-52` cuenta dispositivos distintos de un usuario sobre todo el dataset. La definición declara `24h`, pero cuatro eventos separados por varios días producen `DEVICE_CHANGE_002`; la sonda lo confirmó.
3. `src/cfgi/detection.py:36-40` no filtra `transaction_status == "APPROVED"`. Un evento `DECLINED` de importe 20.000 produjo una señal en la sonda ejecutada.
4. La regla `BEHAVIOR_SHIFT_004` calcula la mediana con todo el conjunto, incluyendo potencialmente el propio evento y datos posteriores (`src/cfgi/detection.py:55-57`). Eso introduce fuga temporal y hace que el resultado no represente un baseline histórico disponible en el momento de la decisión.
5. La evidencia de `REPEATED_003` y `DEVICE_CHANGE_002` declara una ventana que el cálculo no aplicó. Esto reduce la reproducibilidad semántica: el JSON explica una condición diferente de la que realmente se evaluó.
6. `src/cfgi/detection.py:62-64` marca `human_review_required` según la existencia de señales, pero no impone `is_simulated`, autorización o revisión de dataset antes de procesar.

## Duplicación arquitectónica

Hay dos implementaciones incompatibles:

- `src/cfgi/detection.py`: cinco reglas, pandas, IDs `DEVICE_CHANGE_002`, `REPEATED_003` y `BEHAVIOR_SHIFT_004`.
- `src/cfgi_detection/rules.py`: tres reglas, objetos `Event`, ID `NEW_DEVICE_002`, sin repetición ni desviación conductual.

`src/cfgi_detection/rules.py` no es llamado por `scripts/run_demo.py` ni por `dashboard/app.py`. `docs/VERIFICATION.md:7` lo presenta como el motor principal, mientras `README.md:75` y `docs/SCENARIOS.md` describen el motor pandas de cinco reglas. La sonda mostró que el motor legado devuelve `NEW_DEVICE_002`, distinto de `DEVICE_CHANGE_002`.

También existe una inconsistencia de versión: `pyproject.toml:7` declara `0.1.0`, `src/cfgi/__init__.py:1` declara `0.2.0` y `CHANGELOG.md` contiene ambas versiones. Esto puede producir releases y trazabilidad de reglas ambiguas.

# C. Auditoría SQL/PostgreSQL

## Diseño positivo

`sql/001_security_baseline.sql` contiene claves, FK, checks de clasificación/estado, RLS y un trigger append-only para `audit_events`. `sql/002_detection_schema.sql` define reglas, señales, casos, evidencia e índices. Los nombres de regla y versión están presentes en el diseño lógico y existe `sql/verify_security_baseline.sql` para consultar el catálogo.

## Riesgos y defectos

1. **RLS del auditor incompleta.** `sql/001_security_baseline.sql` habilita RLS en `datasets`, `fraud_events` y `audit_events`, pero solo crea una política de lectura para `audit_events` destinada a `cfgi_auditor`? No: la política existente `audit_events_auditor_policy` sí está definida en 001 solo como `FOR SELECT TO cfgi_auditor USING (true)`; en cambio, en `sql/002_detection_schema.sql`, `detection_rules`, `risk_signals`, `fraud_cases` y `evidence` tienen RLS habilitada pero no tienen políticas `FOR SELECT TO cfgi_auditor`. El grant SQL no sustituye a una política RLS. El acceso auditor a esas tablas puede devolver cero filas.
2. `sql/002_detection_schema.sql:67-78` permite al rol de aplicación leer/escribir según `current_setting('app.role')`, pero no hay aislamiento por tenant. El modelo de autorización es un GUC global de sesión, no una política basada en `tenant_id` o equivalente.
3. La arquitectura reconoce que se requiere tenant isolation en `docs/ARCHITECTURE.md:80-85`, pero el esquema no contiene `tenant_id` en las entidades analíticas principales.
4. No se usa `FORCE ROW LEVEL SECURITY`. El propietario de la tabla o un rol con privilegios elevados puede eludir RLS, algo que se menciona como riesgo residual pero no se compensa con una configuración de despliegue.
5. El esquema permite `is_simulated=false` en `fraud_events` y no impone que los datasets públicos/sintéticos solo contengan datos sintéticos. El valor por defecto no es una restricción.
6. `datasets.authorization_ref`, `legal_basis_review_ref` y `retention_until` son opcionales, a pesar de que `docs/DATA_DICTIONARY.md:27` los declara obligatorios. `owner_name` es obligatorio pero no hay control que evite que contenga datos personales.
7. `sql/001_security_baseline.sql` otorga `INSERT` a `cfgi_app` en `datasets` sin una política de transición que limite quién puede pasar un dataset a `APPROVED` o `INGESTED`.
8. `audit_events` es append-only frente a UPDATE/DELETE, pero no hay trigger que garantice la identidad real del actor, un checksum del evento o que el `metadata` sea minimizado. Un rol de aplicación autorizado para insertar puede escribir valores arbitrarios.
9. `sql/rollback_001_security_baseline.sql` elimina políticas y trigger, pero no revoca los grants ni deshabilita RLS. No es un rollback simétrico del estado creado.
10. `sql/rollback_002_detection_schema.sql` elimina tablas en orden razonable para algunas FK, pero no está protegido por un modo de test ni verifica dependencias externas antes de borrar estructuras.
11. `CREATE TABLE IF NOT EXISTS` evita fallar ante una tabla preexistente, pero tampoco detecta drift de columnas, tipos, constraints o políticas. No existe herramienta de migración/versionado de esquema más allá de scripts manuales.

No se ejecutó PostgreSQL real porque `psql` no estaba instalado. Por ello, los efectos exactos de permisos, RLS y vista `audit_logs` deben confirmarse en una instancia efímera antes de considerarlos verificados.

# D. Auditoría de seguridad

## Controles presentes

`SECURITY.md` contiene reporte responsable, MFA/branch protection, rotación, mínimo privilegio y respuesta a incidentes. `.github/workflows/security.yml` ejecuta pytest, Ruff, Bandit, Gitleaks, Dependency Review, CodeQL y un deny-list de SQL. `.gitignore` y `.env.example` reflejan una intención correcta de no versionar secretos.

## Riesgos

1. **Acciones de GitHub no fijadas por commit SHA.** `.github/workflows/security.yml:15,20,40,46,49,54` usa tags mayores (`@v4`, `@v5`, `@v2`, `@v3`). Esto deja una superficie de supply-chain superior a la recomendada para un repositorio que se presenta como security-focused.
2. **Dependencias sin lockfile ni hashes.** `pyproject.toml` y `requirements.txt` usan rangos amplios. No hay `poetry.lock`, `uv.lock`, `requirements.txt` con hashes, SBOM ni `pip-audit`/equivalente en CI.
3. **Secret scan parcial como garantía de privacidad.** Gitleaks detecta secretos conocidos, pero no demuestra ausencia de PII. La prueba anti-PII es incompleta y no se ejecuta sobre todos los campos del fixture.
4. **El workflow no ejecuta PostgreSQL.** El paso de “SQL policy check” solo hace grep (`.github/workflows/security.yml:56-59`); no aplica migraciones, prueba privilegios, RLS, trigger ni rollback.
5. **No hay branch protection, firma de commits o revisión obligatoria declarada en el repositorio.** `SECURITY.md` lo recomienda, pero no es evidencia de que esté configurado en GitHub.
6. **El workflow ejecuta `scripts/run_demo.py`, que escribe el CSV y `reports/metrics.json`.** No hay paso que falle si esos archivos versionados cambian después de la ejecución. Por tanto, un reporte preexistente podría quedar desincronizado sin que CI lo detecte.

Bandit no encontró hallazgos en el código analizado, pero ese resultado no cubre la configuración SQL, permisos PostgreSQL, dependencia de terceros ni lógica de fraude.

# E. Auditoría de privacidad

## Aspectos correctos

El CSV inspeccionado contiene 10.000 filas, `is_simulated=True` en todas, y los identificadores visibles usan prefijos sintéticos. No se observaron correos, teléfonos, cédulas o nombres en los campos principales inspeccionados. `docs/PRIVACY.md`, `docs/RESPONSIBLE_USE.md` y `docs/THREAT_MODEL.md` expresan límites claros: no reidentificación, no decisiones irreversibles y revisión humana.

## Brechas

1. La política de no identificación está documentada, pero no está impuesta por `validate_and_normalize()`. La sonda con `Real Name` fue aceptada.
2. La prueba de privacidad solo comprueba `user_id` y `device_id`, no todas las columnas ni todos los fixtures. Los marcadores prohibidos son una deny-list pequeña y fácilmente evadible.
3. El dashboard muestra `user_id`, `device_id` implícitamente mediante columnas seleccionadas y permite inspección de hasta 500 filas; no hay control de autorización, export restriction real, enmascaramiento por rol o auditoría de acceso (`dashboard/app.py:36-40`). Es aceptable como demo local sintética, no como superficie de producción.
4. El esquema SQL conserva `account_token`, `owner_name`, `actor_id` y metadatos sin política técnica de minimización, retención efectiva, borrado verificable o clasificación de cada campo.
5. `retention_until` es opcional y no existe un job, trigger o procedimiento de eliminación/retirement que haga cumplir la retención.
6. `checksum` aparece en datasets/evidence, pero no se calcula ni verifica en Python o SQL. Documentar un checksum no equivale a integridad criptográfica comprobada.

Clasificación de privacidad: **Parcial**. La intención y los fixtures públicos son adecuados; el perímetro de aceptación no impide que entren datos reales o identificables.

# F. Auditoría de pruebas y QA

## Resultado ejecutado

La suite efectiva contiene 18 tests y todos pasaron. Ruff y Bandit también pasaron en el entorno temporal. El recuento “17 tests” de `docs/TESTING.md:12` está desactualizado.

## Cobertura existente

- `tests/test_detection.py`: positivos y negativos del motor legado.
- `tests/test_pipeline.py`: reproducibilidad, columnas básicas, duplicados parciales, métricas y tokens de usuario/dispositivo.
- `tests/test_sql_security.py`: búsqueda textual de constraints, RLS, grants, trigger y entidades.

## Cobertura faltante

- No hay tests que ejecuten PostgreSQL, `psql`, migraciones, políticas RLS, roles o rollback.
- `tests/test_sql_security.py` no puede descubrir que una política auditoria falte en las tablas de detección porque principalmente verifica que existan fragmentos de texto.
- No hay tests de `transaction_status=DECLINED` en el pipeline pandas.
- No hay tests que demuestren que `REPEATED_003` respeta 10 minutos o `DEVICE_CHANGE_002` respeta 24 horas.
- No hay tests de baseline sin fuga temporal para `BEHAVIOR_SHIFT_004`.
- No hay tests de valores vacíos, espacios, columnas de gobierno, `is_simulated=False`, PII en `merchant_id`, estados inválidos o tokens externos.
- No hay pruebas de carga, propiedad/property-based testing, mutación, contrato entre el motor Python y las reglas SQL, ni pruebas del dashboard.
- Los tests no comprueban que `reports/metrics.json` sea reproducible bit a bit desde el pipeline actual.

# G. Lista priorizada de errores y riesgos

## P0 — corregir antes de datos reales

1. **Aceptación de datos no sintéticos y falta de gate de autorización.** `src/cfgi/ingestion.py:26-43`, `src/cfgi/synthetic.py:8-11`. Impacto: contradice la política de privacidad y puede introducir PII o datos no autorizados.
2. **Reglas temporales incorrectas.** `src/cfgi/detection.py:46-52`. Impacto: falsos positivos y decisiones no reproducibles respecto a la especificación.
3. **Eventos rechazados analizados por el pipeline principal.** `src/cfgi/detection.py:36-40`. Impacto: señales sobre transacciones no aprobadas.
4. **Dos motores de reglas incompatibles.** `src/cfgi/detection.py` frente a `src/cfgi_detection/rules.py`. Impacto: resultados, IDs y documentación dependen del punto de entrada.
5. **Ausencia de integración PostgreSQL y políticas auditoras incompletas en el esquema de detección.** `sql/002_detection_schema.sql:60-78`. Impacto: control de acceso no probado y posible invisibilidad para auditores.

## P1 — corregir para un 80/100 sólido

6. Añadir tenant isolation real y revisar el uso de `current_setting('app.role')`.
7. Hacer obligatorios y verificables los metadatos de dataset; imponer `is_simulated=true` en modo público.
8. Añadir pruebas de integración PostgreSQL en CI con servicio efímero, roles no privilegiados, RLS, trigger append-only y rollback.
9. Fijar actions por SHA, añadir lockfile/hashes, SBOM y auditoría de vulnerabilidades de dependencias.
10. Corregir el baseline conductual para usar solo historia anterior y definir tratamiento de datos escasos.
11. Hacer que el dashboard rechace datasets inválidos y no se presente como superficie autorizada.

## P2 — calidad y mantenibilidad

12. Unificar versión de paquete, changelog y versión de reglas.
13. Actualizar `docs/TESTING.md` de 17 a 18 tests y corregir `docs/VERIFICATION.md` para describir el motor real.
14. Añadir checks de drift entre `reports/metrics.json`, generador y reglas.
15. Añadir escenarios BEC, cambio de beneficiario, reconciliación y contexto solo cuando exista una especificación de datos y evaluación de falsos positivos.

# H. Calificación técnica sobre 100

| Área | Peso | Puntuación | Motivo |
|---|---:|---:|---|
| Arquitectura y coherencia | 15 | 8 | Modularidad y documentación buenas; dos motores incompatibles y flujo SQL no integrado. |
| Python y calidad de código | 15 | 10 | Legible, tipado parcial y lint limpio; validación y ventanas defectuosas. |
| Detección/fraude | 15 | 8 | Cinco reglas reproducibles en demo; métricas sintéticas y semántica temporal incorrecta. |
| PostgreSQL/SQL | 15 | 7 | Buen esqueleto declarativo; RLS incompleta para auditoría, sin ejecución real ni tenant isolation. |
| Seguridad de aplicación/CI | 15 | 9 | SAST, secret scan y CodeQL presentes; acciones no fijadas, sin dependency gate completo, sin DB CI. |
| Privacidad/GRC | 10 | 6 | Políticas y datos públicos sintéticos correctos; enforcement de entrada y retención insuficientes. |
| QA y pruebas | 10 | 6 | 18/18 tests Python pasan; faltan integración, regresión temporal y pruebas de seguridad reales. |
| Documentación/reproducibilidad | 5 | 4 | Amplia y honesta sobre PostgreSQL, pero con recuentos, motor y versión inconsistentes. |
| **Total** | **100** | **58** | **Prototipo sólido de demostración, no listo para producción.** |

# I. Plan de corrección para alcanzar al menos 80/100

## Fase 1 — integridad del pipeline y privacidad

1. Definir un único contrato de evento y eliminar o convertir `src/cfgi_detection/rules.py` en una fachada del motor canónico.
2. Extender `REQUIRED_COLUMNS` o separar explícitamente `INPUT_COLUMNS` y `GOVERNANCE_COLUMNS`. Rechazar por defecto cualquier dataset sin `is_simulated`, clasificación, autorización, propósito, versión de esquema y checksum.
3. En modo público, exigir `is_simulated is True`, tokens sintéticos para usuario/dispositivo/comercio y ausencia de columnas no permitidas. La validación debe revisar todos los valores, no una pequeña deny-list.
4. Filtrar estados no aprobados antes de toda regla o definir formalmente qué reglas pueden analizar rechazos.
5. Implementar ventanas deslizantes reales para repetición y dispositivos. Añadir tests con eventos fuera de ventana.
6. Calcular desviación conductual con un baseline estrictamente anterior al evento y documentar el mínimo de historial.

## Fase 2 — SQL y autorización

7. Añadir `tenant_id` y políticas RLS por tenant a todas las entidades. Separar roles de ingestión, análisis, revisión y migración.
8. Añadir políticas `FOR SELECT` explícitas para `cfgi_auditor` en `detection_rules`, `risk_signals`, `fraud_cases` y `evidence`; verificar también `audit_logs` en PostgreSQL real.
9. Revisar el uso de `app.role`: controlar quién puede establecer el GUC, usar una identidad de conexión/claims verificables y evitar que un rol de aplicación pueda autoelevar su contexto.
10. Hacer cumplir checks de clasificación, retención, checksum y simulación. Añadir triggers/procedimientos para transiciones de estado autorizadas.
11. Completar rollback con revocación/restauración explícita y documentar qué objetos no se eliminan por diseño.

## Fase 3 — pruebas e infraestructura

12. Añadir un job CI con PostgreSQL 15/16, aplicar `001`, `002`, ejecutar `verify_security_baseline.sql`, crear roles de prueba y comprobar SELECT/INSERT/UPDATE/DELETE con RLS.
13. Añadir pruebas del trigger append-only, auditoría, tenant isolation, permisos de auditor y rollback.
14. Añadir tests de PII en todas las columnas del CSV y tests de rechazo de valores no sintéticos.
15. Fijar todas las GitHub Actions por SHA completo. Añadir lockfile/hash de dependencias, `pip-audit` y generación de SBOM.
16. Hacer que CI ejecute el demo en un directorio temporal o compare el árbol de trabajo después de ejecutarlo para impedir que reporte y fixture queden desincronizados.

## Fase 4 — documentación y producto

17. Alinear `pyproject.toml`, `src/cfgi/__init__.py`, `CHANGELOG.md`, IDs de reglas y documentación.
18. Corregir el recuento de tests y describir qué se ejecutó realmente en cada documento.
19. Etiquetar claramente las métricas como sintéticas y añadir intervalos/segmentación cuando se incorporen nuevos escenarios; no usar el 86,7% de recall del fixture como evidencia de rendimiento real.
20. Mantener el dashboard como demo local sintética o añadir autenticación, autorización, auditoría de acceso y controles de exportación antes de presentarlo como servicio.

Con estas fases, la puntuación esperada superaría 80 si las pruebas de PostgreSQL pasan y se corrigen los cinco defectos P0; no debe asignarse esa puntuación por documentación o por métricas sintéticas anticipadas.

## Fuentes internas de evidencia

- `README.md`
- `SECURITY.md`
- `.github/workflows/security.yml`
- `pyproject.toml`, `requirements.txt`, `.env.example`, `.gitignore`
- `src/cfgi/ingestion.py`, `src/cfgi/synthetic.py`, `src/cfgi/detection.py`, `src/cfgi/evaluation.py`
- `src/cfgi_detection/rules.py`
- `sql/001_security_baseline.sql`, `sql/002_detection_schema.sql`, `sql/rollback_*.sql`, `sql/verify_security_baseline.sql`
- `tests/test_detection.py`, `tests/test_pipeline.py`, `tests/test_sql_security.py`
- `dashboard/app.py`
- `docs/ARCHITECTURE.md`, `docs/DATA_DICTIONARY.md`, `docs/PRIVACY.md`, `docs/RESPONSIBLE_USE.md`, `docs/SCENARIOS.md`, `docs/TESTING.md`, `docs/THREAT_MODEL.md`, `docs/VERIFICATION.md`, `docs/REPOSITORY_AUDIT.md`, `docs/PORTFOLIO_EVALUATION.md`
- `data/synthetic/cfgi_events.csv`, `reports/metrics.json`
