#!/bin/sh
# Descarga la fuente Outfit (npm) y la convierte a TTF para el renderizador.
set -e
cd "$(dirname "$0")"
mkdir -p fonts && cd fonts
npm pack @fontsource/outfit >/dev/null
tar xzf fontsource-outfit-*.tgz
python3 -c "
from fontTools.ttLib import TTFont
for w in ['300','500','700','800']:
    f=TTFont(f'package/files/outfit-latin-{w}-normal.woff'); f.flavor=None; f.save(f'Outfit-{w}.ttf')
"
rm -rf package fontsource-outfit-*.tgz
echo "Fuentes listas en $(pwd)"
