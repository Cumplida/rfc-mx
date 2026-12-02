<!-- cumplida:cabecera -->
<p align="center">
  <a href="https://cumplida.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/marca/logo-oscuro.svg">
      <img src=".github/marca/logo-claro.svg" alt="Cumplida" width="176">
    </picture>
  </a>
</p>

<h1 align="center">rfc-mx</h1>

<p align="center">Valida RFC y CURP con su dígito verificador y explica por qué no son válidos. JavaScript, Python y línea de comandos.</p>

<p align="center">
  <a href="https://github.com/Cumplida/rfc-mx/actions/workflows/ci.yml"><img alt="Pruebas" src="https://img.shields.io/github/actions/workflow/status/Cumplida/rfc-mx/ci.yml?branch=main&label=pruebas&style=flat-square&labelColor=67645c&color=1a2b4a"></a>
  <a href="https://github.com/Cumplida/rfc-mx/blob/main/LICENSE"><img alt="Licencia" src="https://img.shields.io/badge/licencia-MIT-1a2b4a?style=flat-square&labelColor=67645c"></a>
  <a href="https://github.com/Cumplida/rfc-mx/blob/main/CHANGELOG.md"><img alt="Versión" src="https://img.shields.io/github/package-json/v/Cumplida/rfc-mx?filename=js%2Fpackage.json&label=versi%C3%B3n&style=flat-square&labelColor=67645c&color=1a2b4a"></a>
</p>

<p align="center">
  <a href="https://cumplida.github.io/rfc-mx/">Demostración en línea</a> ·
  <a href="#fundamento-legal">Fundamento legal</a> ·
  <a href="#cómo-citar">Cómo citar</a>
</p>
<!-- /cumplida:cabecera -->

## Para qué sirve y para quién

Valida RFC (persona física, persona moral y los genéricos `XAXX010101000` y `XEXX010101000`) y CURP de México, con su
dígito verificador, y dice **por qué** no son válidos, en español. Para el contador que revisa una lista de RFC de
clientes antes de timbrar, y para quien programa un sistema que los captura.

## Uso en cinco líneas

```js
import { validarRfc } from 'rfc-mx';
const r = validarRfc('ZZZ991231AB3');
r.valido;               // false
r.errores[0].mensaje;   // «El dígito verificador no coincide: con los primeros 11 caracteres debería ser «2» y dice «3». …»
```

### Instalación

Los paquetes todavía no se publican en npm ni en PyPI. Mientras tanto se instalan desde este repositorio:

```sh
git clone https://github.com/Cumplida/rfc-mx.git && npm install ./rfc-mx/js       # JavaScript (Node 18 o posterior)
pip install "git+https://github.com/Cumplida/rfc-mx.git#subdirectory=python"       # Python (3.10 o posterior)
```

JavaScript corre en Node 18 o posterior y en el navegador, sin dependencias. Python usa sólo la biblioteca estándar.

### Python

```python
from rfc_mx import validar_rfc, validar_curp

validar_rfc("XAXX010101000")["tipo"]            # 'generico_nacional'
validar_curp("ZAZZ800101HNEZZZ01")["fecha_de_nacimiento"]  # '1980-01-01'
```

### Línea de comandos

Las dos versiones aceptan lo mismo:

```sh
npx rfc-mx validar XAXX010101000 ZZZ991231AB3
npx rfc-mx validar --archivo clientes.txt --csv > revision.csv   # uno por renglón
python -m rfc_mx validar --archivo clientes.txt --json
```

Sale con código 0 si todos son válidos y 1 si alguno no lo es, para usarlo en un proceso automático.

## Demostración en línea

