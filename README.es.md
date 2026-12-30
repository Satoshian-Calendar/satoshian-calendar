# Calendario Satoshiano: un calendario de Bitcoin

*[Read this in English](README.md)*

El Calendario Satoshiano es un calendario abierto de Bitcoin, para bitcoiners. Los años se cuentan desde el white paper, los meses duran 21 días y el año tiene cinco estaciones de 73 días.

El 28 de diciembre de 2026 es **16 de Szabo de 19 A.S.**

- 17 meses × 21 días + Semana Génesis (7) + Día del Whitepaper (1) = 365
- 5 estaciones × 73 días = 365, y el 73 es el número primo 21
- Los años bisiestos añaden el Día Nonce
- Los días de la semana son los mismos que en el calendario gregoriano

Las reglas están en [SPEC.es.md](SPEC.es.md). Esto es un borrador: los nombres y los festivos están abiertos a propuestas.

## Descargar

- [Calendario para imprimir, año 19 A.S.](https://github.com/Satoshian-Calendar/satoshian-calendar/releases/latest/download/satoshian-calendar-19-es.pdf): 14 páginas A4, del 31 de octubre de 2026 al 9 de enero de 2028
- [Guía](https://github.com/Satoshian-Calendar/satoshian-calendar/releases/latest/download/satoshian-calendar-guide-es.pdf): cómo funciona el calendario y la historia de cada día especial
- En inglés: [calendario](https://github.com/Satoshian-Calendar/satoshian-calendar/releases/latest/download/satoshian-calendar-19.pdf) y [guía](https://github.com/Satoshian-Calendar/satoshian-calendar/releases/latest/download/satoshian-calendar-guide.pdf)

Todo está en las [versiones publicadas](https://github.com/Satoshian-Calendar/satoshian-calendar/releases).

## Usarlo

La implementación de referencia es un solo archivo de Python, sin dependencias. Lee el reloj del dispositivo.

```
$ python3 python/satoshian.py
16 Szabo 19 A.S.
$ python3 python/satoshian.py 2027-01-03
1 Genesis Week 19 A.S.
```

```python
import satoshian
satoshian.today()                 # SatoshianDate(year=19, kind='month', month=3, day=16)
satoshian.today().season_name     # 'Satoshi'
satoshian.SatoshianDate(20, "nonce").to_gregorian()   # datetime.date(2028, 2, 21)
satoshian.craig_wright_day(19, "ES")   # 16 Szabo; 19 Back fuera del mundo hispanohablante
```

Las pruebas se ejecutan con `python3 python/tests/test_satoshian.py`.

## Se buscan otros lenguajes

C, Rust, JavaScript, PHP, Go y cualquier otro: mira [ports/README.es.md](ports/README.es.md).

## Contenido

| Ruta | Qué contiene |
|---|---|
| `SPEC.es.md` | Las reglas |
| `data/` | Meses, estaciones, fechas señaladas, celebraciones anuales y fechas de prueba comunes, en JSON |
| `DIRECTORY.es.md` | Sitios dedicados solo a Bitcoin para comprar, vender y guardar, con la fecha de la última revisión |
| `python/` | Implementación de referencia y pruebas |
| `tools/` | Generador de los PDF |
| `ports/` | Implementaciones de la comunidad |

Todos los documentos están también en inglés. Si alguna vez no coinciden, vale el inglés hasta que se corrija la diferencia. Los datos y el código usan nombres en inglés.

Cada fecha señalada tiene su fuente. Se agradecen correcciones y fuentes mejores.

## Licencia

No es de nadie. Las reglas, los textos y los datos son de dominio público con [CC0 1.0](LICENSE). El código usa la [licencia MIT](LICENSE-CODE). Cualquiera puede imprimir y vender calendarios basados en él. CC0 no cubre las marcas ni los derechos de las personas que dan nombre a los meses.
