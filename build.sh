#!/bin/sh
# Packs this branch into Drifter-datapack-1.21-26.4.zip
set -e
cd "$(dirname "$0")"
rm -f "Drifter-datapack-1.21-26.4.zip"
zip -qr "Drifter-datapack-1.21-26.4.zip" . -x 'README.md' 'build.sh' '.git/*' '.gitignore' '*.jar' '*.zip'
echo "built Drifter-datapack-1.21-26.4.zip"
