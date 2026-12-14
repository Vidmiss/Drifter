#!/usr/bin/env python3
"""Generates the Drifter datapack into ./drifter (source of truth for every file)."""
import json, os, shutil, textwrap

OUT = "drifter"
F = {}  # path -> content


def fn(name, body):
    F[f"data/drifter/function/{name}.mcfunction"] = textwrap.dedent(body).strip("\n") + "\n"


def js(path, obj):
    F[path] = json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


# ---------------------------------------------------------------- pack meta
js("pack.mcmeta", {
    "pack": {
        "description": [
            {"text": "Drifter", "color": "aqua"},
            {"text": "\nEvery death drops you somewhere random", "color": "gray"},
        ],
        "min_format": 121,
        "max_format": 129,
    }
})
js("data/minecraft/tags/function/load.json", {"values": ["drifter:load"]})
js("data/minecraft/tags/function/tick.json", {"values": ["drifter:tick"]})
js("data/drifter/tags/block/unsafe_landing.json", {"values": [
    "minecraft:cactus", "minecraft:magma_block", "minecraft:powder_snow", "minecraft:sweet_berry_bush",
    "minecraft:campfire", "minecraft:soul_campfire", "minecraft:pointed_dripstone", "minecraft:wither_rose",
    "minecraft:fire", "minecraft:soul_fire", "minecraft:cobweb", "minecraft:lava_cauldron"]})
js("data/minecraft/tags/dialog/quick_actions.json", {"values": ["drifter:player"]})

# Player-facing dialog (Quick Actions key)
js("data/drifter/dialog/player.json", {
    "type": "minecraft:multi_action",
    "title": {"text": "Drifter", "color": "aqua"},
    "body": {
        "type": "minecraft:plain_message",
        "width": 280,
        "contents": [
            {"text": "Every death sends you to a random safe spot in the world.\n", "color": "white"},
            {"text": "Your death point is the only way back to your stuff, so write it down.", "color": "gray"},
        ],
    },
    "actions": [
        {
            "label": "Where did I die?",
            "tooltip": "Shows your last death point and how far away it is",
            "action": {"type": "minecraft:run_command", "command": "trigger drifter set 1"},
        },
        {
            "label": "Current rules",
            "tooltip": "Shows how this server has Drifter set up",
            "action": {"type": "minecraft:run_command", "command": "trigger drifter set 2"},
        },
        {
            "label": {"text": "Settings (operators)", "color": "gold"},
            "tooltip": "Opens the settings screen. Needs operator permission.",
            "action": {"type": "minecraft:run_command", "command": "function drifter:settings"},
        },
    ],
    "columns": 1,
    "exit_action": {"label": "Close"},
})

# ---------------------------------------------------------------- load / tick
fn("load", """
    scoreboard objectives add drifter.died deathCount
    scoreboard objectives add drifter.pending dummy
    scoreboard objectives add drifter.tries dummy
    scoreboard objectives add drifter.count dummy "Drifts"
    scoreboard objectives add drifter.far dummy "Longest drift"
    scoreboard objectives add drifter.v dummy
    scoreboard objectives add drifter.cfg dummy
    scoreboard objectives add drifter trigger

    scoreboard players set #-1 drifter.v -1
    scoreboard players set #2 drifter.v 2
    scoreboard players set #4 drifter.v 4
    scoreboard players set #8 drifter.v 8
    scoreboard players set #10 drifter.v 10
    scoreboard players set #24 drifter.v 24
    scoreboard players set #25 drifter.v 25
    scoreboard players set #60 drifter.v 60
    scoreboard players set #1000 drifter.v 1000
    scoreboard players set #1000000 drifter.v 1000000

    execute unless data storage drifter:config mode run function drifter:config/defaults
    function drifter:config/sync
    function drifter:ui/build
    execute unless score #installed drifter.v matches 1 run function drifter:install
""")

fn("install", """
    # Runs once per world.
    # Full-size vanilla border in every dimension. This also undoes packs that shrank it.
    execute in minecraft:overworld run worldborder center 0 0
    execute in minecraft:overworld run worldborder set 59999968
    execute in minecraft:the_nether run worldborder center 0 0
    execute in minecraft:the_nether run worldborder set 59999968
    execute in minecraft:the_end run worldborder center 0 0
    execute in minecraft:the_end run worldborder set 59999968

    # Leftovers from the older Border RTP pack
    scoreboard objectives remove brtp.deaths
    scoreboard objectives remove brtp.ok
    scoreboard objectives remove brtp.x
    scoreboard objectives remove brtp.z

    scoreboard players set #installed drifter.v 1
    tellraw @a [{text:"Drifter ",color:"aqua"},{text:"is installed. Every death now drops you somewhere random in the world. ",color:"gray"},{text:"[Settings]",color:"gold",click_event:{action:"run_command",command:"/function drifter:settings"},hover_event:{action:"show_text",value:"Operators only"}},{text:" "},{text:"[Commands]",color:"gold",click_event:{action:"run_command",command:"/function drifter:help"},hover_event:{action:"show_text",value:"Operators only"}}]
""")

fn("tick", """
    scoreboard players enable @a drifter
    execute as @a[scores={drifter=1..}] at @s run function drifter:player/menu

    # @e never matches dead players, so these only fire once someone is alive again
    execute as @e[type=minecraft:player,tag=!drifter.seen] at @s run function drifter:core/first_seen
    execute as @e[type=minecraft:player,scores={drifter.died=1..}] at @s run function drifter:core/respawned
    # At most 2 teleports per tick, so chaos mode on a full server doesn't freeze it
    execute as @e[type=minecraft:player,scores={drifter.pending=1..},limit=2,sort=arbitrary] at @s run function drifter:rtp/attempt
""")

# ---------------------------------------------------------------- config
fn("config/defaults", """
    data merge storage drifter:config {mode:0,radius:0,near:3000,protect:10,join:1b,beds:0b,shuffle:0b,coords:1b,cx:0,cz:0}
""")

fn("config/sync", """
    execute store result score #mode drifter.cfg run data get storage drifter:config mode
    execute store result score #radius drifter.cfg run data get storage drifter:config radius
    execute store result score #near drifter.cfg run data get storage drifter:config near
    execute store result score #protect drifter.cfg run data get storage drifter:config protect
    execute store result score #join drifter.cfg run data get storage drifter:config join
    execute store result score #beds drifter.cfg run data get storage drifter:config beds
    execute store result score #shuffle drifter.cfg run data get storage drifter:config shuffle
    execute store result score #coords drifter.cfg run data get storage drifter:config coords
    execute store result score #cx drifter.cfg run data get storage drifter:config cx
    execute store result score #cz drifter.cfg run data get storage drifter:config cz

    # Keep values sane, whatever was typed into storage by hand
    execute unless score #mode drifter.cfg matches 0..1 run scoreboard players set #mode drifter.cfg 0
    execute if score #radius drifter.cfg matches ..-1 run scoreboard players set #radius drifter.cfg 0
    execute if score #near drifter.cfg matches ..499 run scoreboard players set #near drifter.cfg 500
    execute unless score #protect drifter.cfg matches 0..600 run scoreboard players set #protect drifter.cfg 10
""")

