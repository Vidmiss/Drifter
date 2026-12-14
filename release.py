#!/usr/bin/env python3
"""Builds every Drifter download from the validated data pack variants.

dist/
  Drifter-datapack-1.21-26.4.zip        one data pack, overlays pick the right files per version
  Drifter-paper-1.21-26.4.jar           installs that data pack into the main world on start-up
  mods/fabric/Drifter-fabric-<range>.jar      resource-only mods (need Fabric API)
  mods/neoforge/Drifter-neoforge-<range>.jar  lowcodefml, no Java code
  mods/forge/Drifter-forge-<range>.jar        lowcodefml, no Java code
"""
import io, json, os, re, shutil, subprocess, zipfile

import build_multi

VERSION = "2.2.0"
DESC = "Every death drops you somewhere random in the world. Full-size world border, safe landing spots, death coordinates, settings screen."
GROUPS = [
    # name,     label,           fabric range,        maven range,           pack formats, paper range (min, max exclusive)
    ("legacy", "1.21-1.21.4", ">=1.21 <1.21.5", "[1.21,1.21.5)", (48, 61), ("1.21", "1.21.5")),
    ("snbt", "1.21.5", ">=1.21.5 <1.21.6", "[1.21.5,1.21.6)", (71, 71), ("1.21.5", "1.21.6")),
    ("modern", "1.21.6-26.4", ">=1.21.6 <26.5", "[1.21.6,26.5)", (80, 129), ("1.21.6", "26.5")),
]
ICON = open("pack.png", "rb").read()


def pack_meta(lo, hi):
    p = {"description": "Drifter: every death drops you somewhere random", "pack_format": lo}
    if lo < 82:
        p["supported_formats"] = [lo, hi]
    if hi >= 82:
        p["min_format"], p["max_format"] = lo, hi
    return json.dumps({"pack": p}, indent=2)


def add_tree(z, root, prefix=""):
    for dp, _, fs in os.walk(root):
        for f in sorted(fs):
            full = os.path.join(dp, f)
            arc = prefix + os.path.relpath(full, root).replace(os.sep, "/")
            z.write(full, arc)


def jar(path, files, data_root):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("META-INF/MANIFEST.MF", "Manifest-Version: 1.0\r\nImplementation-Title: Drifter\r\n"
                   f"Implementation-Version: {VERSION}\r\n\r\n")
        for k, v in files.items():
            z.writestr(k, v)
        add_tree(z, os.path.join(data_root, "data"), "data/")


def fabric_json(rng):
    return json.dumps({
        "schemaVersion": 1, "id": "drifter", "version": VERSION, "name": "Drifter", "description": DESC,
        "authors": ["Vidmiss"], "license": "MIT", "icon": "assets/drifter/icon.png", "environment": "*",
        "depends": {"fabricloader": ">=0.15.0", "fabric-api": "*", "minecraft": rng},
    }, indent=2)


def mods_toml(neo, rng):
    dep_req = 'type="required"' if neo else "mandatory=true"
    return f'''modLoader="lowcodefml"
loaderVersion="[0,)"
license="MIT"
showAsDataPack=false

[[mods]]
modId="drifter"
version="{VERSION}"
displayName="Drifter"
authors="Vidmiss"
logoFile="drifter.png"
description=\'\'\'{DESC}\'\'\'

[[dependencies.drifter]]
modId="minecraft"
{dep_req}
versionRange="{rng}"
ordering="NONE"
side="BOTH"
'''


def main():
    build_multi.main()
    if os.path.isdir("dist"):
        shutil.rmtree("dist")
    os.makedirs("dist/mods", exist_ok=True)

    # 1. data pack (all versions, overlays)
    shutil.copy("pack.png", "drifter-multi/pack.png")
    dp = "dist/Drifter-datapack-1.21-26.4.zip"
    with zipfile.ZipFile(dp, "w", zipfile.ZIP_DEFLATED) as z:
        add_tree(z, "drifter-multi")
    pack_bytes = open(dp, "rb").read()

    # 2. mods, one jar per version group and loader
    for name, label, frange, mrange, (lo, hi), _ in GROUPS:
        root = os.path.join("variants", name)
        common = {"pack.mcmeta": pack_meta(lo, hi), "pack.png": ICON}
        jar(f"dist/mods/fabric/Drifter-fabric-{label}-{VERSION}.jar",
            {**common, "fabric.mod.json": fabric_json(frange), "assets/drifter/icon.png": ICON}, root)
        jar(f"dist/mods/neoforge/Drifter-neoforge-{label}-{VERSION}.jar",
            {**common, "META-INF/neoforge.mods.toml": mods_toml(True, mrange), "drifter.png": ICON}, root)
        jar(f"dist/mods/forge/Drifter-forge-{label}-{VERSION}.jar",
            {**common, "META-INF/mods.toml": mods_toml(False, mrange), "drifter.png": ICON}, root)

    # 3. Paper plugin: one jar per version range, each carrying only the pack for that range
    plugin_yml = open("paper/plugin.yml").read()
    for name, label, _, _, (lo, hi), (pmin, pmax) in GROUPS:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("pack.mcmeta", pack_meta(lo, hi))
            z.writestr("pack.png", ICON)
            add_tree(z, os.path.join("variants", name, "data"), "data/")
        pj = f"dist/paper/Drifter-paper-{label}-{VERSION}.jar"
        os.makedirs("dist/paper", exist_ok=True)
        with zipfile.ZipFile(pj, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("META-INF/MANIFEST.MF", "Manifest-Version: 1.0\r\n\r\n")
            z.writestr("plugin.yml", re.sub(r"^version: .*$", f"version: '{VERSION}-mc{label}'", plugin_yml, flags=re.M))
            add_tree(z, "paper/build/classes")
            z.writestr("Drifter.zip", buf.getvalue())
            z.writestr("drifter-range.txt", f"{pmin} {pmax} {label}\n")

    # 4. all mod jars in one archive for sending
    with zipfile.ZipFile("dist/Drifter-mods-fabric-neoforge-forge.zip", "w", zipfile.ZIP_DEFLATED) as z:
        add_tree(z, "dist/mods", "Drifter-mods/")
    for dp_, _, fs in os.walk("dist"):
        for f in sorted(fs):
            p = os.path.join(dp_, f)
            print(f"{os.path.getsize(p):>8}  {p}")


if __name__ == "__main__":
    main()
