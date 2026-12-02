# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/); versiones según
[SemVer](https://semver.org/lang/es/).

## Sin publicar

## [0.1.0] — 2026-12-01

Primera versión.

- Validación de RFC de persona física (13) y moral (12): caracteres, estructura, fecha y dígito verificador (módulo 11).
- RFC genéricos `XAXX010101000` y `XEXX010101000` (regla 2.7.1.23 de la RMF para 2026).
- Validación de CURP: estructura, fecha con siglo, sexo, entidad, consonantes y dígito verificador (módulo 10).
- Advertencias por palabras que el SAT y RENAPO no asignan y por «0»/«O» en la homoclave.
- Validación de listas (una columna pegada de una hoja de cálculo) y línea de comandos con salida en texto, CSV o JSON.
- Paquete de JavaScript (ESM con tipos) y de Python (biblioteca estándar) con la misma batería `casos.json`.
- Página de demostración estática en `docs/` que corre en el navegador sin enviar datos.