fn("config/apply", """
    # Called by the settings dialog's Save button. radius -1 means "keep the current custom size".
    execute store result score #oldr drifter.v run data get storage drifter:config radius
    $data merge storage drifter:config {mode:$(mode),radius:$(radius),near:$(near),protect:$(protect),join:$(join),beds:$(beds),shuffle:$(shuffle),coords:$(coords)}
    function drifter:config/sync
    execute if data storage drifter:config {radius:-1} store result storage drifter:config radius int 1 run scoreboard players get #oldr drifter.v
    function drifter:config/sync
    tellraw @s [{text:"Drifter ",color:"aqua"},{text:"settings saved.",color:"gray"}]
    function drifter:status
""")

fn("config/reset", """
    function drifter:config/defaults
    function drifter:config/sync
    tellraw @s [{text:"Drifter ",color:"aqua"},{text:"settings are back to their defaults.",color:"gray"}]
    function drifter:status
""")

fn("config/center_here", """
    execute unless entity @s[type=minecraft:player] run return fail
    execute unless dimension minecraft:overworld run return run tellraw @s [{text:"Drifter ",color:"aqua"},{text:"Stand in the Overworld to set the centre.",color:"red"}]
    execute store result storage drifter:config cx int 1 run data get entity @s Pos[0]
    execute store result storage drifter:config cz int 1 run data get entity @s Pos[2]
    function drifter:config/sync
    function drifter:status/build
    function drifter:config/center_msg with storage drifter:tmp st
""")

fn("config/center_msg", """
    $tellraw @s [{text:"Drifter ",color:"aqua"},{text:"centre set to X ",color:"gray"},{text:"$(cx)",color:"white"},{text:", Z ",color:"gray"},{text:"$(cz)",color:"white"},{text:". It only matters when the world area is smaller than the whole border.",color:"gray"}]
""")

fn("config/center_reset", """
    data merge storage drifter:config {cx:0,cz:0}
    function drifter:config/sync
    tellraw @s [{text:"Drifter ",color:"aqua"},{text:"centre reset to 0 0.",color:"gray"}]
""")

# ---------------------------------------------------------------- core
fn("core/first_seen", """
    tag @s add drifter.seen
    execute if score #join drifter.cfg matches 0 run return 0
    execute if entity @s[tag=drifter.exempt] run return 0
    execute if entity @s[gamemode=spectator] run return 0

    # Only brand-new players: never died, no levels, nothing in their inventory.
    # This keeps people who were already playing where they are when the pack is added.
    execute if data entity @s LastDeathLocation run return 0
    execute unless entity @s[level=0] run return 0
    execute if data entity @s Inventory[0] run return 0
    scoreboard players set @s drifter.pending 2
""")

fn("core/respawned", """
    scoreboard players reset @s drifter.died
    execute if entity @s[gamemode=spectator] run return 0
    execute if entity @s[tag=drifter.exempt] run return 0

    # Optional: a working bed, respawn anchor or /spawnpoint keeps you where you respawned
    execute if score #beds drifter.cfg matches 1 if data entity @s respawn run return run tellraw @s [{text:"Drifter ",color:"aqua"},{text:"You respawned at your spawn point, so you stay put this time.",color:"gray"}]

    scoreboard players set @s drifter.pending 1
    scoreboard players set @s drifter.tries 0
    execute if score #shuffle drifter.cfg matches 1 run function drifter:core/shuffle_others
""")

fn("core/shuffle_others", """
    tag @s add drifter.self
    execute as @e[type=minecraft:player,tag=!drifter.self,tag=!drifter.exempt,gamemode=!spectator] unless score @s drifter.pending matches 1.. run scoreboard players set @s drifter.pending 4
    tag @s remove drifter.self
    tellraw @a [{text:"Drifter ",color:"aqua"},{selector:"@s",color:"white"},{text:" died, so everyone drifts!",color:"gold"}]
""")

# ---------------------------------------------------------------- teleport
fn("rtp/attempt", """
    # Reasons (drifter.pending): 1 death, 2 first join, 3 admin, 4 chaos shuffle
    scoreboard players add @s drifter.tries 1
    function drifter:rtp/where
    # drifter.v: 1 landed, 0 no safe spot found, 2 landed on something nasty (re-roll right away)
    function drifter:rtp/try
    execute if score @s drifter.v matches 2 run function drifter:rtp/try
    execute if score @s drifter.v matches 2 run function drifter:rtp/try
    execute if score @s drifter.v matches 1 run return run function drifter:rtp/landed
    execute if score @s drifter.v matches 2 run effect give @s minecraft:resistance 2 4 true
    execute if score @s drifter.tries matches 6.. run return run function drifter:rtp/give_up
    title @s actionbar {text:"Looking for solid ground...",color:"gray"}
""")

fn("rtp/try", """
    scoreboard players set @s drifter.v 0
    function drifter:rtp/spread with storage drifter:tmp spread
    execute if score @s drifter.v matches 1 at @s if block ~ ~-1 ~ #drifter:unsafe_landing run scoreboard players set @s drifter.v 2
    execute if score @s drifter.v matches 1 at @s if block ~ ~ ~ #drifter:unsafe_landing run scoreboard players set @s drifter.v 2
""")

fn("rtp/where", """
    # Half-width of the Overworld border, minus a 16-block safety margin
    execute in minecraft:overworld store result score #half drifter.v run worldborder get
    scoreboard players operation #half drifter.v /= #2 drifter.v
    scoreboard players remove #half drifter.v 16
    execute if score #half drifter.v matches ..0 run scoreboard players set #half drifter.v 1

    # Default: configured centre, configured area (0 = the whole border)
    scoreboard players operation #x drifter.v = #cx drifter.cfg
    scoreboard players operation #z drifter.v = #cz drifter.cfg
    scoreboard players operation #r drifter.v = #radius drifter.cfg
    execute if score #r drifter.v matches ..0 run scoreboard players operation #r drifter.v = #half drifter.v

    # "Near" mode (not for first joins). After two failed tries it falls back to the world area.
    execute if score #mode drifter.cfg matches 1 unless score @s drifter.pending matches 2 if score @s drifter.tries matches ..2 run function drifter:rtp/near

    # Never reach past the border (assumes the border is centred on 0 0, as install sets it)
    scoreboard players operation #r drifter.v < #half drifter.v
    execute if score #r drifter.v matches ..0 run scoreboard players set #r drifter.v 1
    scoreboard players operation #lim drifter.v = #half drifter.v
    scoreboard players operation #lim drifter.v -= #r drifter.v
    scoreboard players operation #x drifter.v < #lim drifter.v
    scoreboard players operation #z drifter.v < #lim drifter.v
    scoreboard players operation #lim drifter.v *= #-1 drifter.v
    scoreboard players operation #x drifter.v > #lim drifter.v
    scoreboard players operation #z drifter.v > #lim drifter.v

    execute store result storage drifter:tmp spread.x int 1 run scoreboard players get #x drifter.v
    execute store result storage drifter:tmp spread.z int 1 run scoreboard players get #z drifter.v
    execute store result storage drifter:tmp spread.r int 1 run scoreboard players get #r drifter.v
""")

