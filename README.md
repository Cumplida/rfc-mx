# rfc-mx

Valida RFC (persona física, persona moral y los genéricos `XAXX010101000` y `XEXX010101000`) y CURP de México, con su
dígito verificador, y dice **por qué** no son válidos, en español. Para el contador que revisa una lista de RFC de
clientes antes de timbrar, y para quien programa un sistema que los captura.

**Demostración en línea, sin instalar nada:** [cumplida.github.io/rfc-mx](https://cumplida.github.io/rfc-mx/) — pegue
una columna de Excel y vea cuáles fallan y por qué. Todo corre en su navegador; nada se envía.

## Uso

JavaScript (Node 18 o posterior, o el navegador; sin dependencias):

```js
import { validarRfc } from 'rfc-mx';

const r = validarRfc('ZZZ991231AB3');
r.valido;               // false
r.errores[0].mensaje;   // «El dígito verificador no coincide: con los primeros 11 caracteres debería ser «2» y dice «3». …»
```

Python (3.10 o posterior; sólo la biblioteca estándar):

```python
from rfc_mx import validar_rfc, validar_curp

validar_rfc("XAXX010101000")["tipo"]            # 'generico_nacional'
validar_curp("ZAZZ800101HNEZZZ01")["fecha_de_nacimiento"]  # '1980-01-01'
```

Línea de comandos (las dos versiones aceptan lo mismo):

```sh
npx rfc-mx validar XAXX010101000 ZZZ991231AB3
npx rfc-mx validar --archivo clientes.txt --csv > revision.csv   # uno por renglón
python -m rfc_mx validar --archivo clientes.txt --json
```

Sale con código 0 si todos son válidos y 1 si alguno no lo es, para usarlo en un proceso automático.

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

## Fundamento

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

## Límites (qué no hace)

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

Las dos versiones corren la misma batería, [`casos.json`](casos.json). Detalles en [`CONTRIBUTING.md`](CONTRIBUTING.md).
Licencia [MIT](LICENSE).

---

**Hecho por [Cumplida](https://cumplida.com).** Cumplida es software de auditoría y cumplimiento fiscal para despachos
contables de México: con la e.firma de cada cliente descarga del SAT sus CFDI y declaraciones y los concilia todos los
días para decirle al despacho qué falta, qué no cuadra y qué riesgo tiene.

---

### English summary

`rfc-mx` validates Mexican taxpayer IDs (RFC, for individuals, companies and the two generic SAT codes) and CURP
(population registry key), including their check digits, and explains in plain Spanish why a value is invalid. Zero
dependencies; ships as an npm package (ESM + TypeScript types), a Python package (standard library only), a command-line
tool and a static in-browser demo at [cumplida.github.io/rfc-mx](https://cumplida.github.io/rfc-mx/). It checks structure
only; it does not query SAT to confirm that an RFC exists or is active. MIT licensed. Made by
[Cumplida](https://cumplida.com).
