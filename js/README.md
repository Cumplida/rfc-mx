# rfc-mx

Valida RFC (persona física, moral y los genéricos `XAXX010101000` y `XEXX010101000`) y CURP de México, con su dígito
verificador, y explica en español por qué no son válidos. Sin dependencias; ESM con tipos de TypeScript; Node 18 o
posterior y navegadores.

```js
import { validarRfc, validarCurp, validarLista } from 'rfc-mx';

validarRfc('ZZZ991231AB3').errores[0].mensaje;
// «El dígito verificador no coincide: con los primeros 11 caracteres debería ser «2» y dice «3». …»
validarCurp('ZAZZ800101HNEZZZ01').fechaDeNacimiento; // '1980-01-01'
validarLista('XAXX010101000\nZZZ991231AB2').map((r) => r.valido); // [true, true]
```

```sh
npx rfc-mx validar --archivo clientes.txt --csv
```

No consulta al SAT: revisa estructura, fecha y dígito verificador. Documentación completa, fundamento y límites:
[github.com/Cumplida/rfc-mx](https://github.com/Cumplida/rfc-mx). Demostración:
[cumplida.github.io/rfc-mx](https://cumplida.github.io/rfc-mx/). Licencia MIT. Hecho por
[Cumplida](https://cumplida.com).
