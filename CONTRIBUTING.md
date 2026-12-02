# Cómo contribuir

Gracias por tomarse el tiempo. Este repositorio tiene dos implementaciones (JavaScript en `js/` y Python en `python/`)
que deben dar exactamente el mismo resultado.

1. **Todo cambio de comportamiento entra con su caso en [`casos.json`](casos.json).** Las dos baterías lo leen; si sólo
   una implementación pasa, el cambio no está terminado.
2. **Sin dependencias de ejecución**, ni en JavaScript ni en Python.
3. **Los mensajes son para personas:** en español llano, de usted, y dicen por qué y qué revisar.
4. Antes de abrir el *pull request*:

   ```sh
   cd js && node --test
   cd python && python -m unittest discover -s tests
   python3 herramientas/sincronizar.py
   ```

5. Anote el cambio en [`CHANGELOG.md`](CHANGELOG.md), en la sección «Sin publicar».

Si encontró un error pero no tiene tiempo de corregirlo, un *issue* con la entrada, lo que esperaba y lo que obtuvo es
igual de útil. No incluya RFC, CURP ni datos de personas reales: invente uno que reproduzca el problema.
