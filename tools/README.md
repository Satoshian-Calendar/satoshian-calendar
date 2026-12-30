# PDF generator

*[Leer en español](README.es.md)*

Builds the printable calendar for any A.S. year and the guide, in English or Spanish, from the files in `data/`.

```
pip install reportlab
base=https://raw.githubusercontent.com/ArtifexSoftware/urw-base35-fonts/master/fonts
mkdir -p tools/fonts
curl -L -o tools/fonts/NimbusSans-Regular.ttf $base/NimbusSans-Regular.ttf
curl -L -o tools/fonts/NimbusSans-Bold.ttf $base/NimbusSans-Bold.ttf
python3 tools/make_pdfs.py 19
python3 tools/make_pdfs.py 19 --lang es
```

The PDFs go to `dist/`. They are published with each release and are not kept in the repository.

Other languages are welcome. To add one, copy `locales/es.json`, translate the values and open a pull request.

The typeface is Nimbus Sans, a free counterpart of Helvetica. It has its own licence (AGPL, with an exception that allows embedding it in PDFs), so it is not included here.