fn("rtp/near", """
    scoreboard players operation #r drifter.v = #near drifter.cfg
    execute if score @s drifter.tries matches 2 run scoreboard players operation #r drifter.v *= #4 drifter.v
    execute if score @s drifter.pending matches 1 run return run function drifter:rtp/center_death
    function drifter:rtp/center_here
""")

fn("rtp/center_death", """
    # Around the last death point. Nether deaths are scaled x8 to Overworld coordinates.
    # End and modded-dimension deaths keep the configured centre.
    execute unless data entity @s LastDeathLocation run return 0
    data modify storage drifter:tmp d set from entity @s LastDeathLocation
    execute unless data storage drifter:tmp d{dimension:"minecraft:overworld"} unless data storage drifter:tmp d{dimension:"minecraft:the_nether"} run return 0
    execute store result score #x drifter.v run data get storage drifter:tmp d.pos[0]
    execute store result score #z drifter.v run data get storage drifter:tmp d.pos[2]
    execute if data storage drifter:tmp d{dimension:"minecraft:the_nether"} run function drifter:rtp/scale_nether
""")

fn("rtp/center_here", """
    # Around where the player stands now (admin teleports and chaos shuffles)
    execute unless dimension minecraft:overworld unless dimension minecraft:the_nether run return 0
    execute store result score #x drifter.v run data get entity @s Pos[0]
    execute store result score #z drifter.v run data get entity @s Pos[2]
    execute if dimension minecraft:the_nether run function drifter:rtp/scale_nether
""")

fn("rtp/scale_nether", """
    scoreboard players operation #x drifter.v *= #8 drifter.v
    scoreboard players operation #z drifter.v *= #8 drifter.v
""")

fn("rtp/spread", """
    # spreadplayers picks a random spot in the square and skips water, lava and fire
    $execute in minecraft:overworld store success score @s drifter.v run spreadplayers $(x) $(z) 0 $(r) false @s
""")

fn("rtp/landed", """
    scoreboard players operation #reason drifter.v = @s drifter.pending
    scoreboard players reset @s drifter.pending
    scoreboard players reset @s drifter.tries
    scoreboard players add @s drifter.count 1

    execute store result storage drifter:tmp msg.x int 1 run data get entity @s Pos[0]
    execute store result storage drifter:tmp msg.y int 1 run data get entity @s Pos[1]
    execute store result storage drifter:tmp msg.z int 1 run data get entity @s Pos[2]
    execute store result storage drifter:tmp msg.t int 1 run scoreboard players get #protect drifter.cfg
    execute store result score #n drifter.v run data get entity @s Pos[0]
    function drifter:util/fmt
    data modify storage drifter:tmp msg.fx set from storage drifter:tmp out
    execute store result score #n drifter.v run data get entity @s Pos[1]
    function drifter:util/fmt
    data modify storage drifter:tmp msg.fy set from storage drifter:tmp out
    execute store result score #n drifter.v run data get entity @s Pos[2]
    function drifter:util/fmt
    data modify storage drifter:tmp msg.fz set from storage drifter:tmp out
    data modify storage drifter:tmp msg.title set value "Somewhere new"
    execute if score #reason drifter.v matches 2 run data modify storage drifter:tmp msg.title set value "Welcome, wanderer"
    execute if score #reason drifter.v matches 3.. run data modify storage drifter:tmp msg.title set value "Scattered"

    execute if score #protect drifter.cfg matches 1.. run function drifter:rtp/protect with storage drifter:tmp msg
    execute at @s run playsound minecraft:entity.enderman.teleport player @a ~ ~ ~ 1 1
    execute at @s run particle minecraft:reverse_portal ~ ~1 ~ 0.3 0.6 0.3 0.05 80
    function drifter:msg/landed with storage drifter:tmp msg
    execute if score #reason drifter.v matches 1 if score #coords drifter.cfg matches 1 run function drifter:msg/death_point
    execute if score #reason drifter.v matches 2 run tellraw @s [{text:"Drifter ",color:"aqua"},{text:"Welcome! On this server every death drops you somewhere random, so keep your death point in mind. Press your Quick Actions key or type ",color:"gray"},{text:"/trigger drifter",color:"white",click_event:{action:"suggest_command",command:"/trigger drifter"}},{text:" to find it again.",color:"gray"}]
""")

fn("rtp/protect", """
    $effect give @s minecraft:resistance $(t) 4 true
    $title @s actionbar {text:"Spawn protection for $(t) seconds",color:"aqua"}
""")

fn("rtp/give_up", """
    scoreboard players reset @s drifter.pending
    scoreboard players reset @s drifter.tries
    tellraw @s [{text:"Drifter ",color:"aqua"},{text:"Couldn't find solid ground, so you stay here this time.",color:"red"}]
""")

# ---------------------------------------------------------------- messages
fn("msg/landed", """
    title @s times 10 60 20
    $title @s subtitle {text:"X $(fx)   Z $(fz)",color:"gray"}
    $title @s title {text:"$(title)",color:"aqua"}
    $tellraw @s [{text:"Drifter ",color:"aqua"},{text:"You landed at ",color:"gray"},{text:"$(fx) $(fy) $(fz)",color:"white",underlined:true,click_event:{action:"copy_to_clipboard",value:"$(x) $(y) $(z)"},hover_event:{action:"show_text",value:"Click to copy"}}]
""")

