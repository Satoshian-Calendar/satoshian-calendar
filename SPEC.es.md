# Calendario Satoshiano: especificación

*[Read this in English](SPEC.md)*

Estado: borrador 0.1

## Año

1. El año 1 A.S. (Anno Satoshi) empieza el 31 de octubre de 2008 gregoriano, el día en que se publicó el white paper de Bitcoin. No hay año 0, y las fechas anteriores no están definidas.
2. Todos los años empiezan el 31 de octubre gregoriano. En el año gregoriano `g` empieza el año `g - 2007`.
3. El año `n` es bisiesto si lo es el año gregoriano `n + 2008`. Así, 4, 8, 12, 16, 20 y los siguientes de cuatro en cuatro son bisiestos; el 92 (2100) no.

## Orden de los días

| Parte | Duración | Fechas gregorianas |
|---|---|---|
| Día del Whitepaper | 1 | 31 oct |
| Meses 1 a 3 | 3 × 21 | 1 nov a 2 ene |
| Semana Génesis | 7 | 3 a 9 ene |
| Meses 4 y 5 | 2 × 21 | 10 ene a 20 feb |
| Día Nonce, solo en bisiestos | 1 | 21 feb |
| Meses 6 a 17 | 12 × 21 | 21 feb (22 feb en bisiestos) a 30 oct |

El Día del Whitepaper, la Semana Génesis y el Día Nonce no pertenecen a ningún mes. La semana de siete días no se interrumpe nunca: cada día conserva su día de la semana gregoriano.

Los nombres de los meses están en [data/months.json](data/months.json). Pueden cambiar de una edición anual a otra, así que los programas deben guardar el número del mes.

## Estaciones

Hay 5 estaciones de 73 días, independientes de los meses. Empiezan el 31 de octubre, el 12 de enero, el 26 de marzo, el 7 de junio y el 19 de agosto. En los años bisiestos la segunda tiene 74 días, porque contiene el Día Nonce.

## Cuándo empieza un día

El día empieza a medianoche, hora local, como en la vida civil. Los programas usan la fecha local del dispositivo. En los archivos de datos, lo que ocurre en la cadena usa la fecha UTC. Lo demás usa la fecha por la que se conoce, que suele ser la local.

## Cómo se escriben las fechas

| Tipo | Texto en español | Texto en inglés | Forma para máquinas |
|---|---|---|---|
| Día de un mes | 16 de Szabo de 19 A.S. | 16 Szabo 19 A.S. | `AS0019-M03-16` |
| Semana Génesis | 1 de la Semana Génesis de 19 A.S. | 1 Genesis Week 19 A.S. | `AS0019-G-1` |
| Día del Whitepaper | Día del Whitepaper de 19 A.S. | Whitepaper Day 19 A.S. | `AS0019-W` |
| Día Nonce | Día Nonce de 20 A.S. | Nonce Day 20 A.S. | `AS0020-N` |

Las formas para máquinas no quedan en orden cronológico si se ordenan como texto. Hay que ordenar por la fecha gregoriana o por el día del año.

## Algoritmo

Entrada: una fecha gregoriana igual o posterior al 2008-10-31.

```
año      = g.año - 2007 si (g.mes, g.día) >= (10, 31); si no, g.año - 2008
bisiesto = es_bisiesto_gregoriano(año + 2008)
n        = días desde el 31 de octubre (año gregoriano `año + 2007`) hasta g

si n == 0:               Día del Whitepaper
si 64 <= n <= 70:        Semana Génesis, día n - 63
si bisiesto y n == 113:  Día Nonce
si bisiesto y n > 113:   n = n - 1
si n > 70:               n = n - 7
mes = (n - 1) div 21 + 1
día = (n - 1) mod 21 + 1
```

Una implementación es correcta si reproduce todas las entradas de [data/test-vectors.json](data/test-vectors.json).
