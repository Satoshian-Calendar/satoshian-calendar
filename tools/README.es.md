# Generador de los PDF

*[Read this in English](README.md)*

Crea el calendario para imprimir de cualquier año A.S. y la guía, en inglés o en español, a partir de los archivos de `data/`.

```
pip install reportlab
base=https://raw.githubusercontent.com/ArtifexSoftware/urw-base35-fonts/master/fonts
mkdir -p tools/fonts
curl -L -o tools/fonts/NimbusSans-Regular.ttf $base/NimbusSans-Regular.ttf
curl -L -o tools/fonts/NimbusSans-Bold.ttf $base/NimbusSans-Bold.ttf
python3 tools/make_pdfs.py 19 --lang es
python3 tools/make_pdfs.py 19
```

Los PDF se guardan en `dist/`. Se publican con cada versión y no se conservan en el repositorio.

Se agradecen otros idiomas. Para añadir uno, copia `locales/es.json`, traduce los valores y envía un cambio.

La letra es Nimbus Sans, una equivalente libre de Helvetica. Tiene su propia licencia (AGPL, con una excepción que permite incluirla en los PDF), y por eso no está aquí.