fn("msg/fill_death", """
    # Copies LastDeathLocation into drifter:tmp msg.dx/dy/dz/dim. Fails if there is none.
    execute unless data entity @s LastDeathLocation run return fail
    data modify storage drifter:tmp d set from entity @s LastDeathLocation
    execute store result storage drifter:tmp msg.dx int 1 run data get storage drifter:tmp d.pos[0]
    execute store result storage drifter:tmp msg.dy int 1 run data get storage drifter:tmp d.pos[1]
    execute store result storage drifter:tmp msg.dz int 1 run data get storage drifter:tmp d.pos[2]
    data modify storage drifter:tmp msg.dim set from storage drifter:tmp d.dimension
    execute store result score #n drifter.v run data get storage drifter:tmp d.pos[0]
    function drifter:util/fmt
    data modify storage drifter:tmp msg.fdx set from storage drifter:tmp out
    execute store result score #n drifter.v run data get storage drifter:tmp d.pos[1]
    function drifter:util/fmt
    data modify storage drifter:tmp msg.fdy set from storage drifter:tmp out
    execute store result score #n drifter.v run data get storage drifter:tmp d.pos[2]
    function drifter:util/fmt
    data modify storage drifter:tmp msg.fdz set from storage drifter:tmp out
    execute if data storage drifter:tmp d{dimension:"minecraft:overworld"} run data modify storage drifter:tmp msg.dim set value "the Overworld"
    execute if data storage drifter:tmp d{dimension:"minecraft:the_nether"} run data modify storage drifter:tmp msg.dim set value "the Nether"
    execute if data storage drifter:tmp d{dimension:"minecraft:the_end"} run data modify storage drifter:tmp msg.dim set value "the End"
    return 1
""")

fn("msg/death_point", """
    # After a death teleport: where you died and roughly how far that is
    execute unless function drifter:msg/fill_death run return 0
    function drifter:msg/dist_from_here
    execute if score #samedim drifter.v matches 1.. run scoreboard players operation @s drifter.far > #dist drifter.v
    execute if score #samedim drifter.v matches 1 run return run function drifter:msg/death_far with storage drifter:tmp msg
    execute if score #samedim drifter.v matches 2 run return run function drifter:msg/death_nether with storage drifter:tmp msg
    function drifter:msg/death_other with storage drifter:tmp msg
""")

fn("msg/dist_from_here", """
    # #samedim = 1 when the death point is in the player's current dimension; msg.dist = rough distance
    data modify storage drifter:tmp here set from entity @s Dimension
    execute store success score #samedim drifter.v run data modify storage drifter:tmp here set from storage drifter:tmp d.dimension
    execute store success score #samedim drifter.v if score #samedim drifter.v matches 0
    execute store result score #ax drifter.v run data get entity @s Pos[0]
    execute store result score #az drifter.v run data get entity @s Pos[2]
    execute store result score #bx drifter.v run data get storage drifter:tmp d.pos[0]
    execute store result score #bz drifter.v run data get storage drifter:tmp d.pos[2]
    function drifter:util/distance
    scoreboard players operation #n drifter.v = #dist drifter.v
    function drifter:util/fmt
    data modify storage drifter:tmp msg.dist set from storage drifter:tmp out
    # A Nether death seen from the Overworld: compare in Overworld coordinates (x8)
    execute if score #samedim drifter.v matches 0 if data entity @s {Dimension:"minecraft:overworld"} if data storage drifter:tmp d{dimension:"minecraft:the_nether"} run function drifter:msg/dist_nether
""")

fn("msg/dist_nether", """
    scoreboard players operation #bx drifter.v *= #8 drifter.v
    scoreboard players operation #bz drifter.v *= #8 drifter.v
    function drifter:util/distance
    scoreboard players operation #n drifter.v = #dist drifter.v
    function drifter:util/fmt
    data modify storage drifter:tmp msg.dist set from storage drifter:tmp out
    scoreboard players set #samedim drifter.v 2
""")

fn("msg/death_far", """
    $tellraw @s [{text:"Drifter ",color:"aqua"},{text:"You died at ",color:"gray"},{text:"$(fdx) $(fdy) $(fdz)",color:"white",underlined:true,click_event:{action:"copy_to_clipboard",value:"$(dx) $(dy) $(dz)"},hover_event:{action:"show_text",value:"Click to copy"}},{text:" in $(dim), about ",color:"gray"},{text:"$(dist)",color:"gold"},{text:" blocks from here.",color:"gray"}]
""")

fn("msg/death_nether", """
    $tellraw @s [{text:"Drifter ",color:"aqua"},{text:"You died at ",color:"gray"},{text:"$(fdx) $(fdy) $(fdz)",color:"white",underlined:true,click_event:{action:"copy_to_clipboard",value:"$(dx) $(dy) $(dz)"},hover_event:{action:"show_text",value:"Click to copy"}},{text:" in the Nether. That's about ",color:"gray"},{text:"$(dist)",color:"gold"},{text:" Overworld blocks from here, or an eighth of that through the Nether.",color:"gray"}]
""")

fn("msg/death_other", """
    $tellraw @s [{text:"Drifter ",color:"aqua"},{text:"You died at ",color:"gray"},{text:"$(fdx) $(fdy) $(fdz)",color:"white",underlined:true,click_event:{action:"copy_to_clipboard",value:"$(dx) $(dy) $(dz)"},hover_event:{action:"show_text",value:"Click to copy"}},{text:" in $(dim).",color:"gray"}]
""")

fn("util/fmt", """
    # Writes score #n drifter.v into storage drifter:tmp out with dots between thousands: 1.234.567, -5.000, 42
    data modify storage drifter:tmp f.s set value ""
    execute if score #n drifter.v matches ..-1 run data modify storage drifter:tmp f.s set value "-"
    execute if score #n drifter.v matches ..-1 run scoreboard players operation #n drifter.v *= #-1 drifter.v
    scoreboard players operation #fm drifter.v = #n drifter.v
    scoreboard players operation #fm drifter.v /= #1000000 drifter.v
    scoreboard players operation #fk drifter.v = #n drifter.v
    scoreboard players operation #fk drifter.v /= #1000 drifter.v
    scoreboard players operation #fk drifter.v %= #1000 drifter.v
    scoreboard players operation #fu drifter.v = #n drifter.v
    scoreboard players operation #fu drifter.v %= #1000 drifter.v
    execute store result storage drifter:tmp f.m int 1 run scoreboard players get #fm drifter.v
    execute store result storage drifter:tmp f.k int 1 run scoreboard players get #fk drifter.v
    execute store result storage drifter:tmp f.u int 1 run scoreboard players get #fu drifter.v
    # Leading zeros inside a group: 1.005.020
    data modify storage drifter:tmp f.kp set value ""
    execute if score #fk drifter.v matches 10..99 run data modify storage drifter:tmp f.kp set value "0"
    execute if score #fk drifter.v matches 0..9 run data modify storage drifter:tmp f.kp set value "00"
    data modify storage drifter:tmp f.up set value ""
    execute if score #fu drifter.v matches 10..99 run data modify storage drifter:tmp f.up set value "0"
    execute if score #fu drifter.v matches 0..9 run data modify storage drifter:tmp f.up set value "00"
    execute if score #fm drifter.v matches 1.. run return run function drifter:util/fmt_m with storage drifter:tmp f
    execute if score #fk drifter.v matches 1.. run return run function drifter:util/fmt_k with storage drifter:tmp f
    function drifter:util/fmt_u with storage drifter:tmp f
""")

