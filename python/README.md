# rfc-mx

Valida RFC (persona física, moral y los genéricos `XAXX010101000` y `XEXX010101000`) y CURP de México, con su dígito
verificador, y explica en español por qué no son válidos. Sólo la biblioteca estándar; Python 3.10 o posterior.

```python
from rfc_mx import validar_rfc, validar_curp, validar_lista

validar_rfc("ZZZ991231AB3")["errores"][0]["mensaje"]
# 'El dígito verificador no coincide: con los primeros 11 caracteres debería ser «2» y dice «3». …'
validar_curp("ZAZZ800101HNEZZZ01")["fecha_de_nacimiento"]  # '1980-01-01'
[r["valido"] for r in validar_lista("XAXX010101000\nZZZ991231AB2")]  # [True, True]
```

```sh
rfc-mx validar --archivo clientes.txt --csv
python -m rfc_mx validar XAXX010101000
```

No consulta al SAT: revisa estructura, fecha y dígito verificador. Documentación completa, fundamento y límites:
[github.com/Cumplida/rfc-mx](https://github.com/Cumplida/rfc-mx). Demostración:
[cumplida.github.io/rfc-mx](https://cumplida.github.io/rfc-mx/). Licencia MIT. Hecho por
[Cumplida](https://cumplida.com).