[cumplida.github.io/rfc-mx](https://cumplida.github.io/rfc-mx/): pegue una columna de Excel y vea cuáles fallan y por
qué, sin instalar nada. Todo corre en su navegador; nada se envía.

## Qué revisa

| | RFC | CURP |
| --- | --- | --- |
| Largo | 12 (moral) o 13 (física) | 18 |
| Caracteres | letras, números, Ñ y & | letras sin Ñ y números |
| Estructura | 3 o 4 letras, 6 números de fecha, homoclave de 3 | letra, vocal, 2 letras, fecha, sexo (H, M o X), entidad, 3 consonantes, diferenciador |
| Fecha | que el día exista (29 de febrero sólo en año bisiesto) | que exista y no sea futura; el siglo sale de la posición 17 |
| Dígito verificador | módulo 11 | módulo 10 |
| Además | genéricos del SAT; aviso si las 4 letras son una palabra que el SAT no asigna | entidad federativa por nombre; aviso por palabra que RENAPO no asigna |

Cada error trae un `codigo` (`VACIO`, `CARACTERES`, `LONGITUD`, `ESTRUCTURA`, `FECHA`, `HOMOCLAVE`,
`DIGITO_VERIFICADOR`) para el programa y un `mensaje` para la persona. Las `advertencias` no invalidan: avisan algo que
conviene revisar.

Funciones: `validarRfc`, `validarCurp`, `validar` (decide por el largo), `validarLista` (texto con uno por renglón, o
separados por coma, punto y coma o tabulador), `digitoVerificadorRfc`, `digitoVerificadorCurp` y `normalizar`. En
Python, los mismos nombres en `snake_case`. Los tipos de TypeScript vienen en el paquete.

## El dígito verificador del RFC, paso a paso

Ejemplo con el RFC inventado de persona moral `ZZZ991231AB2`. Se toman los 11 primeros caracteres y, por ser persona
moral, se antepone un espacio para completar 12. Cada carácter vale su posición en la cadena
`0123456789ABCDEFGHIJKLMN&OPQRSTUVWXYZ Ñ` (el 0 vale 0, la A vale 10, el & vale 24, la Z vale 36, el espacio 37 y la Ñ
38) y se multiplica por un peso que baja de 13 a 2:

| Carácter | (espacio) | Z | Z | Z | 9 | 9 | 1 | 2 | 3 | 1 | A | B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Valor | 37 | 36 | 36 | 36 | 9 | 9 | 1 | 2 | 3 | 1 | 10 | 11 |
| Peso | 13 | 12 | 11 | 10 | 9 | 8 | 7 | 6 | 5 | 4 | 3 | 2 |
| Producto | 481 | 432 | 396 | 360 | 81 | 72 | 7 | 12 | 15 | 4 | 30 | 22 |

La suma es 1,912. El residuo de dividirla entre 11 es 9, y 11 − 9 = **2**: ése es el último carácter. Si el residuo es
0, el dígito es 0; si 11 menos el residuo da 10, el dígito es «A».

El genérico `XAXX010101000` **no** cumple este cálculo (le tocaría un 4). Un validador que sólo aplica el algoritmo lo
rechaza por error; esta biblioteca lo acepta como lo que es, una clave que fija la regla.

## Fundamento legal

Vigente al 1 de diciembre de 2026, fecha en que se leyeron los textos.

- **RFC genéricos:** regla 2.7.1.23 de la Resolución Miscelánea Fiscal para 2026 (DOF del 28 de diciembre de 2025):
  sin RFC del receptor se consigna `XAXX010101000`, y en operaciones con residentes en el extranjero no inscritos,
  `XEXX010101000`. La regla 2.7.1.21 ata el primero a las operaciones con el público en general, con base en los
  artículos 29 y 29-A, fracción IV, del Código Fiscal de la Federación. Texto leído el 1 de diciembre de 2026 en la
  [Biblioteca fiscal de Cumplida](https://github.com/Cumplida/biblioteca-fiscal-mcp).
- **Estructura y dígito verificador del RFC:** el algoritmo de homoclave y dígito verificador que el SAT documentó en
  su instructivo para generar el RFC (no se publica en el DOF). El cálculo de esta biblioteca reproduce el ejemplo de
  ese instructivo.
- **CURP:** estructura del Instructivo Normativo para la Asignación de la Clave Única de Registro de Población
  (Secretaría de Gobernación, RENAPO) y su dígito verificador de módulo 10.

## Límites

- **No consulta al SAT.** Un RFC puede estar bien formado y no existir, estar cancelado o no corresponder a ese nombre.
  Para eso está la validación oficial del SAT (y su servicio de validación de RFC para facturar).
- No revisa las listas del artículo 69-B ni el estatus en el padrón.
- No calcula la homoclave a partir del nombre (se necesitan las reglas completas del SAT y el nombre exacto como está
  en el padrón); sólo revisa que la que trae sea coherente con el dígito verificador.
- Las listas de palabras que el SAT y RENAPO no asignan producen **advertencias**, no errores.
- Hay casos raros de RFC asignados hace décadas cuyo dígito no cuadra con el algoritmo. Si un RFC real que usted
  confirmó en la constancia de situación fiscal sale «no válido», abra un *issue*.

## Cómo citar

> Cumplida (2026). *rfc-mx: validación de RFC y CURP de México* (versión 0.1.0). https://github.com/Cumplida/rfc-mx

También en [`CITATION.cff`](CITATION.cff).

## Desarrollo

```sh
cd js && node --test            # pruebas de JavaScript
cd python && python -m unittest discover -s tests   # pruebas de Python
python3 herramientas/sincronizar.py   # copia la biblioteca a docs/lib y la licencia a cada paquete
```

Las dos versiones corren la misma batería, [`casos.json`](casos.json). Cómo contribuir:
[`CONTRIBUTING.md`](CONTRIBUTING.md). Soporte: [`SUPPORT.md`](SUPPORT.md). Seguridad: [`SECURITY.md`](SECURITY.md).

## English summary

`rfc-mx` validates Mexican taxpayer IDs (RFC, for individuals, companies and the two generic SAT codes) and CURP
(population registry key), including their check digits, and explains in plain Spanish why a value is invalid. Zero
dependencies; an npm package (ESM + TypeScript types), a Python package (standard library only), a command-line tool
and a static in-browser demo at [cumplida.github.io/rfc-mx](https://cumplida.github.io/rfc-mx/). The packages are not
yet on npm or PyPI; install them from this repository. It checks structure only; it does not query SAT to confirm that
an RFC exists or is active. MIT licensed. Made by [Cumplida](https://cumplida.com).

<!-- cumplida:pie -->
---

## Sobre Cumplida

Cumplida es software de auditoría y cumplimiento fiscal para despachos contables de México. Con la e.firma de cada cliente descarga del SAT sus CFDI y declaraciones y los concilia todos los días para decirle al despacho qué falta, qué no cuadra y qué riesgo tiene.

[cumplida.com](https://cumplida.com) · [Biblioteca fiscal](https://cumplida.com/biblioteca) · [Calculadoras y consultas fiscales](https://cumplida.com/herramientas) · [Todas las herramientas abiertas](https://github.com/Cumplida) · [hola@cumplida.com](mailto:hola@cumplida.com)

### Otras herramientas abiertas de Cumplida

| Repositorio | Qué hace | Para quién |
| --- | --- | --- |
| [biblioteca-fiscal-mcp](https://github.com/Cumplida/biblioteca-fiscal-mcp) | Ley fiscal y jurisprudencia de México por MCP, vigentes a una fecha y listas para citar. Sin cuenta, sólo lectura. | Asistentes de inteligencia artificial |
| [dias-habiles-fiscales](https://github.com/Cumplida/dias-habiles-fiscales) | Cuenta plazos fiscales en días hábiles conforme al artículo 12 del CFF, con los días inhábiles del SAT. JavaScript y Python. | Contadores y fiscalistas · Quienes programan |
| [recargos-y-actualizacion](https://github.com/Cumplida/recargos-y-actualizacion) | Calcula la actualización y los recargos de una contribución (CFF 17-A y 21) con el INPC y las tasas oficiales. JavaScript y Python. | Contadores y fiscalistas · Quienes programan |
| [calculadoras-de-nomina-mx](https://github.com/Cumplida/calculadoras-de-nomina-mx) | Calculadoras de nómina en línea y biblioteca de JavaScript y Python: ISR de sueldos con subsidio, aguinaldo, prima vacacional, PTU, finiquito y liquidación, y cuotas del IMSS e INFONAVIT. | Contadores y fiscalistas · Quienes programan |
| [datos-fiscales-mx](https://github.com/Cumplida/datos-fiscales-mx) | Datos fiscales de fuente oficial en JSON, CSV y Excel: tarifas del ISR y del RESICO, UMA, salarios mínimos, INPC, recargos, cuotas del IMSS y el calendario fiscal 2027. | Contadores y fiscalistas · Quienes programan |
| [herramientas-fiscales-mcp](https://github.com/Cumplida/herramientas-fiscales-mcp) | Servidor MCP local para su asistente de inteligencia artificial: valida RFC y CURP, cuenta plazos en días hábiles, calcula recargos, lee CFDI, cruza el 69-B y calcula ISR de sueldos, aguinaldo y finiquito, con su fundamento. | Asistentes de inteligencia artificial |
| [skills-fiscales-mx](https://github.com/Cumplida/skills-fiscales-mx) | Skills para Claude: consulta de ley fiscal con la versión vigente a la fecha del hecho, explicar un CFDI, contar un plazo fiscal y revisar proveedores en el 69-B. | Asistentes de inteligencia artificial |
| [listas-69b-mx](https://github.com/Cumplida/listas-69b-mx) | Las listas de los artículos 69 y 69-B del CFF publicadas por el SAT, normalizadas y con historial. | Contadores y fiscalistas · Quienes programan |
| [cfdi-lector](https://github.com/Cumplida/cfdi-lector) | Lee CFDI 4.0 y 3.3 (ingreso, egreso, traslado, pago y nómina) con sus complementos y los entrega como datos. JavaScript, Python y línea de comandos. | Quienes programan |
| [xml-a-excel](https://github.com/Cumplida/xml-a-excel) | Convierte los XML de sus CFDI, sueltos o en ZIP, a un Excel con comprobantes, conceptos, pagos, nómina y resumen por mes. En su navegador, sin subir nada. | Contadores y fiscalistas |
| [plantillas-fiscales-mx](https://github.com/Cumplida/plantillas-fiscales-mx) | Plantillas de Excel y formatos de Word para contadores: control de cartera, recargos, plazos en días hábiles, IVA mensual, ISR de sueldos y validación de RFC, sin macros y con su fundamento. | Contadores y fiscalistas |

<sub>© 2026 Cumplida · Zapopan, Jalisco, México · Licencia de este repositorio: [MIT](LICENSE) · No constituye asesoría fiscal ni legal.</sub>
<!-- /cumplida:pie -->