fn("util/fmt_m", """
    $data modify storage drifter:tmp out set value "$(s)$(m).$(kp)$(k).$(up)$(u)"
""")

fn("util/fmt_k", """
    $data modify storage drifter:tmp out set value "$(s)$(k).$(up)$(u)"
""")

fn("util/fmt_u", """
    $data modify storage drifter:tmp out set value "$(s)$(u)"
""")

fn("util/distance", """
    # Rough 2D distance between (#ax,#az) and (#bx,#bz), within about 4%.
    # Uses 0.96*max + 0.4*min so it never overflows, even across the whole 60-million-block world.
    scoreboard players operation #dx drifter.v = #ax drifter.v
    scoreboard players operation #dx drifter.v -= #bx drifter.v
    scoreboard players operation #dz drifter.v = #az drifter.v
    scoreboard players operation #dz drifter.v -= #bz drifter.v
    execute if score #dx drifter.v matches ..-1 run scoreboard players operation #dx drifter.v *= #-1 drifter.v
    execute if score #dz drifter.v matches ..-1 run scoreboard players operation #dz drifter.v *= #-1 drifter.v
    scoreboard players operation #hi drifter.v = #dx drifter.v
    scoreboard players operation #hi drifter.v > #dz drifter.v
    scoreboard players operation #lo drifter.v = #dx drifter.v
    scoreboard players operation #lo drifter.v < #dz drifter.v
    scoreboard players operation #hi drifter.v *= #24 drifter.v
    scoreboard players operation #lo drifter.v *= #10 drifter.v
    scoreboard players operation #hi drifter.v += #lo drifter.v
    scoreboard players operation #hi drifter.v /= #25 drifter.v
    scoreboard players operation #dist drifter.v = #hi drifter.v
""")

# ---------------------------------------------------------------- player menu (/trigger drifter)
fn("player/menu", """
    execute if score @s drifter matches 1 run function drifter:player/info
    execute if score @s drifter matches 2 run function drifter:player/rules
    execute if score @s drifter matches 3 run dialog show @s drifter:player
    scoreboard players set @s drifter 0
""")

fn("player/info", """
    scoreboard players add @s drifter.count 0
    scoreboard players add @s drifter.far 0
    scoreboard players operation #n drifter.v = @s drifter.count
    function drifter:util/fmt
    data modify storage drifter:tmp msg.cnt set from storage drifter:tmp out
    scoreboard players operation #n drifter.v = @s drifter.far
    function drifter:util/fmt
    data modify storage drifter:tmp msg.far set from storage drifter:tmp out
    function drifter:player/stats with storage drifter:tmp msg
    execute unless function drifter:msg/fill_death run return run tellraw @s [{text:"Drifter ",color:"aqua"},{text:"You haven't died yet.",color:"gray"}]
    function drifter:msg/dist_from_here
    execute if score #samedim drifter.v matches 1 run return run function drifter:msg/death_far with storage drifter:tmp msg
    execute if score #samedim drifter.v matches 2 run return run function drifter:msg/death_nether with storage drifter:tmp msg
    function drifter:msg/death_other with storage drifter:tmp msg
""")

fn("player/stats", """
    $tellraw @s [{text:"Drifter ",color:"aqua"},{text:"You have drifted ",color:"gray"},{text:"$(cnt)",color:"white"},{text:" times. Longest drift from a death point: ",color:"gray"},{text:"$(far)",color:"white"},{text:" blocks.",color:"gray"}]
""")

fn("player/rules", """
    function drifter:status/build
    function drifter:status/rules with storage drifter:tmp st
""")

# ---------------------------------------------------------------- status (/function drifter:status)
fn("status", """
    function drifter:status/build
    function drifter:status/rules with storage drifter:tmp st
    tellraw @s [{text:"  ",color:"gray"},{text:"[Edit settings]",color:"gold",click_event:{action:"run_command",command:"/function drifter:settings"}},{text:"  "},{text:"[Teleport me]",color:"aqua",click_event:{action:"run_command",command:"/function drifter:teleport"}}]
""")

fn("status/build", """
    execute in minecraft:overworld store result score #half drifter.v run worldborder get
    scoreboard players operation #half drifter.v /= #2 drifter.v
    scoreboard players operation #n drifter.v = #half drifter.v
    function drifter:util/fmt
    data modify storage drifter:tmp st.half set from storage drifter:tmp out
    scoreboard players operation #n drifter.v = #radius drifter.cfg
    function drifter:util/fmt
    data modify storage drifter:tmp st.radius set from storage drifter:tmp out
    scoreboard players operation #n drifter.v = #near drifter.cfg
    function drifter:util/fmt
    data modify storage drifter:tmp st.near set from storage drifter:tmp out
    execute store result storage drifter:tmp st.protect int 1 run scoreboard players get #protect drifter.cfg
    scoreboard players operation #n drifter.v = #cx drifter.cfg
    function drifter:util/fmt
    data modify storage drifter:tmp st.cx set from storage drifter:tmp out
    scoreboard players operation #n drifter.v = #cz drifter.cfg
    function drifter:util/fmt
    data modify storage drifter:tmp st.cz set from storage drifter:tmp out

    data modify storage drifter:tmp st.where set value "anywhere inside the world border"
    execute if score #radius drifter.cfg matches 1.. run function drifter:status/where_radius with storage drifter:tmp st
    execute if score #mode drifter.cfg matches 1 run function drifter:status/where_near with storage drifter:tmp st

    data modify storage drifter:tmp st.s_join set value "off"
    execute if score #join drifter.cfg matches 1 run data modify storage drifter:tmp st.s_join set value "on"
    data modify storage drifter:tmp st.s_beds set value "always drift"
    execute if score #beds drifter.cfg matches 1 run data modify storage drifter:tmp st.s_beds set value "keep you there"
    data modify storage drifter:tmp st.s_mode set value "anywhere in the world area"
    execute if score #mode drifter.cfg matches 1 run data modify storage drifter:tmp st.s_mode set value "near where they died"
    data modify storage drifter:tmp st.area set value "the whole world border"
    execute if score #radius drifter.cfg matches 1.. run function drifter:status/area with storage drifter:tmp st
    data modify storage drifter:tmp st.s_coords set value "off"
    execute if score #coords drifter.cfg matches 1 run data modify storage drifter:tmp st.s_coords set value "on"
    data modify storage drifter:tmp st.s_shuffle set value "off"
    execute if score #shuffle drifter.cfg matches 1 run data modify storage drifter:tmp st.s_shuffle set value "ON: one death moves everyone"
""")

fn("status/where_radius", """
    $data modify storage drifter:tmp st.where set value "within $(radius) blocks of $(cx) $(cz)"
""")

