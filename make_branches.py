#!/usr/bin/env python3
"""Creates one orphan branch per download in ./branches/<name>/ (unpacked, with README and build.sh)."""
import os, shutil, subprocess, zipfile, stat

V = "2.2.1"
RANGES = ["1.21-1.21.4", "1.21.5", "1.21.6-26.4"]
OUT = "branches"
LOADER_NOTE = {
    "fabric": "Needs Fabric Loader and **Fabric API**. Put the jar in your `mods` folder.",
    "neoforge": "Resource-only NeoForge mod (`lowcodefml`, no Java code). Put the jar in your `mods` folder.",
    "forge": "Resource-only Forge mod (`lowcodefml`, no Java code). Put the jar in your `mods` folder.",
}

def wr(path, text, exe=False):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    if exe:
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)

def unzip(src, dst, skip=("META-INF/MANIFEST.MF",)):
    with zipfile.ZipFile(src) as z:
        for n in z.namelist():
            if n in skip or n.endswith("/"):
                continue
            p = os.path.join(dst, n)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(z.read(n))

ZIP_SH = """#!/bin/sh
# Packs this branch into {out}
set -e
cd "$(dirname "$0")"
rm -f "{out}"
zip -qr "{out}" . -x 'README.md' 'build.sh' '.git/*' '.gitignore' '*.jar' '*.zip'
echo "built {out}"
"""

branches = {}
if os.path.isdir(OUT):
    shutil.rmtree(OUT)

# data pack (all versions, overlays)
d = os.path.join(OUT, "datapack")
unzip("dist/Drifter-datapack-1.21-26.4.zip", d, skip=())
wr(f"{d}/build.sh", ZIP_SH.format(out="Drifter-datapack-1.21-26.4.zip"), exe=True)
wr(f"{d}/README.md", f"""# Drifter {V}: data pack (Minecraft 1.21 – 26.4)

One data pack for every version. `pack.mcmeta` overlays pick the right files:
`data/` for 1.21–1.21.4, `drifter_1_21_5/` for 1.21.5, `drifter_1_21_6/` for 1.21.6–26.4.

**Build:** `./build.sh` → `Drifter-datapack-1.21-26.4.zip`. Put the zip in your world's `datapacks` folder and run `/reload`.

Generated from the `main` branch (`gen_pack.py` + `release.py`); edit there, not here.
""")
branches["datapack"] = d

for r in RANGES:
    for loader in ("fabric", "neoforge", "forge"):
        name = f"{loader}/{r}"
        d = os.path.join(OUT, loader, r)
        jar = f"Drifter-{loader}-{r}-{V}.jar"
        unzip(f"dist/mods/{loader}/{jar}", d)
        wr(f"{d}/build.sh", ZIP_SH.format(out=jar), exe=True)
        wr(f"{d}/README.md", f"""# Drifter {V}: {loader.capitalize()} {r}

{LOADER_NOTE[loader]}

This branch is the jar's contents, unpacked. **Build:** `./build.sh` → `{jar}`.

Generated from the `main` branch (`gen_pack.py` + `release.py`); edit there, not here.
""")
        branches[name] = d

    # paper: source + stubs + plugin.yml + the pack for this range
    name = f"paper/{r}"
    d = os.path.join(OUT, "paper", r)
    jar = f"Drifter-paper-{r}-{V}.jar"
    with zipfile.ZipFile(f"dist/paper/{jar}") as z:
        os.makedirs(f"{d}/pack", exist_ok=True)
        with zipfile.ZipFile(__import__("io").BytesIO(z.read("Drifter.zip"))) as inner:
            inner.extractall(f"{d}/pack")
        wr(f"{d}/plugin.yml", z.read("plugin.yml").decode())
        wr(f"{d}/drifter-range.txt", z.read("drifter-range.txt").decode())
    shutil.copytree("paper/src", f"{d}/src")
    shutil.copytree("paper/stubs", f"{d}/stubs")
    wr(f"{d}/build.sh", f"""#!/bin/sh
# Builds {jar} (needs a JDK 21+ and zip)
set -e
cd "$(dirname "$0")"
rm -rf build && mkdir -p build/stubs build/classes build/jar
javac --release 21 -d build/stubs $(find stubs -name '*.java')
javac --release 21 -cp build/stubs -d build/classes src/drifter/paper/DrifterPlugin.java
cp -r build/classes/. build/jar/
cp plugin.yml drifter-range.txt build/jar/
(cd pack && zip -qr ../build/jar/Drifter.zip .)
rm -f "{jar}"
(cd build/jar && zip -qr "../../{jar}" .)
echo "built {jar}"
""", exe=True)
    wr(f"{d}/.gitignore", "build/\n*.jar\n")
    wr(f"{d}/README.md", f"""# Drifter {V}: Paper {r}

A small plugin that installs the Drifter data pack (in `pack/`) into the main world's `datapacks` folder on start-up.
It checks the server version and refuses to install on anything outside {r}.

**Build:** `./build.sh` → `{jar}` (needs a JDK 21+). Put it in your server's `plugins` folder.

`stubs/` holds compile-only copies of the five Bukkit methods the plugin calls, so it builds without downloading the Paper API.

Generated from the `main` branch (`gen_pack.py` + `release.py`); edit there, not here.
""")
    branches[name] = d

for n, d in branches.items():
    print(n, "->", d)
