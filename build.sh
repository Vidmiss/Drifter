#!/bin/sh
# Builds Drifter-paper-1.21.6-26.4-2.2.0.jar (needs a JDK 21+ and zip)
set -e
cd "$(dirname "$0")"
rm -rf build && mkdir -p build/stubs build/classes build/jar
javac --release 21 -d build/stubs $(find stubs -name '*.java')
javac --release 21 -cp build/stubs -d build/classes src/drifter/paper/DrifterPlugin.java
cp -r build/classes/. build/jar/
cp plugin.yml drifter-range.txt build/jar/
(cd pack && zip -qr ../build/jar/Drifter.zip .)
rm -f "Drifter-paper-1.21.6-26.4-2.2.0.jar"
(cd build/jar && zip -qr "../../Drifter-paper-1.21.6-26.4-2.2.0.jar" .)
echo "built Drifter-paper-1.21.6-26.4-2.2.0.jar"