fn("status/area", """
    $data modify storage drifter:tmp st.area set value "$(radius) blocks around $(cx) $(cz)"
""")

fn("status/where_near", """
    $data modify storage drifter:tmp st.where set value "within $(near) blocks of where you died"
""")

fn("status/rules", """
    tellraw @s {text:"--- Drifter ---",color:"aqua"}
    $tellraw @s [{text:"After a death you land ",color:"gray"},{text:"$(where)",color:"white"},{text:". The border reaches $(half) blocks from the centre.",color:"gray"}]
    $tellraw @s [{text:"Spawn protection: ",color:"gray"},{text:"$(protect)s",color:"white"},{text:"   First-join teleport: ",color:"gray"},{text:"$(s_join)",color:"white"}]
    $tellraw @s [{text:"Beds and anchors: ",color:"gray"},{text:"$(s_beds)",color:"white"},{text:"   Chaos mode: ",color:"gray"},{text:"$(s_shuffle)",color:"white"}]
""")

# ---------------------------------------------------------------- settings dialog (/function drifter:settings)
radius_presets = [
    (0, "Whole world border"),
    (10000000, "Within 10.000.000 blocks"),
    (5000000, "Within 5.000.000 blocks"),
    (1000000, "Within 1.000.000 blocks"),
    (500000, "Within 500.000 blocks"),
    (100000, "Within 100.000 blocks"),
    (25000, "Within 25.000 blocks"),
    (10000, "Within 10.000 blocks"),
]


