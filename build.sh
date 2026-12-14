#!/bin/sh
# Packs this branch into Drifter-fabric-1.21-1.21.4-2.2.0.jar
set -e
cd "$(dirname "$0")"
rm -f "Drifter-fabric-1.21-1.21.4-2.2.0.jar"
zip -qr "Drifter-fabric-1.21-1.21.4-2.2.0.jar" . -x 'README.md' 'build.sh' '.git/*' '.gitignore' '*.jar' '*.zip'
echo "built Drifter-fabric-1.21-1.21.4-2.2.0.jar"
