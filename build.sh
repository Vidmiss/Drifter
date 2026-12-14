#!/bin/sh
# Packs this branch into Drifter-forge-1.21.6-26.4-2.2.0.jar
set -e
cd "$(dirname "$0")"
rm -f "Drifter-forge-1.21.6-26.4-2.2.0.jar"
zip -qr "Drifter-forge-1.21.6-26.4-2.2.0.jar" . -x 'README.md' 'build.sh' '.git/*' '.gitignore' '*.jar' '*.zip'
echo "built Drifter-forge-1.21.6-26.4-2.2.0.jar"