def snbt(v):
    """Minimal JSON-ish -> SNBT printer (unquoted keys, quoted strings)."""
    if isinstance(v, bool):
        return "1b" if v else "0b"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, list):
        return "[" + ",".join(snbt(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ",".join(f"{k}:{snbt(x)}" for k, x in v.items()) + "}"
    raise TypeError(v)


TEMPLATE = ("function drifter:config/apply {mode:$(mode),radius:$(radius),near:$(near),protect:$(protect),"
            "join:$(join),beds:$(beds),shuffle:$(shuffle),coords:$(coords)}")

settings_dialog = {
    "type": "minecraft:multi_action",
    "title": {"text": "Drifter settings", "color": "aqua"},
    "body": {"type": "minecraft:plain_message", "width": 310,
             "contents": {"text": "Changes apply to the next teleport. Players can open their own menu with the Quick Actions key.", "color": "gray"}},
    "inputs": [
        {"type": "minecraft:single_option", "key": "mode", "label": "Where players land", "width": 310,
         "options": [{"id": "0", "display": "Anywhere in the world area"},
                     {"id": "1", "display": "Near where they died"}]},
        {"type": "minecraft:single_option", "key": "radius", "label": "World area", "width": 310,
         "options": [{"id": str(v), "display": t} for v, t in radius_presets]
                    + [{"id": "-1", "display": "Keep the current custom size"}]},
        {"type": "minecraft:number_range", "key": "near", "label": "Near-death radius", "width": 310,
         "start": 500, "end": 25000, "step": 500, "initial": 3000},
        {"type": "minecraft:number_range", "key": "protect", "label": "Spawn protection (seconds)", "width": 310,
         "start": 0, "end": 30, "step": 1, "initial": 10},
        {"type": "minecraft:boolean", "key": "join", "label": "Teleport brand-new players on first join",
         "on_true": "1b", "on_false": "0b"},
        {"type": "minecraft:boolean", "key": "beds", "label": "Beds and respawn anchors cancel the teleport",
         "on_true": "1b", "on_false": "0b"},
        {"type": "minecraft:boolean", "key": "shuffle", "label": "Chaos mode: one death moves everyone",
         "on_true": "1b", "on_false": "0b"},
        {"type": "minecraft:boolean", "key": "coords", "label": "Tell players where they died",
         "on_true": "1b", "on_false": "0b"},
    ],
    "actions": [
        {"label": {"text": "Save", "color": "green"}, "tooltip": "Apply these settings",
         "action": {"type": "minecraft:dynamic/run_command", "template": TEMPLATE}},
        {"label": "Restore defaults", "tooltip": "Whole border, 10s protection, first-join teleport on",
         "action": {"type": "minecraft:run_command", "command": "function drifter:config/reset"}},
        {"label": "Teleport me now", "tooltip": "Random teleport for you, right now",
         "action": {"type": "minecraft:run_command", "command": "function drifter:teleport"}},
        {"label": {"text": "Scatter everyone now", "color": "gold"}, "tooltip": "Every online player gets a random teleport",
         "action": {"type": "minecraft:run_command", "command": "function drifter:scatter_all"}},
        {"label": "Centre on my position", "tooltip": "Only used when the world area is smaller than the whole border",
         "action": {"type": "minecraft:run_command", "command": "function drifter:config/center_here"}},
        {"label": "Show current rules", "tooltip": "Prints the current settings in chat",
         "action": {"type": "minecraft:run_command", "command": "function drifter:status"}},
    ],
    "columns": 2,
    "exit_action": {"label": "Close"},
}

# ---------------------------------------------------------------- chat settings menu (/function drifter:menu)
fn("menu", """
    execute unless entity @s[type=minecraft:player] run return fail
    function drifter:status/build
    function drifter:menu/next
    function drifter:menu/show with storage drifter:tmp st
""")

radius_cycle = [v for v, _ in radius_presets]
nxt = ["    data modify storage drifter:tmp st.n_radius set value 0"]
for a, b in zip(radius_cycle, radius_cycle[1:] + [radius_cycle[0]]):
    nxt.append(f"    execute if score #radius drifter.cfg matches {a} run data modify storage drifter:tmp st.n_radius set value {b}")
fn("menu/next", "\n".join([
    "    # Values the buttons switch to",
    "    execute store result storage drifter:tmp st.n_mode int 1 if score #mode drifter.cfg matches 0",
    "    execute store result storage drifter:tmp st.n_join byte 1 if score #join drifter.cfg matches 0",
    "    execute store result storage drifter:tmp st.n_beds byte 1 if score #beds drifter.cfg matches 0",
    "    execute store result storage drifter:tmp st.n_shuffle byte 1 if score #shuffle drifter.cfg matches 0",
    "    execute store result storage drifter:tmp st.n_coords byte 1 if score #coords drifter.cfg matches 0",
] + nxt + [
    "    scoreboard players operation #t drifter.v = #near drifter.cfg",
    "    scoreboard players add #t drifter.v 500",
    "    execute if score #t drifter.v matches 25001.. run scoreboard players set #t drifter.v 25000",
    "    execute store result storage drifter:tmp st.near_up int 1 run scoreboard players get #t drifter.v",
    "    scoreboard players operation #t drifter.v = #near drifter.cfg",
    "    scoreboard players remove #t drifter.v 500",
    "    execute if score #t drifter.v matches ..499 run scoreboard players set #t drifter.v 500",
    "    execute store result storage drifter:tmp st.near_dn int 1 run scoreboard players get #t drifter.v",
    "    scoreboard players operation #t drifter.v = #protect drifter.cfg",
    "    scoreboard players add #t drifter.v 5",
    "    execute if score #t drifter.v matches 61.. run scoreboard players set #t drifter.v 60",
    "    execute store result storage drifter:tmp st.prot_up int 1 run scoreboard players get #t drifter.v",
    "    scoreboard players operation #t drifter.v = #protect drifter.cfg",
    "    scoreboard players remove #t drifter.v 5",
    "    execute if score #t drifter.v matches ..-1 run scoreboard players set #t drifter.v 0",
    "    execute store result storage drifter:tmp st.prot_dn int 1 run scoreboard players get #t drifter.v",
]))


def btn(label, color, cmd, hover):
    return ('{text:"[' + label + ']",color:"' + color + '",click_event:{action:"run_command",command:"' + cmd +
            '"},hover_event:{action:"show_text",value:"' + hover + '"}}')


def setb(key, val, label, hover, color="gold"):
    return btn(label, color, "/function drifter:config/set {key:'" + key + "',value:$(" + val + ")}", hover)


SP = '{text:" "}'
fn("menu/show", "\n".join([
    '    tellraw @s {text:"--- Drifter settings (click to change) ---",color:"aqua"}',
    '    $tellraw @s [{text:"Landing: ",color:"gray"},{text:"$(s_mode) ",color:"white"},' + setb("mode", "n_mode", "switch", "Toggle between the whole area and near the death point") + ']',
    '    $tellraw @s [{text:"World area: ",color:"gray"},{text:"$(area) ",color:"white"},' + setb("radius", "n_radius", "next size", "Cycles: whole border, 10M, 5M, 1M, 500k, 100k, 25k, 10k") + ',' + SP + ',' + btn("shrink", "gold", "/function drifter:radius/shrink", "Halve the landing radius") + ',' + SP + ',' + btn("grow", "gold", "/function drifter:radius/grow", "Double the landing radius") + ']',
    '    $tellraw @s [{text:"Near-death radius: ",color:"gray"},{text:"$(near) ",color:"white"},' + setb("near", "near_dn", "-500", "Smaller") + ',' + SP + ',' + setb("near", "near_up", "+500", "Bigger") + ']',
    '    $tellraw @s [{text:"Spawn protection: ",color:"gray"},{text:"$(protect)s ",color:"white"},' + setb("protect", "prot_dn", "-5", "Shorter") + ',' + SP + ',' + setb("protect", "prot_up", "+5", "Longer") + ']',
    '    $tellraw @s [{text:"First-join teleport: ",color:"gray"},{text:"$(s_join) ",color:"white"},' + setb("join", "n_join", "toggle", "Brand-new players start somewhere random") + ']',
    '    $tellraw @s [{text:"Beds and anchors: ",color:"gray"},{text:"$(s_beds) ",color:"white"},' + setb("beds", "n_beds", "toggle", "Whether a working bed or anchor cancels the teleport") + ']',
    '    $tellraw @s [{text:"Chaos mode: ",color:"gray"},{text:"$(s_shuffle) ",color:"white"},' + setb("shuffle", "n_shuffle", "toggle", "One death moves everyone") + ']',
    '    $tellraw @s [{text:"Death coordinates: ",color:"gray"},{text:"$(s_coords) ",color:"white"},' + setb("coords", "n_coords", "toggle", "Tell players where they died") + ']',
    '    tellraw @s [' + ",".join([
        btn("Teleport me", "aqua", "/function drifter:teleport", "Random teleport for you, right now"), SP,
        btn("Scatter everyone", "gold", "/function drifter:scatter_all", "Every online player gets a random teleport"), SP,
        btn("Centre here", "aqua", "/function drifter:config/center_here", "Used when the world area is smaller than the border"), SP,
        btn("Defaults", "red", "/function drifter:config/reset", "Restore the default settings")]) + ']',
]))

fn("config/set", """
    # Used by the chat menu: /function drifter:config/set {key:'near',value:3000}
    $data modify storage drifter:config $(key) set value $(value)
    function drifter:config/sync
    function drifter:menu
""")

fn("ui/build", f"""
    # Dialog skeleton. Not a macro line, so the $(...) in the template stays literal
    # until the client fills it in from the inputs.
    data modify storage drifter:ui settings set value {snbt(settings_dialog)}
""")

prep = [
    "# Mark the current values as the dialog's starting values",
    "execute store result storage drifter:ui settings.inputs[0].options[0].initial byte 1 if score #mode drifter.cfg matches 0",
    "execute store result storage drifter:ui settings.inputs[0].options[1].initial byte 1 if score #mode drifter.cfg matches 1",
]
for i, (v, _) in enumerate(radius_presets):
    prep.append(f"execute store result storage drifter:ui settings.inputs[1].options[{i}].initial byte 1 if score #radius drifter.cfg matches {v}")
prep.append("execute store result storage drifter:ui settings.inputs[1].options[%d].initial byte 1 %s" % (
    len(radius_presets), " ".join(f"unless score #radius drifter.cfg matches {v}" for v, _ in radius_presets)))
prep += [
    "execute store result storage drifter:ui settings.inputs[2].initial int 1 run scoreboard players get #near drifter.cfg",
    "execute store result storage drifter:ui settings.inputs[3].initial int 1 run scoreboard players get #protect drifter.cfg",
    "execute store result storage drifter:ui settings.inputs[4].initial byte 1 run scoreboard players get #join drifter.cfg",
    "execute store result storage drifter:ui settings.inputs[5].initial byte 1 run scoreboard players get #beds drifter.cfg",
    "execute store result storage drifter:ui settings.inputs[6].initial byte 1 run scoreboard players get #shuffle drifter.cfg",
    "execute store result storage drifter:ui settings.inputs[7].initial byte 1 run scoreboard players get #coords drifter.cfg",
]
fn("ui/prepare", "\n".join(prep))

fn("ui/show", """
    $dialog show @s $(settings)
""")

fn("settings", """
    execute unless entity @s[type=minecraft:player] run return fail
    function drifter:ui/prepare
    function drifter:ui/show with storage drifter:ui
""")

# ---------------------------------------------------------------- admin API
# ---------------------------------------------------------------- landing radius commands (operators)
fn("radius/set", """
    # /function drifter:radius/set {blocks:5000}   (0 = the whole world border)
    $scoreboard players set #t drifter.v $(blocks)
    execute if score #t drifter.v matches ..-1 run scoreboard players set #t drifter.v 0
    execute if score #t drifter.v matches 1..15 run scoreboard players set #t drifter.v 16
    function drifter:radius/apply
""")

fn("radius/shrink", """
    # Halves the landing radius (the whole border counts as its half-width)
    function drifter:radius/current
    scoreboard players operation #t drifter.v /= #2 drifter.v
    execute if score #t drifter.v matches ..15 run scoreboard players set #t drifter.v 16
    function drifter:radius/apply
""")

fn("radius/grow", """
    # Doubles the landing radius; past the border it becomes the whole border again
    execute if score #radius drifter.cfg matches 0 run return run tellraw @s [{text:"Drifter ",color:"aqua"},{text:"The landing area is already the whole world border.",color:"gray"}]
    scoreboard players operation #t drifter.v = #radius drifter.cfg
    scoreboard players operation #t drifter.v *= #2 drifter.v
    function drifter:radius/apply
""")

fn("radius/reset", """
    scoreboard players set #t drifter.v 0
    function drifter:radius/apply
""")

fn("radius/current", """
    # #t = current landing radius in blocks, with "whole border" turned into the border's half-width
    scoreboard players operation #t drifter.v = #radius drifter.cfg
    execute in minecraft:overworld store result score #half drifter.v run worldborder get
    scoreboard players operation #half drifter.v /= #2 drifter.v
    scoreboard players remove #half drifter.v 16
    execute if score #t drifter.v matches 0 run scoreboard players operation #t drifter.v = #half drifter.v
""")

fn("radius/apply", """
    # Saves #t as the landing radius. Anything as big as the border becomes "whole border" (0).
    execute in minecraft:overworld store result score #half drifter.v run worldborder get
    scoreboard players operation #half drifter.v /= #2 drifter.v
    scoreboard players remove #half drifter.v 16
    execute if score #t drifter.v >= #half drifter.v run scoreboard players set #t drifter.v 0
    execute store result storage drifter:config radius int 1 run scoreboard players get #t drifter.v
    function drifter:config/sync
    function drifter:status/build
    function drifter:radius/tell with storage drifter:tmp st
""")

fn("radius/tell", """
    $tellraw @s [{text:"Drifter ",color:"aqua"},{text:"Players now land within ",color:"gray"},{text:"$(area)",color:"white"},{text:". ",color:"gray"},{text:"[shrink]",color:"gold",click_event:{action:"run_command",command:"/function drifter:radius/shrink"},hover_event:{action:"show_text",value:"Halve it"}},{text:" "},{text:"[grow]",color:"gold",click_event:{action:"run_command",command:"/function drifter:radius/grow"},hover_event:{action:"show_text",value:"Double it"}},{text:" "},{text:"[whole border]",color:"gold",click_event:{action:"run_command",command:"/function drifter:radius/reset"}}]
""")

fn("help", """
    tellraw @s {text:"--- Drifter commands (operators) ---",color:"aqua"}
    tellraw @s [{text:"/function drifter:settings",color:"white",click_event:{action:"suggest_command",command:"/function drifter:settings"}},{text:"  settings screen",color:"gray"}]
    tellraw @s [{text:"/function drifter:radius/set {blocks:5000}",color:"white",click_event:{action:"suggest_command",command:"/function drifter:radius/set {blocks:5000}"}},{text:"  exact landing radius (0 = whole border)",color:"gray"}]
    tellraw @s [{text:"/function drifter:radius/shrink",color:"white",click_event:{action:"suggest_command",command:"/function drifter:radius/shrink"}},{text:"  halve it   ",color:"gray"},{text:"/function drifter:radius/grow",color:"white",click_event:{action:"suggest_command",command:"/function drifter:radius/grow"}},{text:"  double it",color:"gray"}]
    tellraw @s [{text:"/function drifter:radius/reset",color:"white",click_event:{action:"suggest_command",command:"/function drifter:radius/reset"}},{text:"  whole border again",color:"gray"}]
    tellraw @s [{text:"/execute as <player> run function drifter:teleport",color:"white",click_event:{action:"suggest_command",command:"/execute as @p run function drifter:teleport"}},{text:"  teleport one player   ",color:"gray"},{text:"/function drifter:scatter_all",color:"white",click_event:{action:"suggest_command",command:"/function drifter:scatter_all"}},{text:"  everyone",color:"gray"}]
    tellraw @s [{text:"/function drifter:status",color:"white",click_event:{action:"suggest_command",command:"/function drifter:status"}},{text:"  current rules   ",color:"gray"},{text:"/function drifter:uninstall",color:"white",click_event:{action:"suggest_command",command:"/function drifter:uninstall"}},{text:"  remove everything",color:"gray"}]
""")

fn("teleport", """
    # Usage: /execute as <player> run function drifter:teleport
    execute unless entity @s[type=minecraft:player] run return fail
    scoreboard players set @s drifter.pending 3
    scoreboard players set @s drifter.tries 0
""")

fn("scatter_all", """
    execute as @e[type=minecraft:player,tag=!drifter.exempt,gamemode=!spectator] run scoreboard players set @s drifter.tries 0
    execute as @e[type=minecraft:player,tag=!drifter.exempt,gamemode=!spectator] run scoreboard players set @s drifter.pending 4
    tellraw @a [{text:"Drifter ",color:"aqua"},{text:"Everyone is being scattered!",color:"gold"}]
""")

fn("uninstall", """
    # Removes every trace of Drifter. Disable the pack right after: /datapack disable <name>
    scoreboard objectives remove drifter.died
    scoreboard objectives remove drifter.pending
    scoreboard objectives remove drifter.tries
    scoreboard objectives remove drifter.count
    scoreboard objectives remove drifter.far
    scoreboard objectives remove drifter.v
    scoreboard objectives remove drifter.cfg
    scoreboard objectives remove drifter
    data remove storage drifter:config mode
    data remove storage drifter:config radius
    data remove storage drifter:config near
    data remove storage drifter:config protect
    data remove storage drifter:config join
    data remove storage drifter:config beds
    data remove storage drifter:config shuffle
    data remove storage drifter:config coords
    data remove storage drifter:config cx
    data remove storage drifter:config cz
    data remove storage drifter:ui settings
    data remove storage drifter:tmp spread
    data remove storage drifter:tmp msg
    data remove storage drifter:tmp st
    data remove storage drifter:tmp d
    data remove storage drifter:tmp here
    tag @a remove drifter.seen
    tellraw @s [{text:"Drifter ",color:"aqua"},{text:"removed. Now disable the pack: ",color:"gray"},{text:"[/datapack list]",color:"white",click_event:{action:"suggest_command",command:"/datapack list"}}]
""")


def write():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    for p, c in F.items():
        full = os.path.join(OUT, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(c)
    print(f"wrote {len(F)} files")


if __name__ == "__main__":
    write()
