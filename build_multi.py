#!/usr/bin/env python3
"""Builds Drifter for every Minecraft version from 1.21 to 26.4 as one data pack with overlays.

  root            1.21 - 1.21.4   (formats 48-61)  JSON text, SpawnX respawn data, chat settings menu
  drifter_1_21_5  1.21.5          (format 71)      SNBT text, respawn{} data, chat settings menu
  drifter_1_21_6  1.21.6 - 26.4   (formats 80-129) SNBT text, dialogs (settings screen + Quick Actions)
"""
import json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
import gen_pack
from validate import parse_snbt_at

MIN_FMT, MAX_FMT = 48, 129


def variants():
    modern = dict(gen_pack.F)
    snbt = {k: v for k, v in modern.items()
            if "/dialog/" not in k and "/tags/dialog/" not in k and "/function/ui/" not in k}
    snbt["data/drifter/function/settings.mcfunction"] = (
        "# No dialogs before 1.21.6: the settings screen is a clickable chat menu\n"
        "execute unless entity @s[type=minecraft:player] run return fail\n"
        "function drifter:menu\n")
    snbt["data/drifter/function/player/menu.mcfunction"] = snbt["data/drifter/function/player/menu.mcfunction"].replace(
        "run dialog show @s drifter:player", "run function drifter:player/info")
    snbt["data/drifter/function/load.mcfunction"] = snbt["data/drifter/function/load.mcfunction"].replace(
        "function drifter:ui/build\n", "")
    snbt["data/drifter/function/rtp/landed.mcfunction"] = snbt["data/drifter/function/rtp/landed.mcfunction"].replace(
        "Press your Quick Actions key or type ", "Type ")
    legacy = {}
    for k, v in snbt.items():
        if k.endswith(".mcfunction"):
            v = v.replace("if data entity @s respawn ", "if data entity @s SpawnX ")
            v = "\n".join(to_json_text(line) for line in v.split("\n"))
        legacy[k] = v
    return legacy, snbt, modern


COMP_AT = re.compile(r"(tellraw @[a-z](?:\[[^\]]*\])? |title @[a-z](?:\[[^\]]*\])? (?:title|subtitle|actionbar) )")


def legacy_obj(v):
    if isinstance(v, list):
        return [legacy_obj(x) for x in v]
    if not isinstance(v, dict):
        return v
    out = {}
    for k, x in v.items():
        if k == "click_event":
            a = x["action"]
            val = x.get("command", x.get("value", x.get("url")))
            out["clickEvent"] = {"action": a, "value": val}
        elif k == "hover_event":
            out["hoverEvent"] = {"action": "show_text", "contents": legacy_obj(x["value"])}
        elif k in ("extra", "with"):
            out[k] = legacy_obj(x)
        else:
            out[k] = x
    return out


def to_json_text(line):
    out, i = "", 0
    while True:
        m = COMP_AT.search(line, i)
        if not m:
            return out + line[i:]
        out += line[i:m.end()]
        v, e = parse_snbt_at(line, m.end())
        out += json.dumps(legacy_obj(v), ensure_ascii=False, separators=(",", ":"))
        i = e


def write(dirname, files):
    for k, v in files.items():
        p = os.path.join(dirname, k)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(v)


def main(out="drifter-multi"):
    legacy, snbt, modern = variants()
    assert set(legacy) <= set(snbt) <= set(modern), "every overlay must replace every base file"
    if os.path.isdir(out):
        shutil.rmtree(out)
    # standalone copies for validation
    for name, files in (("legacy", legacy), ("snbt", snbt), ("modern", modern)):
        write(os.path.join("variants", name), files)
    base = {k: v for k, v in legacy.items() if k != "pack.mcmeta"}
    write(out, base)
    write(os.path.join(out, "drifter_1_21_5"), {k: v for k, v in snbt.items() if k != "pack.mcmeta"})
    write(os.path.join(out, "drifter_1_21_6"), {k: v for k, v in modern.items() if k != "pack.mcmeta"})
    meta = {
        "pack": {
            "description": [{"text": "Drifter", "color": "aqua"},
                            {"text": "\nEvery death drops you somewhere random", "color": "gray"}],
            "pack_format": MIN_FMT,
            "supported_formats": [MIN_FMT, MAX_FMT],
            "min_format": MIN_FMT,
            "max_format": MAX_FMT,
        },
        "overlays": {"entries": [
            {"formats": {"min_inclusive": 71, "max_inclusive": 79}, "min_format": 71, "max_format": 79,
             "directory": "drifter_1_21_5"},
            {"formats": {"min_inclusive": 80, "max_inclusive": MAX_FMT}, "min_format": 80, "max_format": MAX_FMT,
             "directory": "drifter_1_21_6"},
        ]},
    }
    with open(os.path.join(out, "pack.mcmeta"), "w") as f:
        json.dump(meta, f, indent=2)
    print("built", out, len(base), len(snbt), len(modern))


if __name__ == "__main__":
    main()
