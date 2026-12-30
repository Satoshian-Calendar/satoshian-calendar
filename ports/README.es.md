# Otros lenguajes

*[Read this in English](README.md)*

Cada lenguaje tiene su carpeta: `ports/c`, `ports/rust`, `ports/php`, etcétera.

Una implementación necesita:

1. Una función que reciba una fecha gregoriana y devuelva año, tipo, mes, día y estación.
2. Una función que haga lo mismo con la fecha de hoy, usando el reloj y la zona horaria del dispositivo.
3. La conversión inversa, a gregoriano.
4. Una prueba que compruebe todas las entradas de `../data/test-vectors.json`.
5. Un README corto con un ejemplo.

Opcional: el Día de Craig Wright según la región, a partir de `../data/observances.json`. La región debe ser un parámetro; el idioma del dispositivo por sí solo no la indica.

Evita dependencias si el lenguaje lo permite. Guarda los números de los meses y ten los nombres en una sola tabla, porque pueden cambiar entre ediciones. No calcules los días dividiendo segundos entre 86.400 en hora local: el cambio de hora lo estropea.

Todo se publica con la licencia MIT.
