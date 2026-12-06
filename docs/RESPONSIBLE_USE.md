# Responsible Use

CFGI produce indicadores, no veredictos. Toda señal requiere revisión humana y evidencia trazable.

## No permitido

- acceder sin autorización a datos privados;
- incluir nombres de personas, cédulas, pasaportes, teléfonos, correos, direcciones, cuentas, tarjetas, IBAN, identificadores fiscales o cualquier dato que permita identificar a una persona;
- usar credenciales robadas o bases filtradas;
- identificar personas detrás de datos anonimizados;
- bloquear, sancionar, despedir o denunciar automáticamente;
- inferir culpabilidad desde un score;
- enviar datos sensibles a servicios externos no aprobados;
- publicar datos personales, financieros o fiscales.

## Requisitos para producción

- autorización del propietario de los datos;
- propósito y base legal documentados;
- clasificación y minimización;
- evaluación de seguridad y privacidad;
- retención y borrado definidos;
- RBAC, cifrado y auditoría;
- pruebas de precisión, recall, FPR/FNR y sesgo;
- proceso de apelación y revisión humana;
- evaluación profesional de Ley 8968 y demás obligaciones aplicables.

Si un caso de uso no puede implementarse legalmente con los datos disponibles, debe deshabilitarse.

## Identificadores de demostración

Las demos deben usar tokens como `usuario_anonimo_0001`, `dispositivo_anonimo_0001_01` y `comercio_sintetico_0001`. No deben usar nombres ficticios que parezcan personas reales ni valores con formato de cédula, teléfono, correo, cuenta bancaria o identificador fiscal. La etiqueta `is_simulated=true` es obligatoria.
